"""Section breaks for Second Brain ep 1: a short paper chapter card BETWEEN script sections (never over speech).

The creator's script splits the episode into sections; each section after the hook opens with a 2.4 s card
inserted at the cut where the section's first sentence starts. The card tears in over the last frame before the
break and tears away to the first frame after it; voice is silent during the card (music bed runs under it).

usage (venv python):  chapters.py stills        -> p3/stills/chapters/*.jpg
                      chapters.py build         -> edited/p3_ch.mp4 (edited/p3.mp4 + cards)
"""
import json, subprocess, sys, wave
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as PL                                   # noqa: E402
import sb_style as S                                # noqa: E402
X = S.X

P = Path(__file__).resolve().parent
ROOT = P.parent
BODY = ROOT / "edited" / "p3.mp4"
OUT = ROOT / "edited" / "p3_ch.mp4"
TMP = P / "_chapters"
CARD = 2.4                  # seconds
T_IN, T_OUT = 0.45, 0.4     # tear in / tear away

SECTIONS = PL.SECTIONS


def join_frames():
    """Frame index (edited timeline) of the cut where each section starts: the segment holding its first word."""
    segs = json.load(open(ROOT / "work" / "cut" / "p3_segs.json"))["segments"]
    out = []
    for mic, *_ in SECTIONS:
        f = 0
        for sg in segs:
            if sg["mic_t"] - 0.8 <= mic <= sg["mic_t"] + sg["nf"] / 30:   # whisper word starts run early
                out.append(f)
                break
            f += sg["nf"]
        else:
            raise SystemExit(f"no segment for mic {mic}")
    return out


def grab_frame(src, idx):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", f"select=eq(n\\,{idx})", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombuffer("RGB", (S.W, S.H), raw, "raw", "RGB", 0, 1).convert("RGBA")


def card_frame(t, sec, before, after):
    _, part, l1, l2 = sec
    card = Image.new("RGBA", (S.W, S.H), (0, 0, 0, 255))
    PL.chapter_card(card, t, part, l1, l2)
    if t < T_IN:                                    # tear in over the frame before the break
        m = X.tear_mask(S.ease_in_out(t / T_IN), seed=7)
        out = before.copy()
        card.putalpha(m)
        out.alpha_composite(card)
        return out.convert("RGB")
    if t > CARD - T_OUT:                            # tear away to the frame after it
        p = (t - (CARD - T_OUT)) / T_OUT
        m = X.tear_mask(S.ease_in_out(p), seed=11)
        out = card.copy()
        nxt = after.copy()
        nxt.putalpha(m)
        out.alpha_composite(nxt)
        return out.convert("RGB")
    return card.convert("RGB")


def render_card(i, sec, before, after, path):
    n = int(round(CARD * X.FPS))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S.W}x{S.H}",
                            "-r", str(X.FPS), "-i", "-", "-c:v", "hevc_videotoolbox", "-b:v", "24M", "-tag:v", "hvc1",
                            "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    for k in range(n):
        enc.stdin.write(card_frame(k / X.FPS, sec, before, after).tobytes())
    enc.stdin.close()
    enc.wait()
    # audio: paper sound on the tear in and a softer one on the tear away
    a = np.zeros(int(CARD * X.SR), np.float32)
    for t, kind, g in ((0.0, "paper", -18), (CARD - T_OUT, "whoosh", -26)):
        y = X.sfx(kind, 40 + i)
        k = int(t * X.SR)
        a[k:k + len(y)] += y[:len(a) - k] * 10 ** (g / 20)
    wav = path.with_suffix(".wav")
    with wave.open(str(wav), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(X.SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    return wav


def build():
    TMP.mkdir(exist_ok=True)
    joins = join_frames()
    print("breaks at", [round(f / 30, 2) for f in joins])
    vids, wavs = [], []
    for i, (sec, f) in enumerate(zip(SECTIONS, joins)):
        before, after = grab_frame(BODY, f - 1), grab_frame(BODY, f)
        p = TMP / f"card{i}.mp4"
        wavs.append(render_card(i, sec, before, after, p))
        vids.append(p)
    # one re-encode: body pieces + cards through the concat filter (frame-exact cuts)
    edges = [0] + joins + [None]
    inputs = ["-i", str(BODY)]
    for v, w in zip(vids, wavs):
        inputs += ["-i", str(v), "-i", str(w)]
    fc, labels = [], []
    for k in range(len(edges) - 1):
        a, b = edges[k], edges[k + 1]
        tv = f"trim=start_frame={a}" + (f":end_frame={b}" if b is not None else "")
        ta = f"atrim=start={a / 30:.6f}" + (f":end={b / 30:.6f}" if b is not None else "")
        fc.append(f"[0:v]{tv},setpts=PTS-STARTPTS[v{k}];[0:a]{ta},asetpts=PTS-STARTPTS,"
                  f"aformat=sample_rates=48000:channel_layouts=stereo[a{k}]")
        labels.append(f"[v{k}][a{k}]")
        if k < len(vids):
            fc.append(f"[{1 + 2 * k}:v]setpts=PTS-STARTPTS[cv{k}];[{2 + 2 * k}:a]aformat=sample_rates=48000:"
                      f"channel_layouts=stereo[ca{k}]")
            labels.append(f"[cv{k}][ca{k}]")
    fc.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[v]", "-map",
                    "[a]", "-c:v", "hevc_videotoolbox", "-b:v", "24M", "-tag:v", "hvc1", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(OUT)], check=True)
    print("wrote", OUT)


if __name__ == "__main__":
    if sys.argv[1] == "stills":
        d = P / "stills" / "chapters"
        d.mkdir(parents=True, exist_ok=True)
        blank = Image.new("RGBA", (S.W, S.H), (40, 40, 40, 255))
        for i, sec in enumerate(SECTIONS):
            for t in (0.25, 1.4, CARD - 0.2):
                card_frame(t, sec, blank, blank).resize((1280, 720)).save(d / f"c{i}_{t:.2f}.jpg", quality=85)
        print(d)
    elif sys.argv[1] == "build":
        build()
