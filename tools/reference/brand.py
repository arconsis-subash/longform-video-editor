"""Series intro (7 s, music) and outro (9 s, music) for the Model Deployment episodes.

usage: brand.py intro|outro EP NEIGHBOUR_FRAME.png OUT.mp4      (video + SFX only; music is mixed in assemble.py)
       brand.py still intro|outro EP t [t ...]                    -> series/stills/
The intro tears away to reveal NEIGHBOUR (first frame of what follows); the outro tears in over it (last frame before).
"""
import subprocess, sys, wave
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from explainer import *          # noqa: F401,F403

P = Path(__file__).resolve().parent
INTRO_LEN, OUTRO_LEN = 7.0, 9.0
CREATOR = "Your Name"              # shown on the intro card and the outro
ROLE = "Your role  ·  Company"
DROP = 4.0                       # music hit (track 11.4 s, intro starts at track 7.4 s)
EPISODES = ["Model selection & quantization", "What happens when a prompt comes in", "vLLM serving engine",
            "Kubernetes, KServe, Knative & Kubeflow", "Speculative decoding & NCM"]
BROWN = (176, 96, 34)
NEXT_LINES = {1: ("What happens when", "a prompt comes in"), 2: ("vLLM", "serving engine"),
              3: ("Kubernetes, KServe,", "Knative & Kubeflow"), 4: ("Speculative", "decoding & NCM")}


def grid_bg(img, a=1.0):
    full_bg(img)
    if a < 1:
        img.alpha_composite(Image.new("RGBA", img.size, (0, 0, 0, int(255 * (1 - a)))))


NODES = [("MODEL", "Hugging Face", 330), ("GPU", "VRAM · KV cache", 750), ("ENGINE", "vLLM", 1170),
         ("USERS", "requests", 1590)]


def pipeline(img, t, dim):
    """Four boxes wired left to right with data dots flowing, built up before the drop."""
    d = Draw(img)
    y = 540
    for i, (name, sub, x) in enumerate(NODES):
        t0 = 0.35 + i * 0.75
        p = prog(t, t0, 0.4)
        if p <= 0:
            continue
        if i:                                   # wire from the previous box
            x0 = NODES[i - 1][2] + 140
            x1 = x0 + (x - 140 - x0) * ease_out(prog(t, t0 - 0.25, 0.35))
            d.line([s(x0), s(y), s(x1), s(y)], fill=with_alpha(DIM, dim), width=s(4))
            for k in range(3):                  # flowing packets
                f = ((t - t0) * 0.9 + k / 3) % 1
                if t > t0 + 0.2:
                    px = x0 + (x - 140 - x0) * f
                    d.ellipse([s(px - 7), s(y - 7), s(px + 7), s(y + 7)], fill=with_alpha(TEAL, dim))
        sc = ease_back(p)
        w, h = 280 * sc, 150 * sc
        rrect(d, (x - w / 2, y - h / 2, x + w / 2, y + h / 2), 22, fill=with_alpha(PANEL, dim),
              outline=with_alpha(ORANGE if i == 1 else GREY, dim * 0.9), width=3)
        a = dim * clamp(p * 2 - 0.6)
        draw_text(img, (x, y - 14), name, font("Black", 40), WHITE, "mm", alpha=a)
        draw_text(img, (x, y + 34), sub, font("Medium", 24), GREY, "mm", alpha=a)


def intro_frame(t, ep, after):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    grid_bg(img, clamp(t / 0.5))
    # build-up: byline + pipeline, pushed back and dimmed at the drop
    k = ease_out(prog(t, 0.6, 0.5))
    pre = 1 - ease_out(prog(t, DROP - 0.15, 0.35))
    draw_text(img, (960, 250 - 12 * (1 - k)), "A SERIES BY " + CREATOR.upper(), font("Bold", 30), ORANGE, "mm",
              alpha=k * pre)
    if pre > 0:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pipeline(layer, t, 1.0)
        z = 1 + 0.05 * clamp(t / DROP)        # slow push-in towards the drop
        layer = layer.resize((int(W * z), int(H * z)), Image.BILINEAR).crop(
            (int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
        if pre < 1:
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * pre)))
        img.alpha_composite(layer)
    # the drop: title card slams in
    p = prog(t, DROP, 0.4)
    if p > 0:
        card = paper_card(1320, 330, seed=21)
        sc = 1.25 - 0.25 * ease_back(p, 2.2)
        tile = card.copy()
        tw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cx, cy = 960, 470
        draw_text(tw, (cx, cy - 52), "MODEL DEPLOYMENT", font("Black", 100), INK, "mm")
        draw_text(tw, (cx, cy + 62), "FROM A MODEL FILE TO A PRODUCTION API", font("Bold", 30), BROWN, "mm")
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        paste_scaled(layer, tile, cx, cy, 1.0, 1.0, -1.2)
        tape(layer, cx - 590, cy - 150, -14, 130)
        tape(layer, cx + 590, cy - 150, 12, 130)
        layer.alpha_composite(tw)
        layer = layer.resize((int(W * sc), int(H * sc)), Image.BICUBIC)
        ox, oy = (layer.width - W) // 2, (layer.height - H) // 2
        if sc >= 1:
            layer = layer.crop((ox, oy, ox + W, oy + H))
        else:
            pad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            pad.alpha_composite(layer, (-ox, -oy))
            layer = pad
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * min(1, p * 3))))
        img.alpha_composite(layer)
        # episode row
        x = 960 - 5 * 150 / 2 + 75
        for i in range(5):
            on = i + 1 == ep
            sp = pill(f"EP {i + 1}", 30, ORANGE if on else PANEL, INK if on else GREY)
            pop_in(img, sp, x, 760, t, DROP + 0.45 + i * 0.12)
            x += 150
        a = ease_out(prog(t, DROP + 1.2, 0.4))
        draw_text(img, (960, 850 - 10 * (1 - a)), f"Episode {ep}  ·  {EPISODES[ep - 1]}", font("Bold", 38),
                  WHITE, "mm", alpha=a)
    # tear away into the episode
    po = prog(t, INTRO_LEN - 0.5, 0.5)
    if po > 0:
        base = after.copy()
        m = tear_mask(po, seed=33)
        top = img.copy()
        top.putalpha(Image.fromarray(255 - np.array(m)))
        base.alpha_composite(top)
        img = base
    return img


def outro_frame(t, ep, before):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    img.paste(paper_texture(), (0, 0))
    a = ease_out(prog(t, 0.45, 0.45))
    draw_text(img, (160, 150 - 12 * (1 - a)), "MODEL DEPLOYMENT  ·  SERIES", font("Bold", 30), BROWN, alpha=a)
    draw_text(img, (160, 196 - 12 * (1 - a)), "Thanks for watching!", font("Black", 92), INK, alpha=a)
    # episode list, this one ticked
    d = Draw(img)
    for i, name in enumerate(EPISODES):
        p = ease_out(prog(t, 1.0 + i * 0.15, 0.35))
        y = 380 + i * 92
        on = i + 1 == ep
        if on:
            rrect(d, (140, y - 10, 1140, y + 66), 14, fill=with_alpha(YELLOW, 0.75 * p))
        draw_text(img, (170 - 20 * (1 - p), y), f"{i + 1:02d}", font("Black", 40), BROWN, alpha=p)
        draw_text(img, (250 - 20 * (1 - p), y + 2), name, font("Bold" if on else "Medium", 38), INK,
                  alpha=p * (1 if on else 0.75))
        if i + 1 < ep or on:
            check_mark(d, 1095, y + 26, 34, (60, 140, 90, int(255 * p)), clamp((t - 1.6 - i * 0.15) / 0.3), 6)
    # right side: what next
    cx = 1480
    p = prog(t, 2.2, 0.4)
    if p > 0:
        card = paper_card(560, 380, seed=40 + ep, color=(250, 245, 233))
        paste_scaled(img, card, cx, 560, ease_back(p), min(1, p * 2.5), 2.0)
        q = clamp(p * 2 - 0.5)
        tape(img, cx, 400, -6, 140)
        if ep < 5:
            draw_text(img, (cx - 240, 440), "NEXT EPISODE", font("Black", 28), BROWN, alpha=q)
            l1, l2 = NEXT_LINES[ep]
            draw_text(img, (cx - 240, 490), f"{ep + 1:02d}  {l1}", font("Black", 40), INK, alpha=q)
            draw_text(img, (cx - 240, 542), l2, font("Black", 40), INK, alpha=q)
        else:
            draw_text(img, (cx - 240, 440), "THAT'S THE SERIES", font("Black", 28), BROWN, alpha=q)
            draw_text(img, (cx - 240, 490), "Questions? Ask in", font("Black", 40), INK, alpha=q)
            draw_text(img, (cx - 240, 542), "the comments", font("Black", 40), INK, alpha=q)
        sp = pill("SUBSCRIBE", 30, RED, WHITE, icon="▶")
        pop_in(img, sp, cx, 670, t, 3.0)
    b = ease_out(prog(t, 3.4, 0.5))
    draw_text(img, (160, 930), f"{CREATOR}  ·  {ROLE}", font("Medium", 30),
              (110, 100, 90), alpha=b)
    # tear in over the episode's last frame, fade to black at the end
    pi = prog(t, 0.0, 0.5)
    if pi < 1:
        base = before.copy()
        top = img.copy()
        top.putalpha(tear_mask(pi, seed=44))
        base.alpha_composite(top)
        img = base
    fo = prog(t, OUTRO_LEN - 0.9, 0.9)
    if fo > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return img


SFX = {"intro": [(0.35, "tick"), (1.1, "tick"), (1.85, "tick"), (2.6, "tick"), (DROP - 0.9, "rise"),
                 (DROP, "stamp")] + [(DROP + 0.45 + i * 0.12, "pop") for i in range(5)] +
                [(INTRO_LEN - 0.5, "paper")],
       "outro": [(0.0, "paper"), (2.2, "paper"), (3.0, "pop")]}


def render(kind, ep, neigh, out):
    nb = Image.open(neigh).convert("RGBA").resize((W, H))
    n = int((INTRO_LEN if kind == "intro" else OUTRO_LEN) * FPS)
    tmp = Path(out).with_suffix(".v.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "hevc_videotoolbox", "-b:v", "24M", "-tag:v", "hvc1",
                            "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    fn = intro_frame if kind == "intro" else outro_frame
    for i in range(n):
        enc.stdin.write(fn(i / FPS, ep, nb).convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    fx = mix_sfx(SFX[kind], n / FPS)[:int(n / FPS * SR)]
    wv = Path(out).with_suffix(".wav")
    with wave.open(str(wv), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(fx, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(wv), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
                    str(out)], check=True)
    tmp.unlink()
    wv.unlink()


if __name__ == "__main__":
    if sys.argv[1] == "still":
        kind, ep = sys.argv[2], int(sys.argv[3])
        (P / "stills").mkdir(exist_ok=True)
        nb = Image.new("RGBA", (W, H), (60, 70, 80, 255))
        for t in sys.argv[4:]:
            fn = intro_frame if kind == "intro" else outro_frame
            fn(float(t), ep, nb).convert("RGB").resize((1280, 720), Image.LANCZOS).save(
                P / "stills" / f"{kind}{ep}_{float(t):04.1f}.jpg", quality=85)
    else:
        render(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4])
