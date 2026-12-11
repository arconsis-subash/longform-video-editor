"""Section 3, base 239.75 - 403.75: the turning points (collateral, 1990, conflict), remittance, the rent-vs-loan sum.

Covers: r7_collateral, r7b_hold_land, r8_liberalisation, r9_remittance, r10_rental_yield. Facts, numbers and
word times are those of plan.py's r7 - r10 beats (script sections 3 and 4); only the look changed.
His cut drops 287.96-289.25 (a repeated phrase inside r8) and three frames before r10.
On camera he is centred in this whole stretch: overlays sit on the dark wall at x >= 1300, y 200-560.
"""
import math
from PIL import Image, ImageDraw
from .common import *          # noqa: F401,F403
from . import common as K_

# ------------------------------------------------------------------ small drawing helpers


def arrow(lay, x0, y0, x1, y1, p, col=PAPER, w=5, head=20):
    """Straight arrow that grows from (x0, y0) to (x1, y1) as p goes 0 -> 1."""
    if p <= 0:
        return
    e = ease_out(clamp(p))
    xe, ye = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
    d = ImageDraw.Draw(lay)
    d.line([s(x0), s(y0), s(xe), s(ye)], fill=col + (255,), width=s(w))
    ang = math.atan2(y1 - y0, x1 - x0)
    pts = [(xe + head * math.cos(ang), ye + head * math.sin(ang))] + \
          [(xe + head * 0.9 * math.cos(ang + k), ye + head * 0.9 * math.sin(ang + k)) for k in (2.5, -2.5)]
    d.polygon([(s(x), s(y)) for x, y in pts], fill=col + (255,))


def ring(lay, cx, cy, r, w, frac, color, alpha=255, start=-90.0):
    """Antialiased arc of a ring (frac of the full circle, clockwise from the top)."""
    if frac <= 0 or alpha <= 0:
        return
    q = 2
    half = int((r + w) * C.K * q)
    tile = Image.new("RGBA", (2 * half, 2 * half), (0, 0, 0, 0))
    m = half - int(r * C.K * q)
    ImageDraw.Draw(tile).arc([m, m, 2 * half - m, 2 * half - m], start, start + 360 * min(frac, 1.0),
                             fill=color + (int(alpha),), width=int(w * C.K * q))
    tile = tile.resize((half, half), Image.LANCZOS)
    comp(lay, tile, s(cx) - half // 2, s(cy) - half // 2)


def dot(d, x, y, r, fill, outline=None, width=3):
    d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=fill, outline=outline, width=s(width))


def bez(p0, p1, bulge, u):
    """Point at u on a gentle arc from p0 to p1 (bulge = sideways lift as a share of the distance)."""
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    cx, cy = mx + dy * bulge, my - dx * bulge
    return ((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * cx + u * u * p1[0],
            (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * cy + u * u * p1[1])


def flow(lay, p0, p1, bulge, p, t, col=PAPER, w=4, phase=0.0):
    """Arc that draws itself from p0 to p1, then carries small dots along it (money / people moving)."""
    if p <= 0:
        return
    e = ease_io(clamp(p))
    n = max(2, int(48 * e))
    pts = [bez(p0, p1, bulge, e * i / (n - 1)) for i in range(n)]
    d = ImageDraw.Draw(lay)
    d.line([(s(x), s(y)) for x, y in pts], fill=col + (150,), width=s(w), joint="curve")
    for k in range(3):
        u = ((t * 0.45 + phase + k / 3) % 1.0)
        if u <= e:
            x, y = bez(p0, p1, bulge, u)
            dot(d, x, y, 7, col + (255,))


# ------------------------------------------------------------------ the turning-point timeline (r7, r8)

NODES = [(400, "1980s"), (780, "1990"), (1160, "द्वन्द्वकाल"), (1540, "REMITTANCE")]


def timeline(lay, t, t0, idx, y=860):
    """Line of the four turning points; nodes before idx are done, idx lights up at t0."""
    d = ImageDraw.Draw(lay)
    x_prev = NODES[idx - 1][0] if idx else 260
    x_now = x_prev + (NODES[idx][0] - x_prev) * ease_io(P(t, t0, 0.5))
    d.line([s(260), s(y), s(1680), s(y)], fill=(255, 255, 255, 40), width=s(3))
    d.line([s(260), s(y), s(x_now), s(y)], fill=PAPER + (230,), width=s(4))
    for i, (x, lab) in enumerate(NODES):
        if i < idx:
            dot(d, x, y, 11, PAPER + (255,))
            text(lay, (x, y + 52), lab, font("ne" if i == 2 else "caps", 30), PAPER, "mm", alpha=0.6,
                 track=0 if i == 2 else 2)
        elif i == idx:
            pin(lay, x, y, t, t0 + 0.4)
        else:
            dot(d, x, y, 10, (0, 0, 0, 0), outline=(255, 255, 255, 70))


def tl_bg(t, t0, dur, n):
    img = bg_chart(t - t0, dur, 1.0, 1.05, dx=(18 if n % 2 else -18))
    lay = new_layer()
    title(lay, f"TURNING POINT  ·  {n}", t, t0 + 0.08)
    return img, lay


# ------------------------------------------------------------------ R7 collateral, 239.75 - 251.7

def r7_a(t):
    """239.75  '... in the late 1980s banks began to accept land as loan collateral'"""
    t0, dur = 239.75, 4.67
    img, lay = tl_bg(t, t0, dur, 1)
    timeline(lay, t, t0 + 0.1, 0)
    keyword(lay, (960, 330), "1980s", font("serif", 210), t, 239.92)
    text(lay, (960, 470), "दशकको अन्त्यतिर", font("nem", 40), PAPER, "mm", alpha=P(t, 240.6, 0.25), shadow=0.6)
    y = 640
    tag(lay, 960, y, "बैंक", t, 241.68, kind="paper", size=56, anchor="m")
    tag(lay, 520, y, "जग्गा", t, 242.30, kind="paper", size=56, anchor="m")
    tag(lay, 1400, y, "LOAN", t, 243.12, kind="yellow", size=56, anchor="m", face="ne")
    arrow(lay, 640, y, 850, y, P(t, 242.7, 0.35))
    arrow(lay, 1070, y, 1270, y, P(t, 243.2, 0.35))
    text(lay, (745, y - 44), "धितो", font("ne", 38), RED_T, "mm", alpha=P(t, 243.52, 0.2), stroke=0.5, shadow=0.7)
    credit(lay, "SOURCE: REPUBLICA, “PRICED OUT”")
    return finish(img, lay, t - t0, dur)


def r7_b(t):
    """244.42  'mostly valued above the market price'"""
    t0, dur = 244.42, 3.04
    lt = t - t0
    img = bg_chart(lt, dur, 1.05, 1.0, dx=-20)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "जग्गाको मूल्याङ्कन", t, t0 + 0.05, face="ne", size=36)
    tag(lay, 200, 260, "धेरैजसो", t, 244.5, kind="paper", size=50)
    base, h1, h2 = 830, 280, 500
    d.line([s(480), s(base), s(1440), s(base)], fill=PAPER + (200,), width=s(3))
    bar(lay, 640, base, 220, h1, P(t, 245.3, 0.5), PAPER)
    text(lay, (750, base + 52), "बजार मूल्य", font("ne", 40), PAPER, "mm", alpha=P(t, 245.3, 0.25), stroke=0.4)
    bar(lay, 1060, base, 220, h2, P(t, 246.3, 0.55), RED)
    text(lay, (1170, base + 52), "बैंकको मूल्याङ्कन", font("ne", 40), PAPER, "mm", alpha=P(t, 246.3, 0.25), stroke=0.4)
    pd = P(t, 246.7, 0.3)
    if pd > 0:                                   # the market level carried across, and the excess above it
        for x in range(880, 1040, 26):
            d.line([s(x), s(base - h1), s(x + 13), s(base - h1)], fill=PAPER + (int(200 * pd),), width=s(3))
        arrow(lay, 1330, base - h1, 1330, base - h1 - (h2 - h1 - 22) * ease_out(pd), 1.0, YELLOW, 5, 18)
        tag(lay, 1368, base - (h1 + h2) / 2, "बजारभन्दा बढी", t, 246.75, kind="yellow", size=44)
    credit(lay, "SOURCE: REPUBLICA, “PRICED OUT”")
    return finish(img, lay, lt, dur)


def r7_c(t):
    """247.46  'this changed the very role of land. Land was no longer only a place to live ...'"""
    t0, dur = 247.46, 4.24
    p = ease_io((t - t0) / dur)
    img, proj = MAP().frame(90.6 - 0.5 * p, 27.0, 64 + 7 * p)
    MAP().highlight(img, proj, "NPL", alpha=0.85)
    tag(img, 1330, 300, "जग्गाको भूमिका", t, 248.6, kind="paper", size=54, anchor="m")
    keyword(img, (1330, 480), "फेरियो", font("ne", 190), t, 249.45, stroke=2.5)
    box = tag(img, 1330, 760, "बस्ने ठाउँ मात्र", t, 250.4, kind="paper", size=56, anchor="m")
    ps = ease_out(P(t, 251.25, 0.25))
    if ps > 0:
        ImageDraw.Draw(img).line([s(box[0] - 16), s(760), s(box[0] - 16 + (box[2] - box[0] + 32) * ps), s(760)],
                                 fill=RED_T + (255,), width=s(9))
    credit(img, "MAP: NATURAL EARTH")
    return img


# ------------------------------------------------------------------ R7b hold land, 254.95 - 263.75

def r7b_a(t):
    """254.95  'whoever has land gets a loan'"""
    t0, dur = 254.95, 2.05
    lt = t - t0
    img = bg_chart(lt, dur, 1.0, 1.04, dx=16)
    lay = new_layer()
    tag(lay, 560, 520, "जसको जग्गा", t, 255.02, kind="paper", size=74, anchor="m")
    arrow(lay, 830, 520, 1060, 520, P(t, 255.95, 0.3), PAPER, 7, 26)
    tag(lay, 1360, 520, "उसको LOAN", t, 256.08, kind="yellow", size=74, anchor="m")
    return finish(img, lay, lt, dur, z=0.03)


PLOTS = [(c, r) for r in range(4) for c in range(8)]
PLOT_ORDER = [13, 2, 27, 8, 21, 30, 5, 16, 11, 24, 19, 0, 29, 14, 7, 22, 3, 26, 9, 18]


def r7b_b(t):
    """257.0  'so even without needing it, the habit of buying land and keeping it grew'"""
    t0, dur = 257.0, 3.54
    lt = t - t0
    img = bg_chart(lt, dur, 1.04, 1.0, dx=-18, dy=8)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    x0, y0, w, h, g = 250, 300, 164, 116, 14
    for i, (c, r) in enumerate(PLOTS):
        a = P(t, t0 + 0.05 + i * 0.012, 0.15)
        if a <= 0:
            continue
        bx, by = x0 + c * (w + g), y0 + r * (h + g)
        held = i in PLOT_ORDER and P(t, 259.0 + PLOT_ORDER.index(i) * 0.06, 0.12)
        d.rectangle([s(bx), s(by), s(bx + w), s(by + h)], fill=(255, 255, 255, int(14 * a)),
                    outline=(255, 255, 255, int(70 * a)), width=s(2))
        if held:
            d.rectangle([s(bx), s(by), s(bx + w), s(by + h)], fill=RED + (int(235 * held),),
                        outline=(255, 250, 240, int(150 * held)), width=s(2))
    tag(lay, 250, 215, "प्रयोग गर्न नपरे पनि", t, 257.8, kind="paper", size=46)
    tag(lay, 1670, 890, "जग्गा किनेर राख्ने चलन", t, 259.3, kind="red", size=50, anchor="r")
    al = P(t, 259.0, 0.25)
    if al > 0:
        d.rectangle([s(250), s(872), s(286), s(908)], fill=RED + (int(255 * al),))
        text(lay, (304, 890), "= किनेर राखिएको जग्गा", font("nem", 32), PAPER, "lm", alpha=al * 0.85)
    credit(lay, "SOURCE: REPUBLICA, “PRICED OUT”")
    return finish(img, lay, lt, dur)


def r7b_c(t):
    """260.54  'and prices began to climb'"""
    t0, dur = 260.54, 3.21
    lt = t - t0
    img = bg_chart(lt, dur, 1.0, 1.05, dx=22)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    xa, xb, yb = 760, 1700, 850
    d.line([s(xa), s(yb), s(xb), s(yb)], fill=PAPER + (200,), width=s(3))
    d.line([s(xa), s(yb), s(xa), s(250)], fill=PAPER + (90,), width=s(3))
    for gy in (400, 550, 700):
        d.line([s(xa), s(gy), s(xb), s(gy)], fill=(255, 255, 255, 22), width=s(2))
    p = P(t, 260.9, 1.3)
    if p > 0:
        e = ease_io(p)
        n = max(2, int(60 * e))
        pts = [(xa + 20 + (xb - xa - 110) * (e * i / (n - 1)), yb - 40 - 470 * (e * i / (n - 1)) ** 1.8)
               for i in range(n)]
        d.line([(s(x), s(y)) for x, y in pts], fill=RED_T + (255,), width=s(11), joint="curve")
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        ang = math.atan2(y2 - y1, x2 - x1)
        hd = [(x2 + 34 * math.cos(ang), y2 + 34 * math.sin(ang))] + \
             [(x2 + 30 * math.cos(ang + k), y2 + 30 * math.sin(ang + k)) for k in (2.5, -2.5)]
        d.polygon([(s(x), s(y)) for x, y in hd], fill=RED_T + (255,))
    text(lay, (1230, yb + 50), "समय", font("nem", 32), PAPER, "mm", alpha=0.7)
    tag(lay, 160, 400, "जग्गाको भाउ", t, 260.9, kind="paper", size=52)
    keyword(lay, (156, 560), "उकालो", font("ne", 170), t, 261.16, anchor="lm", stroke=2.5)
    return finish(img, lay, lt, dur)


# ------------------------------------------------------------------ R8 liberalisation, 272.15 - 293.15

def r8_a(t):
    """272.15  'in the early 1990s the economy was liberalised'"""
    t0, dur = 272.15, 2.41
    img, lay = tl_bg(t, t0, dur, 2)
    timeline(lay, t, t0 + 0.1, 1)
    keyword(lay, (960, 360), "1990", font("serif", 230), t, 272.4)
    tag(lay, 960, 600, "आर्थिक उदारीकरण", t, 273.5, kind="red", size=60, anchor="m")
    credit(lay, "SOURCE: NEPALI TIMES")
    return finish(img, lay, t - t0, dur)


def r8_b(t):
    """274.56  'private banks opened (more capacity to lend); housing companies and plotting made trading land
    a business'"""
    t0, dur = 274.56, 7.33
    lt = t - t0
    img = bg_chart(lt, dur, 1.05, 1.0, dx=-22)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "1990 पछि", t, t0 + 0.05, face="ne", size=36)
    # row 1: private banks -> lending capacity
    tag(lay, 170, 330, "PRIVATE BANK खुले", t, 274.6, kind="paper", size=54)
    text(lay, (930, 262), "LOAN दिने क्षमता", font("ne", 40), PAPER, "lm", alpha=P(t, 275.46, 0.25), stroke=0.4,
         shadow=0.6)
    pc = P(t, 275.46, 0.2)
    if pc > 0:
        d.rectangle([s(930), s(302), s(1750), s(362)], fill=(255, 255, 255, int(16 * pc)))
        d.rectangle([s(930), s(302), s(930 + 200 * ease_out(pc)), s(362)], fill=PAPER + (255,))
        g = ease_out(P(t, 275.9, 0.8))
        if g > 0:
            d.rectangle([s(1130), s(302), s(1130 + 620 * g), s(362)], fill=RED + (255,))
            arrow(lay, 1130 + 620 * g + 12, 332, 1130 + 620 * g + 40, 332, 1.0, RED_T, 5, 20)
    # row 2: housing companies + plotting -> buying and selling land becomes a business
    tag(lay, 170, 610, "HOUSING COMPANY", t, 276.94, kind="paper", size=54)
    tag(lay, 170, 712, "PLOTTING BUSINESS", t, 278.3, kind="paper", size=54)
    pb = P(t, 276.94, 0.25)
    if pb > 0:
        bx0, by0, bx1, by1 = 930, 520, 1410, 800
        d.rectangle([s(bx0), s(by0), s(bx1), s(by1)], fill=(255, 255, 255, int(20 * pb)),
                    outline=PAPER + (int(230 * pb),), width=s(3))
        for k in range(1, 4):                                   # the block is cut into plots
            pk = ease_out(P(t, 278.4 + k * 0.12, 0.3))
            x = bx0 + (bx1 - bx0) * k / 4
            if pk > 0:
                d.line([s(x), s(by0), s(x), s(by0 + (by1 - by0) * pk)], fill=PAPER + (230,), width=s(3))
        for k in range(1, 3):
            pk = ease_out(P(t, 278.8 + k * 0.12, 0.3))
            y = by0 + (by1 - by0) * k / 3
            if pk > 0:
                d.line([s(bx0), s(y), s(bx0 + (bx1 - bx0) * pk), s(y)], fill=PAPER + (230,), width=s(3))
        for k, (c, r) in enumerate([(1, 0), (3, 1), (0, 2), (2, 2), (2, 0), (0, 1)]):   # plots sold one by one
            ps = P(t, 279.5 + k * 0.28, 0.15)
            if ps > 0:
                cw, ch = (bx1 - bx0) / 4, (by1 - by0) / 3
                d.rectangle([s(bx0 + c * cw + 5), s(by0 + r * ch + 5), s(bx0 + (c + 1) * cw - 4),
                             s(by0 + (r + 1) * ch - 4)], fill=RED + (int(235 * ps),))
    tag(lay, 1450, 660, "किनबेच नै व्यवसाय", t, 279.4, kind="red", size=46)
    credit(lay, "SOURCE: NEPALI TIMES")
    return finish(img, lay, lt, dur)


ORIGINS = [(80.60, 28.70), (81.62, 28.05), (82.18, 29.27), (83.98, 28.21), (83.45, 27.70), (85.92, 26.73),
           (87.28, 26.45), (87.92, 26.91), (86.71, 27.34), (81.25, 29.55)]


def r8_c(t):
    """281.89  'and people from all over the country came to the Kathmandu valley looking for opportunity'"""
    t0, dur = 281.89, 3.48
    p = ease_io((t - t0) / dur)
    img, proj = MAP().frame(84.2 + 0.25 * p, 27.75, 150 + 12 * p)
    MAP().highlight(img, proj, "NPL", color=(74, 66, 58), alpha=0.95)
    lay = new_layer()
    kx, ky = proj(*KTM)
    for i, (lo, la) in enumerate(ORIGINS):
        x, y = proj(lo, la)
        a = P(t, 282.0 + i * 0.05, 0.2)
        if a > 0:
            dot(ImageDraw.Draw(lay), x, y, 9, PAPER + (int(255 * a),))
        flow(lay, (x, y), (kx, ky), 0.16 if x < kx else -0.16, P(t, 282.75 + i * 0.07, 0.9), t, PAPER, 4,
             phase=i * 0.137)
    pin(lay, kx, ky, t, 283.6, r=14)
    tag(lay, kx + 34, ky + 70, "काठमाडौं उपत्यका", t, 283.65, kind="red", size=48)
    tag(lay, 150, 180, "अवसरको खोजीमा", t, 281.95, kind="paper", size=50)
    tag(lay, 150, 280, "देशभरका मान्छे", t, 282.75, kind="paper", size=50)
    img.alpha_composite(lay)
    credit(img, "SOURCE: NEPALI TIMES  ·  MAP: NATURAL EARTH")
    return img


def r8_d(t):
    """285.37  'more loans, more buyers and limited land - these three together ...' (his cut ends this at 287.96)"""
    t0, dur = 285.37, 2.6
    lt = t - t0
    img = bg_chart(lt, dur, 1.0, 1.04, dx=18)
    lay = new_layer()
    y = 500
    b1 = tag(lay, 180, y, "धेरै LOAN", t, 285.6, kind="paper", size=62)
    x2 = b1[2] + 110
    b2 = tag(lay, x2, y, "धेरै BUYER", t, 286.3, kind="paper", size=62)
    x3 = b2[2] + 110
    b3 = tag(lay, x3, y, "सीमित जग्गा", t, 286.84, kind="yellow", size=62)
    text(lay, (b1[2] + 55, y - 4), "+", font("serif", 80), PAPER, "mm", alpha=P(t, 286.3, 0.15), shadow=0.6)
    text(lay, (b2[2] + 55, y - 4), "+", font("serif", 80), PAPER, "mm", alpha=P(t, 286.84, 0.15), shadow=0.6)
    pbr = ease_out(P(t, 287.5, 0.35))
    if pbr > 0:                                           # "these three together"
        d = ImageDraw.Draw(lay)
        xm = (b1[0] + b3[2]) / 2
        half = (b3[2] - b1[0]) / 2 * pbr
        d.line([s(xm - half), s(y + 90), s(xm + half), s(y + 90)], fill=PAPER + (230,), width=s(4))
        d.line([s(xm - half), s(y + 70), s(xm - half), s(y + 90)], fill=PAPER + (230,), width=s(4))
        d.line([s(xm + half), s(y + 70), s(xm + half), s(y + 90)], fill=PAPER + (230,), width=s(4))
    return finish(img, lay, lt, dur, z=0.03)


def r8_e(t):
    """289.25  '... were the next jump in prices' - the Nepali Times headline"""
    t0, dur = 289.25, 2.25
    lt = t - t0
    img = bg_desk(lt, dur)
    lay = new_layer()
    sp = clip("nepali_times_headline.jpg", (14, 106, 506, 234), 1160, mark=(277, 122, 482, 160), seed=5)
    clipping(lay, sp, 960, 440, 1160, t, 289.27, angle=2.2, sweep=290.1, sweep_d=0.5)
    lay = push(lay, 1 + 0.03 * clamp(lt / dur), 960, 460)
    tag(lay, 960, 800, "भाउको अर्को उछाल", t, 290.14, kind="red", size=54, anchor="m")
    credit(lay, "NEPALI TIMES, 5 FEB 2022")
    img.alpha_composite(lay)
    return img


def r8_f(t):
    """291.5  'the next turning point: the conflict years'"""
    t0, dur = 291.5, 1.65
    img, lay = tl_bg(t, t0, dur, 3)
    timeline(lay, t, t0 + 0.05, 2)
    keyword(lay, (960, 400), "द्वन्द्वकाल", font("ne", 190), t, 292.0, stroke=2.5)
    return finish(img, lay, t - t0, dur)


# ------------------------------------------------------------------ R9 remittance, 308.35 - 328.65

DOHA, RIYADH, KL = (51.53, 25.29), (46.72, 24.69), (101.69, 3.14)


def r9_a(t):
    """308.35  'every year about 9 to 10 billion dollars of remittance comes into Nepal'"""
    t0, dur = 308.35, 3.97
    p = ease_io((t - t0) / dur)
    img, proj = MAP().frame(77.0 + 1.5 * p, 17.0 + 0.6 * p, 26.5 + 2.5 * p)
    MAP().highlight(img, proj, "NPL", alpha=ease_out(P(t, 308.5, 0.4)))
    lay = new_layer()
    title(lay, "REMITTANCE", t, t0 + 0.15)
    kx, ky = proj(*KTM)
    for (lo, la), name, tt, anc, dx, dy, bulge in ((RIYADH, "SAUDI", 308.55, "l", 22, 44, 0.20),
                                                   (DOHA, "QATAR", 308.75, "l", 26, -36, 0.16),
                                                   (KL, "MALAYSIA", 308.95, "r", -26, 0, 0.18)):
        x, y = proj(lo, la)
        flow(lay, (x, y), (kx, ky), bulge, P(t, tt + 0.25, 1.0), t, YELLOW, 5, phase=tt)
        pin(lay, x, y, t, tt, color=(60, 56, 52))
        tag(lay, x + dx, y + dy, name, t, tt + 0.05, kind="paper", face="caps", size=38, stroke=0, anchor=anc)
    red_box(lay, 760, 640, "$9–10 BN", t, 309.48, w=640, h=210, size=118)
    text(lay, (446, 800), "करिब ९–१० अर्ब डलर  ·  हरेक वर्ष", font("ne", 42), PAPER, "lm", alpha=P(t, 310.4, 0.25),
         stroke=0.5, shadow=0.9)
    tag(lay, kx + 30, ky - 46, "नेपाल", t, 311.5, kind="red", size=44)
    img.alpha_composite(lay)
    credit(img, "SOURCE: KATMANDU JOURNAL  ·  MAP: NATURAL EARTH")
    return img


def r9_b(t):
    """312.32  'about a quarter of our GDP: of every 4 rupees the country produces in a year, about 1 is sent
    by Nepalis sweating abroad'"""
    t0, dur = 312.32, 8.86
    lt = t - t0
    img = bg_chart(lt, dur, 1.0, 1.05, dx=20)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "नेपालको कुल GDP", t, t0 + 0.05, face="ne", size=36)
    cx, cy, r = 520, 560, 250
    a0 = P(t, t0 + 0.1, 0.3)
    ring(lay, cx, cy, r, 64, 1.0, (255, 255, 255), alpha=34 * a0)
    ring(lay, cx, cy, r, 64, 0.25 * ease_io(P(t, 314.1, 0.6)), YELLOW)
    text(lay, (cx, cy), "GDP", font("caps", 110), PAPER, "mm", alpha=0.55 * P(t, 312.9, 0.25) * (1 - P(t, 314.0, 0.15)),
         track=6)
    text(lay, (cx, cy - 16), "1/4", font("serif", 170), YELLOW, "mm", alpha=P(t, 314.18, 0.2), shadow=0.8,
         glow=YELLOW)
    text(lay, (cx, cy + 108), "REMITTANCE", font("caps", 40), PAPER, "mm", alpha=P(t, 314.5, 0.25), track=4)
    # right: four rupees, one of them sent home from abroad
    text(lay, (1010, 330), "देशले वर्षभरि उत्पादन गर्ने", font("nem", 38), PAPER, "lm", alpha=P(t, 315.5, 0.25),
         shadow=0.6)
    text(lay, (1010, 396), "हरेक ४ रुपैयाँमा", font("ne", 54), PAPER, "lm", alpha=P(t, 316.96, 0.2), stroke=0.6,
         shadow=0.6)
    for i in range(4):
        a = P(t, 316.96 + i * 0.1, 0.18)
        if a <= 0:
            continue
        x, y, rr = 1090 + i * 205, 580, 84
        hot = P(t, 318.0, 0.2) if i == 3 else 0
        col = tuple(int(PAPER[k] + (YELLOW[k] - PAPER[k]) * hot) for k in range(3))
        dot(d, x, y, rr * (0.8 + 0.2 * ease_out(a)), (255, 255, 255, int(18 * a)) if not hot else col + (255,),
            outline=col + (int((90 + 165 * hot) * a),), width=5)
        text(lay, (x, y - 4), "रु", font("ne", 64), INK if hot > 0.5 else PAPER, "mm", alpha=a * (1.0 if hot else 0.55),
             stroke=0.6)
    text(lay, (1705, 706), "१ रुपैयाँ", font("ne", 46), YELLOW, "mm", alpha=P(t, 318.0, 0.2), stroke=0.6, shadow=0.7)
    tag(lay, 1010, 820, "विदेशमा पसिना बगाउने नेपालीको", t, 318.7, kind="red", size=46)
    credit(lay, "SOURCE: KATMANDU JOURNAL")
    return finish(img, lay, lt, dur)


def r9_c(t):
    """321.18  'money this big has to go somewhere - and a large share of it goes into houses and land'"""
    t0, dur = 321.18, 7.47
    p = ease_io((t - t0) / dur)
    img, proj = MAP().frame(84.25, 27.0 + 0.15 * p, 96 + 10 * p)
    MAP().highlight(img, proj, "NPL", alpha=0.6)
    kx, ky = proj(*KTM)
    tag(img, 960, 130, "यति ठूलो पैसा कहाँ जान्छ?", t, 321.25, kind="yellow", size=54, anchor="m")
    pin(img, kx, ky, t, 323.84, color=(60, 56, 52), r=13)
    tag(img, kx + 32, ky, "ठूलो हिस्सा", t, 324.5, kind="paper", size=46)
    keyword(img, (610, 850), "घरमा", font("ne", 170), t, 325.2, stroke=2.5)
    text(img, (905, 866), "र", font("ne", 90), PAPER, "mm", alpha=P(t, 325.85, 0.2), stroke=1, shadow=0.9)
    keyword(img, (1290, 850), "जग्गामा", font("ne", 170), t, 325.95, stroke=2.5)
    credit(img, "SOURCE: KATMANDU JOURNAL  ·  MAP: NATURAL EARTH")
    return img


# ------------------------------------------------------------------ R10 rent vs loan interest, 338.55 - 386.4

def r10_a(t):
    """338.55  'a small sum: a house in a prime area of Kathmandu rents for only about 1.7 % of its price a year'"""
    t0, dur = 338.55, 8.19
    lt = t - t0
    img = bg_chart(lt, dur, 1.0, 1.05, dx=-20)
    lay = new_layer()
    title(lay, "RENTAL YIELD", t, t0 + 0.2)
    tag(lay, 160, 250, "एउटा सानो हिसाब", t, 338.7, kind="yellow", size=54)
    tag(lay, 160, 400, "PRIME AREA को घर", t, 339.96, kind="paper", size=54)
    tag(lay, 160, 505, "भाडामा दिँदा", t, 341.76, kind="paper", size=54)
    text(lay, (166, 650), "वर्षमा घरको मूल्यको", font("nem", 44), PAPER, "lm", alpha=P(t, 342.28, 0.25), shadow=0.6)
    tag(lay, 160, 760, "मात्र भाडा", t, 345.72, kind="red", size=54)
    cx, cy, r = 1340, 560, 270
    a0 = P(t, 342.28, 0.3)
    ring(lay, cx, cy, r, 60, 1.0, (255, 255, 255), alpha=36 * a0)
    text(lay, (cx, cy + r + 70), "घरको मूल्य", font("nem", 34), PAPER, "mm", alpha=a0 * 0.75)
    pa = ease_out(P(t, 344.14, 0.35))
    ring(lay, cx, cy, r, 60, 0.017 * pa, YELLOW)
    text(lay, (cx, cy - 10), "1.7%", font("serif", 170), PAPER, "mm", alpha=P(t, 344.14, 0.2), shadow=0.8)
    return finish(img, lay, lt, dur)


def r10_b(t):
    """346.74  'but a bank loan to buy that same house costs 8 to 12 % interest'"""
    t0, dur = 346.74, 5.74
    lt = t - t0
    img = bg_chart(lt, dur, 1.05, 1.0, dx=22)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "भाडा  ·  LOAN को ब्याज", t, t0 + 0.05, face="ne", size=36)
    base, u = 850, 54                                           # 54 px per percentage point
    d.line([s(380), s(base), s(1180), s(base)], fill=PAPER + (200,), width=s(3))
    for v in (4, 8, 12):
        d.line([s(380), s(base - v * u), s(1180), s(base - v * u)], fill=(255, 255, 255, 24), width=s(2))
        text(lay, (356, base - v * u), f"{v}%", font("serifb", 28), PAPER, "rm", alpha=0.6)
    bar(lay, 480, base, 240, 1.7 * u, 1.0, PAPER)
    text(lay, (600, base - 1.7 * u - 44), "1.7%", font("serif", 58), PAPER, "mm", shadow=0.6)
    text(lay, (600, base + 52), "भाडा", font("ne", 42), PAPER, "mm", stroke=0.4)
    text(lay, (930, base + 52), "LOAN को ब्याज", font("ne", 42), PAPER, "mm", alpha=P(t, 348.9, 0.25), stroke=0.4)
    p8 = P(t, 350.0, 0.5)
    bar(lay, 810, base, 240, 8 * u, p8, RED)
    p12 = ease_out(P(t, 350.5, 0.45))
    if p12 > 0:                                                 # the 8-12 range: hatched top
        y0, y1 = base - 8 * u - 4 * u * p12, base - 8 * u
        d.rectangle([s(810), s(y0), s(1050), s(y1)], fill=RED + (90,), outline=RED_T + (255,), width=s(3))
        yy = y1 - 18
        while yy > y0 + 4:
            d.line([s(810), s(yy), s(1050), s(yy)], fill=RED_T + (150,), width=s(2))
            yy -= 22
    tag(lay, 1300, 300, "त्यही घर किन्न BANK LOAN", t, 347.4, kind="paper", size=44)
    red_box(lay, 1560, 520, "8–12%", t, 350.06, w=520, h=220, size=130)
    text(lay, (1560, 690), "ब्याज तिर्नुपर्छ", font("ne", 46), PAPER, "mm", alpha=P(t, 351.3, 0.25), stroke=0.5,
         shadow=0.6)
    return finish(img, lay, lt, dur)


def r10_c(t):
    """352.48  'say you buy a Rs 1 crore house fully on loan: rent about 1.7 lakh a year, interest alone about
    10 lakh - a loss of more than 8 lakh every year'"""
    t0, dur = 352.48, 14.8
    lt = t - t0
    img = bg_chart(lt, dur, 1.0, 1.06, dx=-24, dy=6)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "मानौं", t, 352.55, face="ne", size=36)
    tag(lay, 600, 240, "पूरै LOAN लिएर", t, 353.7, kind="paper", size=58, anchor="m")
    tag(lay, 1230, 240, "Rs 1 करोडको घर", t, 354.75, kind="yellow", size=58, anchor="m")
    x0, full = 560, 760                                         # 76 px per lakh
    text(lay, (200, 400), "वर्षभरिको भाडा", font("ne", 46), PAPER, "lm", alpha=P(t, 356.16, 0.25), stroke=0.5,
         shadow=0.6)
    K_.hbar(lay, x0, 372, full, 56, P(t, 357.7, 0.5) * 0.17 if t >= 357.7 else 0, PAPER, track=t >= 356.16)
    text(lay, (1720, 400), "+ Rs 1.7 लाख", font("ne", 62), PAPER, "rm", alpha=P(t, 357.98, 0.2), stroke=0.8,
         shadow=0.7)
    text(lay, (200, 540), "ब्याज मात्रै", font("ne", 46), PAPER, "lm", alpha=P(t, 360.5, 0.25), stroke=0.5, shadow=0.6)
    K_.hbar(lay, x0, 512, full, 56, P(t, 361.2, 0.6) if t >= 361.2 else 0, RED, track=t >= 360.5)
    text(lay, (1720, 540), "− Rs 10 लाख", font("ne", 62), RED_T, "rm", alpha=P(t, 361.48, 0.2), stroke=0.8,
         shadow=0.7)
    pl = ease_out(P(t, 362.64, 0.45))
    if pl > 0:
        d.line([s(200), s(640), s(200 + 1520 * pl), s(640)], fill=PAPER + (220,), width=s(4))
    text(lay, (200, 790), "हरेक वर्ष", font("ne", 54), PAPER, "lm", alpha=P(t, 364.14, 0.2), stroke=0.6, shadow=0.6)
    red_box(lay, 1060, 790, "− Rs 8 लाख+", t, 364.94, w=700, h=200, size=104, face="ne")
    keyword(lay, (1470, 790), "घाटा", font("ne", 120), t, 366.16, anchor="lm", stroke=2)
    return finish(img, lay, lt, dur)


def r10_d(t):
    """367.3  'then why do people buy?'"""
    t0, dur = 367.3, 2.88
    lt = t - t0
    img = bg_chart(lt, dur, 1.06, 1.0, dx=16)
    lay = new_layer()
    tag(lay, 960, 350, "त्यसो भए मान्छे", t, 367.4, kind="paper", size=56, anchor="m")
    keyword(lay, (960, 580), "किन किन्छन्?", font("ne", 210), t, 368.5, stroke=2.5)
    return finish(img, lay, lt, dur, z=0.04)


def r10_e(t):
    """370.18  'because they believe that in a few years the price itself rises so much the loss is easily
    covered'"""
    t0, dur = 370.18, 6.72
    lt = t - t0
    img = bg_chart(lt, dur, 1.0, 1.05, dx=-20)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    xa_ = 330
    title(lay, "किन किन्छन्?", t, 370.25, face="ne", size=36)
    tag(lay, xa_ + 40, 280, "उनीहरूको विश्वास", t, 370.9, kind="yellow", size=54)
    xa, xb, yb = 330, 1590, 840
    d.line([s(xa), s(yb), s(xb), s(yb)], fill=PAPER + (200,), width=s(3))
    for gy in (360, 520, 680):
        d.line([s(xa), s(gy), s(xb), s(gy)], fill=(255, 255, 255, 22), width=s(2))
    text(lay, (960, yb + 54), "केही वर्षमा", font("ne", 40), PAPER, "mm", alpha=P(t, 372.0, 0.25), stroke=0.4)
    p = P(t, 372.6, 1.7)
    if p > 0:
        e = ease_io(p)
        n = max(2, int(70 * e))
        pts = [(xa + 30 + (xb - xa - 130) * (e * i / (n - 1)), yb - 46 - 480 * (e * i / (n - 1)) ** 1.9)
               for i in range(n)]
        d.line([(s(x), s(y)) for x, y in pts], fill=RED_T + (255,), width=s(11), joint="curve")
        dot(d, pts[-1][0], pts[-1][1], 13, RED_T + (255,))
    tag(lay, xa + 40, 384, "घरको भाउ यति बढ्छ कि", t, 373.0, kind="paper", size=48)
    tag(lay, xb + 20, 300, "घाटा पूरा", t, 375.2, kind="yellow", size=54, anchor="r")
    return finish(img, lay, lt, dur)


_quote = {}


def quote_sprite():
    """The agent's line as a paper note (text from the script; not a newspaper clipping)."""
    if C.K not in _quote:
        k = C.K
        w, h = 1500 * k, 470 * k
        src = Image.new("RGB", (w, h), (255, 255, 255))
        d = ImageDraw.Draw(src)
        d.text((70 * k, 78 * k), "एक REAL ESTATE AGENT:", font=font("ne", 40), fill=(120, 104, 90), anchor="ls")
        d.text((70 * k, 212 * k), "“मान्छे भाडा कमाउन किन्दैनन्,", font=font("ne", 84), fill=(24, 20, 18), anchor="ls",
               stroke_width=k, stroke_fill=(24, 20, 18))
        l2 = "भाउ सधैं बढ्छ भनेर किन्छन्।”"
        d.text((70 * k, 356 * k), l2, font=font("ne", 84), fill=(24, 20, 18), anchor="ls", stroke_width=k,
               stroke_fill=(24, 20, 18))
        x1 = 70 * k + int(font("ne", 84).getlength("भाउ सधैं बढ्छ")) + 8 * k
        path = K_.CACHE / f"quote_agent_k{k}.png"
        src.save(path)
        _quote[k] = clipping_sprite(str(path), (0, 0, w, h), 1300, seed=11, mark=(58 * k, 270 * k, x1, 384 * k))
    return _quote[C.K]


def r10_f(t):
    """376.9  'as one real-estate agent puts it: people don't buy to earn rent, they buy because prices always
    rise'"""
    t0, dur = 376.9, 5.84
    lt = t - t0
    img = bg_desk(lt, dur, 1.0, 1.06, dx=10, dy=-12)
    lay = new_layer()
    clipping(lay, quote_sprite(), 960, 500, 1300, t, 376.95, angle=-1.8, sweep=380.9, sweep_d=0.7)
    lay = push(lay, 1 + 0.03 * clamp(lt / dur), 960, 500)
    img.alpha_composite(lay)
    return img


def r10_g(t):
    """382.74  'in economics this is called speculation'"""
    t0, dur = 382.74, 3.66
    lt = t - t0
    img = bg_chart(lt, dur, 1.07, 1.0, dx=-16)
    lay = new_layer()
    tag(lay, 960, 360, "ECONOMICS मा", t, 382.8, kind="paper", size=50, anchor="m")
    keyword(lay, (960, 570), "SPECULATION", font("caps", 220), t, 383.4)
    return finish(img, lay, lt, dur, z=0.045)


# ------------------------------------------------------------------ speaker on camera

X = 1300


def cam_key(img, t):
    # 251.7-254.95  "... it became the key for taking money out of the bank"
    tag(img, X, 300, "बैंकबाट पैसा निकाल्ने", t, 252.0, kind="paper", size=42, out=254.8)
    tag(img, X, 392, "साँचो", t, 253.7, kind="red", size=56, out=254.8)


def cam_1990(img, t):
    # 263.75-272.15  "the next turning point: the 1990s. Democracy came, freedom; people from the villages
    # moved to Kathmandu; with more demand, prices rose too"
    out = 269.6
    tag(img, X, 250, "TURNING POINT  ·  1990 को दशक", t, 263.9, kind="paper", size=38, out=out)
    tag(img, X, 340, "प्रजातन्त्र  ·  FREEDOM", t, 265.35, kind="yellow", size=42, out=out)
    tag(img, X, 432, "गाउँबाट काठमाडौंतिर", t, 268.1, kind="red", size=42, out=out)
    tag(img, X, 340, "माग बढ्यो, भाउ पनि बढ्यो", t, 269.9, kind="paper", size=42, out=271.95)


def cam_conflict(img, t):
    # 293.15-301  "living in the villages became hard, insecure; people came to Kathmandu"
    out = 298.45
    tag(img, X, 290, "गाउँ: INSECURE", t, 295.3, kind="paper", size=44, out=out)
    tag(img, X, 382, "मान्छे काठमाडौंतिर", t, 296.9, kind="red", size=44, out=out)
    # 298.6-308.35  "and the biggest turning point of all: remittance. Earned abroad, spent in Nepal - on a
    # plot: it feels safe, it feels secure"
    out2 = 304.5
    tag(img, X, 250, "सबैभन्दा ठूलो TURNING POINT", t, 299.3, kind="paper", size=38, out=out2)
    a = 1 - P(t, out2, 0.15)
    if t >= 301.2 and a > 0:
        lay = new_layer()
        keyword(lay, (X - 4, 372), "REMITTANCE", font("caps", 104), t, 301.2, anchor="lm")
        comp(img, fade(lay, a), 0, 0)
    tag(img, X, 290, "कहाँ खर्च गर्ने?", t, 304.7, kind="paper", size=44, out=308.2)
    tag(img, X, 382, "घडेरीमा", t, 305.76, kind="red", size=50, out=308.2)
    tag(img, X, 478, "SAFE  ·  SECURE", t, 306.4, kind="yellow", size=42, out=308.2)


def cam_cause(img, t):
    # 328.65-338.4  "the main reason is not the salary of people living in Kathmandu; it is money earned in
    # the Gulf, abroad"
    out = 338.25
    b = tag(img, X, 290, "काठमाडौंको तलब", t, 333.9, kind="paper", size=44, out=out)
    ps = ease_out(P(t, 334.7, 0.2)) * (1 - P(t, out, 0.15))
    if ps > 0:
        ImageDraw.Draw(img).line([s(b[0] - 10), s(290), s(b[0] - 10 + (b[2] - b[0] + 20) * ps), s(290)],
                                 fill=RED_T + (255,), width=s(7))
    tag(img, X, 386, "खाडी  ·  विदेशको कमाइ", t, 335.1, kind="yellow", size=46, out=out)


def cam_invest(img, t):
    # 386.4-403.75  "they don't buy to rent out or to live in, but as an investment; new flats mostly stay
    # empty; the buyer is abroad. And one more factor here: the banks"
    tag(img, X, 290, "बस्न वा भाडाका लागि होइन", t, 388.2, kind="paper", size=40, out=392.5)
    tag(img, X, 380, "INVESTMENT", t, 390.9, kind="yellow", size=48, out=392.5, face="caps", stroke=0)
    tag(img, X, 290, "नयाँ FLAT: प्रायः खाली", t, 393.0, kind="paper", size=42, out=397.7)
    tag(img, X, 380, "किन्ने मान्छे विदेशमा", t, 396.0, kind="red", size=42, out=397.7)
    tag(img, X, 330, "अर्को कारक: बैंक", t, 399.9, kind="yellow", size=46, out=403.55)


# ------------------------------------------------------------------ registry

COVERS = [
    (239.75, 251.70, switch([(239.75, r7_a), (244.42, r7_b), (247.46, r7_c)]), "r7_collateral"),
    (254.95, 263.75, switch([(254.95, r7b_a), (257.0, r7b_b), (260.54, r7b_c)]), "r7b_hold_land"),
    (272.15, 293.15, switch([(272.15, r8_a), (274.56, r8_b), (281.89, r8_c), (285.37, r8_d), (288.0, r8_e),
                             (291.5, r8_f)]), "r8_liberalisation"),
    (308.35, 328.65, switch([(308.35, r9_a), (312.32, r9_b), (321.18, r9_c)]), "r9_remittance"),
    (338.55, 386.40, switch([(338.55, r10_a), (346.74, r10_b), (352.48, r10_c), (367.3, r10_d), (370.18, r10_e),
                             (376.9, r10_f), (382.74, r10_g)]), "r10_rental_yield"),
]
CAMS = [(251.7, 254.95, cam_key), (263.75, 272.15, cam_1990), (293.15, 308.35, cam_conflict),
        (328.65, 338.55, cam_cause), (386.4, 403.75, cam_invest)]
SFX = [
    # r7
    (239.92, "hit"), (241.68, "swish"), (242.3, "swish"), (243.12, "swish"), (243.52, "tick"),
    (244.5, "swish"), (245.3, "slide"), (246.3, "slide"), (246.75, "tick"), (248.6, "swish"), (249.45, "thump"), (250.4, "swish"),
    (251.25, "pen"), (252.0, "swish"), (253.7, "tick"),
    # r7b
    (255.02, "swish"), (256.08, "thump"), (257.8, "swish"), (259.0, "tickrun:1.2"), (259.3, "swish"),
    (260.9, "slide"), (261.16, "hit"),
    # camera 1990
    (263.9, "swish"), (265.35, "tick"), (268.1, "swish"), (269.9, "swish"),
    # r8
    (272.4, "hit"), (273.5, "swish"), (274.6, "swish"), (275.9, "slide"), (276.94, "swish"), (278.3, "swish"),
    (278.5, "pen"), (279.4, "thump"), (281.95, "whoosh"), (282.75, "swish"), (283.6, "thump"),
    (285.6, "swish"), (286.3, "swish"), (286.84, "swish"), (287.5, "tick"),
    (289.27, "paper"), (290.1, "pen"), (290.14, "swish"), (292.0, "hit"),
    # camera conflict / remittance
    (295.3, "swish"), (296.9, "swish"), (299.3, "swish"), (301.2, "hit"), (304.7, "swish"), (305.76, "thump"),
    (306.4, "tick"),
    # r9
    (307.25, "riser"), (308.35, "flash"), (308.55, "tick"), (308.75, "tick"), (308.95, "tick"), (309.48, "hit"),
    (311.5, "swish"), (312.4, "swish"), (314.1, "slide"), (314.18, "thump"), (316.96, "tickrun:0.4"),
    (318.0, "tick"), (318.7, "swish"), (321.25, "whoosh"), (324.5, "swish"), (325.2, "hit"), (325.95, "thump"),
    # camera cause
    (333.9, "swish"), (334.7, "pen"), (335.1, "swish"),
    # r10
    (338.7, "swish"), (339.96, "swish"), (341.76, "swish"), (344.14, "hit"), (345.72, "swish"), (347.4, "swish"), (350.0, "slide"),
    (350.06, "hit"), (354.75, "swish"), (357.7, "slide"), (357.98, "tick"), (361.2, "slide"), (361.48, "thump"),
    (362.64, "pen"), (364.94, "hit"), (366.16, "thump"), (353.7, "swish"), (367.4, "swish"), (368.5, "hit"), (370.9, "swish"), (372.6, "slide"),
    (373.0, "swish"), (375.2, "tick"), (376.95, "paper"), (380.9, "pen"), (382.8, "swish"), (383.4, "hit"),
    # camera invest
    (388.2, "swish"), (390.9, "tick"), (393.0, "swish"), (396.0, "swish"), (399.9, "swish"),
]
LEAKS = [308.35]
SHEET = [240.4, 242.0, 243.9, 245.7, 247.2, 248.9, 250.0, 251.5, 253.9, 255.5, 256.7, 258.4, 260.3, 261.0, 263.2,
         266.5, 268.9, 271.0, 272.9, 274.3, 275.6, 277.4, 279.2, 281.5, 282.6, 284.9, 286.5, 287.8, 289.6, 291.2,
         292.6, 296.0, 297.8, 300.2, 302.6, 307.2, 308.4, 308.9, 309.9, 311.9, 313.6, 314.8, 317.4, 320.6, 322.6,
         324.9, 327.6, 334.4, 337.0, 339.4, 341.2, 343.4, 345.9, 347.9, 349.6, 351.9, 354.2, 356.9, 359.4, 362.2,
         364.4, 366.9, 367.9, 369.6, 371.6, 373.6, 376.4, 377.6, 380.4, 382.4, 383.0, 385.4, 389.4, 391.8, 395.0,
         397.2, 401.6]
