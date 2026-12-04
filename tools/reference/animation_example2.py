"""Standalone 4K animation, episode 4 summary:
"So the short version is: use vLLM for inference efficiency, Kubernetes for compute orchestration, and KServe when
 you want a model-serving control plane. Choose Knative only if its traffic-based behavior matches your workload."
(t=0 is "So")

usage: stack_summary.py still t [t ...]   -> series/stills/stack_<t>.jpg
       stack_summary.py render             -> ~/Desktop/Model deployment final/animations/The short version - stack.mp4
"""
import math, subprocess, sys, wave
from pathlib import Path
from PIL import Image
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from explainer import *          # noqa: F401,F403

P = Path(__file__).resolve().parent
OUT = Path.home() / "Desktop/Model deployment final/animations/The short version - stack.mp4"
LEN = 18.6
T_VLLM, T_INF, T_K8S, T_COMP, T_KS, T_CP, T_KN, T_ONLY, T_TRAF, T_MATCH = \
    2.68, 4.22, 5.36, 6.62, 8.72, 10.74, 12.5, 13.0, 15.22, 16.38
GREEN = (96, 196, 140)
BLUE = (110, 150, 230)


def slab(img, d, t, t0, t_role, y, x0, x1, h, name, role, tags, col, rise):
    p = ease_out(prog(t, t0 - 0.1, 0.5))
    if p <= 0:
        return
    dy = rise * (1 - p)
    a = clamp(p * 1.6)
    rrect(d, (x0, y + dy, x1, y + h + dy), 20, fill=with_alpha((30, 28, 26), a), outline=with_alpha(col, a), width=3)
    rrect(d, (x0, y + dy, x0 + 12, y + h + dy), 6, fill=with_alpha(col, a))
    draw_text(img, (x0 + 40, y + 26 + dy), name, font("Black", 44), WHITE, alpha=a)
    q = ease_out(prog(t, t_role, 0.4))
    draw_text(img, (x0 + 40, y + 84 + dy), role, font("Bold", 26), col, alpha=a * q)
    # small tags on the right side of the slab
    xx = x1 - 30
    for i, tg in enumerate(reversed(tags)):
        sp = pill(tg, 18, (52, 48, 44), (220, 214, 204), padx=12, pady=6)
        w = sp.width / K
        pp = prog(t, t_role + 0.2 + (len(tags) - 1 - i) * 0.12, 0.3)
        if pp > 0:
            paste_scaled(img, sp, xx - w / 2, y + h / 2 + dy, ease_back(pp), min(1, pp * 2.5) * a)
        xx -= w + 10


def use_label(img, t, t0, y, text):
    """'use … for …' line on the far left, in the order he says it."""
    a = ease_out(prog(t, t0, 0.35))
    draw_text(img, (120, y), text, font("Bold", 24), GREY, alpha=a)


def knative(img, d, t):
    p = prog(t, T_KN - 0.1, 0.4)
    if p <= 0:
        return
    x0, y0, x1, y1 = 1230, 330, 1800, 880
    a = clamp(p * 2)
    sc = ease_back(p)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = (x1 - x0) * sc, (y1 - y0) * sc
    b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    rrect(d, b, 20, fill=with_alpha((26, 24, 22), a))
    # dashed outline = optional
    for (ax, ay), (bx, by) in (((b[0], b[1]), (b[2], b[1])), ((b[2], b[1]), (b[2], b[3])),
                               ((b[2], b[3]), (b[0], b[3])), ((b[0], b[3]), (b[0], b[1]))):
        L = math.dist((ax, ay), (bx, by))
        k = 0
        while k * 26 < L:
            f0, f1 = k * 26 / L, min(1, (k * 26 + 16) / L)
            d.line([s(ax + (bx - ax) * f0), s(ay + (by - ay) * f0), s(ax + (bx - ax) * f1), s(ay + (by - ay) * f1)],
                   fill=with_alpha(BLUE, a), width=s(3))
            k += 1
    draw_text(img, (x0 + 36, y0 + 30), "OPTIONAL", font("Bold", 22), BLUE, alpha=a)
    draw_text(img, (x0 + 36, y0 + 62), "Knative", font("Black", 44), WHITE, alpha=a)
    stamp(img, "ONLY IF", x1 - 120, y0 + 70, t, T_ONLY, RED, -8, 34)
    # traffic-based behaviour: requests over time and replicas that follow (down to zero when idle)
    q = ease_out(prog(t, T_TRAF - 0.1, 0.4))
    draw_text(img, (x0 + 36, y0 + 140), "traffic-based behaviour", font("Bold", 26), BLUE, alpha=q)
    gx0, gx1, gy0, gy1 = x0 + 40, x1 - 40, y0 + 200, y0 + 420
    if q > 0:
        d.line([s(gx0), s(gy1), s(gx1), s(gy1)], fill=with_alpha(DIM, q), width=s(2))
        draw_text(img, (gx0, gy1 + 12), "time →", font("Medium", 18), GREY, alpha=q)
        draw_text(img, (gx1, gy0 - 30), "requests", font("Medium", 18), ORANGE, "ra", alpha=q)
        draw_text(img, (gx1, gy0 - 8), "replicas", font("Medium", 18), TEAL, "ra", alpha=q)
        f = ease_in_out(prog(t, T_TRAF + 0.1, 1.4))
        n = 120
        traffic = [max(0.0, math.sin(i / n * 2 * math.pi * 1.0 - 0.6)) ** 1.5 * (0.9 if i < n / 2 else 0.6)
                   for i in range(n + 1)]
        pts = [(gx0 + (gx1 - gx0) * i / n, gy1 - (gy1 - gy0) * v) for i, v in enumerate(traffic)]
        m = max(2, int(n * f))
        d.line([(s(x), s(y)) for x, y in pts[:m]], fill=with_alpha(ORANGE, q), width=s(4))
        # replicas: ceiling of traffic in steps of 1/3, lagging a little
        prev = None
        for i in range(0, m, 2):
            v = traffic[max(0, i - 4)]
            r = math.ceil(v * 3 - 0.05) / 3 if v > 0.02 else 0
            x, y = gx0 + (gx1 - gx0) * i / n, gy1 - (gy1 - gy0) * r * 0.95
            if prev:
                d.line([s(prev[0]), s(prev[1]), s(x), s(prev[1]), s(x), s(y)], fill=with_alpha(TEAL, q), width=s(3))
            prev = (x, y)
        z = clamp((f - 0.62) / 0.15)
        if z > 0:
            zx = gx0 + (gx1 - gx0) * 0.78
            draw_text(img, (zx, gy1 - 40), "scale to zero", font("Bold", 18), TEAL, "mm", alpha=z * q)
    # the condition
    c = prog(t, T_MATCH - 0.1, 0.35)
    if c > 0:
        sp = pill("matches your workload?", 24, (40, 52, 70), (200, 215, 245), padx=18, pady=10)
        paste_scaled(img, sp, cx, y1 - 70, ease_back(c), min(1, c * 2.5))


def frame(t):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    full_bg(img)
    d = Draw(img)
    heading(img, t + 0.1, "The short version", "Who does what", x=120, y=80)
    # stack, positioned top→bottom but arriving in the order he says them
    ox = 325 * (1 - ease_in_out(prog(t, T_KN - 0.4, 0.6)))     # centred until Knative needs the room
    slab(img, d, t, T_VLLM, T_INF, 360, 300 + ox, 1130 + ox, 150, "vLLM", "inference efficiency",
         ["batching", "KV cache"], ORANGE, -60)
    slab(img, d, t, T_K8S, T_COMP, 730, 140 + ox, 1130 + ox, 150, "Kubernetes", "compute orchestration",
         ["nodes", "GPUs", "containers"], TEAL, 60)
    slab(img, d, t, T_KS, T_CP, 545, 220 + ox, 1130 + ox, 150, "KServe", "model-serving control plane",
         ["InferenceService", "rollouts", "scaling"], YELLOW, 0)
    knative(img, d, t)
    return img


EVENTS = [(0.0, "whoosh"), (T_VLLM, "paper"), (T_INF + 0.2, "pop"), (T_K8S, "paper"), (T_COMP + 0.2, "pop"),
          (T_KS, "paper"), (T_CP + 0.2, "pop"), (T_KN, "pop"), (T_ONLY, "stamp"), (T_TRAF, "rise"),
          (T_MATCH, "pop")]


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
                P / "stills" / f"stack_{float(t):04.1f}.jpg", quality=85)
    else:
        render()
