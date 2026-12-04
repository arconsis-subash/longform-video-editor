"""9:16 thumbnails for the Model Deployment reels, same look as thumbs_long.py (warm glow, blurred slide, graded
green-screen cut-out, white headline with orange key words), laid out inside the Shorts safe area.
usage: thumbs_short.py [EP ...]  -> ~/Desktop/Model deployment final/shorts/<reel> - thumbnail.jpg"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import thumbs_long as tl  # noqa: E402

W, H = 1080, 1920
OUT = Path.home() / "Desktop/Model deployment final/shorts"
SHORTS = {
    5: dict(title="Episode 5 reel - Speculative decoding - faster LLM tokens on the same GPU", photo="DSC07639",
            slide=(0, 0, 2600, 1400), lines=["Faster Tokens,", "Same GPU."], hi="Same GPU.",
            sub="Speculative decoding"),
}


def background():
    a = np.ones((H, W, 3), np.float32) * (15, 12, 10)
    yy, xx = np.mgrid[0:H, 0:W]
    a[((xx + yy) % 22 < 2) & (yy < 300)] += 6                             # hatch band at the top
    g = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 760) / 560) ** 2))   # amber glow behind the head
    a += g[..., None] * np.array([70, 40, 20])
    v = ((xx - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2
    a *= (1 - 0.9 * v)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def slide(img, ep, crop):
    fr = Image.open(tl.HERE / f"bg{ep}.png").convert("RGB").crop(crop)
    sw = 980
    fr = fr.resize((sw, fr.height * sw // fr.width), Image.LANCZOS).filter(ImageFilter.GaussianBlur(4))
    fr = Image.eval(fr, lambda v: int(v * 0.55))
    m = Image.new("L", fr.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, fr.width - 1, fr.height - 1], 24, fill=255)
    x, y = (W - sw) // 2, 390
    img.paste(fr, (x, y), m)
    ImageDraw.Draw(img).rounded_rectangle([x, y, x + sw - 1, y + fr.height - 1], 24, outline=(60, 50, 44), width=2)


def person(img, photo):
    p = tl.key(photo)
    pw = 1060
    p = p.resize((pw, p.height * pw // p.width), Image.LANCZOS)
    x, y = (W - pw) // 2, 440
    fade = np.clip((p.height - np.arange(p.height)) / 340, 0, 1) ** 1.5   # photo ends at his waist: melt it away
    a = np.asarray(p.getchannel("A")).astype(np.float32) * fade[:, None]
    p.putalpha(Image.fromarray(a.astype(np.uint8)))
    s = Image.new("RGBA", p.size, (0, 0, 0, 0))
    s.putalpha(p.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6)))
    img.alpha_composite(s, (x + 12, y + 10))
    img.alpha_composite(p, (x, y))


def shade(img):
    yy = np.linspace(0, 1, H)[:, None]
    a = np.clip((yy - 0.55) / 0.3, 0, 1) ** 1.2 * 240
    lay = np.zeros((H, W, 4), np.uint8)
    lay[..., 3] = np.broadcast_to(a, (H, W)).astype(np.uint8)
    img.alpha_composite(Image.fromarray(lay, "RGBA"))


def badge(img, ep):
    d = ImageDraw.Draw(img)
    big, small = tl.font("Bold", 52), tl.font("SemiBold", 24)
    tw = big.getlength("Model Deployment")
    x0, y0 = (W - tw - 56) / 2, 190
    d.rectangle([x0, y0, x0 + tw + 56, y0 + 100], outline=(240, 240, 240), width=3)
    lab = f"EPISODE {ep:02d}"
    lw = small.getlength(lab) + 26
    d.rectangle([W / 2 - lw / 2, y0 - 15, W / 2 + lw / 2, y0 + 15], fill=(15, 12, 10))
    d.text((W / 2, y0), lab, font=small, fill=tl.ORANGE, anchor="mm")
    d.text((W / 2, y0 + 54), "Model Deployment", font=big, fill=(245, 245, 245), anchor="mm")


def headline(img, lines, hi, sub, top=1240):
    size = 150
    f = tl.font("ExtraBold", size)
    while max(f.getlength(s) for s in lines) > W - 110:
        size -= 4
        f = tl.font("ExtraBold", size)
    sh = Image.new("RGBA", (W, H))
    ds, d = ImageDraw.Draw(sh), ImageDraw.Draw(img)
    y = top
    for s in lines:
        x = (W - f.getlength(s)) / 2
        ds.text((x, y), s, font=f, fill=(0, 0, 0, 220))
        y += size
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    y = top
    for s in lines:
        x = (W - f.getlength(s)) / 2
        pre, post = (s.split(hi, 1) + [""])[:2] if hi in s else (s, None)
        d.text((x, y), pre, font=f, fill=(255, 255, 255))
        if post is not None:
            xx = x + f.getlength(pre)
            d.text((xx, y), hi, font=f, fill=tl.ORANGE)
            d.text((xx + f.getlength(hi), y), post, font=f, fill=(255, 255, 255))
        y += size
    sf = tl.font("SemiBold", 50)
    d.text((W / 2, y + 60), sub, font=sf, fill=(225, 215, 205), anchor="mm")


def render(ep):
    e = SHORTS[ep]
    img = background()
    slide(img, ep, e["slide"])
    person(img, e["photo"])
    shade(img)
    badge(img, ep)
    headline(img, e["lines"], e["hi"], e["sub"])
    out = OUT / f"{e['title']} - thumbnail.jpg"
    img.convert("RGB").save(out, quality=94)
    print(out)


if __name__ == "__main__":
    for ep in [int(a) for a in sys.argv[1:]] or SHORTS:
        render(ep)
