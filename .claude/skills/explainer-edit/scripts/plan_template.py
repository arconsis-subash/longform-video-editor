"""Explainer-style overlay plan for one video. Copy to <project>/pN/plan.py and fill the BEATS section.

usage: plan.py still <t> [<t> ...]      -> stills/t_<t>.jpg
       plan.py sheet                    -> stills/sheet.jpg (one still per beat, mid-beat)
       plan.py list [--json]            -> beat list / work/pN_covered.json (full-screen spans for gaze_scan)
       plan.py pacing                   -> longest stretches without a new visual (must stay under the limits)
       plan.py render [start end] [--preview]

Run with ~/longform-video-editor/.venv/bin/python (system python has no numpy).
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "longform-video-editor/tools/reference"))
sys.path.insert(0, str(Path.home() / ".claude/skills/explainer-edit/scripts"))
from PIL import Image                                   # noqa: E402
import explainer as X                                   # noqa: E402
import beats as B                                       # noqa: E402

P = Path(__file__).resolve().parent                     # <project>/pN
ROOT = P.parent
EP = P.name                                             # "p1"
SRC = str(ROOT / "base" / f"{EP}.mp4")                  # graded, cut episode (no overlays)
OUT = ROOT / "edited" / f"{EP}.mp4"
A = P / "assets"                                        # screenshots, clips, photos (+ credits.txt)
WORDS = json.load(open(ROOT / "work" / f"{EP}_base_words.json"))   # whisper words of the BASE CUT: [{"w","s","e"}]

B.set_theme("dark")                                     # one theme per video: "dark" or "light"


def at(word, after=0.0):
    """Start time of the first word starting with `word` (case-insensitive) at or after `after`."""
    w0 = word.lower()
    for w in WORDS:
        if w["s"] >= after - 0.05 and w["w"].lower().strip(".,?!:;\"'„“").startswith(w0):
            return w["s"]
    raise KeyError(f"{word} after {after}")


def end(word, after=0.0):
    w0 = word.lower()
    for w in WORDS:
        if w["s"] >= after - 0.05 and w["w"].lower().strip(".,?!:;\"'„“").startswith(w0):
            return w["e"]
    raise KeyError(f"{word} after {after}")


scenes, events, zooms = [], [], []


def add(t0, t1, kind="full", name="", tin=0.0, tout=0.0, blur=0, sfx="auto", marks=()):
    """Register a beat. Explainer style uses hard cuts (tin=tout=0) for full beats; give tin>0 for a paper wipe.
    blur=<px> blurs the speaker behind an overlay beat. sfx: 'auto' (from B.SFX_FOR), a kind, or None.
    marks: absolute times where something new builds inside the beat (tiles, bars, highlights); pacing counts them."""
    def deco(fn):
        nm = name or getattr(fn, "__qualname__", "beat").split(".")[0]
        sc = X.Scene(t0, t1, fn, kind, nm, tin, tout)
        sc.blur = blur
        sc.marks = list(marks)
        scenes.append(sc)
        k = B.SFX_FOR.get(nm.split(".")[0]) if sfx == "auto" else sfx
        if k:
            events.append((t0, k))
        return fn
    return deco


def zoom(t0, t1, z=1.06):
    zooms.append((t0, t1, z))


def frame_hold(t0, t1, z=2.0, cx=0.5, cy=0.48):
    """Tight head-and-shoulders crop for a camera window (cuts in, slow 3 % drift). Default framing for camera
    moments: face about a fifth to a quarter of the width (creator feedback 2026-12-04: wide shots feel too far)."""
    zooms.append((t0, t1, z, cx, cy, "hold"))


# ======================= BEATS (write them in timeline order) =======================
# Every beat lands on its word: t0 = at("word"); element times inside a beat are at("other") - t0.
# Example:
# t = at("studiert");  add(t, end("studiert") + 0.4, "overlay")(B.keyword("studiert"))
# t = at("Bachelor");  add(t, at("schlaflose"))(B.icon_tiles([("Bachelor", A/"cap.png", 0),
#                                                           ("Master", A/"cap2.png", at("Master") - t),
#                                                           ("Praktika", A/"case.png", at("Praktika") - t)]))
# t = at("Kapitel");   add(t, t + 2.6, sfx="rise")(B.chapter(2, "Die Ursachen"))
# t = at("meiner", 140); add(t, at("Fazit"), "overlay", sfx=None)(B.tag("Meinung"))
# t = at("Akademisierungswelle"); add(t, t + 4.5, "overlay", blur=14)(B.definition("Akademisierungswelle", "..."))

# ====================================================================================


def close_gaps(max_gap=0.35):
    """Full beats that hand over to another full beat must touch: a 0.05 s gap flashes 1-3 frames of raw camera.
    Runs automatically before every mode."""
    fulls = sorted((sc for sc in scenes if sc.kind == "full"), key=lambda c: c.t0)
    for a, b in zip(fulls, fulls[1:]):
        if 0 < b.t0 - a.t1 <= max_gap:
            a.t1 = b.t0


def covered():
    return [[round(sc.t0, 3), round(sc.t1, 3)] for sc in scenes if sc.kind == "full"]


def pacing(limit_hook=3.0, limit_body=6.0, hook_end=50.0, total=None):
    """Longest gaps between visual changes (beat starts/ends). The style needs one every ~2-4 s."""
    marks = sorted({0.0} | {sc.t0 for sc in scenes} | {sc.t1 for sc in scenes} | {m for sc in scenes for m in sc.marks}
                   | ({total} if total else set()))
    bad = []
    for a, b in zip(marks, marks[1:]):
        lim = limit_hook if a < hook_end else limit_body
        if b - a > lim:
            bad.append((a, b, b - a))
    return bad


def frame_at(t):
    import subprocess
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", SRC, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{X.W}x{X.H}", "-"], capture_output=True).stdout
    return Image.frombuffer("RGB", (X.W, X.H), raw, "raw", "RGB", 0, 1)


def still(t):
    from PIL import ImageFilter
    base = X.zoom_frame(frame_at(t), *X.zoom_params(zooms, t))
    act = [sc for sc in scenes if sc.active(t)]
    blur = max([sc.blur for sc in act if sc.blur] or [0])
    if blur:
        base = base.filter(ImageFilter.GaussianBlur(X.s(blur)))
    img = base.convert("RGBA")
    for sc in sorted(act, key=lambda c: c.kind != "full"):
        layer = Image.new("RGBA", (X.W, X.H), (0, 0, 0, 0))
        sc.fn(layer, t - sc.t0, sc.t1 - sc.t0)
        img.alpha_composite(layer)
    return img.convert("RGB").resize((1920, 1080), Image.LANCZOS)


if __name__ == "__main__":
    close_gaps()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    (P / "stills").mkdir(exist_ok=True)
    if cmd == "still":
        for t in map(float, sys.argv[2:]):
            still(t).save(P / "stills" / f"t_{t:07.2f}.jpg", quality=90)
    elif cmd == "sheet":
        ims = [still((sc.t0 + sc.t1) / 2).resize((640, 360)) for sc in scenes]
        cols = 4
        sheet = Image.new("RGB", (640 * cols, 360 * ((len(ims) + cols - 1) // cols)))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % cols) * 640, (i // cols) * 360))
        sheet.save(P / "stills" / "sheet.jpg", quality=85)
    elif cmd == "list":
        if "--json" in sys.argv:
            out = ROOT / "work" / f"{EP}_covered.json"
            out.write_text(json.dumps(covered()))
            print(out)
        else:
            for sc in scenes:
                print(f"{sc.t0:8.2f} {sc.t1:8.2f} {sc.kind:8s} blur={sc.blur:<3} {sc.name}")
            print(len(scenes), "beats")
    elif cmd == "pacing":
        for a, b, d in pacing():
            print(f"  {a:8.2f} -> {b:8.2f}   {d:4.1f}s without a new visual")
    elif cmd == "render":
        nums = [float(x) for x in sys.argv[2:] if not x.startswith("--")]
        start, stop = (nums + [0.0, None])[:2] if nums else (0.0, None)
        OUT.parent.mkdir(exist_ok=True)
        X.run(SRC, str(OUT), scenes, zooms, events, start, stop, preview_scale=0.5 if "--preview" in sys.argv else 1)
        print(OUT)
