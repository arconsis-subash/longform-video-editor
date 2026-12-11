"""Vertical reel 2 (1080x1920): "39% tax on work, 5% on land profit", cinedoc look, no music.

Two pieces of base/p1_graded.mp4 joined at a pause:
  A1  480.33 - 482.13  on camera: "you have 20 lakh rupees"            (wide 9:16 crop)
  A2  485.46 - 534.42  one unbroken stretch of sound:
        485.46 - 494.54  on camera (punched in, which hides the jump cut): shares = risk, business = risk, land = safe
        494.54 - 534.42  all graphics (plan.py cover r13_tax: he reads here, so the face stays hidden)
then a 1.8 s end card that points to the full video.

The hesitation between the pieces (482.8 - 485.5, "now... this... um", looking away) is left out.
All times in the beat code are base-cut seconds, as in plan.py and demo_cinedoc.py.

usage: reel_tax.py sheet | still <src_t> ... | render
"""
import math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(REPO / "tools" / "reference"))
import cinedoc as C

W, H = 1080, 1920
C.W, C.H, C.FPS = W, H, 24            # the kit draws in this design space from here on
FPS = 24
from cinedoc import (s, P, clamp, ease_out, ease_io, font, text, text_w, tag, title, keyword, comp, fade, drift, push,
                     grain, light_leak, RED, RED_T, YELLOW, PAPER, INK, DIM)

PROJ = Path(__file__).resolve().parent.parent
SRC = str(PROJ / "base" / "p1_graded.mp4")
OUT = PROJ / "edited" / "reel_tax.mp4"
SCRATCH = Path("/private/tmp/claude-501/s/789136967218/scratchpad/reel_tax")
SCRATCH.mkdir(parents=True, exist_ok=True)

F = lambda n: n / 24.0                 # every cut sits on the 24 fps frame grid of the base cut
A1 = (F(11528), F(11571))              # 480.333 - 482.125, starts on open eyes
A2 = (F(11651), F(12826))              # 485.458 - 534.417
CUT = F(11869)                         # 494.542: camera -> graphics (plan.py cover r13_tax starts at 494.55)
END_D = 1.8
CROP1 = "crop=1216:2160:1492:0"        # wide
CROP2 = "crop=1080:1920:1560:70"       # punched in 1.126x
LEN_A1, LEN_A2 = A1[1] - A1[0], A2[1] - A2[0]
R_CUT = LEN_A1 + (CUT - A2[0])
TOTAL = LEN_A1 + LEN_A2 + END_D
WHITE = (255, 250, 240)


def R(src):
    """Reel time of a base-cut time."""
    return src - A1[0] if src < 483.5 else LEN_A1 + (src - A2[0])


def S(r):
    """Base-cut time of a reel time (inside the two pieces)."""
    return A1[0] + r if r < LEN_A1 else A2[0] + (r - LEN_A1)


def new_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def cred(img, txt, a=1.0):
    text(img, (W - 56, 1552), txt, font("capsm", 22), (220, 214, 204), "rs", alpha=0.8 * a, track=2)


_BG = {}


def bg(kind, seed):
    if (kind, seed) not in _BG:
        fn = C.wood_bg.__wrapped__ if kind == "wood" else C.charcoal_bg.__wrapped__
        _BG[(kind, seed)] = fn(seed, 1.10)
    return _BG[(kind, seed)]


def fit(txt, face, size, maxw, stroke=0):
    f = font(face, size)
    w = text_w(txt, f, stroke)
    return f if w <= maxw else font(face, int(size * maxw / w))


def numbox(lay, cx, cy, txt, t, t0, w=520, h=250, size=176, ghost_t=None):
    """Red box with one big serif number; it pops on its word. Before that an empty hairline frame holds the place."""
    if ghost_t is not None:
        g = ease_out(P(t, ghost_t, 0.3)) * (1 - P(t, t0, 0.12))
        if g > 0:
            ImageDraw.Draw(lay).rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                                          fill=(255, 255, 255, int(12 * g)), outline=(255, 255, 255, int(80 * g)),
                                          width=2)
    pb = P(t, t0, 0.2)
    if pb <= 0:
        return
    e = ease_out(pb)
    box = Image.new("RGBA", (w, h), RED + (255,))
    text(box, (w / 2, h * 0.47), txt, font("serif", size), WHITE, "mm")
    z = 1.14 - 0.14 * e
    bz = box.resize((int(w * z), int(h * z)), Image.BICUBIC)
    sh = Image.new("RGBA", (bz.width + 80, bz.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([40, 54, 40 + bz.width, 54 + bz.height], fill=(0, 0, 0, 150))
    comp(lay, fade(sh.filter(ImageFilter.GaussianBlur(16)), e), int(cx - bz.width / 2 - 40), int(cy - bz.height / 2 - 40))
    comp(lay, fade(bz, clamp(pb * 2)), int(cx - bz.width / 2), int(cy - bz.height / 2))


# ------------------------------------------------------------------ A: on camera

HOOK_OUT = 487.05


def hook(img, t):
    a = 1 - P(t, HOOK_OUT, 0.2)        # on screen from the very first frame: it is the hook
    if a > 0:
        lay = new_layer()
        text(lay, (540, 1262), "३९% TAX", font("ne", 150), YELLOW, "mm", stroke=2, shadow=1.0, glow=YELLOW)
        comp(img, fade(lay, a), 0, 0)
        tag(img, 540, 1112, "मेहनतको कमाइमा", t, A1[0] - 1, kind="paper", size=48, anchor="m", out=HOOK_OUT)
        tag(img, 540, 1412, "जग्गाको नाफामा ५%", t, A1[0] + 0.42, kind="red", size=56, anchor="m", out=HOOK_OUT)
    # the three options, one label per spoken word
    tag(img, 590, 1190, "SHARE · ETF", t, 487.3, kind="paper", face="caps", size=58, anchor="r", stroke=0, out=492.4)
    tag(img, 612, 1190, "RISK", t, 488.8, kind="red", face="caps", size=58, anchor="l", stroke=0, out=492.4)
    tag(img, 590, 1318, "BUSINESS", t, 490.25, kind="paper", face="caps", size=58, anchor="r", stroke=0, out=492.4)
    tag(img, 612, 1318, "RISK", t, 491.2, kind="red", face="caps", size=58, anchor="l", stroke=0, out=492.4)
    tag(img, 540, 1150, "SAFE ठाउँ", t, 492.68, kind="paper", size=58, anchor="m")
    keyword(img, (540, 1330), "जग्गा", font("ne", 210), t, 494.05, stroke=2.5)


# ------------------------------------------------------------------ B: all graphics

def beat_land(t):
    """Tax on land profit: 7% inside five years, 5% after."""
    lt = t - CUT
    img = drift(bg("charcoal", 3), lt, 8.5, 1.0, 1.05, dy=-14)
    lay = new_layer()
    intro = 1 - P(t, 496.3, 0.18)                                                      # "now look at the tax"
    text(lay, (560, 900), "%", font("serif", 1100), PAPER, "mm", alpha=0.03 + 0.04 * intro)   # texture only
    if intro > 0:
        li = new_layer()
        text(li, (540, 640), "जग्गाको नाफामा", font("ne", 64), PAPER, "mm", alpha=P(t, CUT + 0.05, 0.2), stroke=0.6,
             shadow=0.6)
        pk = P(t, 495.22, 0.2)
        if pk > 0:
            text(li, (540, 850), "TAX", font("caps", 330), PAPER, "mm", alpha=ease_out(pk), shadow=0.8, track=10)
            ImageDraw.Draw(li).rectangle([540 - 150 * ease_out(pk), 1030, 540 + 150 * ease_out(pk), 1040],
                                         fill=RED + (255,))
        comp(lay, fade(li, intro), 0, 0)
    title(lay, "जग्गाको नाफामा TAX", t, 496.35, y=310, face="ne", size=50)
    dimA = 1 - 0.6 * P(t, 500.7, 0.3)
    la = new_layer()
    tag(la, 110, 540, "किनेको ५ वर्षभित्र बेचे", t, 496.55, kind="paper", size=48)
    numbox(la, 370, 740, "7%", t, 498.8, ghost_t=496.6)
    text(la, (668, 695), "करिब", font("nem", 46), PAPER, "lm", alpha=P(t, 498.56, 0.2), shadow=0.5)
    text(la, (664, 782), "TAX", font("caps", 104), PAPER, "lm", alpha=P(t, 499.74, 0.2), track=4)
    comp(lay, fade(la, dimA), 0, 0)
    tag(lay, 110, 1030, "५ वर्षपछि बेचे", t, 500.75, kind="paper", size=48)
    numbox(lay, 370, 1230, "5%", t, 502.1, ghost_t=500.85)
    tag(lay, 668, 1230, "मात्र", t, 502.6, kind="yellow", size=66)
    cred(lay, "NEPAL · TAX ON LAND PROFIT · APPROX.")
    img.alpha_composite(push(lay, 1 + 0.022 * clamp(lt / 8.5), W / 2, H / 2))
    return img


def beat_income(t):
    """The same money earned by work: income tax up to 39%. Bars share one scale (760 px = 39%)."""
    lt = t - 503.0
    img = drift(bg("charcoal", 5), lt, 8.2, 1.05, 1.0, dx=-14)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "त्यही पैसा  ·  दुई TAX", t, 503.4, y=310, face="ne", size=50)
    x0, full = 110, 760
    # land profit
    tag(lay, x0, 470, "जग्गाको नाफा", t, 502.7, kind="paper", size=50)
    ln = full * 7 / 39 * ease_out(P(t, 502.95, 0.45))
    if ln > 1:
        d.rectangle([x0, 540, x0 + ln, 650], fill=PAPER + (255,))
    text(lay, (x0 + full * 7 / 39 + 34, 592), "5–7%", font("serif", 124), PAPER, "lm", alpha=P(t, 503.1, 0.2),
         shadow=0.5)
    # earned income
    tag(lay, x0, 800, "जागिर · BUSINESS को कमाइ", t, 504.9, kind="paper", size=50)
    pt = ease_out(P(t, 507.05, 0.35))
    if pt > 0:
        d.rectangle([x0, 866, x0 + full * pt, 946], fill=(255, 255, 255, 12), outline=(255, 255, 255, 80), width=2)
        text(lay, (x0 + 4, 1000), "INCOME TAX", font("caps", 50), PAPER, "lm", alpha=pt, track=5)
    text(lay, (x0 + full, 1000), "माथिल्लो slab", font("nem", 40), DIM, "rm", alpha=P(t, 507.9, 0.25))
    lr = full * ease_out(P(t, 509.5, 0.5))
    if lr > 1:
        d.rectangle([x0, 866, x0 + lr, 946], fill=RED + (255,))
    numbox(lay, 540, 1225, "39%", t, 509.6, w=700, h=300, size=214)
    text(lay, (540, 1440), "सम्म", font("ne", 62), PAPER, "mm", alpha=P(t, 510.45, 0.2), stroke=0.6, shadow=0.6)
    cred(lay, "NEPAL · INCOME TAX, TOP SLAB")
    img.alpha_composite(push(lay, 1 + 0.02 * clamp(lt / 8.2), W / 2, H / 2))
    return img


def spring(x):
    """0 -> 1 with one soft overshoot."""
    if x <= 0:
        return 0.0
    return 1 - math.exp(-5.2 * x) * math.cos(9.0 * x)


def beat_scale(t):
    """The state's scale: earned money carries the heavy tax, land profit the light one."""
    lt = t - 511.36
    img = drift(bg("charcoal", 3), lt, 8.0, 1.0, 1.05, dy=12)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    px, py, half, hang = 540, 640, 352, 196
    th = math.radians(12.5 * spring((t - 514.68) / 1.1) - 1.6 * spring((t - 518.68) / 0.9))
    grow = ease_out(P(t, 511.18, 0.45))
    col = PAPER + (int(255 * grow),)
    d.line([px, py, px, py + 640 * grow], fill=col, width=8)                           # post
    if grow >= 1:
        d.line([px - 170, py + 640, px + 170, py + 640], fill=col, width=10)           # foot
    hx, hy = half * math.cos(th) * grow, half * math.sin(th) * grow
    Lx, Ly, Rx, Ry = px - hx, py + hy, px + hx, py - hy
    d.line([Lx, Ly, Rx, Ry], fill=col, width=10)                                       # beam
    d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=RED + (int(255 * grow),))
    tag(lay, px, py - 120, "राज्यको TAX", t, 511.55, kind="red", size=56, anchor="m")
    if grow >= 1:
        for ex, ey in ((Lx, Ly), (Rx, Ry)):
            d.line([ex, ey, ex - 120, ey + hang], fill=PAPER + (200,), width=3)
            d.line([ex, ey, ex + 120, ey + hang], fill=PAPER + (200,), width=3)
            d.rounded_rectangle([ex - 150, ey + hang - 4, ex + 150, ey + hang + 12], 6, fill=PAPER + (255,))
    # weights
    pw = P(t, 514.56, 0.14)
    if pw > 0:
        bx, by = Lx, Ly + hang - 4 - 150 - 70 * (1 - ease_out(pw))
        d.rectangle([bx - 112, by, bx + 112, by + 150], fill=RED + (int(255 * clamp(pw * 2)),))
        text(lay, (bx, by + 70), "39%", font("serif", 84), WHITE, "mm", alpha=clamp(pw * 2))
    ps = P(t, 518.58, 0.14)
    if ps > 0:
        bx, by = Rx, Ry + hang - 4 - 64 - 50 * (1 - ease_out(ps))
        d.rectangle([bx - 56, by, bx + 56, by + 64], fill=PAPER + (int(255 * clamp(ps * 2)),))
        text(lay, (bx, by + 30), "5%", font("serif", 42), INK, "mm", alpha=clamp(ps * 2))
    # labels under the pans (fixed places: the pans move, the words stay readable)
    tag(lay, 60, 1040, "मेहनत · उत्पादन", t, 512.7, kind="paper", size=50)
    text(lay, (64, 1150), "धेरै TAX", font("ne", 84), RED_T, "lm", alpha=P(t, 514.64, 0.2), stroke=1.2, shadow=0.7)
    tag(lay, 1020, 900, "जग्गाको भाउ", t, 516.2, kind="paper", size=50, anchor="r")
    tag(lay, 1020, 1000, "बसीबसी कमाइ", t, 517.36, kind="yellow", size=50, anchor="r")
    text(lay, (1016, 1110), "थोरै TAX", font("ne", 84), PAPER, "rm", alpha=P(t, 518.64, 0.2), stroke=1.2, shadow=0.7)
    img.alpha_composite(push(lay, 1 + 0.022 * clamp(lt / 8.0), W / 2, 880))
    return img


def beat_choice(t):
    lt = t - 519.38
    img = drift(bg("charcoal", 5), lt, 3.6, 1.0, 1.06)
    lay = new_layer()
    text(lay, (540, 640), "यस्तो SYSTEM मा", font("nem", 60), PAPER, "mm", alpha=P(t, 519.4, 0.2), shadow=0.6)
    tag(lay, 540, 800, "RATIONAL मान्छेले", t, 520.55, kind="paper", size=66, anchor="m")
    keyword(lay, (540, 1030), "जग्गा नै रोज्छ", fit("जग्गा नै रोज्छ", "ne", 156, 940, 2), t, 521.94, stroke=2)
    img.alpha_composite(push(lay, 1 + 0.03 * clamp(lt / 3.6), W / 2, 900))
    return img


_CARD = None


def card_sprite():
    """Paper note, 900 x 760, with fibre noise and a soft edge shade."""
    global _CARD
    if _CARD is None:
        w, h = 900, 760
        n = C.fractal(w, h, 9, (90, 30, 6, 2), 0.7)
        a = np.array(PAPER, np.float32)[None, None, :] * (0.97 + 0.05 * n[..., None])
        a *= C.vignette_mask(w, h, 0.9, 2.0)
        _CARD = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _CARD


def beat_quote(t):
    """The former government economist's question, on a paper note on the desk."""
    lt = t - 522.66
    img = drift(bg("wood", 4), lt, 8.3, 1.0, 1.06, dy=-14)
    lay = new_layer()
    x0, y0 = 90, 500
    sh = Image.new("RGBA", (1000, 860), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([50, 66, 950, 826], fill=(0, 0, 0, 170))
    comp(lay, sh.filter(ImageFilter.GaussianBlur(20)), x0 - 50, y0 - 50)
    lay.alpha_composite(card_sprite(), (x0, y0))
    d = ImageDraw.Draw(lay)
    brown = (110, 96, 84)
    text(lay, (x0 + 44, y0 + 44), "“", font("serif", 190), RED, "la", alpha=0.9)
    head = 1 - P(t, 525.36, 0.16)                                   # "listen to a former government economist's question"
    if head > 0:
        text(lay, (540, y0 + 300), "पूर्व सरकारी अर्थशास्त्रीको", font("ne", 62), INK, "mm", alpha=P(t, 523.1, 0.2) * head,
             stroke=0.5)
        text(lay, (540, y0 + 470), "प्रश्न", font("ne", 168), RED, "mm", alpha=P(t, 524.5, 0.15) * head, stroke=2)
    p0 = P(t, 525.4, 0.2)
    text(lay, (560, y0 + 92), "पूर्व सरकारी अर्थशास्त्रीको प्रश्न", font("nem", 42), brown, "mm", alpha=p0)
    if p0 > 0:
        d.line([560 - 90 * p0, y0 + 136, 560 + 90 * p0, y0 + 136], fill=RED + (255,), width=4)
    text(lay, (540, y0 + 250), "जग्गा कारोबारबाट", font("ne", 76), INK, "mm", alpha=P(t, 525.56, 0.2), stroke=0.6)
    text(lay, (540, y0 + 358), "बढी कमाइन्छ भने,", font("ne", 76), INK, "mm", alpha=P(t, 526.4, 0.2), stroke=0.6)
    sw = ease_out(P(t, 527.66, 0.5))
    if sw > 0:                                                                        # highlighter under the question
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(hl).rounded_rectangle([170, y0 + 452, 170 + 740 * sw, y0 + 566], 10, fill=YELLOW + (215,))
        lay.alpha_composite(hl)
    text(lay, (540, y0 + 506), "किन BUSINESS", font("ne", 92), RED, "mm", alpha=P(t, 527.7, 0.15), stroke=1.2)
    text(lay, (540, y0 + 636), "बनाउने?”", font("ne", 92), RED, "mm", alpha=P(t, 528.15, 0.15), stroke=1.2)
    e = ease_out(P(t, 522.66, 0.22))
    lay = lay.rotate(1.8, resample=Image.BICUBIC, center=(540, 880))
    lay = push(lay, (1.10 - 0.10 * e) * (1 + 0.035 * clamp(lt / 8.3)), 540, 880)
    lay = fade(lay, clamp(P(t, 522.66, 0.12)))
    tag(lay, 540, 1380, "यही कारणले नेपालमा…", t, 529.05, kind="red", size=56, anchor="m")
    img.alpha_composite(lay)
    return img


def factory(d, x, y, p, col):
    """Line drawing of a factory, 300 wide, standing on y. p draws it left to right."""
    pts = [(0, 0), (0, -130), (70, -180), (70, -130), (140, -180), (140, -130), (210, -180), (210, -130),
           (236, -130), (236, -260), (276, -260), (276, -130), (300, -130), (300, 0), (0, 0)]
    n = max(2, int(len(pts) * p))
    d.line([(x + a, y + b) for a, b in pts[:n]], fill=col, width=6, joint="curve")
    if p >= 1:
        for k in range(3):
            d.rectangle([x + 36 + k * 76, y - 84, x + 76 + k * 76, y - 44], outline=col, width=4)


def beat_plot(t):
    """Few open a factory, many do plotting: one field cut into small plots."""
    lt = t - 531.25
    img = drift(bg("charcoal", 3), lt, 3.6, 1.05, 1.0, dy=-10)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "नेपालमा", t, 531.1, y=310, face="ne", size=50)
    pf = ease_out(P(t, 531.18, 0.4))
    factory(d, 110, 700, pf, PAPER + (235,))
    text(lay, (470, 560), "कम", font("ne", 70), DIM, "lm", alpha=P(t, 531.56, 0.2), stroke=0.6)
    text(lay, (466, 660), "FACTORY", font("caps", 112), PAPER, "lm", alpha=P(t, 532.26, 0.2), track=4)
    gx, gy, gw, gh, cols, rows = 110, 900, 860, 344, 10, 4
    po = ease_out(P(t, 531.18, 0.4))
    if po > 0:
        d.rectangle([gx, gy, gx + gw * po, gy + gh], fill=(255, 255, 255, 10), outline=PAPER + (150,), width=3)
    cw, ch = gw / cols, gh / rows
    order = [(c, r) for r in range(rows) for c in range(cols)]
    rng = np.random.default_rng(4)
    rng.shuffle(order)
    for k, (c, r) in enumerate(order):
        a = P(t, 533.1 + k * 0.021, 0.12)
        if a <= 0:
            continue
        d.rectangle([gx + c * cw + 5, gy + r * ch + 5, gx + (c + 1) * cw - 5, gy + (r + 1) * ch - 5],
                    fill=RED + (int(235 * a),))
    text(lay, (gx + 4, 856), "धेरै", font("ne", 70), YELLOW, "lm", alpha=P(t, 533.04, 0.2), stroke=0.6, shadow=0.6)
    tag(lay, 540, 1350, "PLOTTING", t, 533.64, kind="yellow", face="caps", size=104, anchor="m", stroke=0)
    img.alpha_composite(push(lay, 1 + 0.02 * clamp(lt / 3.6), W / 2, H / 2))
    return img


def cover(t):
    if t < 503.0:
        return beat_land(t)
    if t < 511.36:
        return beat_income(t)
    if t < 519.38:
        return beat_scale(t)
    if t < 522.66:
        return beat_choice(t)
    if t < 531.25:
        return beat_quote(t)
    return beat_plot(t)


def end_card(lt):
    img = drift(bg("charcoal", 5), lt, END_D, 1.0, 1.05)
    text(img, (540, 790), "जग्गाको भाउ आकाशमा — किन?", font("ne", 62), PAPER, "mm", alpha=P(lt, -0.08, 0.2), stroke=0.6)
    keyword(img, (540, 940), "पूरा VIDEO मा", font("ne", 118), lt, 0.25, stroke=1.5)
    tag(img, 540, 1110, "YouTube  ·  HungryMind", lt, 0.55, kind="red", face="caps", size=52, anchor="m", stroke=0)
    return img


def frame_at(r, base=None, i=0):
    """Finished RGB frame at reel time r. base = cropped camera frame, needed only before R_CUT."""
    if r < R_CUT - 1e-6:
        img = base.convert("RGBA")
        hook(img, S(r))
        fr = img.convert("RGB")
    elif r < LEN_A1 + LEN_A2 - 1e-6:
        fr = cover(S(r)).convert("RGB")
    else:
        fr = end_card(r - LEN_A1 - LEN_A2).convert("RGB")
    fr = light_leak(fr, (r - (R_CUT - 0.125)) / 0.30)
    return grain(fr, i, sigma=2.4)


# ------------------------------------------------------------------ sound (no music: creator's choice)

SFX = [(A1[0] + 0.02, "thump"), (A1[0] + 0.42, "swish"),
       (487.3, "swish"), (488.8, "tick"), (490.25, "swish"), (491.2, "tick"), (492.68, "swish"), (494.05, "hit"),
       (CUT, "flash"), (495.22, "swish"), (496.5, "swish"), (498.8, "hit"), (500.75, "swish"), (502.1, "thump"),
       (502.6, "tick"),
       (502.98, "slide"), (504.9, "swish"), (507.05, "tick"), (509.5, "slide"), (509.6, "hit"),
       (511.55, "swish"), (512.7, "tick"), (514.66, "thump"), (516.2, "tick"), (517.36, "tick"), (518.66, "tick"),
       (519.45, "swish"), (520.55, "swish"), (521.94, "hit"),
       (522.66, "paper"), (524.5, "thump"), (525.56, "tick"), (527.66, "pen"), (529.05, "swish"),
       (531.25, "swish"), (532.26, "thump"), (533.1, "tickrun:0.8"), (533.64, "thump")]


def build_audio(out_wav):
    parts = []
    for k, (a, b) in enumerate((A1, A2)):
        p = SCRATCH / f"v{k}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", SRC, "-vn",
                        "-ac", "1", "-ar", str(C.SR), str(p)], check=True)
        parts.append(C.read_wav(p)[:, 0].copy())
    f = int(0.012 * C.SR)                                       # 12 ms fades at the join and the end
    parts[0][-f:] *= np.linspace(1, 0, f)
    parts[1][:f] *= np.linspace(0, 1, f)
    parts[1][-f * 4:] *= np.linspace(1, 0, f * 4)
    voice = np.concatenate(parts + [np.zeros(int(END_D * C.SR), np.float32)])
    v_db = C.voice_level(np.concatenate(parts))
    ev = [(R(t), k) for t, k in SFX] + [(LEN_A1 + LEN_A2 + 0.25, "thump")]
    fx = C.mix_sfx(ev, len(voice) / C.SR + 0.01, v_db)
    n = min(len(voice), len(fx))
    mix = (voice[:n] + fx[:n])[:, None] * np.ones((1, 2), np.float32)
    pre = SCRATCH / "premix.wav"
    C.write_wav(pre, mix * 0.7)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(pre), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float(r.split("I:")[-1].split("LUFS")[0])
    gain = -16.0 - lufs
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.79:level=false", "-ar", str(C.SR), str(out_wav)], check=True)
    print(f"voice {v_db:.1f} dBFS | no music | premix {lufs:.1f} LUFS -> gain {gain:+.1f} dB")


# ------------------------------------------------------------------ render / stills

def crop_of(r):
    return CROP1 if r < LEN_A1 - 1e-6 else CROP2


def cam_frame(r):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{S(r) - 0.01:.3f}", "-i", SRC, "-frames:v", "1", "-vf",
                          f"{crop_of(r)},scale={W}:{H}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return Image.frombuffer("RGB", (W, H), raw, "raw", "RGB", 0, 1)


def still(r):
    r = round(r * FPS) / FPS
    base = cam_frame(r) if r < R_CUT - 1e-6 else None
    return frame_at(r, base, int(round(r * FPS)))


def decoder(t0, n, crop):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0 - 0.01:.3f}", "-i", SRC, "-frames:v", str(n),
                             "-vf", f"{crop},scale={W}:{H}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)


def render():
    tmp = SCRATCH / "reel_video.mp4"
    n1 = int(round(LEN_A1 * FPS))
    n2 = int(round((CUT - A2[0]) * FPS))
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "23", "-preset", "slow",
                            "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    fs = W * H * 3
    n = int(round(TOTAL * FPS))
    dec, base = decoder(A1[0], n1, CROP1), None
    for i in range(n):
        r = i / FPS
        if i == n1:
            dec.wait()
            dec = decoder(A2[0], n2, CROP2)
        if i < n1 + n2:
            raw = dec.stdout.read(fs)
            if len(raw) == fs:
                base = Image.frombuffer("RGB", (W, H), raw, "raw", "RGB", 0, 1)
            else:
                print("  short read at frame", i, flush=True)
        enc.stdin.write(frame_at(r, base, i).tobytes())
        if i % 120 == 0:
            print(f"  {r:5.1f}s / {TOTAL:.1f}s", flush=True)
    enc.stdin.close()
    enc.wait()
    dec.kill()
    wav = SCRATCH / "reel_mix.wav"
    build_audio(wav)
    OUT.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(OUT)],
                   check=True)
    print("wrote", OUT)
    prev = OUT.with_name("reel_tax_preview.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT), "-vf", "scale=720:1280", "-c:v", "libx264", "-crf",
                    "26", "-preset", "slow", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(prev)],
                   check=True)
    print("wrote", prev)


SHEET_SRC = [480.36, 481.4, 486.4, 488.2, 489.1, 490.9, 491.5, 493.4, 494.4, 494.9, 496.0, 498.2, 499.2, 500.4,
             502.9, 503.9, 506.4, 508.6, 510.7, 512.3, 514.4, 515.6, 517.0, 519.0, 520.3, 522.5, 524.6, 526.9,
             528.5, 530.6, 531.5, 532.8, 534.3]

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "still":
        for a in sys.argv[2:]:
            p = SCRATCH / f"still_{float(a):.2f}.jpg"
            still(R(float(a))).save(p, quality=92)
            print(p)
    elif cmd == "sheet":
        rs = [R(t) for t in SHEET_SRC] + [LEN_A1 + LEN_A2 + 1.4]
        ims = [still(r).resize((270, 480), Image.LANCZOS) for r in rs]
        cols = 12
        rows = -(-len(ims) // cols)
        sh = Image.new("RGB", (cols * 270, rows * 480), (0, 0, 0))
        for j, im in enumerate(ims):
            sh.paste(im, ((j % cols) * 270, (j // cols) * 480))
        p = SCRATCH / "sheet.jpg"
        sh.save(p, quality=90)
        print(p)
    elif cmd == "render":
        render()
