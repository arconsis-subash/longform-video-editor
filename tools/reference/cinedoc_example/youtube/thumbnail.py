"""YouTube thumbnails for "जग्गाको भाउ" (HungryMind). Run: ../../../.venv/bin/python3 thumbnail.py
A  banker + creator, "जग्गाको भाउ बढ्नुमा / बैंकको गल्ती?"
B  creator alone, "३७ वर्षको तलब / = १ घडेरी?"
C  creator alone, "जग्गा किन / यति महँगो?" + "income को 36.6×" badge
assets/me2.png + me2_mask.png      creator's green-screen thinking photo, keyed and despilled (me.png = older video frame)
assets/guest.png + guest_mask.png  cutout from the reference thumbnail the creator supplied
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops

HERE = Path(__file__).resolve().parent
K = 2                                   # work at 2560x1440, export 1280x720
W, H = 1280 * K, 720 * K
KOH = "/System/Library/Fonts/Kohinoor.ttc"
YELLOW, RED, WHITE, INK = (250, 204, 60), (222, 68, 52), (255, 255, 255), (14, 12, 11)
s = lambda v: int(round(v * K))
F = lambda size: ImageFont.truetype(KOH, s(size), index=2)

def cutout(name, crop, scale, bright=1.0, contrast=1.0, color=1.0):
    im = Image.open(HERE / "assets" / f"{name}.png").convert("RGB")
    m = Image.open(HERE / "assets" / f"{name}_mask.png").convert("L").resize(im.size, Image.LANCZOS)
    im, m = im.crop(crop), m.crop(crop)
    size = (int(im.width * scale * K), int(im.height * scale * K))
    im, m = im.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    m = m.point(lambda v: 0 if v < 90 else min(255, int((v - 90) * 255 / 120)))   # tighten the soft edge
    return im, m

def place(canvas, im, m, x, y, outline=WHITE, ow=5, glow=None):
    x, y = s(x), s(y)
    if glow:
        g = Image.new("L", canvas.size, 0); g.paste(m, (x, y))
        g = g.filter(ImageFilter.GaussianBlur(s(34)))
        canvas.paste(Image.new("RGB", canvas.size, glow), (0, 0), g.point(lambda v: int(v * 0.55)))
    sh = Image.new("L", canvas.size, 0); sh.paste(m, (x + s(8), y + s(10)))
    canvas.paste(Image.new("RGB", canvas.size, (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(s(10))).point(lambda v: int(v * 0.6)))
    if ow:
        o = Image.new("L", canvas.size, 0); o.paste(m, (x, y))
        o = o.filter(ImageFilter.MaxFilter(2 * s(ow) + 1)).filter(ImageFilter.GaussianBlur(s(0.8)))
        canvas.paste(Image.new("RGB", canvas.size, outline), (0, 0), o)
    canvas.paste(im, (x, y), m)

def backdrop(left=(120, 26, 18), right=(96, 70, 14)):
    c = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(c, "RGBA")
    for i in range(0, W, s(64)):
        d.line([i, 0, i, H], fill=(255, 255, 255, 9), width=1)
    for j in range(0, H, s(64)):
        d.line([0, j, W, j], fill=(255, 255, 255, 9), width=1)
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([s(-140), s(-120), s(620), s(640)], fill=left)
    gd.ellipse([s(700), s(-100), s(1400), s(600)], fill=right)
    return ImageChops.screen(c, glow.filter(ImageFilter.GaussianBlur(s(120))))

def arrow(c, pts, w=15):
    d = ImageDraw.Draw(c, "RGBA")
    P = [(s(x), s(y)) for x, y in pts]
    d.line(P, fill=(0, 0, 0, 150), width=s(w + 11), joint="curve")
    d.line(P, fill=RED + (255,), width=s(w), joint="curve")
    (x0, y0), (ax, ay) = P[-2], P[-1]
    import math
    a = math.atan2(ay - y0, ax - x0); L, B = s(w * 4.6), s(w * 3.0)
    tip = (ax + L * 0.55 * math.cos(a), ay + L * 0.55 * math.sin(a))
    bx, by = ax - L * 0.45 * math.cos(a), ay - L * 0.45 * math.sin(a)
    d.polygon([tip, (bx - B * math.sin(a), by + B * math.cos(a)), (bx + B * math.sin(a), by - B * math.cos(a))], fill=RED + (255,))

def text(c, xy, t, f, fill, sw=5, anchor="ms"):
    d = ImageDraw.Draw(c, "RGBA"); xy = (s(xy[0]), s(xy[1])); sw = s(sw)
    d.text((xy[0] + s(5), xy[1] + s(7)), t, font=f, fill=(0, 0, 0, 230), anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0, 230))
    d.text(xy, t, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0, 255))

def slab_text(c, xy, t, f, top, bottom, anchor="ms", pad=34):
    d = ImageDraw.Draw(c, "RGBA")
    bb = d.textbbox((s(xy[0]), s(xy[1])), t, font=f, anchor=anchor)
    d.rounded_rectangle([bb[0] - s(pad), s(top), bb[2] + s(pad), s(bottom)], radius=s(14), fill=RED + (255,))
    text(c, xy, t, f, YELLOW, 6, anchor)

def fade_bottom(c, start=380, span=150, strength=0.96):
    band = Image.new("L", (1, H), 0)
    for y in range(H):
        t = (y / K - start) / span
        band.putpixel((0, y), int(255 * strength * max(0.0, min(1.0, t)) ** 1.25))
    c.paste(Image.new("RGB", (W, H), (8, 7, 6)), (0, 0), band.resize((W, H)))

ME = dict(bright=1.10, contrast=1.14, color=1.12)

def variant_a():
    c = backdrop()
    arrow(c, [(440, 372), (496, 330), (530, 350), (584, 262), (620, 286), (672, 176), (706, 200), (752, 96)])
    g_im, g_m = cutout("guest", (0, 0, 660, 646), 1.12)
    place(c, g_im, g_m, -70, 46, glow=(190, 40, 28))
    m_im, m_m = cutout("me2", (520, 40, 1640, 1100), 0.96, **ME)
    place(c, m_im, m_m, 604, -24, glow=(200, 150, 30))
    fade_bottom(c)
    text(c, (640, 512), "जग्गाको भाउ बढ्नुमा", F(84), WHITE)
    slab_text(c, (640, 672), "बैंकको गल्ती?", F(168), 536, 706)
    return c

def variant_b():
    c = backdrop(left=(110, 24, 16), right=(100, 74, 14))
    arrow(c, [(60, 640), (170, 590), (230, 612), (340, 520), (400, 545), (520, 440)], w=17)
    m_im, m_m = cutout("me2", (440, 30, 1700, 1333), 1.2, **ME)
    place(c, m_im, m_m, 452, -70, glow=(200, 150, 30))
    fade_bottom(c, start=560, span=160, strength=0.85)
    text(c, (60, 190), "३७ वर्षको तलब", F(112), WHITE, 6, "ls")
    slab_text(c, (84, 372), "= १ घडेरी?", F(150), 240, 404, "ls", pad=24)
    return c

def variant_c():
    c = backdrop(left=(30, 70, 66), right=(120, 26, 18))
    arrow(c, [(40, 566), (150, 530), (215, 548), (330, 470), (390, 490), (500, 410), (560, 428), (650, 372)], w=17)
    m_im, m_m = cutout("me2", (440, 30, 1700, 1333), 1.2, **ME)
    place(c, m_im, m_m, 452, -70, glow=(200, 60, 40))
    fade_bottom(c, start=560, span=160, strength=0.85)
    text(c, (60, 170), "जग्गा किन", F(124), WHITE, 6, "ls")
    text(c, (60, 330), "यति महँगो?", F(150), YELLOW, 7, "ls")
    d = ImageDraw.Draw(c, "RGBA")                      # badge: income x 36.6
    d.rounded_rectangle([s(60), s(590), s(500), s(690)], radius=s(16), fill=RED + (255,), outline=(0, 0, 0, 255), width=s(5))
    text(c, (280, 662), "Income को 36.6×", F(58), WHITE, 3)
    return c

def build():
    for name, fn in [("bank-ko-galti", variant_a)]:   # B and C were rejected by the creator; kept above for reference only
        out = fn().resize((1280, 720), Image.LANCZOS)
        out.save(HERE / f"thumbnail_{name}.png")
        out.convert("RGB").save(HERE / f"thumbnail_{name}.jpg", quality=93)
        print("wrote", f"thumbnail_{name}.jpg")

if __name__ == "__main__":
    build()
