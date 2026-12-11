"""Section 2, base 88.95 - 239.75: how big the gap is (r2), 28 % a year and the examples (r3), the 2026 picture
and "sticky price" (r5), ropani -> aana (r6), with the camera stretches between them.

Facts, numbers and word times are those of plan.py's r2, r3, r4, r5_*, r6_* (word times: work/p1_chopped_segs.json).
The speaker's shots are not zoomed, cropped or blurred: overlays sit on the wall to his right (x 1290-1880, y 140-520).
"""
import math
from PIL import Image, ImageDraw
from .common import *          # noqa: F401,F403
from .common import C

SRC_KJ26 = "SOURCE: KATMANDU JOURNAL, APR 2026"
SRC_LAND = "SOURCE: DISCOURSE ON LAND IN KATHMANDU"
WHITE = (255, 250, 240)


def _arrow(d, x0, y0, x1, y1, col, p=1.0, w=5, head=20):
    """Straight arrow that grows from (x0, y0) to (x1, y1)."""
    if p <= 0:
        return
    p = ease_out(clamp(p))
    ex, ey = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
    d.line([s(x0), s(y0), s(ex), s(ey)], fill=col + (255,), width=s(w))
    a = math.atan2(y1 - y0, x1 - x0)
    pts = [(ex + head * 0.5 * math.cos(a), ey + head * 0.5 * math.sin(a))] + \
          [(ex + head * math.cos(a + k), ey + head * math.sin(a + k)) for k in (2.55, -2.55)]
    d.polygon([(s(x), s(y)) for x, y in pts], fill=col + (255,))


def _square(d, x, yb, side, a, col=PAPER, fill=18, width=4):
    """Outlined plot of land standing on the baseline yb."""
    if a <= 0:
        return
    d.rectangle([s(x), s(yb - side), s(x + side), s(yb)], fill=(255, 255, 255, int(fill * a)),
                outline=col + (int(255 * a),), width=s(width))


# ================================================================== r2  88.95 - 123.3  the numbers, one by one

def r2_a(t):
    """88.95-97.5  map: Nepal's per capita income, about $1,447 a year"""
    lt, dur = t - 88.95, 8.55
    p = ease_io(clamp(lt / dur))
    img, proj = MAP().frame(77.6 + 0.9 * p, 27.3, 62 + 7 * p)
    MAP().highlight(img, proj, "NPL", alpha=ease_out(P(t, 89.0, 0.45)))
    map_labels(img, proj)
    x, y = proj(84.1, 30.6)
    text(img, (x, y - 30), "NEPAL", font("caps", 46), PAPER, "ms", alpha=P(t, 89.2, 0.3), track=7)
    title(img, "PER CAPITA INCOME", t, 89.0)
    tag(img, 150, 380, "देशको कुल कमाइ ÷ जनसंख्या", t, 89.75, kind="paper", size=42)
    text(img, (156, 470), "वर्षमा करिब", font("nem", 40), PAPER, "la", alpha=P(t, 92.3, 0.25), shadow=0.9)
    keyword(img, (146, 620), "$1,447", font("serif", 190), t, 93.68, anchor="lm")
    tag(img, 156, 770, "मात्र", t, 95.64, kind="red", size=50)
    credit(img, "MAP: NATURAL EARTH")
    return img


def r2_b(t):
    """97.5-104.6  a government salary: $270 a month, twelve months, about $3,200 a year"""
    lt, dur = t - 97.5, 7.1
    img = bg_chart(lt, dur, 1.0, 1.05, dx=20)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "सरकारी कर्मचारीको तलब", t, 97.5, face="ne", size=36)
    text(lay, (184, 300), "महिनामा करिब", font("nem", 40), PAPER, "la", alpha=P(t, 98.8, 0.25), shadow=0.6)
    text(lay, (176, 455), "$270", font("serif", 180), PAPER, "lm", alpha=P(t, 99.9, 0.2), shadow=0.6)
    x0, y0, sz, gap = 180, 640, 84, 14
    n = 12 * clamp((t - 102.0) / 0.95)
    for i in range(12):
        a = P(t, 97.5 + i * 0.03, 0.15)
        if a <= 0:
            continue
        cx = x0 + i * (sz + gap)
        d.rectangle([s(cx), s(y0), s(cx + sz), s(y0 + sz)], fill=(255, 255, 255, int(14 * a)),
                    outline=(255, 255, 255, int(70 * a)), width=s(2))
        f = clamp(n - i)
        if f > 0:
            d.rectangle([s(cx), s(y0), s(cx + sz * f), s(y0 + sz)], fill=PAPER + (255,))
    text(lay, (184, 760), "× १२ महिना", font("nem", 36), PAPER, "la", alpha=P(t, 102.0, 0.25) * 0.9, shadow=0.6)
    text(lay, (1248, 300), "वर्षमा करिब", font("nem", 40), PAPER, "la", alpha=P(t, 102.72, 0.25), shadow=0.6)
    keyword(lay, (1240, 455), "$3,200", font("serif", 132), t, 103.02, anchor="lm")
    return finish(img, lay, lt, dur)


def r2_c(t):
    """104.6-111.2  the average family home, $274,000, against one year of that salary (bars to scale)"""
    lt, dur = t - 104.6, 6.6
    img = bg_chart(lt, dur, 1.05, 1.0, dx=-22)
    lay = new_layer()
    title(lay, "काठमाडौं  ·  औसत FAMILY HOME", t, 104.6, face="ne", size=36)
    x0, wmax = 400, 1340
    for y, lab, t0 in ((610, "घर", 106.5), (790, "तलब / वर्ष", 104.6)):
        text(lay, (180, y + 35), lab, font("ne", 40), PAPER, "lm", alpha=P(t, t0, 0.25), shadow=0.6)
        if P(t, t0, 0.25) > 0:
            hbar(lay, x0, y, wmax, 70, 0)
    hbar(lay, x0, 610, wmax, 70, P(t, 108.95, 0.7), RED, track=False)
    hbar(lay, x0, 790, wmax * 3200 / 274000, 70, P(t, 104.75, 0.3), PAPER, track=False)
    text(lay, (x0 + 40, 825), "$3,200", font("serifb", 44), PAPER, "lm", alpha=P(t, 104.85, 0.25), shadow=0.6)
    red_box(lay, 760, 380, "$274,000", t, 108.88, w=760, h=220, size=124)
    return finish(img, lay, lt, dur)


def r2_d(t):
    """111.2-118.0  the Kathmandu Post headline on the desk; a small 2BHK in Hattiban = 20 years of full salary"""
    lt, dur = t - 111.2, 6.8
    img = bg_desk(lt, dur)
    lay = new_layer()
    sp = clip("kpost_distant_dream.jpg", (28, 204, 532, 388), 1120, mark=(40, 276, 240, 310), seed=9)
    clipping(lay, sp, 960, 400, 1120, t, 111.25, angle=1.8, sweep=112.3, sweep_d=0.6)
    lay = push(lay, 1 + 0.03 * clamp(lt / dur), 960, 420)
    tag(lay, 960, 745, "हात्तीवन  ·  सानो 2BHK FLAT", t, 113.1, kind="paper", size=44, anchor="m")
    tag(lay, 960, 850, "= २० वर्षको पूरा तलब", t, 115.6, kind="red", size=56, anchor="m")
    credit(lay, "THE KATHMANDU POST")
    img.alpha_composite(lay)
    return img


def r2_e(t):
    """118.0-123.3  years of full salary on one line: 20 for the flat, 37 for a small plot"""
    lt, dur = t - 118.0, 5.3
    img = bg_chart(lt, dur, 1.0, 1.05, dx=18, dy=-8)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "कति वर्षको पूरा तलब?", t, 118.05, face="ne", size=36)
    x0, ppy, y = 200, 38, 720
    X = lambda v: x0 + v * ppy
    pl = ease_out(P(t, 118.05, 0.4))
    d.line([s(x0), s(y), s(x0 + (X(40) - x0) * pl), s(y)], fill=PAPER + (230,), width=s(3))
    for v in range(0, 41, 5):
        if X(v) > x0 + (X(40) - x0) * pl:
            break
        d.line([s(X(v)), s(y), s(X(v)), s(y + 22)], fill=PAPER + (230,), width=s(3))
        text(lay, (X(v), y + 56), str(v), font("serifb", 30), PAPER, "mm", alpha=pl)
    text(lay, (X(40) + 44, y + 56), "वर्ष", font("nem", 30), PAPER, "lm", alpha=pl * 0.9)
    pf = ease_out(P(t, 118.15, 0.45))
    d.rectangle([s(x0), s(y - 62), s(x0 + (X(20) - x0) * pf), s(y - 40)], fill=PAPER + (255,))
    tag(lay, X(20), y - 112, "2BHK FLAT  ·  २०", t, 118.3, kind="paper", size=34, anchor="m")
    pr = ease_out(P(t, 120.14, 0.55))
    if pr > 0:
        d.rectangle([s(x0), s(y - 32), s(x0 + (X(37) - x0) * pr), s(y - 8)], fill=RED + (255,))
    pk = P(t, 120.14, 0.3)
    if pk > 0:
        xk = X(37)
        d.line([s(xk), s(y - 4), s(xk), s(y - 4 - 190 * ease_out(pk))], fill=YELLOW + (255,), width=s(5))
        d.ellipse([s(xk - 11), s(y - 11), s(xk + 11), s(y + 11)], fill=YELLOW + (255,))
    keyword(lay, (1600, 330), "३७ वर्ष", font("ne", 130), t, 120.14, stroke=2)
    tag(lay, 1600, 470, "सानो घडेरी", t, 118.9, kind="red", size=46, anchor="m")
    tag(lay, 200, 900, "पूरा तलब = एक पैसा खर्च नगरी", t, 122.3, kind="paper", size=42)
    return finish(img, lay, lt, dur, z=0.02)


# ================================================================== r3  141.55 - 171.3  28 % a year, examples

def r3_chart(t):
    """141.55-152.8  two lines: house prices +28 % a year, salaries a quarter of that pace; the gap widens"""
    lt, dur = t - 141.55, 11.25
    img = bg_chart(lt, dur, 1.0, 1.06, dx=24)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "घरको भाउ  vs  तलब", t, 141.55, face="ne", size=36)
    x0, x1, yb, yt = 190, 1090, 880, 260
    pa = ease_out(P(t, 141.55, 0.5))
    d.line([s(x0), s(yb), s(x0), s(yb - (yb - yt) * pa)], fill=PAPER + (200,), width=s(3))
    d.line([s(x0), s(yb), s(x0 + (x1 - x0) * pa), s(yb)], fill=PAPER + (200,), width=s(3))
    for gy in (725, 570, 415):
        d.line([s(x0), s(gy), s(x0 + (x1 - x0) * pa), s(gy)], fill=(255, 255, 255, 20), width=s(2))
    red = lambda u: yb - 40 - 540 * u ** 2.2
    pap = lambda u: yb - 40 - 125 * u
    n = 48
    pg = P(t, 150.2, 1.2)
    if pg > 0:
        m = max(2, int(n * ease_out(pg)))
        top = [(x0 + (x1 - x0) * i / (n - 1), red(i / (n - 1))) for i in range(m)]
        bot = [(x0 + (x1 - x0) * i / (n - 1), pap(i / (n - 1))) for i in range(m)]
        d.polygon([(s(x), s(y)) for x, y in top + bot[::-1]], fill=YELLOW + (60,))

    def curve(f, p, col):
        if p <= 0:
            return None
        k = max(2, int(n * p))
        pts = [(x0 + (x1 - x0) * (p * i / (k - 1)), f(p * i / (k - 1))) for i in range(k)]
        d.line([(s(x), s(y)) for x, y in pts], fill=col + (255,), width=s(9), joint="curve")
        ex, ey = pts[-1]
        d.ellipse([s(ex - 9), s(ey - 9), s(ex + 9), s(ey + 9)], fill=col + (255,))
        return pts[-1]
    e1 = curve(red, P(t, 144.0, 1.4), RED_T)
    e2 = curve(pap, P(t, 146.44, 1.2), PAPER)
    if e1:
        text(lay, (e1[0] - 30, e1[1] - 8), "घरको भाउ", font("ne", 38), RED_T, "rs", alpha=P(t, 144.2, 0.25), stroke=0.5,
             shadow=0.7)
    if e2:
        text(lay, (e2[0] - 10, e2[1] + 62), "तलब", font("ne", 38), PAPER, "rs", alpha=P(t, 146.6, 0.25), stroke=0.5,
             shadow=0.7)
    keyword(lay, (800, 640), "GAP", font("caps", 120), t, 150.2)
    red_box(lay, 1490, 390, "+28%", t, 144.86, w=600, h=240, size=150)
    text(lay, (1490, 565), "घरको भाउ  ·  हरेक वर्ष", font("nem", 40), PAPER, "mm", alpha=P(t, 145.3, 0.25), shadow=0.6)
    tag(lay, 1490, 690, "तलब: एक चौथाइ गति", t, 147.38, kind="paper", size=44, anchor="m")
    tag(lay, 1490, 800, "हरेक वर्ष झन् फराकिलो", t, 151.5, kind="yellow", size=44, anchor="m")
    credit(lay, "REPORTED FIGURE")
    return finish(img, lay, lt, dur, z=0.02)


def r3_steps(t):
    """152.8-157.0  your salary moves one step, the plot's price moves four"""
    lt, dur = t - 152.8, 4.2
    img = bg_chart(lt, dur, 1.05, 1.0, dx=-20)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "एक कदम  vs  चार कदम", t, 152.8, face="ne", size=36)
    x0, sz, gap = 640, 190, 34
    for y, lab, col, t0, steps, ts in ((400, "तलब", PAPER, 152.85, 1, 153.72), (700, "घडेरीको भाउ", RED_T, 155.1, 4, 156.02)):
        a = P(t, t0, 0.25)
        text(lay, (200, y), lab, font("ne", 56), col, "lm", alpha=a, stroke=0.6, shadow=0.7)
        if a > 0:
            d.line([s(x0 - 20), s(y + sz / 2 + 18), s(1760), s(y + sz / 2 + 18)], fill=(255, 255, 255, int(60 * a)),
                   width=s(3))
        for i in range(4):
            cx = x0 + i * (sz + gap)
            if a > 0:
                d.rectangle([s(cx), s(y - sz / 2), s(cx + sz), s(y + sz / 2)], outline=(255, 255, 255, int(46 * a)),
                            width=s(2))
            p = P(t, ts + i * 0.14, 0.16)
            if i < steps and p > 0:
                k = (1 - ease_out(p)) * 26
                fill = PAPER if steps == 1 else RED
                d.rectangle([s(cx - k), s(y - sz / 2 - k), s(cx + sz + k), s(y + sz / 2 + k)], fill=fill + (int(255 * p),))
                text(lay, (cx + sz / 2, y - 6), "१२३४"[i], font("ne", 96), INK if steps == 1 else WHITE, "mm", alpha=p)
    return finish(img, lay, lt, dur)


def r4_bhaktapur(t):
    """157.0-166.3  a plot in Bhaktapur: about +7,000 % in two decades, Rs 1 lakh -> Rs 71 lakh (reported)"""
    lt, dur = t - 157.0, 9.3
    img = bg_chart(lt, dur, 1.0, 1.06, dx=-18, dy=10)
    lay = new_layer()
    title(lay, "भक्तपुर  ·  एउटा PLOT", t, 158.56, face="ne", size=36)
    tag(lay, 200, 260, "केही उदाहरण", t, 157.0, kind="paper", size=40)
    tag(lay, 200, 350, "दुई दशकमा", t, 159.88, kind="paper", size=40)
    red_box(lay, 560, 550, "+7,000%", t, 161.16, w=720, h=240, size=136)
    base = 850
    bar(lay, 1180, base, 170, 8, P(t, 163.72, 0.3), PAPER)
    bar(lay, 1500, base, 170, 568, P(t, 165.2, 0.7), RED)
    text(lay, (1265, base - 50), "Rs 1 लाख", font("ne", 44), PAPER, "mm", alpha=P(t, 163.72, 0.25), stroke=0.5, shadow=0.7)
    text(lay, (1585, base - 568 - 50), "Rs 71 लाख", font("ne", 44), RED_T, "mm", alpha=P(t, 165.5, 0.25), stroke=0.5,
         shadow=0.7)
    if P(t, 163.72, 0.3) > 0:
        ImageDraw.Draw(lay).line([s(1120), s(base), s(1730), s(base)], fill=PAPER + (200,), width=s(3))
        _arrow(ImageDraw.Draw(lay), 1375, base - 30, 1475, base - 30, PAPER, P(t, 164.8, 0.3))
    text(lay, (200, 760), "भनिन्छ", font("nem", 36), DIM, "la", alpha=P(t, 162.72, 0.3))
    credit(lay, "REPORTED FIGURES")
    return finish(img, lay, lt, dur, z=0.02)


def r4_tinkune(t):
    """166.3-171.3  Tinkune: about four times in six years (reported); "but there is a twist\""""
    lt, dur = t - 166.3, 5.0
    img = bg_chart(lt, dur, 1.04, 1.0, dx=22)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    tag(lay, 200, 300, "तीनकुने", t, 166.74, kind="red", size=60)
    tag(lay, 200, 410, "६ वर्षमा", t, 167.56, kind="paper", size=44)
    keyword(lay, (194, 600), "4×", font("serif", 210), t, 168.7, anchor="lm")
    text(lay, (204, 730), "करिब ४ गुणा", font("ne", 48), PAPER, "la", alpha=P(t, 168.9, 0.25), stroke=0.5, shadow=0.7)
    sz = 200
    _square(d, 840, 640, sz, P(t, 166.3, 0.25), fill=26)
    _arrow(d, 1075, 540, 1175, 540, PAPER, P(t, 168.5, 0.25))
    for i in range(4):
        p = P(t, 168.7 + i * 0.1, 0.18)
        if p > 0:
            cx, cy = 1230 + (i % 2) * (sz + 18), 322 + (i // 2) * (sz + 18)
            k = (1 - ease_out(p)) * 20
            d.rectangle([s(cx - k), s(cy - k), s(cx + sz + k), s(cy + sz + k)], fill=RED + (int(255 * p),))
    tag(lay, 960, 900, "तर यहाँ एउटा TWIST छ", t, 170.3, kind="yellow", size=46, anchor="m")
    text(lay, (204, 820), "भनिन्छ", font("nem", 36), DIM, "la", alpha=P(t, 169.2, 0.3))
    credit(lay, "REPORTED FIGURES")
    return finish(img, lay, lt, dur)


# ================================================================== r5  178.75 - 199.1  the 2026 picture

def r5_map(t):
    """178.75-188.2  map: Kathmandu and Lalitpur, price per square metre the highest, transactions far down"""
    lt, dur = t - 178.75, 9.45
    p = ease_io(clamp(lt / dur))
    img, proj = MAP().frame(87.6 - 0.5 * p, 27.9, 82 + 8 * p)
    MAP().highlight(img, proj, "NPL", alpha=0.92)
    title(img, "2026 को तस्बिर", t, 179.0, face="ne", size=36)
    kx, ky = proj(*KTM)
    pin(img, kx, ky, t, 180.6)
    if t >= 180.7:
        ImageDraw.Draw(img).line([s(kx), s(ky), s(kx - 40), s(ky + 150)], fill=PAPER + (230,), width=s(3))
    tag(img, kx - 40, ky + 160, "काठमाडौं + ललितपुर", t, 180.7, kind="red", size=44, anchor="m")
    ac = P(t, 181.5, 0.25)
    if ac > 0:
        soft_card(img, (1350, 230, 1850, 900), alpha=0.9, a=ac)
        lay = new_layer()
        base = 790
        bar(lay, 1420, base, 150, 430, P(t, 182.4, 0.6), RED)
        text(lay, (1495, base + 46), "भाउ / m²", font("ne", 36), PAPER, "mm", alpha=P(t, 181.76, 0.25))
        text(lay, (1495, base - 430 - 40), "देशकै उच्च", font("ne", 36), RED_T, "mm", alpha=P(t, 184.3, 0.25), stroke=0.4)
        h2 = 400 - 310 * ease_io(P(t, 187.26, 0.8))
        bar(lay, 1640, base, 150, h2, P(t, 185.9, 0.5), PAPER)
        text(lay, (1715, base + 46), "किनबेच", font("ne", 36), PAPER, "mm", alpha=P(t, 185.9, 0.25))
        text(lay, (1715, base - h2 - 40), "धेरै घट्यो", font("ne", 36), PAPER, "mm", alpha=P(t, 187.6, 0.25), stroke=0.4)
        if t >= 187.26:
            _arrow(ImageDraw.Draw(lay), 1715, base - 395, 1715, base - h2 - 84, RED_T, 1.0, w=6, head=24)
        comp(img, fade(lay, ac), 0, 0)
        tag(img, 1328, 230, "TRANSACTION", t, 186.78, kind="paper", face="caps", size=36, stroke=0)
    credit(img, SRC_KJ26 + "  ·  MAP: NATURAL EARTH")
    return img


def r5_sticky(t):
    """188.2-196.0  "sticky price": sellers wait instead of cutting, so the market jams rather than crashes"""
    lt, dur = t - 188.2, 7.8
    img = bg_chart(lt, dur, 1.0, 1.05, dx=-20)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    text(lay, (960, 170), "यसलाई भनिन्छ", font("nem", 40), PAPER, "mm", alpha=P(t, 188.2, 0.2) * 0.9, shadow=0.6)
    keyword(lay, (960, 300), "STICKY PRICE", font("caps", 170), t, 189.26)
    y, xa, xb = 640, 330, 1560
    text(lay, (200, y), "भाउ", font("ne", 50), PAPER, "lm", alpha=P(t, 190.3, 0.25), stroke=0.6, shadow=0.7)
    pl = clamp((t - 190.4) / 2.2)
    if pl > 0:
        ex = xa + (xb - xa) * pl
        d.line([s(xa), s(y), s(ex), s(y)], fill=PAPER + (255,), width=s(10))
        d.ellipse([s(ex - 12), s(y - 12), s(ex + 12), s(y + 12)], fill=PAPER + (255,))
    tag(lay, 330, 540, "बेच्ने: भाउ घटाउँदैन, पर्खन्छ", t, 191.3, kind="paper", size=42)
    pd = clamp((t - 193.2) / 0.7)
    if pd > 0:
        gx0, gy0, gx1, gy1 = 760, y + 26, 1380, 900
        for i in range(14):
            u0, u1 = i / 14, (i + 0.55) / 14
            if u0 > pd:
                break
            d.line([s(gx0 + (gx1 - gx0) * u0), s(gy0 + (gy1 - gy0) * u0), s(gx0 + (gx1 - gx0) * u1),
                    s(gy0 + (gy1 - gy0) * u1)], fill=DIM + (220,), width=s(6))
    text(lay, (1420, 900), "CRASH", font("caps", 70), DIM, "lm", alpha=P(t, 194.08, 0.2), track=3)
    ps = ease_out(P(t, 194.4, 0.25))
    if ps > 0:
        d.line([s(1405), s(902), s(1405 + 250 * ps), s(902)], fill=RED_T + (255,), width=s(8))
    tag(lay, 1600, y, "जाम", t, 195.24, kind="red", size=70)
    credit(lay, SRC_KJ26)
    return finish(img, lay, lt, dur, z=0.02)


def r5_back(t):
    """196.0-199.1  "but this story of rising prices is not today's": the timeline runs back from 2026"""
    lt, dur = t - 196.0, 3.1
    img = bg_chart(lt, dur, 1.06, 1.0, dx=30)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    y, xr, xl = 700, 1700, 220
    X = lambda yr: xl + (yr - 1980) / 46 * (xr - xl)
    pl = ease_io(clamp((t - 196.2) / 2.3))
    xe = xr - (xr - xl) * pl
    d.line([s(xe), s(y), s(xr), s(y)], fill=PAPER + (230,), width=s(4))
    for yr in (2026, 2020, 2010, 2000, 1990, 1980):
        if X(yr) < xe - 1:
            continue
        d.line([s(X(yr)), s(y - 16), s(X(yr)), s(y + 16)], fill=PAPER + (230,), width=s(4))
        text(lay, (X(yr), y + 62), str(yr), font("serifb", 38), PAPER, "mm")
    d.ellipse([s(xr - 13), s(y - 13), s(xr + 13), s(y + 13)], fill=YELLOW + (255,))
    tag(lay, xr, y - 70, "आज", t, 196.05, kind="yellow", size=40, anchor="m")
    text(lay, (960, 300), "भाउ बढ्ने कथा", font("ne", 96), PAPER, "mm", alpha=P(t, 196.6, 0.2), stroke=1.2, shadow=0.8)
    tag(lay, 960, 440, "आजको होइन", t, 198.16, kind="red", size=66, anchor="m")
    return finish(img, lay, lt, dur, z=0.03)


# ================================================================== r6  206.35 - 232.7  ropani -> aana

def r6_units(t):
    """206.35-211.1  the units of land, drawn to scale: ropani, aana, paisa, dam"""
    lt, dur = t - 206.35, 4.75
    img = bg_chart(lt, dur, 1.0, 1.05, dx=20)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "जग्गा नाप्ने एकाइ", t, 206.45, face="ne", size=36)
    yb = 780
    _square(d, 190, yb, 440, 1.0, fill=22)
    text(lay, (410, yb - 220), "रोपनी", font("ne", 76), PAPER, "mm", stroke=0.8, shadow=0.6)
    for x, side, lab, t0 in ((760, 110, "आना", 207.04), (1000, 55, "पैसा", 207.8), (1195, 27.5, "दाम", 208.68)):
        p = P(t, t0, 0.2)
        _arrow(d, x - 92, yb - 30, x - 28, yb - 30, PAPER, P(t, t0 - 0.2, 0.25), w=4, head=16)
        _square(d, x, yb, side, p, col=YELLOW if lab == "आना" else PAPER, fill=40)
        text(lay, (x + side / 2, yb + 56), lab, font("ne", 44), YELLOW if lab == "आना" else PAPER, "mm", alpha=p,
             stroke=0.5, shadow=0.6)
    tag(lay, 1340, 380, "नाप्ने एकाइ नै", t, 209.5, kind="paper", size=46)
    tag(lay, 1340, 490, "यो कथाको प्रमाण", t, 210.3, kind="yellow", size=52)
    credit(lay, SRC_LAND)
    return finish(img, lay, lt, dur)


def _person(d, x, y, a, col=PAPER):
    c = col + (int(255 * a),)
    d.ellipse([s(x - 17), s(y - 62), s(x + 17), s(y - 28)], fill=c)
    d.rounded_rectangle([s(x - 26), s(y - 20), s(x + 26), s(y + 50)], s(16), fill=c)


def r6_shift(t):
    """211.1-220.8  until the 1990s land was traded by the ropani; fewer could afford one, so trade moved to aana"""
    lt, dur = t - 211.1, 9.7
    img = bg_chart(lt, dur, 1.05, 1.0, dx=-24)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "1990 को दशकसम्म", t, 211.2, face="ne", size=36)
    x0, yb, side = 190, 800, 500
    _square(d, x0, yb, side, 1.0, fill=22)
    c = side / 4
    pa = P(t, 219.94, 0.25)
    for i in range(1, 4):
        d.line([s(x0 + i * c), s(yb - side), s(x0 + i * c), s(yb)], fill=(255, 255, 255, 40 + int(60 * pa)), width=s(2))
        d.line([s(x0), s(yb - i * c), s(x0 + side), s(yb - i * c)], fill=(255, 255, 255, 40 + int(60 * pa)), width=s(2))
    if pa > 0:
        d.rectangle([s(x0 + 3), s(yb - c + 3), s(x0 + c - 3), s(yb - 3)], fill=RED + (int(255 * pa),))
        text(lay, (x0 + c / 2, yb - c / 2), "आना", font("ne", 40), WHITE, "mm", alpha=pa, stroke=0.5)
    text(lay, (x0 + side / 2, yb - side / 2 - 50), "रोपनी", font("ne", 76), PAPER, "mm", alpha=1 - 0.65 * pa, stroke=0.8,
         shadow=0.6)
    tag(lay, 800, 290, "किनबेच: रोपनीमा", t, 213.6, kind="paper", size=46)
    tag(lay, 800, 400, "भाउ बढ्यो", t, 214.94, kind="red", size=42)
    tag(lay, 1070, 400, "DEMAND बढ्यो", t, 215.66, kind="red", size=42)
    for i in range(10):
        a = P(t, 216.64 + i * 0.03, 0.2)
        if a <= 0:
            continue
        gone = P(t, 217.5 + (9 - i) * 0.07, 0.3) if i >= 2 else 0
        _person(d, 830 + i * 96, 580, a * (1 - 0.82 * gone), PAPER)
    text(lay, (804, 690), "रोपनीमा किन्न सक्ने मान्छे", font("nem", 38), PAPER, "la", alpha=P(t, 216.8, 0.25), shadow=0.6)
    text(lay, (1330, 690), "घटे", font("ne", 42), RED_T, "la", alpha=P(t, 218.3, 0.2), stroke=0.5, shadow=0.6)
    tag(lay, 800, 830, "कारोबार: आनामा", t, 219.6, kind="yellow", size=54)
    credit(lay, SRC_LAND)
    return finish(img, lay, lt, dur, z=0.02)


def r6_aana(t):
    """220.8-226.7  one aana is about 342 sq ft: one sixteenth of a ropani"""
    lt, dur = t - 220.8, 5.9
    img = bg_chart(lt, dur, 1.0, 1.05, dx=22, dy=8)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "एकाइ कति सानो?", t, 220.8, face="ne", size=36)
    text(lay, (196, 320), "1 आना", font("ne", 96), PAPER, "lm", alpha=P(t, 220.8, 0.2), stroke=1.0, shadow=0.7)
    text(lay, (560, 330), "= करिब", font("nem", 44), PAPER, "lm", alpha=P(t, 221.96, 0.2), shadow=0.7)
    red_box(lay, 560, 540, "342 sq ft", t, 222.24, w=740, h=230, size=124)
    gx, gy, c = 1200, 290, 130
    pg = ease_out(P(t, 224.3, 0.5))
    if pg > 0:
        text(lay, (gx + 2 * c, gy - 50), "1 रोपनी", font("ne", 44), PAPER, "mm", alpha=P(t, 224.92, 0.25), stroke=0.5,
             shadow=0.6)
        ph = P(t, 225.42, 0.25)
        if ph > 0:
            d.rectangle([s(gx + 4), s(gy + 3 * c + 4), s(gx + c - 4), s(gy + 4 * c - 4)], fill=YELLOW + (int(255 * ph),))
            text(lay, (gx + c / 2, gy + 3.5 * c), "1 आना", font("ne", 32), INK, "mm", alpha=ph, stroke=0.4)
        for i in range(5):
            d.line([s(gx + i * c), s(gy), s(gx + i * c), s(gy + 4 * c * pg)], fill=PAPER + (int(210 * pg),), width=s(3))
            d.line([s(gx), s(gy + i * c), s(gx + 4 * c * pg), s(gy + i * c)], fill=PAPER + (int(210 * pg),), width=s(3))
    tag(lay, 196, 780, "रोपनीको १६ भागको १ भाग मात्र", t, 225.42, kind="yellow", size=46)
    credit(lay, SRC_LAND)
    return finish(img, lay, lt, dur)


def r6_point(t):
    """226.7-232.7  when the market's unit keeps shrinking, the price has grown that large; "the big turning point\""""
    lt, dur = t - 226.7, 6.0
    img = bg_chart(lt, dur, 1.05, 1.0, dx=-18)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "एकाइ सानो  =  भाउ ठूलो", t, 226.7, face="ne", size=36)
    cx, yb = 560, 760
    side = 360 - 290 * ease_io(clamp((t - 227.4) / 1.6))
    d.rectangle([s(cx - 180), s(yb - 360), s(cx + 180), s(yb)], outline=(255, 255, 255, 40), width=s(2))
    _square(d, cx - side / 2, yb, side, P(t, 226.7, 0.2), fill=40)
    tag(lay, cx, yb + 80, "बजारको एकाइ: सानो", t, 227.96, kind="paper", size=44, anchor="m")
    d.line([s(1140), s(yb), s(1600), s(yb)], fill=PAPER + (200,), width=s(3))
    bar(lay, 1260, yb, 220, 500, clamp((t - 229.2) / 1.1), RED)
    tag(lay, 1370, yb + 80, "भाउ: ठूलो", t, 229.6, kind="red", size=50, anchor="m")
    tag(lay, 960, 960, "ठूलो TURNING POINT", t, 231.2, kind="yellow", size=44, anchor="m")
    credit(lay, SRC_LAND)
    return finish(img, lay, lt, dur, z=0.02)


# ================================================================== speaker on camera

def cam_a(img, t):
    # 123.3-130.3  "...only if you save it without spending anything. In real life that is not possible."
    tag(img, 1300, 290, "एक पैसा खर्च नगरी", t, 124.2, kind="paper", size=42, out=127.2)
    tag(img, 1300, 290, "जीवनमा त्यो सम्भव छैन", t, 128.3, kind="red", size=42, out=130.4)
    # 130.3-141.55  "the plot's price is rising every year, the salary far more weakly"
    tag(img, 1300, 290, "घडेरीको भाउ: हरेक वर्ष बढ्दै", t, 133.2, kind="red", size=40, out=141.4)
    tag(img, 1300, 380, "तलब: निकै ढिलो", t, 136.7, kind="paper", size=40, out=141.4)


def cam_b(img, t):
    # 171.3-178.75  "in the last few years there are no buyers, yet the price will not come down. How?"
    tag(img, 1300, 290, "किन्ने मान्छे: छैन", t, 173.3, kind="paper", size=42, out=178.6)
    tag(img, 1300, 380, "भाउ: घट्दै घट्दैन", t, 175.5, kind="red", size=42, out=178.6)


def cam_c(img, t):
    # 199.1-206.35  "the story begins in the 1980s; our grandparents traded land by the ropani"
    tag(img, 1300, 290, "कथा सुरु: 1980 को दशक", t, 200.4, kind="yellow", size=42, out=206.2)
    tag(img, 1300, 380, "हजुरबा-हजुरआमा: रोपनीमा", t, 204.2, kind="paper", size=40, out=206.2)


def cam_d(img, t):
    # 232.7-239.75  "in the 1980s banks began to take land as collateral, valued well above the price"
    tag(img, 1300, 290, "1980 को दशक", t, 232.85, kind="yellow", size=42, out=239.6)
    tag(img, 1300, 380, "जग्गा = COLLATERAL", t, 235.06, kind="paper", size=42, out=239.6)
    tag(img, 1300, 470, "बढी मूल्याङ्कन", t, 238.6, kind="red", size=42, out=239.6)


COVERS = [
    (88.95, 123.3, switch([(88.95, r2_a), (97.5, r2_b), (104.6, r2_c), (111.2, r2_d), (118.0, r2_e)]), "r2_income_numbers"),
    (141.55, 171.3, switch([(141.55, r3_chart), (152.8, r3_steps), (157.0, r4_bhaktapur), (166.3, r4_tinkune)]),
     "r3_28_percent"),
    (178.75, 199.1, switch([(178.75, r5_map), (188.2, r5_sticky), (196.0, r5_back)]), "r5_sticky_price"),
    (206.35, 232.7, switch([(206.35, r6_units), (211.1, r6_shift), (220.8, r6_aana), (226.7, r6_point)]), "r6_land_units"),
]
CAMS = [(123.3, 141.55, cam_a), (171.3, 178.75, cam_b), (199.1, 206.35, cam_c), (232.7, 239.75, cam_d)]
SFX = [
    # r2
    (88.95, "whoosh"), (89.75, "swish"), (93.68, "hit"), (95.64, "tick"),
    (97.5, "swish"), (97.55, "tickrun:0.4"), (99.9, "thump"), (102.0, "tickrun:0.9"), (103.02, "hit"),
    (104.6, "swish"), (104.75, "tick"), (106.5, "swish"), (108.88, "hit"), (108.95, "slide"),
    (111.25, "paper"), (112.3, "pen"), (113.1, "swish"), (115.6, "thump"),
    (118.05, "swish"), (118.9, "swish"), (120.14, "hit"), (122.3, "swish"),
    # camera
    (124.2, "swish"), (128.3, "swish"), (133.2, "swish"), (136.7, "swish"),
    # r3 / r4
    (141.6, "swish"), (144.0, "slide"), (144.86, "hit"), (146.44, "slide"), (147.38, "swish"), (150.2, "thump"),
    (151.5, "swish"), (152.8, "swish"), (153.72, "tick"), (156.02, "tickrun:0.5"),
    (157.1, "swish"), (159.88, "swish"), (161.16, "hit"), (163.72, "tick"), (165.2, "slide"),
    (166.74, "swish"), (167.56, "swish"), (168.7, "hit"), (170.3, "swish"),
    (173.3, "swish"), (175.5, "swish"),
    # r5
    (178.75, "whoosh"), (180.6, "tick"), (182.4, "slide"), (184.3, "tick"), (185.9, "slide"), (187.26, "slide"),
    (188.2, "swish"), (189.26, "hit"), (191.3, "swish"), (194.08, "tick"), (194.4, "pen"), (195.24, "thump"),
    (196.2, "whoosh"), (198.16, "thump"),
    (200.4, "swish"), (204.2, "swish"),
    # r6
    (206.35, "flash"), (207.04, "tick"), (207.8, "tick"), (208.68, "tick"), (209.5, "swish"), (210.3, "swish"),
    (211.2, "swish"), (213.6, "swish"), (214.94, "swish"), (215.66, "swish"), (217.5, "tickrun:0.7"), (219.94, "thump"),
    (220.9, "swish"), (222.24, "hit"), (224.3, "slide"), (225.42, "tick"),
    (226.8, "swish"), (227.4, "slide"), (229.2, "slide"), (231.2, "swish"),
    (232.85, "swish"), (235.06, "swish"), (238.6, "swish"),
]
LEAKS = [206.35]            # the history chapter opens
SHEET = [89.6, 91.5, 94.4, 96.6, 98.4, 100.4, 102.5, 104.2, 106.9, 109.2, 110.6, 111.6, 113.6, 116.8, 118.6, 119.6,
         120.8, 122.9, 125.0, 129.2, 134.5, 138.5, 142.6, 144.6, 145.6, 147.9, 150.9, 152.5, 153.9, 156.6,
         158.0, 160.4, 162.0, 164.4, 166.0, 167.2, 168.3, 169.4, 171.0, 174.0, 177.0, 179.6, 181.2, 183.4, 185.0,
         186.6, 188.0, 189.0, 189.9, 192.6, 194.2, 195.8, 196.9, 198.9, 201.5, 205.2, 206.6, 208.0, 210.8, 212.5,
         214.4, 216.2, 217.3, 218.9, 220.5, 221.6, 223.4, 225.0, 226.4, 227.3, 229.0, 230.6, 232.4, 234.0, 236.5, 239.2]
