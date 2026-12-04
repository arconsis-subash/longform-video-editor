"""16:9 YouTube thumbnails for the Model Deployment series, conference-talk style: dark hatched background, a real
overlay slide from the episode behind the presenter, presenter cut out of the green-screen photo shoot, big white
two-line headline at the bottom, series box top-left, name top-right, white tech card by the shoulder.
usage: thumbs_long.py [EP ...]  -> ~/Desktop/Model deployment final/thumbnails/"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage

HERE = Path(__file__).parent / "thumbs"
PHOTOS = Path.home() / "Documents/Personal/images"
OUT = Path.home() / "Desktop/Model deployment final/thumbnails"
FONTS = Path.home() / "Library/Fonts"
W, H = 1920, 1080
ORANGE = (247, 152, 56)

EPS = {
    1: dict(topic="Model selection & quantization", title="1 - Model selection and quantization", photo="DSC07636", bg_crop=(0, 0, 3840, 1400),
            lines=["Will It Fit", "Your GPU?"], hi="GPU?", card="7B = 14 GB?", px=960, card_x=1150, card_y=305),
    2: dict(topic="Prefill, decode & the KV cache", title="2 - What happens when a prompt comes in", photo="DSC07629", bg_crop=(0, 0, 3840, 1400),
            lines=["It Loads. Then", "Out of Memory."], hi="Out of Memory.", card="KV Cache", px=960),
    3: dict(topic="vLLM serving engine", title="3 - vLLM serving engine", photo="DSC07633", bg_crop=(0, 0, 3840, 1400),
            lines=["1,000 Tokens/s.", "Per User?"], hi="Per User?", card="vLLM", px=1240, card_left=True, card_y=470),
    4: dict(topic="Kubernetes, KServe, Knative & Kubeflow", title="4 - Kubernetes, KServe, Knative and Kubeflow", photo="DSC07625", bg_crop=(0, 0, 3840, 1400),
            lines=["CPU Looks Fine.", "Users Wait."], hi="Users Wait.", card="KServe", px=960),
    5: dict(topic="Speculative decoding & NCM", title="5 - Speculative decoding and NCM", photo="DSC07639", bg_crop=(0, 0, 3840, 1400),
            lines=["Faster Tokens,", "Same GPU."], hi="Same GPU.", card="Speculative Decoding", px=960, card_x=1190, card_y=430),
}


def font(weight, size):
    return ImageFont.truetype(str(FONTS / f"Inter-{weight}.otf"), int(size))


def key(name):
    """Green-screen key -> RGBA cut-out cropped to the person."""
    cache = HERE / f"key_{name}.png"
    if cache.exists():
        return Image.open(cache)
    im = ImageOps.exif_transpose(Image.open(PHOTOS / f"{name}.JPG")).convert("RGB")
    im = im.resize((im.width * 2400 // im.width, im.height * 2400 // im.width), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = g - np.maximum(r, b)
    alpha = 1 - np.clip((spill - 8) / 30, 0, 1)
    lab, n = ndimage.label(alpha > 0.5)                    # keep only the person blob
    if n > 1:
        sizes = ndimage.sum(np.ones_like(alpha), lab, range(1, n + 1))
        keep = lab == (1 + int(np.argmax(sizes)))
        keep = ndimage.binary_fill_holes(keep)
        alpha = np.where(ndimage.binary_dilation(keep, iterations=3), alpha, 0)
        alpha = np.where(keep, np.maximum(alpha, 0.0), alpha)
    alpha = ndimage.gaussian_filter(alpha, 0.8)
    a[..., 1] = np.minimum(g, np.maximum(r, b) + 4)          # despill
    a = grade(a, alpha)
    rgba = np.dstack([np.clip(a, 0, 255), alpha * 255]).astype(np.uint8)
    out = Image.fromarray(rgba, "RGBA")
    out = out.crop(out.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    out.save(cache)
    return out


def grade(a, alpha):
    """Match the series' moody look: warm, lower saturation, deep shadows, amber rim light from behind."""
    x = np.clip(a, 0, 255) / 255
    x = x ** 0.9                                                           # open the face a little
    lum = (x * [0.299, 0.587, 0.114]).sum(-1, keepdims=True)
    x = lum + (x - lum) * 0.78                                             # calmer colour
    x = x * 0.55 + (0.5 - 0.5 * np.cos(np.pi * x)) * 0.45                  # soft S-curve
    sh_w = (1 - lum) ** 2                                                  # split tone
    x = x + sh_w * np.array([0.012, -0.004, -0.02]) + lum * np.array([0.05, 0.015, -0.045])
    x = x * (0.94 + 0.06 * lum)                                            # sink the shadows
    edge = np.clip(alpha - ndimage.gaussian_filter(alpha, 28), 0, 1)      # soft rim inside the outline
    edge = ndimage.gaussian_filter(edge, 6) * alpha
    x = x + edge[..., None] * lum * np.array([0.30, 0.17, 0.06])          # only where there is light to catch
    return x * 255


def background():
    a = np.ones((H, W, 3), np.float32) * (15, 12, 10)
    yy, xx = np.mgrid[0:H, 0:W]
    hatch = ((xx + yy) % 22 < 2) & (yy < 210)                              # diagonal hatch band at the top
    a[hatch] += 6
    g = np.exp(-(((xx - W / 2) / 620) ** 2 + ((yy - 420) / 420) ** 2))   # amber glow behind the head
    a += g[..., None] * np.array([70, 40, 20])
    v = ((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2
    a *= (1 - 0.8 * v)[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img)
    for x in range(0, W, 14):                                                # one thin guide line
        d.line([(x, 210), (x + 6, 210)], fill=(52, 44, 40), width=1)
    return img


def slide(img, ep):
    fr = Image.open(HERE / f"bg{ep}.png").convert("RGB").crop(EPS[ep]["bg_crop"])
    sw = 1700
    fr = fr.resize((sw, fr.height * sw // fr.width), Image.LANCZOS)
    fr = fr.filter(ImageFilter.GaussianBlur(5))
    fr = Image.eval(fr, lambda v: int(v * 0.55))
    m = Image.new("L", fr.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], 26, fill=255)
    x, y = (W - sw) // 2, 245
    sh = Image.new("RGBA", (W, H))
    ImageDraw.Draw(sh).rounded_rectangle([x + 10, y + 20, x + sw + 10, y + fr.height + 20], 26, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    img.paste(fr, (x, y), m)
    ImageDraw.Draw(img).rounded_rectangle([x, y, x + sw - 1, y + fr.height - 1], 26, outline=(60, 50, 44), width=2)


def person(img, ep):
    p = key(EPS[ep]["photo"])
    ph = 1010
    p = p.resize((p.width * ph // p.height, ph), Image.LANCZOS)
    x, y = EPS[ep]["px"] - p.width // 2, H - ph + 40
    al = p.getchannel("A")
    glow = Image.new("RGBA", (W, H))
    g = Image.new("RGBA", p.size, (255, 236, 210, 0))
    g.putalpha(al.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.10)))
    glow.paste(g, (x, y), g)
    img.alpha_composite(glow)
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
    """What the episode is about, as a pill under the headline."""
    f = font("SemiBold", 46)
    tw = f.getlength(t)
    x0, y0, h = (W - tw) / 2 - 34, H - 118, 76
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x0, y0, x0 + tw + 68, y0 + h], h / 2, fill=(20, 16, 13), outline=ORANGE, width=3)
    d.text((W / 2, y0 + h / 2 + 1), t, font=f, fill=(245, 238, 230), anchor="mm")


def headline(img, lines, hi):
    size = 150
    f = font("ExtraBold", size)
    while max(f.getlength(s) for s in lines) > W - 220:
        size -= 4
        f = font("ExtraBold", size)
    sh = Image.new("RGBA", (W, H))
    top = H - 150 - size * 1.0 * len(lines)
    for layer, blur in ((sh, 16), (img, 0)):
        d = ImageDraw.Draw(layer)
        y = top
        for s in lines:
            x = (W - f.getlength(s)) / 2
            if layer is sh:
                d.text((x, y), s, font=f, fill=(0, 0, 0, 220), anchor="la")
            else:                                          # key words in orange
                pre, post = (s.split(hi, 1) + [""])[:2] if hi in s else (s, None)
                d.text((x, y), pre, font=f, fill=(255, 255, 255), anchor="la")
                if post is not None:
                    xx = x + f.getlength(pre)
                    d.text((xx, y), hi, font=f, fill=ORANGE, anchor="la")
                    d.text((xx + f.getlength(hi), y), post, font=f, fill=(255, 255, 255), anchor="la")
            y += size * 1.0
        if layer is sh:
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))


def badge(img, ep):
    d = ImageDraw.Draw(img)
    x, y = 70, 62
    big, small = font("Bold", 50), font("SemiBold", 22)
    tw = big.getlength("Model Deployment")
    d.rectangle([x, y, x + tw + 50, y + 96], outline=(240, 240, 240), width=3)
    lab = f"EPISODE {ep:02d}"
    lw = small.getlength(lab) + 24
    cx = x + (tw + 50) / 2
    d.rectangle([cx - lw / 2, y - 14, cx + lw / 2, y + 14], fill=(13, 13, 15))
    d.text((cx, y), lab, font=small, fill=ORANGE, anchor="mm")
    d.text((x + 25, y + 52), "Model Deployment", font=big, fill=(245, 245, 245), anchor="lm")


def card(img, ep):
    e = EPS[ep]
    f = font("SemiBold", 62)
    tw = f.getlength(e["card"])
    w, h = tw + 150, 118
    x = e.get("card_x", 160 if e.get("card_left") else 1260)
    x = max(140, min(x, W - 140 - w))
    y = e.get("card_y", 300)
    sh = Image.new("RGBA", (W, H))
    ImageDraw.Draw(sh).rounded_rectangle([x + 6, y + 14, x + w + 6, y + h + 14], 16, fill=(0, 0, 0, 160))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x, y, x + w, y + h], 16, fill=(250, 250, 250))
    d.ellipse([x + 38, y + h / 2 - 24, x + 86, y + h / 2 + 24], fill=(15, 15, 18))
    d.text((x + 110, y + h / 2 + 2), e["card"], font=f, fill=(15, 15, 18), anchor="lm")


def render(ep):
    img = background()
    slide(img, ep)
    person(img, ep)
    shade(img)
    badge(img, ep)
    headline(img, EPS[ep]["lines"], EPS[ep]["hi"])
    topic(img, EPS[ep]["topic"])
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{EPS[ep]['title']} - thumbnail.jpg"
    img.convert("RGB").save(out, quality=94)
    print(out)


if __name__ == "__main__":
    for ep in [int(a) for a in sys.argv[1:]] or EPS:
        render(ep)
