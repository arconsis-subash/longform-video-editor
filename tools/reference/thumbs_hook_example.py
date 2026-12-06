"""Approved thumbnails (2026-12-05): conference-talk template + a hook. The *_cb / vllm_speed entries are the approved ones.

Template: warm dark bg, blurred episode slide, keyed photo, series box top-left, 2-line headline, topic pill.
Hook layer: an expressive pose that acts out the headline, ONE red (problem) or orange (win) key word, and ONE
tilted prop on the slide: error toast (error="..."), sticky note (("note", [crossed, new])), AI chat bubble
(("bubble", text)), before/after result card (("win"|"win_left", [old, new])). The pose's hand may "hold" the prop.
Every claim must be true: a number on the thumbnail is one the creator said or measured.
usage: thumbs_hook_example.py KEY [--out]
"""
import sys, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage

HERE = Path(__file__).parent
PHOTOS = Path.home() / "Documents/Personal/images"
FONTS = Path.home() / "Library/Fonts"
W, H = 1920, 1080
ORANGE = (247, 152, 56)
PROJ = Path.home() / "longform-video-editor/projects/rec-0412/youtube"

EPS = {
    "sb1": dict(series="Second Brain", label="EPISODE 01", topic="Building a second brain that works",
                photo="DSC07637", bg="sb_179.png", bg_crop=(0, 0, 3840, 1500), lines=["Productive", "Procrastination."],
                hi="Procrastination.", px=960,
                out=[PROJ / "ep1/Episode 1 thumbnail.jpg", Path.home() / "Desktop/Second Brain final/youtube/ep1/Episode 1 thumbnail.jpg"]),
    "sb2": dict(series="Second Brain", label="EPISODE 02", topic="Semantic search, RAG, Hindsight & Cognee",
                photo="DSC07644", bg="sb_344.png", bg_crop=(0, 0, 3840, 1500), lines=["The AI That", "Remembers."],
                hi="Remembers.", px=960,
                out=[PROJ / "ep2/Episode 2 thumbnail.jpg", Path.home() / "Desktop/Second Brain final/youtube/ep2/Episode 2 thumbnail.jpg"]),
    "vllm": dict(series="Model Deployment", label="BONUS EPISODE", topic="vLLM serve flags",
                 photo="DSC07630", bg="vl_14.png", bg_crop=(500, 380, 3340, 1700), lines=["It Fits the GPU.", "Still Crashes."],
                 hi="Still Crashes.", px=960,
                 out=[PROJ / "vllm-flags/vLLM flags thumbnail.jpg", Path.home() / "Desktop/Model Deployment final/youtube/vllm-flags/vLLM flags thumbnail.jpg"]),
}
EPS["sb1_cb"] = dict(EPS["sb1"], photo="DSC07650", lines=["Perfect Notes.", "ZERO Progress."], hi="ZERO",
                     hi_col=(255, 70, 60), error=("note", ["Start work", "Organize notes"]))
EPS["sb2_cb"] = dict(EPS["sb2"], photo="DSC07627", lines=["Your AI Forgets", "EVERYTHING."], hi="EVERYTHING.",
                     hi_col=(255, 70, 60), error=("bubble", "Who are you again?"))
EPS["vllm_num"] = dict(EPS["vllm"], photo="DSC07629", lines=["28 GB Model. 40 GB GPU.", "Still CRASHES?!"], hi="CRASHES?!",
                       hi_col=(255, 70, 60), error="CUDA out of memory")
EPS["vllm_speed"] = dict(EPS["vllm"], photo="DSC07633", px=1080, lines=["15 → 160 Tokens/s", "Just Fixing FLAGS."], hi="FLAGS.",
                         error=("win_left", ["15 tok/s", "160 tok/s"]))
# clickbait variant of the same template: stressed pose, red OOM error on the slide, question headline
EPS["vllm_cb"] = dict(EPS["vllm"], photo="DSC07629", lines=["It Fits the GPU...", "So Why CRASH?!"], hi="CRASH?!",
                      hi_col=(255, 70, 60), error="CUDA out of memory")


def font(weight, size):
    return ImageFont.truetype(str(FONTS / f"Inter-{weight}.otf"), int(size))


def key(name):
    cache = HERE / f"key_{name}.png"
    if cache.exists():
        return Image.open(cache)
    im = ImageOps.exif_transpose(Image.open(PHOTOS / f"{name}.JPG")).convert("RGB")
    im = im.resize((2400, im.height * 2400 // im.width), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = g - np.maximum(r, b)
    alpha = 1 - np.clip((spill - 8) / 30, 0, 1)
    lab, n = ndimage.label(alpha > 0.5)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(alpha), lab, range(1, n + 1))
        keep = ndimage.binary_fill_holes(lab == (1 + int(np.argmax(sizes))))
        alpha = np.where(ndimage.binary_dilation(keep, iterations=3), alpha, 0)
    alpha = ndimage.gaussian_filter(alpha, 0.8)
    a[..., 1] = np.minimum(g, np.maximum(r, b) + 4)
    a = grade(a, alpha)
    out = Image.fromarray(np.dstack([np.clip(a, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    out = out.crop(out.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    out.save(cache)
    return out


def grade(a, alpha):
    x = np.clip(a, 0, 255) / 255
    x = x ** 0.9
    lum = (x * [0.299, 0.587, 0.114]).sum(-1, keepdims=True)
    x = lum + (x - lum) * 0.78
    x = x * 0.55 + (0.5 - 0.5 * np.cos(np.pi * x)) * 0.45
    sh_w = (1 - lum) ** 2
    x = x + sh_w * np.array([0.012, -0.004, -0.02]) + lum * np.array([0.05, 0.015, -0.045])
    x = x * (0.94 + 0.06 * lum)
    edge = np.clip(alpha - ndimage.gaussian_filter(alpha, 28), 0, 1)
    edge = ndimage.gaussian_filter(edge, 6) * alpha
    x = x + edge[..., None] * lum * np.array([0.12, 0.07, 0.025])      # faint rim only
    return x * 255


def background():
    a = np.ones((H, W, 3), np.float32) * (15, 12, 10)
    yy, xx = np.mgrid[0:H, 0:W]
    a[((xx + yy) % 22 < 2) & (yy < 210)] += 6
    g = np.exp(-(((xx - W / 2) / 620) ** 2 + ((yy - 420) / 420) ** 2))
    a += g[..., None] * np.array([70, 40, 20])
    v = ((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2
    a *= (1 - 0.8 * v)[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 14):
        d.line([(x, 210), (x + 6, 210)], fill=(52, 44, 40), width=1)
    return img


def slide(img, e):
    fr = Image.open(HERE / e["bg"]).convert("RGB").crop(e["bg_crop"])
    sw = 1700
    fr = fr.resize((sw, fr.height * sw // fr.width), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5))
    fr = Image.eval(fr, lambda v: int(v * 0.55))
    m = Image.new("L", fr.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], 26, fill=255)
    x, y = (W - sw) // 2, 245
    sh = Image.new("RGBA", (W, H))
    ImageDraw.Draw(sh).rounded_rectangle([x + 10, y + 20, x + sw + 10, y + fr.height + 20], 26, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    img.paste(fr, (x, y), m)
    ImageDraw.Draw(img).rounded_rectangle([x, y, x + sw - 1, y + fr.height - 1], 26, outline=(60, 50, 44), width=2)


def person(img, e):
    p = key(e["photo"])
    ph = 1010
    p = p.resize((p.width * ph // p.height, ph), Image.LANCZOS)
    x, y = e["px"] - p.width // 2, H - ph + 40
    al = p.getchannel("A")
    sh = Image.new("RGBA", (W, H))
    s = Image.new("RGBA", p.size, (0, 0, 0, 0))
    s.putalpha(al.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    sh.paste(s, (x + 14, y + 10), s)
    img.alpha_composite(sh)
    img.alpha_composite(p, (x, y))


def shade(img):
    yy = np.linspace(0, 1, H)[:, None]
    a = np.clip((yy - 0.45) / 0.33, 0, 1) ** 1.2 * 240
    lay = np.zeros((H, W, 4), np.uint8)
    lay[..., 3] = np.broadcast_to(a, (H, W)).astype(np.uint8)
    img.alpha_composite(Image.fromarray(lay, "RGBA"))


def topic(img, t):
    f = font("SemiBold", 46)
    tw = f.getlength(t)
    x0, y0, h = (W - tw) / 2 - 34, H - 118, 76
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x0 + tw + 68, y0 + h], h / 2, fill=(20, 16, 13), outline=ORANGE, width=3)
    d.text((W / 2, y0 + h / 2 + 1), t, font=f, fill=(245, 238, 230), anchor="mm")


def headline(img, lines, hi, hi_col=ORANGE):
    size = 150
    f = font("ExtraBold", size)
    while max(f.getlength(s) for s in lines) > W - 220:
        size -= 4
        f = font("ExtraBold", size)
    sh = Image.new("RGBA", (W, H))
    top = H - 150 - size * len(lines)
    for layer in (sh, img):
        d = ImageDraw.Draw(layer)
        y = top
        for s in lines:
            x = (W - f.getlength(s)) / 2
            if layer is sh:
                d.text((x, y), s, font=f, fill=(0, 0, 0, 220))
            else:
                pre, post = (s.split(hi, 1) + [""])[:2] if hi in s else (s, None)
                d.text((x, y), pre, font=f, fill=(255, 255, 255))
                if post is not None:
                    xx = x + f.getlength(pre)
                    d.text((xx, y), hi, font=f, fill=hi_col)
                    d.text((xx + f.getlength(hi), y), post, font=f, fill=(255, 255, 255))
            y += size
        if layer is sh:
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))


def badge(img, e):
    d = ImageDraw.Draw(img)
    x, y = 70, 62
    big, small = font("Bold", 50), font("SemiBold", 22)
    tw = big.getlength(e["series"])
    d.rectangle([x, y, x + tw + 50, y + 96], outline=(240, 240, 240), width=3)
    lw = small.getlength(e["label"]) + 24
    cx = x + (tw + 50) / 2
    d.rectangle([cx - lw / 2, y - 14, cx + lw / 2, y + 14], fill=(13, 13, 15))
    d.text((cx, y), e["label"], font=small, fill=ORANGE, anchor="mm")
    d.text((x + 25, y + 52), e["series"], font=big, fill=(245, 245, 245), anchor="lm")


def error_chip(img, msg):
    """Red terminal error toast, tilted, on the right of the slide + a red ring round the flags on the left."""
    RED = (235, 55, 45)
    if isinstance(msg, tuple):
        return {"note": sticky, "bubble": bubble, "win": win, "win_left": lambda i, r: win(i, r, True)}[msg[0]](img, msg[1])
    f, fs = font("ExtraBold", 50), font("Bold", 30)
    tw = f.getlength(msg)
    w, h = int(tw + 150), 150
    c = Image.new("RGBA", (w + 60, h + 60))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([30, 30, 30 + w, 30 + h], 22, fill=(40, 10, 10, 245), outline=RED, width=5)
    d.ellipse([58, 68, 118, 128], fill=RED)
    d.text((88, 97), "!", font=font("ExtraBold", 48), fill="white", anchor="mm")
    d.text((140, 62), "RuntimeError", font=fs, fill=(255, 150, 140))
    d.text((140, 98), msg, font=f, fill="white")
    c = c.rotate(-5, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", c.size)
    sh.putalpha(c.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.7)))
    x, y = W - c.width - 70, 255
    img.alpha_composite(sh, (x + 10, y + 16))
    img.alpha_composite(c, (x, y))


def _place(img, c, x, y):
    sh = Image.new("RGBA", c.size)
    sh.putalpha(c.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * 0.7)))
    img.alpha_composite(sh, (x + 10, y + 16))
    img.alpha_composite(c, (x, y))


def sticky(img, lines):
    """Yellow sticky note, slightly tilted, handwritten-ish bold text."""
    w, h = 470, 250
    c = Image.new("RGBA", (w + 40, h + 40))
    d = ImageDraw.Draw(c)
    d.rectangle([20, 20, 20 + w, 20 + h], fill=(255, 214, 72, 255))
    d.rectangle([20, 20, 20 + w, 62], fill=(240, 192, 40, 255))
    f = font("ExtraBold", 50)
    y = 100
    for i, t in enumerate(lines):
        d.text((50, y), t, font=f, fill=(35, 28, 20))
        y += 70
    tw = f.getlength(lines[0])          # strike through the first line
    d.line([(44, 125), (56 + tw, 118)], fill=(220, 40, 35), width=8)
    c = c.rotate(7, resample=Image.BICUBIC, expand=True)
    _place(img, c, W - c.width - 120, 235)


def bubble(img, text):
    """Chat reply bubble from the AI: avatar dot + message, tilted."""
    f, fs = font("ExtraBold", 54), font("Bold", 28)
    tw = f.getlength(text)
    w, h = int(tw + 170), 160
    c = Image.new("RGBA", (w + 60, h + 80))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([30, 30, 30 + w, 30 + h], 40, fill=(245, 245, 247, 250))
    d.polygon([(70, 30 + h - 4), (60, 30 + h + 40), (120, 30 + h - 4)], fill=(245, 245, 247, 250))
    d.ellipse([58, 70, 128, 140], fill=ORANGE)
    d.text((93, 105), "AI", font=font("ExtraBold", 30), fill="white", anchor="mm")
    d.text((150, 58), "Assistant", font=fs, fill=(120, 120, 128))
    d.text((150, 96), text, font=f, fill=(25, 25, 30))
    c = c.rotate(-5, resample=Image.BICUBIC, expand=True)
    _place(img, c, W - c.width - 60, 250)


def win(img, rows, left=False):
    """Green before/after speed card: struck-out old value, new value big."""
    GREEN, RED = (60, 210, 110), (235, 70, 60)
    fs, fb, fl = font("Bold", 30), font("ExtraBold", 74), font("SemiBold", 28)
    w, h = 470, 250
    c = Image.new("RGBA", (w + 60, h + 60))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([30, 30, 30 + w, 30 + h], 24, fill=(12, 30, 18, 245), outline=GREEN, width=5)
    d.text((60, 52), "OUTPUT SPEED", font=fs, fill=(150, 230, 170))
    old, new = rows
    d.text((60, 92), old, font=font("ExtraBold", 50), fill=(200, 200, 200))
    ow = font("ExtraBold", 50).getlength(old)
    d.line([(54, 124), (66 + ow, 118)], fill=RED, width=7)
    d.text((60, 160), new, font=fb, fill=GREEN)
    c = c.rotate(5 if left else -5, resample=Image.BICUBIC, expand=True)
    _place(img, c, 110 if left else W - c.width - 70, 250)


def render(k):
    e = EPS[k]
    img = background()
    slide(img, e)
    person(img, e)
    shade(img)
    badge(img, e)
    if e.get("error"):
        error_chip(img, e["error"])
    headline(img, e["lines"], e["hi"], e.get("hi_col", ORANGE))
    topic(img, e["topic"])
    rgb = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
    rgb.save(HERE / f"{k}.jpg", quality=94)
    rgb.resize((320, 180), Image.LANCZOS).save(HERE / f"{k}_320.jpg", quality=90)
    if "--out" in sys.argv:
        for o in e["out"]:
            o.parent.mkdir(parents=True, exist_ok=True)
            rgb.save(o, quality=94)
            print(o)


if __name__ == "__main__":
    for k in [a for a in sys.argv[1:] if not a.startswith("--")] or EPS:
        render(k)
