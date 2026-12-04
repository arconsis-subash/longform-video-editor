"""Find every moment the speaker is NOT looking into the camera, so each one gets covered by an overlay.

usage: gaze_scan.py VIDEO OUT.json [--fps 5] [--start S] [--end E] [--csv existing.csv]
                    [--covered covered.json] [--cuts cuts.json] [--sheet sheet.jpg]

  VIDEO       the base cut you will put overlays on (timings match that file)
  --covered   JSON list [[t0, t1], ...] of times already covered by full-screen overlays
              (plan.py list --json); look-aways outside them are reported as UNCOVERED
  --cuts      JSON list of jump-cut times; cuts not inside a covered span are reported too
  --sheet     contact sheet with one frame per look-away, for checking by eye (needs Pillow)

Look-away = no face, head turned (yaw) or tilted (pitch) away from the speaker's own camera-facing pose,
pupils off-centre, or eyes nearly closed for longer than a blink. Baselines come from the video itself.
"""
import argparse, csv, json, os, statistics, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FACEPOSE = HERE / "gaze" / "facepose"

YAW_MAX, PITCH_MAX, PUPIL_MAX, EYE_MIN = 14.0, 12.0, 0.12, 0.45   # deviations that count as "away"
MERGE_GAP, MIN_LEN, PAD = 0.45, 0.3, 0.25                            # seconds


def ensure_facepose():
    if FACEPOSE.exists():
        return
    subprocess.run(["swiftc", "-O", "-swift-version", "5", str(HERE / "gaze/facepose.swift"), "-o", str(FACEPOSE)],
                   check=True, stderr=subprocess.DEVNULL)


def fnum(x):
    return float(x) if x not in ("", None) else None


def load(path):
    rows = []
    for r in csv.DictReader(open(path)):
        rows.append({k: (int(v) if k == "faces" else fnum(v)) for k, v in r.items()})
    return rows


def baseline(rows):
    """Camera-facing pose of THIS speaker: medians over frames whose head is roughly frontal."""
    front = [r for r in rows if r["faces"] and r["yaw"] is not None and abs(r["yaw"]) < 10]
    if len(front) < 5:
        front = [r for r in rows if r["faces"]]

    def med(k):
        v = [r[k] for r in front if r[k] is not None]
        return statistics.median(v) if v else None
    pl, pr = med("pupil_l"), med("pupil_r")
    return {"yaw": med("yaw") or 0.0, "pitch": med("pitch"), "pupil": (pl + pr) / 2 if pl and pr else None,
            "eye_open": med("eye_open")}


def reason(r, b):
    if not r["faces"]:
        return "no face"
    if r["yaw"] is not None and abs(r["yaw"] - b["yaw"]) > YAW_MAX:
        return "head turned"
    if r["pitch"] is not None and b["pitch"] is not None and abs(r["pitch"] - b["pitch"]) > PITCH_MAX:
        return "head tilted"
    ps = [p for p in (r["pupil_l"], r["pupil_r"]) if p is not None]
    if ps and b["pupil"] is not None and abs(sum(ps) / len(ps) - b["pupil"]) > PUPIL_MAX:
        return "eyes off-centre"
    if r["eye_open"] is not None and b["eye_open"] and r["eye_open"] < EYE_MIN * b["eye_open"]:
        return "eyes closed / looking down"
    return None


def intervals(rows, b, step):
    out = []
    for r in rows:
        why = reason(r, b)
        if why is None:
            continue
        if out and r["t"] - out[-1]["t1"] <= MERGE_GAP:
            out[-1]["t1"] = r["t"] + step
            out[-1]["why"].add(why)
        else:
            out.append({"t0": r["t"], "t1": r["t"] + step, "why": {why}})
    res = []
    for iv in out:
        if iv["t1"] - iv["t0"] < MIN_LEN:
            continue                       # a blink or a glance shorter than a beat
        res.append({"t0": round(max(0, iv["t0"] - PAD), 2), "t1": round(iv["t1"] + PAD, 2),
                    "why": ", ".join(sorted(iv["why"]))})
    return res


def minus(iv, covered):
    """Parts of [t0, t1] that no covered span hides."""
    parts = [(iv["t0"], iv["t1"])]
    for c0, c1 in covered:
        nxt = []
        for a, z in parts:
            if c1 <= a or c0 >= z:
                nxt.append((a, z))
                continue
            if a < c0:
                nxt.append((a, c0))
            if z > c1:
                nxt.append((c1, z))
        parts = nxt
    return [(round(a, 2), round(z, 2)) for a, z in parts if z - a >= 0.15]


def sheet(video, ivs, path):
    from PIL import Image, ImageDraw
    tiles = []
    with tempfile.TemporaryDirectory() as td:
        for i, iv in enumerate(ivs[:60]):
            t = (iv["t0"] + iv["t1"]) / 2
            f = Path(td) / f"{i}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                            "-vf", "scale=480:-2", str(f)], check=True)
            im = Image.open(f).convert("RGB")
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, im.width, 26], fill=(0, 0, 0))
            d.text((6, 6), f"{iv['t0']:.1f}-{iv['t1']:.1f}s  {iv['why']}", fill=(255, 220, 90))
            tiles.append(im)
    if not tiles:
        return
    cols = 4
    w, h = tiles[0].size
    out = Image.new("RGB", (w * cols, h * ((len(tiles) + cols - 1) // cols)), (20, 20, 20))
    for i, im in enumerate(tiles):
        out.paste(im, ((i % cols) * w, (i // cols) * h))
    out.save(path, quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--fps", type=float, default=5)
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float)
    ap.add_argument("--csv")
    ap.add_argument("--covered")
    ap.add_argument("--cuts")
    ap.add_argument("--sheet")
    o = ap.parse_args()

    csv_path = o.csv
    if not csv_path:
        ensure_facepose()
        csv_path = str(Path(o.out).with_suffix(".csv"))
        cmd = [str(FACEPOSE), o.video, csv_path, str(o.fps), str(o.start)] + ([str(o.end)] if o.end else [])
        subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL)
    rows = load(csv_path)
    b = baseline(rows)
    ivs = intervals(rows, b, 1 / o.fps)
    covered = json.load(open(o.covered)) if o.covered else []
    report = {"video": o.video, "baseline": b, "away": ivs}
    if o.covered:
        report["uncovered"] = [{"t0": a, "t1": z, "why": iv["why"]} for iv in ivs for a, z in minus(iv, covered)]
    if o.cuts:
        cuts = json.load(open(o.cuts))
        report["uncovered_cuts"] = [c for c in cuts if not any(c0 - 0.05 <= c <= c1 + 0.05 for c0, c1 in covered)]
    json.dump(report, open(o.out, "w"), indent=1, ensure_ascii=False)

    total = sum(iv["t1"] - iv["t0"] for iv in ivs)
    span = (rows[-1]["t"] - rows[0]["t"]) if rows else 0
    print(f"{len(ivs)} look-away moments, {total:.1f} s of {span:.0f} s "
          f"(baseline yaw {b['yaw']:.1f}°, pitch {b['pitch'] if b['pitch'] is None else round(b['pitch'], 1)}°)")
    for iv in ivs:
        print(f"  {iv['t0']:8.2f} - {iv['t1']:8.2f}  {iv['why']}")
    if "uncovered" in report:
        u = report["uncovered"]
        print(f"UNCOVERED: {len(u)} spans, {sum(x['t1'] - x['t0'] for x in u):.1f} s" + ("" if u else "  -> all covered"))
        for x in u:
            print(f"  {x['t0']:8.2f} - {x['t1']:8.2f}  {x['why']}")
    if o.sheet:
        sheet(o.video, report.get("uncovered") or ivs, o.sheet)
        print("sheet:", o.sheet)
    sys.exit(1 if report.get("uncovered") else 0)


if __name__ == "__main__":
    main()
