"""Standalone 4K animation, episode 5: find your real bottleneck before optimising.
"Find out whether you're limited by prefill, decode, KV-cache capacity, scheduling, or the number of available GPUs."
(t=0 is "Find"). Metrics named are ones vLLM / the GPU actually expose (TTFT, inter-token latency, KV-cache usage,
waiting requests, GPU utilisation).

usage: bottlenecks.py still t [t ...]   -> series/stills/bneck_<t>.jpg
       bottlenecks.py render             -> ~/Desktop/Model deployment final/animations/Find your bottleneck.mp4
"""
import math, subprocess, sys, wave
from pathlib import Path
from PIL import Image
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from explainer import *          # noqa: F401,F403

P = Path(__file__).resolve().parent
OUT = Path.home() / "Desktop/Model deployment final/animations/Find your bottleneck.mp4"
LEN = 8.6
T_LIM, T_SCAN, T_FOOT = 1.38, 6.3, 7.1
PURPLE = (170, 140, 230)
CARDS = [  # title, what it means, metric to watch, start, gauge value, colour
    ("Prefill", "reading the prompt", "time to first token", 1.94, 0.78, ORANGE),
    ("Decode", "one token at a time", "inter-token latency", 2.58, 0.62, TEAL),
    ("KV-cache capacity", "memory for context", "KV-cache usage %", 3.16, 0.93, YELLOW),
    ("Scheduling", "who runs next", "requests waiting", 4.18, 0.70, PURPLE),
    ("Number of GPUs", "raw compute you have", "GPU utilisation", 5.20, 0.88, RED),
]
X0, CW, GAP, Y0, CH = 110, 320, 25, 290, 560


def gauge(d, img, cx, cy, r, v, col, a):
    # track, coloured fill up to v, and a needle
    box = [s(cx - r), s(cy - r), s(cx + r), s(cy + r)]
    d.d.arc(box, 180, 360, fill=(58, 54, 50), width=s(18))
    if v > 0:
        d.d.arc(box, 180, 180 + 180 * v, fill=col if v < 0.85 else RED, width=s(18))
    ang = math.pi * (1 + v)
    nx, ny = cx + (r - 30) * math.cos(ang), cy + (r - 30) * math.sin(ang)
    d.line([s(cx), s(cy), s(nx), s(ny)], fill=WHITE + (int(255 * a),), width=s(5))
    d.ellipse([s(cx - 10), s(cy - 10), s(cx + 10), s(cy + 10)], fill=WHITE + (int(255 * a),))


def frame(t):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    full_bg(img)
    d = Draw(img)
    heading(img, t + 0.1, "Diagnose first", "What is actually limiting you?", x=120, y=80)
    pos = clamp((t - T_SCAN) / 0.32 - 0.5, 0, 4)          # magnifier position in card units
    scan_i = int(pos + 0.5) if T_SCAN < t < T_SCAN + 0.32 * 5.5 else -1
    for i, (title, what, metric, t0, v, col) in enumerate(CARDS):
        p = prog(t, t0 - 0.1, 0.35)
        if p <= 0:
            # empty slot so the row reads as "five things to check"
            q = ease_out(prog(t, T_LIM - 0.2, 0.4))
            x = X0 + i * (CW + GAP)
            if q > 0:
                rrect(d, (x, Y0, x + CW, Y0 + CH), 22, outline=with_alpha((54, 50, 46), q), width=2)
                draw_text(img, (x + CW / 2, Y0 + CH / 2), "?", font("Black", 60), (60, 56, 52), "mm", alpha=q)
            continue
        a = clamp(p * 2)
        sc = ease_back(p)
        x = X0 + i * (CW + GAP)
        cx = x + CW / 2
        w, h = CW * sc, CH * sc
        lit = scan_i == i
        rrect(d, (cx - w / 2, Y0 + CH / 2 - h / 2, cx + w / 2, Y0 + CH / 2 + h / 2), 22,
              fill=with_alpha((28, 26, 24), a), outline=with_alpha(WHITE if lit else col, a), width=5 if lit else 3)
        draw_text(img, (x + 28, Y0 + 30), f"{i + 1}", font("Black", 30), col, alpha=a)
        draw_text(img, (x + 28, Y0 + 72), title, font("Black", 32 if len(title) < 15 else 28), WHITE, alpha=a)
        draw_text(img, (x + 28, Y0 + 116), what, font("Medium", 21), GREY, alpha=a)
        # live gauge: sweeps up, then wobbles a little
        g = ease_out(prog(t, t0, 0.8))
        val = v * g + 0.025 * math.sin(t * 3.1 + i * 1.7) * g
        gauge(d, img, cx, Y0 + 330, 105, clamp(val), col, a)
        draw_text(img, (cx - 105, Y0 + 362), "low", font("Medium", 17), GREY, "mm", alpha=a)
        draw_text(img, (cx + 105, Y0 + 362), "high", font("Medium", 17), GREY, "mm", alpha=a)
        # metric to watch
        draw_text(img, (x + 28, Y0 + 440), "WATCH", font("Bold", 18), GREY, alpha=a)
        sp = pill(metric, 20, (48, 44, 40), (230, 224, 214), padx=14, pady=8)
        paste_scaled(img, sp, x + 28 + sp.width / K / 2, Y0 + 494, 1.0, a)
    # magnifier sweeping across the row
    if t > T_SCAN - 0.2:
        mx = X0 + CW / 2 + pos * (CW + GAP)
        ma = clamp((t - T_SCAN + 0.2) / 0.3)
        my = Y0 + 300
        d.ellipse([s(mx - 46), s(my - 46), s(mx + 46), s(my + 46)], outline=WHITE + (int(255 * ma),), width=s(7))
        d.line([s(mx + 32), s(my + 32), s(mx + 70), s(my + 70)], fill=WHITE + (int(255 * ma),), width=s(10))
    f = ease_out(prog(t, T_FOOT, 0.45))
    draw_text(img, (960, 948 - 10 * (1 - f)), "Measure first. Then pick the optimisation that fixes it.",
              font("Bold", 32), YELLOW, "mm", alpha=f)
    return img


EVENTS = [(0.0, "whoosh"), (T_LIM - 0.2, "paper")] + [(c[3], "pop") for c in CARDS] + \
         [(T_SCAN + k * 0.32, "tick") for k in range(5)] + [(T_FOOT, "paper")]


def render():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    n = int(LEN * FPS)
    tmp = OUT.with_suffix(".v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "hevc_videotoolbox", "-b:v", "24M", "-tag:v", "hvc1",
                            "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for i in range(n):
        enc.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    fx = mix_sfx(EVENTS, LEN)[:int(LEN * SR)]
    wv = OUT.with_suffix(".wav")
    with wave.open(str(wv), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(fx, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(wv), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0", "-c:a", "aac", "-b:a", "256k", str(OUT)],
                   check=True)
    tmp.unlink()
    wv.unlink()


if __name__ == "__main__":
    if sys.argv[1] == "still":
        (P / "stills").mkdir(exist_ok=True)
        for t in sys.argv[2:]:
            frame(float(t)).convert("RGB").resize((1280, 720), Image.LANCZOS).save(
                P / "stills" / f"bneck_{float(t):04.1f}.jpg", quality=85)
    else:
        render()
