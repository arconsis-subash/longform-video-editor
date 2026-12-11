"""Vertical thumbnails (1080x1920) for the land-price Shorts, in the approved thumbnail look: the creator's
green-screen "thinking" photo, a yellow key phrase, and the headline on a red slab. Text stays inside the centre
4:5 area because some YouTube surfaces crop Shorts thumbnails.
Run: ../../../../.venv/bin/python3 thumb_short.py   -> thumb_<key>.jpg next to this file
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import thumbnail as T

T.K, T.W, T.H = 1, 1080, 1920
W, H = 1080, 1920
THUMBS = {
    "tax": ("मेहनतको कमाइमा", "३९% TAX", "जग्गाको नाफामा ५%"),
    "rent": ("१ करोडको घर भाडामा", "८ लाख घाटा", "हरेक वर्ष — किन?"),
    "37years": ("सरकारी कर्मचारीको", "३७ वर्षको तलब", "= काठमाडौंमा एउटा घडेरी"),
}


def fit(txt, size, max_w):
    while True:
        f = ImageFont.truetype(T.KOH, size, index=2)
        if f.getlength(txt) <= max_w or size < 40:
            return f
        size -= 4


def make(key):
    small, big, slab = THUMBS[key]
    c = Image.new("RGB", (W, H), T.INK)
    d = ImageDraw.Draw(c, "RGBA")
    for i in range(0, W, 72):
        d.line([i, 0, i, H], fill=(255, 255, 255, 9), width=1)
    for j in range(0, H, 72):
        d.line([0, j, W, j], fill=(255, 255, 255, 9), width=1)
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-260, 60, 620, 940], fill=(128, 28, 18))
    gd.ellipse([520, 620, 1340, 1500], fill=(100, 72, 14))
    c = ImageChops.screen(c, glow.filter(ImageFilter.GaussianBlur(150)))
    im, m = T.cutout("me2", (440, 30, 1700, 1333), 0.98, **T.ME)
    T.place(c, im, m, (W - im.width) // 2 + 10, 690, glow=(255, 214, 120))
    band = Image.new("L", (1, H), 0)                       # darken the bottom so the slab reads
    for y in range(H):
        band.putpixel((0, y), int(240 * max(0.0, min(1.0, (y - 1380) / 260)) ** 1.2))
    c.paste(Image.new("RGB", (W, H), (8, 7, 6)), (0, 0), band.resize((W, H)))
    T.text(c, (W // 2, 420), small, fit(small, 92, 960), T.WHITE, 5)
    T.text(c, (W // 2, 640), big, fit(big, 210, 1000), T.YELLOW, 8)
    f = fit(slab, 96, 900)
    T.slab_text(c, (W // 2, 1560), slab, f, 1452, 1600, pad=38)
    out = HERE / f"thumb_{key}.jpg"
    c.save(out, quality=92)
    return out


if __name__ == "__main__":
    for k in (sys.argv[1:] or THUMBS):
        print(make(k))
