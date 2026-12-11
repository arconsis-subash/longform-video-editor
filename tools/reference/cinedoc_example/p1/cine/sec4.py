"""Section 4, base 403.75 - 580.35: the bank loop, tax, and the Bhairahawa airport.

Covers: r11_bank_lending 403.75-435.58, r12_feedback_loop 453.79-480.3, r13_tax 494.55-534.5, r15_airport
542.95-573.3. Facts, numbers and word times are those of plan.py (r11_*, r12, r13_*, r14*, r15*, r16), re-timed on a
fresh transcript of the base cut.

His cut 435.58-453.79 removes the end of the camera line "this is the loop: land prices rise," plus step one of the
step-by-step. So the loop diagram opens inside r11 at 432.0 with step 1 ("जग्गाको भाउ बढ्छ", 433.94), and carries on
straight after the cut at 453.79 with "दोस्रो ...": one diagram across the cut.
"""
import os
from PIL import ImageEnhance, ImageFont
from .common import *          # noqa: F401,F403
from . import common as K_

BHR = (83.4163, 27.5057)       # Gautam Buddha airport, Bhairahawa


# ------------------------------------------------------------------ helpers

def aa_tile(w, h, fn, q=2):
    """Antialiased line art: fn(d, S) draws on a transparent tile of design size w x h (S maps design px)."""
    k = C.K * q
    tile = Image.new("RGBA", (int(w * k), int(h * k)), (0, 0, 0, 0))
    fn(ImageDraw.Draw(tile), lambda v: v * k)
    return tile.resize((int(w * C.K), int(h * C.K)), Image.LANCZOS)


def map_dim(lon, lat, ppd, hl=0.55, dim=0.62):
    """Live map with Nepal lit, darkened so big type can sit on it."""
    img, proj = MAP().frame(lon, lat, ppd)
    MAP().highlight(img, proj, "NPL", alpha=hl)
    return ImageEnhance.Brightness(img.convert("RGB")).enhance(dim).convert("RGBA"), proj


def pf(face, px):
    path, style = C.FACES[face]
    return ImageFont.truetype(path, int(px), index=C._face_index(path, style))


def _page(name, w, h, fn):
    """A printed page (white, fixed px) written once to the cache; becomes a torn-paper sprite via common.clip."""
    p = K_.CACHE / f"sec4_{name}_v4.png"
    if not p.exists():
        im = Image.new("RGB", (w, h), (255, 255, 255))
        fn(im, ImageDraw.Draw(im))
        tmp = p.with_name(f"{p.stem}_{os.getpid()}.png")
        im.save(tmp)
        os.replace(tmp, p)
    return str(p)


def doc(lay, sets, cx, cy, t, t0, angle, swaps=(), sweep=None, sweep_d=0.5):
    """Paper on the desk whose print builds: sets[i] shows from swaps[i-1] (same paper, more ink)."""
    cur = sets[sum(1 for x in swaps if t >= x)]
    clipping(lay, cur, cx, cy, 0, t, t0, angle=angle, sweep=sweep if cur[1] is not None else None, sweep_d=sweep_d)


def big_type(lay, xy, txt, f, t, t0, color=PAPER, anchor="mm", stroke=0.8):
    text(lay, xy, txt, f, color, anchor, alpha=P(t, t0, 0.2), stroke=stroke, shadow=0.9)


# ------------------------------------------------------------------ r11  bank lending  403.75 - 432.0

def r11_a(t):
    """403.75  the whole loan book as one bar, the 12 % tied to real estate in red"""
    lt, D = t - 403.75, 9.15
    img = bg_chart(lt, D, 1.0, 1.05, dx=22)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "BANK LOAN  ·  REAL ESTATE", t, 403.9)
    x0, x1, y, h = 150, 1770, 330, 100
    text(lay, (x0, y - 52), "बैंकहरूले दिएको कुल LOAN", font("nem", 44), PAPER, "lm", alpha=P(t, 404.0, 0.25), shadow=0.6)
    pl = ease_out(P(t, 404.2, 0.8))
    if pl > 0:
        d.rectangle([s(x0), s(y), s(x0 + (x1 - x0) * pl), s(y + h)], fill=PAPER + (58,))
        d.rectangle([s(x0), s(y + h - 4), s(x0 + (x1 - x0) * pl), s(y + h)], fill=PAPER + (150,))
    p12 = ease_out(P(t, 406.16, 0.5))
    if p12 > 0:
        d.rectangle([s(x0), s(y), s(x0 + (x1 - x0) * 0.12 * p12), s(y + h)], fill=RED + (255,))
    red_box(lay, 400, 660, "12%", t, 406.16, w=500, h=260, size=156)
    text(lay, (400, 838), "करिब", font("nem", 40), PAPER, "mm", alpha=P(t, 406.3, 0.25) * 0.9, shadow=0.6)
    text(lay, (760, 570), "अर्थात् लगभग", font("nem", 44), PAPER, "lm", alpha=P(t, 407.8, 0.25), shadow=0.7)
    keyword(lay, (756, 690), "Rs 4 खर्ब 27 अर्ब", font("ne", 124), t, 408.58, anchor="lm", stroke=1.6)
    tag(lay, 760, 850, "सिधै REAL ESTATE सँग जोडिएको", t, 410.96, kind="red", size=44)
    return finish(img, lay, lt, D)


def r11_b(t):
    """412.9  ring: more than two thirds of all loans are secured on land"""
    lt, D = t - 412.9, 5.0
    img = bg_chart(lt, D, 1.05, 1.0, dx=-18)
    lay = new_layer()
    title(lay, "अझ ठूलो कुरा", t, 413.05, face="ne", size=36)
    cx, cy, R, wd = 520, 590, 270, 78
    frac = 0.68 * ease_io(P(t, 415.42, 1.0))
    a0 = P(t, 413.3, 0.4)

    def ring(d, S):
        box = [S(R + 20 - R), S(R + 20 - R), S(R + 20 + R), S(R + 20 + R)]
        d.arc(box, 0, 360, fill=PAPER + (int(46 * a0),), width=int(S(wd)))
        if frac > 0:
            d.arc(box, -90, -90 + 360 * frac, fill=RED + (255,), width=int(S(wd)))
    comp(lay, aa_tile(2 * R + 40, 2 * R + 40, ring), s(cx - R - 20), s(cy - R - 20))
    text(lay, (cx, cy - 22), "2/3", font("serif", 132), PAPER, "mm", alpha=P(t, 415.42, 0.25), shadow=0.6)
    text(lay, (cx, cy + 78), "भन्दा बढी", font("nem", 38), PAPER, "mm", alpha=P(t, 415.9, 0.25), shadow=0.6)
    tag(lay, 960, 400, "बैंकले दिएको LOAN", t, 414.38, kind="paper", size=44)
    big_type(lay, (964, 520), "को धितो", font("ne", 76), t, 416.36, anchor="lm")
    keyword(lay, (958, 700), "जग्गा नै हो", font("ne", 170), t, 416.86, anchor="lm", stroke=2.2)
    return finish(img, lay, lt, D)


FALL = [(419.02, "जग्गाको भाउ खस्कियो", "paper"), (421.2, "धितोको मूल्य खस्कियो", "paper"),
        (422.46, "बैंक डराउँछन्", "paper"), (423.86, "LOAN दिन छोड्छन्", "paper"), (425.22, "अर्थतन्त्र सुस्त", "red")]


def r11_c(t):
    """417.85  a line that steps down: price falls -> collateral falls -> banks scared -> lending stops -> economy"""
    lt, D = t - 417.85, 9.5
    img = bg_chart(lt, D, 1.0, 1.05, dx=-20, dy=10)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "जग्गाको भाउ खस्कियो भने…", t, 418.0, face="ne", size=36)
    pts = [(470 + i * 330, 290 + i * 112) for i in range(5)]
    g = P(t, 418.1, 0.4)
    for x, y in pts:
        d.line([s(120), s(y), s(1800), s(y)], fill=(255, 255, 255, int(16 * g)), width=s(2))
    prog = [P(t, T - 0.55, 0.5) for T, _, _ in FALL]

    def line(dd, S):
        for i in range(1, 5):
            p = ease_io(prog[i])
            if p > 0:
                (ax, ay), (bx, by) = pts[i - 1], pts[i]
                dd.line([S(ax - 440), S(ay - 260), S(ax - 440 + (bx - ax) * p), S(ay - 260 + (by - ay) * p)],
                        fill=RED_T + (255,), width=int(S(7)))
    comp(lay, aa_tile(1400, 520, line), s(440), s(260))
    for (T, txt, kind), (x, y) in zip(FALL, pts):
        pin(lay, x, y, t, T, color=RED if kind == "red" else (60, 56, 52))
        tag(lay, x + 24, y + 70, txt, t, T + 0.05, kind=kind, size=40 if kind == "paper" else 46, anchor="r")
    return finish(img, lay, lt, D)


def r11_d(t):
    """427.35  on the map: government and banks both dislike a sudden fall"""
    lt, D = t - 427.35, 4.65
    p = clamp(lt / D)
    img, proj = map_dim(88.3 - 0.3 * p, 27.2, 60 + 6 * p)
    lay = new_layer()
    tag(lay, 1130, 330, "सरकार", t, 427.88, kind="paper", size=54)
    tag(lay, 1380, 330, "बैंक", t, 428.82, kind="paper", size=54)
    text(lay, (1560, 332), "दुवैलाई", font("nem", 44), PAPER, "lm", alpha=P(t, 429.22, 0.25), shadow=0.9)
    big_type(lay, (1134, 470), "जग्गाको भाउ", font("ne", 70), t, 429.84, anchor="lm")
    keyword(lay, (1126, 610), "अचानक झरेको", font("ne", 112), t, 430.42, anchor="lm", stroke=1.6)
    keyword(lay, (1126, 760), "मन पर्दैन", font("ne", 112), t, 431.22, color=RED_T, anchor="lm", stroke=1.6)
    credit(lay, "MAP: NATURAL EARTH")
    img.alpha_composite(lay)
    return img


# ------------------------------------------------------------------ the loop  432.0 - 435.58 | 453.79 - 477.35

LOOP_C, LOOP_R = (600, 600), 310
NODES = [(433.94, "१  भाउ बढ्छ"), (454.7, "२  धितोको VALUE बढ्छ"), (459.5, "३  बैंकले धेरै LOAN"),
         (463.2, "४  LOAN अर्को जग्गामा"), (465.3, "५  किन्ने धेरै")]
ARCS = [(453.85, 0.8), (457.6, 1.3), (460.7, 1.5), (464.5, 0.7), (466.15, 0.6)]      # arc i: node i -> node i+1
SPIN = 467.54


def loop(t):
    """one diagram on both sides of his cut: five short labels on a circle, a red arrow going round"""
    lt = t - 432.0 if t < 440 else t - 453.79 + 3.58
    D = 27.2
    img = bg_chart(lt, D, 1.0, 1.06, dx=-22)
    lay = new_layer()
    title(lay, "यो LOOP  ·  STEP BY STEP", t, 432.15, face="ne", size=36)
    (cx, cy), R = LOOP_C, LOOP_R
    cx = 960 - (960 - cx) * ease_io(P(t, 468.95, 0.7))      # centred until the name of the loop needs the right half
    ang = [-90 + i * 72 for i in range(5)]
    g = P(t, 432.4, 0.5)
    m = 40

    def ring(d, S):
        box = [S(m), S(m), S(m + 2 * R), S(m + 2 * R)]
        d.arc(box, 0, 360, fill=PAPER + (int(40 * g),), width=int(S(4)))
        for i, (T, dur) in enumerate(ARCS):
            p = ease_io(P(t, T, dur))
            if p <= 0:
                continue
            a1 = ang[i] + 72 * p
            d.arc(box, ang[i], a1, fill=RED_T + (255,), width=int(S(7)))
            if p < 1 or True:
                a = math.radians(min(a1, ang[i] + 72 * max(p, 0.08)))
                hx, hy = m + R + R * math.cos(a), m + R + R * math.sin(a)
                tx, ty = -math.sin(a), math.cos(a)
                if p < 1:                        # the arrow head rides the growing end
                    pts = [(hx + tx * 22, hy + ty * 22), (hx - ty * 15, hy + tx * 15), (hx + ty * 15, hy - tx * 15)]
                    d.polygon([(S(x), S(y)) for x, y in pts], fill=RED_T + (255,))
        if t >= SPIN:                            # the cycle runs again: a bright head keeps circling
            a = -90 + 360 * (((t - SPIN) / 2.6) % 1.0)
            d.arc(box, a - 46, a, fill=YELLOW + (255,), width=int(S(9)))
            ar = math.radians(a)
            hx, hy = m + R + R * math.cos(ar), m + R + R * math.sin(ar)
            d.ellipse([S(hx - 15), S(hy - 15), S(hx + 15), S(hy + 15)], fill=YELLOW + (255,))
    comp(lay, aa_tile(2 * R + 2 * m, 2 * R + 2 * m, ring), s(cx - R - m), s(cy - R - m))
    pos = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in ang]
    again = 466.7
    for i, ((T, txt), (x, y)) in enumerate(zip(NODES, pos)):
        if i == 0:
            tag(lay, x, y, txt, t, T, kind="red", size=44, anchor="m", out=again)
            tag(lay, x, y, "१  भाउ फेरि बढ्छ", t, again, kind="yellow", size=44, anchor="m")
        elif i == 2:
            tag(lay, cx + 14, y, txt, t, T, kind="paper", size=40, anchor="l")
        elif i == 3:
            tag(lay, cx - 14, y, txt, t, T, kind="paper", size=40, anchor="r")
        else:
            tag(lay, x, y, txt, t, T, kind="paper", size=40, anchor="m")
    text(lay, (cx, cy - 34), "चक्र फेरि", font("ne", 46), YELLOW, "mm", alpha=P(t, 468.2, 0.2), stroke=0.6, shadow=0.8)
    text(lay, (cx, cy + 34), "सुरुबाट घुम्छ", font("ne", 46), YELLOW, "mm", alpha=P(t, 468.7, 0.2), stroke=0.6, shadow=0.8)
    text(lay, (1150, 300), "ECONOMICS मा यसलाई", font("nem", 38), PAPER, "lm", alpha=P(t, 469.44, 0.25), shadow=0.7)
    keyword(lay, (1146, 410), "POSITIVE", font("caps", 96), t, 470.8, anchor="lm")
    keyword(lay, (1146, 516), "FEEDBACK LOOP", font("caps", 96), t, 471.34, anchor="lm")
    tag(lay, 1150, 690, "हरेक STEP ले अर्को STEP धकेल्छ", t, 473.26, kind="paper", size=38)
    tag(lay, 1150, 780, "बाहिरबाट नरोकेसम्म", t, 475.5, kind="paper", size=38)
    tag(lay, 1150, 880, "आफैं रोकिँदैन", t, 476.6, kind="red", size=48)
    return finish(img, lay, lt, D, z=0.03)


def tax_card(t):
    """477.35  "and the main reason for it is tax" -> the next chapter"""
    lt, D = t - 477.35, 2.95
    img = bg_chart(lt, D, 1.08, 1.0, dx=14, dy=-8)
    lay = new_layer()
    tag(lay, 960, 330, "यसको मुख्य कारण", t, 477.36, kind="paper", size=50, anchor="m")
    keyword(lay, (960, 590), "TAX", font("caps", 330), t, 478.88)
    tag(lay, 960, 850, "अब आफैंलाई सोध्नुस्", t, 479.5, kind="red", size=44, anchor="m")
    return finish(img, lay, lt, D, z=0.05)


# ------------------------------------------------------------------ r13  tax  494.55 - 534.5

INKC = (26, 24, 22)


def _receipt(head, num, extra=None):
    def fn(im, d):
        d.text((750, 118), "जग्गा बेच्दाको नाफामा TAX", font=pf("ne", 62), fill=INKC, anchor="mm")
        d.line([110, 196, 1390, 196], fill=INKC, width=5)
        d.line([110, 210, 1390, 210], fill=INKC, width=2)
        if head:
            d.text((750, 322), head, font=pf("nes", 104), fill=INKC, anchor="mm")
        if num:
            d.text((290, 520), "करिब", font=pf("nem", 60), fill=(90, 84, 76), anchor="mm")
            d.text((700 if extra else 750, 720), num, font=pf("serif", 470), fill=INKC, anchor="mm")
            if extra:
                d.text((1210, 850), extra, font=pf("ne", 112), fill=INKC, anchor="mm")
        for x in range(110, 1390, 34):
            d.line([x, 1010, x + 18, 1010], fill=INKC, width=3)
        d.text((750, 1076), "T A X   O N   P R O F I T   ·   L A N D   S A L E", font=pf("capsm", 34), fill=(90, 84, 76),
               anchor="mm")
    return fn


def receipts():
    crop = (0, 0, 1500, 1150)
    aa = clip(_page("r7_head", 1500, 1150, _receipt(None, None)), crop, 720, seed=5)
    a0 = clip(_page("r7_blank", 1500, 1150, _receipt("किनेको ५ वर्षभित्र बेचे", None)), crop, 720, seed=5)
    a1 = clip(_page("r7", 1500, 1150, _receipt("किनेको ५ वर्षभित्र बेचे", "7%")), crop, 720, seed=5)
    b0 = clip(_page("r5_blank", 1500, 1150, _receipt("५ वर्षपछि बेचे", None)), crop, 720, seed=8)
    b1 = clip(_page("r5", 1500, 1150, _receipt("५ वर्षपछि बेचे", "5%", "मात्र")), crop, 720, seed=8,
              mark=(1050, 778, 1372, 930))
    return (aa, a0, a1), (b0, b1)


def r13_a(t):
    """494.55  two receipts on the desk: sold within 5 years ~7 %, after 5 years only 5 %"""
    lt, D = t - 494.55, 8.4
    img = bg_desk(lt, D)
    lay = new_layer()
    ra, rb = receipts()
    doc(lay, ra, 520, 600, t, 494.6, -3.0, swaps=(496.2, 498.6))
    doc(lay, rb, 1400, 600, t, 500.06, 2.4, swaps=(501.66,), sweep=502.38, sweep_d=0.4)
    lay = push(lay, 1 + 0.03 * clamp(lt / D), 960, 600)
    tag(lay, 960, 110, "अब TAX हेरौं", t, 494.56, kind="red", size=48, anchor="m")
    img.alpha_composite(lay)
    return img


def r13_b(t):
    """502.95  two bars on one scale: land profit 5-7 %, salary / business income up to 39 %"""
    lt, D = t - 502.95, 7.95
    img = bg_chart(lt, D, 1.0, 1.05, dx=20)
    lay = new_layer()
    title(lay, "तर त्यही पैसा…", t, 503.1, face="ne", size=36)
    x0, ppp = 160, 33.4                                   # design px per percentage point
    text(lay, (x0, 318), "जग्गा बेचेर कमाएको नाफा", font("nem", 44), PAPER, "lm", alpha=P(t, 503.25, 0.25), shadow=0.6)
    hbar(lay, x0, 360, 7 * ppp, 96, P(t, 503.3, 0.5), PAPER, track=False)
    text(lay, (x0 + 7 * ppp + 34, 408), "5–7%", font("serif", 92), PAPER, "lm", alpha=P(t, 503.5, 0.25), shadow=0.6)
    text(lay, (x0, 592), "जागिर वा BUSINESS गरेर कमाए", font("nem", 44), PAPER, "lm", alpha=P(t, 504.24, 0.25), shadow=0.6)
    d = ImageDraw.Draw(lay)
    a = P(t, 504.3, 0.3)
    d.rectangle([s(x0), s(634), s(x0 + 39 * ppp), s(730)], fill=(255, 255, 255, int(16 * a)))
    hbar(lay, x0, 634, 39 * ppp, 96, P(t, 508.72, 0.7), RED, track=False)
    tag(lay, x0, 810, "INCOME TAX  ·  माथिल्लो SLAB", t, 506.9, kind="paper", size=44)
    red_box(lay, 1650, 682, "39%", t, 508.72, w=360, h=230, size=128)
    text(lay, (1650, 842), "सम्म", font("nem", 44), PAPER, "mm", alpha=P(t, 509.66, 0.25), shadow=0.6)
    return finish(img, lay, lt, D)


def r13_scale(t):
    """510.9  a balance: money from work carries the heavy tax, money from sitting on land the light one"""
    lt, D = t - 510.9, 8.05
    img = bg_chart(lt, D, 1.05, 1.0, dx=-16, dy=8)
    lay = new_layer()
    title(lay, "राज्यले कसबाट कति TAX लिन्छ?", t, 511.0, face="ne", size=36)
    th = math.radians(8.5) * ease_io(P(t, 514.42, 0.9))
    px, py, L, drop = 960, 290, 470, 240
    ends = [(px - L * math.cos(th), py + L * math.sin(th)), (px + L * math.cos(th), py - L * math.sin(th))]
    g = P(t, 511.0, 0.4)
    ox, oy = 280, 180

    def art(d, S):
        col = PAPER + (int(235 * g),)
        d.line([S(px - ox), S(py - oy), S(px - ox), S(880 - oy)], fill=col, width=int(S(8)))
        d.line([S(px - 130 - ox), S(880 - oy), S(px + 130 - ox), S(880 - oy)], fill=col, width=int(S(8)))
        d.line([S(ends[0][0] - ox), S(ends[0][1] - oy), S(ends[1][0] - ox), S(ends[1][1] - oy)], fill=col, width=int(S(9)))
        d.ellipse([S(px - 16 - ox), S(py - 16 - oy), S(px + 16 - ox), S(py + 16 - oy)], fill=RED + (int(255 * g),))
        for ex, ey in ends:
            for sx in (-175, 175):
                d.line([S(ex - ox), S(ey - oy), S(ex + sx - ox), S(ey + drop - oy)], fill=PAPER + (int(150 * g),),
                       width=int(S(3)))
            d.line([S(ex - 190 - ox), S(ey + drop - oy), S(ex + 190 - ox), S(ey + drop - oy)], fill=col, width=int(S(8)))
    comp(lay, aa_tile(1360, 720, art), s(ox), s(oy))
    d = ImageDraw.Draw(lay)
    (lx, ly), (rx, ry) = ends
    ly, ry = ly + drop, ry + drop
    pa = ease_out(P(t, 512.3, 0.3))
    if pa > 0:
        d.rectangle([s(lx - 150), s(ly - 4 - 170 * pa), s(lx + 150), s(ly - 4)], fill=RED + (255,))
        text(lay, (lx, ly - 92), "39%", font("serif", 104), (255, 250, 240), "mm", alpha=P(t, 512.45, 0.2))
    tag(lay, lx, ly + 62, "मेहनत र उत्पादनको कमाइ", t, 512.3, kind="paper", size=36, anchor="m")
    tag(lay, lx, ly + 148, "धेरै TAX", t, 514.42, kind="red", size=50, anchor="m")
    pb = ease_out(P(t, 515.66, 0.3))
    if pb > 0:
        d.rectangle([s(rx - 150), s(ry - 4 - 34 * pb), s(rx + 150), s(ry - 4)], fill=PAPER + (255,))
        text(lay, (rx, ry - 100), "5–7%", font("serif", 84), PAPER, "mm", alpha=P(t, 515.8, 0.2), shadow=0.7)
    tag(lay, rx, ry + 62, "बसीबसी: जग्गाको भाउ बढेर", t, 516.3, kind="paper", size=36, anchor="m")
    tag(lay, rx, ry + 148, "थोरै TAX", t, 518.5, kind="yellow", size=50, anchor="m")
    return finish(img, lay, lt, D)


def r13_c(t):
    """518.95  "in a system like this a rational person picks land" """
    lt, D = t - 518.95, 3.65
    p = clamp(lt / D)
    img, _ = map_dim(84.6, 26.2 - 0.1 * p, 64 + 5 * p, hl=0.5, dim=0.5)
    lay = new_layer()
    tag(lay, 960, 400, "यस्तो SYSTEM मा", t, 519.05, kind="paper", size=46, anchor="m")
    big_type(lay, (960, 560), "RATIONAL मान्छेले", font("ne", 92), t, 520.16)
    keyword(lay, (960, 770), "जग्गा नै रोज्छ", font("ne", 190), t, 521.72, stroke=2.4)
    img.alpha_composite(lay)
    return img


Q1, Q2 = "“जग्गा कारोबारबाट बढी कमाइन्छ भने,", "किन BUSINESS बनाउने?”"


def _quote(n):
    def fn(im, d):
        d.text((150, 150), "एक पूर्व सरकारी अर्थशास्त्रीको प्रश्न", font=pf("nem", 70), fill=(104, 92, 80), anchor="lm")
        d.line([150, 226, 520, 226], fill=(170, 44, 40), width=8)
        if n >= 1:
            d.text((150, 440), Q1, font=pf("ne", 118), fill=INKC, anchor="lm")
        if n >= 2:
            d.text((150, 700), Q2, font=pf("ne", 160), fill=INKC, anchor="lm")
    return fn


def quote_sets():
    crop = (0, 0, 2400, 900)
    f2 = pf("ne", 160)
    b = ImageDraw.Draw(Image.new("RGB", (8, 8))).textbbox((150, 700), Q2, font=f2, anchor="lm")
    mark = (b[0] - 14, b[1] - 10, b[2] + 14, b[3] + 14)
    return (clip(_page("q0", 2400, 900, _quote(0)), crop, 1420, seed=13),
            clip(_page("q1", 2400, 900, _quote(1)), crop, 1420, seed=13),
            clip(_page("q2", 2400, 900, _quote(2)), crop, 1420, seed=13, mark=mark))


def r13_quote(t):
    """522.6  the economist's question, typed on a slip of paper on the desk"""
    lt, D = t - 522.6, 6.15
    img = bg_desk(lt, D, 1.06, 1.0, dx=12, dy=10)
    lay = new_layer()
    doc(lay, quote_sets(), 960, 540, t, 522.62, -1.6, swaps=(525.48, 527.3), sweep=527.95, sweep_d=0.6)
    img.alpha_composite(push(lay, 1 + 0.035 * clamp(lt / D), 960, 520))
    return img


def r13_e(t):
    """528.75  few open a factory, many go into plotting (tiles: few vs many, no count implied)"""
    lt, D = t - 528.75, 5.75
    img = bg_chart(lt, D, 1.0, 1.05, dx=18)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "यही कारणले नेपालमा…", t, 528.9, face="ne", size=36)
    sz, gap = 96, 16
    text(lay, (470, 400), "कम मान्छेले", font("nem", 46), PAPER, "mm", alpha=P(t, 530.66, 0.25), shadow=0.6)
    g = P(t, 529.2, 0.4)
    for i in range(3):
        x = 310 + i * (sz + gap)
        d.rectangle([s(x), s(470), s(x + sz), s(470 + sz)], outline=(255, 255, 255, int(60 * g)), width=s(2))
        a = P(t, 530.7 + i * 0.08, 0.15)
        if a > 0:
            d.rectangle([s(x), s(470), s(x + sz), s(470 + sz)], fill=PAPER + (int(255 * a),))
    tag(lay, 470, 660, "FACTORY खोल्छन्", t, 532.18, kind="paper", size=48, anchor="m")
    d.line([s(790), s(300), s(790), s(860)], fill=(255, 255, 255, int(40 * P(t, 530.6, 0.3))), width=s(2))
    text(lay, (1330, 250), "धेरैले", font("nem", 46), PAPER, "mm", alpha=P(t, 533.14, 0.2), shadow=0.6)
    for i in range(32):
        x, y = 890 + (i % 8) * (sz + gap), 310 + (i // 8) * (sz + gap)
        d.rectangle([s(x), s(y), s(x + sz), s(y + sz)], outline=(255, 255, 255, int(60 * g)), width=s(2))
        a = P(t, 533.14 + i * 0.022, 0.12)
        if a > 0:
            d.rectangle([s(x), s(y), s(x + sz), s(y + sz)], fill=RED + (int(255 * a),))
    tag(lay, 1330, 838, "PLOTTING गर्छन्", t, 533.5, kind="red", size=52, anchor="m")
    return finish(img, lay, lt, D)


# ------------------------------------------------------------------ r15  Bhairahawa airport  542.95 - 573.3

def r15_a(t):
    """543.0 (his cut lands here)  map pushes in on Bhairahawa; land cost > Rs 20 arba, about 3x the building cost"""
    lt, D = t - 543.0, 11.6
    p = clamp(lt / D)
    e = ease_out(clamp(lt / 2.6))
    img, proj = MAP().frame(87.4 - 1.5 * e - 0.2 * p, 27.9 - 0.5 * e, 44 + 18 * e + 4 * p)
    MAP().highlight(img, proj, "NPL", alpha=0.9)
    lay = new_layer()
    title(lay, "BHAIRAHAWA AIRPORT", t, 543.05)
    x, y = proj(*BHR)
    pin(lay, x, y, t, 542.5)
    tag(lay, x - 30, y, "भैरहवा AIRPORT", t, 542.6, kind="paper", size=42, anchor="r")
    ac = P(t, 544.8, 0.25)
    if ac > 0:
        soft_card(lay, (1190, 230, 1860, 880), alpha=0.9, a=ac)
        cx = 1232
        text(lay, (cx, 292), "जग्गा अधिग्रहणमा मात्रै", font("nem", 38), PAPER, "lm", alpha=P(t, 545.06, 0.25))
        hbar(lay, cx, 330, 580, 66, P(t, 545.4, 0.7), RED)
        text(lay, (cx, 452), "Rs 20 अर्बभन्दा बढी", font("ne", 60), RED_T, "lm", alpha=P(t, 546.6, 0.2), stroke=0.6)
        text(lay, (cx, 560), "AIRPORT बनाउने खर्च", font("nem", 38), PAPER, "lm", alpha=P(t, 548.9, 0.25))
        d = ImageDraw.Draw(lay)
        d.rectangle([s(cx), s(598), s(cx + 580), s(664)], fill=(255, 255, 255, int(16 * P(t, 548.9, 0.25))))
        hbar(lay, cx, 598, 580 / 3, 66, P(t, 549.74, 0.5), PAPER, track=False)
        keyword(lay, (cx - 4, 782), "×3", font("serif", 138), t, 550.66, anchor="lm")
        text(lay, (cx + 240, 790), "करिब ३ गुणा", font("ne", 50), PAPER, "lm", alpha=P(t, 550.8, 0.2), stroke=0.5)
    tag(lay, 110, 900, "RUNWAY र TERMINAL भन्दा माटो महँगो", t, 551.96, kind="red", size=44)
    credit(lay, "SOURCE: KATMANDU JOURNAL  ·  MAP: NATURAL EARTH")
    img.alpha_composite(lay)
    return img


def r15_b(t):
    """555.05  whose money? our tax"""
    lt, D = t - 555.05, 4.65
    img = bg_chart(lt, D, 1.07, 1.0, dx=-14)
    lay = new_layer()
    big_type(lay, (960, 330), "यो पैसा कसको?", font("ne", 116), t, 555.12, stroke=1.2)
    keyword(lay, (960, 570), "हाम्रै TAX को", font("ne", 200), t, 555.98, stroke=2.4)
    for x, txt, T in ((600, "सडक", 557.32), (960, "अस्पताल", 557.88), (1340, "AIRPORT", 558.56)):
        tag(lay, x, 850, txt, t, T, kind="paper", size=50, anchor="m")
    return finish(img, lay, lt, D, z=0.04)


def r15_c(t):
    """559.7  public projects: the soil costs more than the building, and we carry it through tax"""
    lt, D = t - 559.7, 5.6
    img = bg_chart(lt, D, 1.0, 1.05, dx=20, dy=6)
    lay = new_layer()
    title(lay, "PUBLIC PROJECT", t, 559.8)
    soft_card(lay, (170, 200, 900, 940), alpha=0.86, a=P(t, 559.75, 0.25))
    base = 820
    bar(lay, 280, base, 200, 220, P(t, 559.96, 0.5), PAPER)
    bar(lay, 590, base, 200, 520, P(t, 561.26, 0.6), RED)
    text(lay, (380, base + 52), "बनाउने खर्च", font("ne", 38), PAPER, "mm", alpha=P(t, 559.96, 0.25))
    text(lay, (690, base + 52), "माटोको खर्च", font("ne", 38), RED_T, "mm", alpha=P(t, 561.26, 0.25), stroke=0.4)
    tag(lay, 1000, 330, "माटोमा बढी तिर्नुपर्छ", t, 561.5, kind="red", size=44)
    big_type(lay, (1004, 480), "त्यसको भार", font("ne", 70), t, 562.48, anchor="lm")
    keyword(lay, (998, 640), "हामी नै तिर्छौं", font("ne", 136), t, 563.56, anchor="lm", stroke=1.8)
    tag(lay, 1004, 800, "आफ्नै TAX बाट", t, 564.56, kind="paper", size=46)
    return finish(img, lay, lt, D)


def r16_a(t):
    """565.3  second effect: money meant for factory, school, skill ends up locked in soil"""
    lt, D = t - 565.3, 4.0
    img = bg_chart(lt, D, 1.05, 1.0, dx=-18)
    lay = new_layer()
    title(lay, "दोस्रो असर", t, 565.42, face="ne", size=36)
    xs = (460, 960, 1460)
    for x, txt, T in zip(xs, ("FACTORY", "SCHOOL", "SKILL"), (566.22, 566.94, 567.52)):
        tag(lay, x, 290, txt, t, T, kind="paper", face="caps", size=58, anchor="m", stroke=0)
    text(lay, (960, 400), "मा जानुपर्ने पैसा", font("nem", 44), PAPER, "mm", alpha=P(t, 567.88, 0.25), shadow=0.7)
    pl = ease_io(P(t, 568.15, 0.45))

    def flow(d, S):
        for x in xs:
            ex = 960 + (x - 960) * 0.45
            if pl > 0:
                d.line([S(x - 420), S(10), S(x - 420 + (ex - x) * pl), S(10 + 200 * pl)], fill=PAPER + (210,), width=int(S(5)))
    comp(lay, aa_tile(1080, 220, flow), s(420), s(440))
    ps = ease_out(P(t, 568.48, 0.35))
    if ps > 0:
        d = ImageDraw.Draw(lay)
        d.rectangle([s(960 - 560 * ps), s(662), s(960 + 560 * ps), s(812)], fill=RED + (255,))
        text(lay, (960, 732), "माटोमा थुनिएर बस्छ", font("ne", 76), (255, 250, 240), "mm", alpha=P(t, 568.62, 0.2), stroke=0.8)
    return finish(img, lay, lt, D)


def r16_b(t):
    """569.3  wealth comes from inherited land and timing, not from work; then "third: the young" """
    lt, D = t - 569.3, 4.0
    p = clamp(lt / D)
    img, _ = map_dim(84.4 + 0.2 * p, 25.9, 66 + 5 * p, hl=0.5, dim=0.5)
    lay = new_layer()
    text(lay, (960, 250), "धन", font("ne", 84), PAPER, "mm", alpha=P(t, 569.42, 0.2), stroke=0.8, shadow=0.9)
    b = tag(lay, 960, 380, "मेहनतले", t, 570.0, kind="paper", size=56, anchor="m")
    ps = ease_out(P(t, 570.44, 0.25))
    if ps > 0:
        ImageDraw.Draw(lay).line([s(b[0] - 14), s(382), s(b[0] - 14 + (b[2] - b[0] + 28) * ps), s(378)],
                                 fill=RED + (255,), width=s(9))
    keyword(lay, (960, 590), "पुर्खाको जग्गा", font("ne", 170), t, 570.66, stroke=2.2)
    keyword(lay, (960, 770), "+ TIMING", font("caps", 130), t, 571.55)
    tag(lay, 960, 930, "तेस्रो असर: युवा", t, 572.4, kind="red", size=44, anchor="m")
    img.alpha_composite(lay)
    return img


# ------------------------------------------------------------------ speaker on camera (he is centred: clear wall at x > 1300)

def cam_twenty(img, t):
    # 480.3-486.7  "if you have 20 lakh rupees, where would you put it?"
    out = 486.6
    a = 1 - P(t, out, 0.15)
    if a > 0:
        lay = new_layer()
        text(lay, (1316, 232), "तपाईंसँग", font("ne", 46), PAPER, "lm", alpha=P(t, 480.4, 0.2), stroke=0.5, shadow=0.9)
        keyword(lay, (1308, 350), "२० लाख", font("ne", 150), t, 480.98, anchor="lm", stroke=2)
        comp(img, fade(lay, a), 0, 0)
    tag(img, 1312, 480, "कहाँ लगाउने?", t, 483.4, kind="paper", size=44, out=out)
    # 486.9-494.5  shares? business? ... "the safe place is land"
    out = 494.4
    tag(img, 1312, 250, "SHARE?", t, 486.95, kind="paper", size=44, out=out)
    tag(img, 1312, 340, "BUSINESS?", t, 490.25, kind="paper", size=44, out=out)
    tag(img, 1312, 440, "SAFE ठाउँ = जग्गा", t, 492.66, kind="red", size=48, out=out)


def cam_bill(img, t):
    # 534.5-541.5  "landowners and plotters gain, but the bill is paid by all of us"
    out = 541.35
    tag(img, 1312, 250, "फाइदा: जग्गाधनीलाई", t, 536.06, kind="paper", size=42, out=out)
    tag(img, 1312, 340, "BILL: हामी सबै नेपाली", t, 539.14, kind="red", size=44, out=out)


def cam_youth(img, t):
    # 573.3-580.35  "third, the young: they have given up on building a house, sell the land and go abroad"
    out = 580.2
    tag(img, 1312, 250, "तेस्रो असर: युवा", t, 572.9, kind="red", size=44, out=out)
    tag(img, 1312, 340, "घर बनाउने सपना छोडिसके", t, 575.3, kind="paper", size=36, out=out)
    tag(img, 1312, 426, "जग्गा बेचेर विदेश पलायन", t, 577.9, kind="paper", size=36, out=out)


# ------------------------------------------------------------------ registry

COVERS = [
    (403.75, 435.58, switch([(403.75, r11_a), (412.9, r11_b), (417.85, r11_c), (427.35, r11_d), (432.0, loop)]),
     "r11_bank_lending"),
    (453.79, 480.30, switch([(453.79, loop), (477.35, tax_card)]), "r12_feedback_loop"),
    (494.55, 534.50, switch([(494.55, r13_a), (502.95, r13_b), (510.9, r13_scale), (518.95, r13_c),
                             (522.6, r13_quote), (528.75, r13_e)]), "r13_tax"),
    (542.95, 573.30, switch([(542.95, r15_a), (555.05, r15_b), (559.7, r15_c), (565.3, r16_a), (569.3, r16_b)]),
     "r15_airport"),
]
CAMS = [(480.3, 494.55, cam_twenty), (534.5, 541.5, cam_bill), (573.3, 580.35, cam_youth)]
LEAKS = [403.75]
SFX = [
    (402.7, "riser"), (403.75, "flash"), (404.2, "slide"), (406.16, "hit"), (408.58, "thump"), (410.96, "swish"),
    (414.38, "swish"), (415.42, "slide"), (416.86, "hit"),
    (419.02, "tick"), (421.2, "tick"), (422.46, "tick"), (423.86, "tick"), (425.22, "thump"),
    (427.88, "swish"), (428.82, "swish"), (430.42, "thump"), (431.22, "tick"),
    (432.15, "swish"), (433.94, "tick"),
    (453.9, "slide"), (454.7, "tick"), (457.6, "slide"), (459.5, "tick"), (460.7, "slide"), (463.2, "tick"),
    (464.5, "slide"), (465.3, "tick"), (466.7, "thump"), (467.54, "whoosh"), (470.8, "hit"), (473.26, "swish"),
    (475.5, "swish"), (476.6, "thump"),
    (477.36, "swish"), (478.88, "hit"), (479.5, "swish"),
    (480.98, "thump"), (483.4, "swish"), (486.95, "swish"), (490.25, "swish"), (492.66, "thump"),
    (494.6, "paper"), (496.2, "tick"), (498.6, "thump"), (500.06, "paper"), (501.66, "thump"), (502.38, "pen"),
    (503.3, "slide"), (504.24, "swish"), (506.9, "swish"), (508.72, "hit"),
    (512.3, "thump"), (514.42, "slide"), (515.66, "tick"), (518.5, "swish"),
    (519.05, "swish"), (521.72, "hit"),
    (522.62, "paper"), (525.48, "tick"), (527.3, "tick"), (527.95, "pen"),
    (530.7, "tick"), (532.18, "swish"), (533.14, "tickrun:0.7"), (533.5, "thump"),
    (536.06, "swish"), (539.14, "swish"),
    (543.0, "whoosh"), (545.4, "slide"), (546.6, "thump"), (549.74, "slide"), (550.66, "hit"), (551.96, "swish"),
    (555.12, "swish"), (555.98, "hit"), (557.32, "tick"), (557.88, "tick"), (558.56, "tick"),
    (559.96, "slide"), (561.26, "slide"), (563.56, "thump"), (564.56, "swish"),
    (566.22, "tick"), (566.94, "tick"), (567.52, "tick"), (568.48, "thump"),
    (570.0, "swish"), (570.44, "pen"), (570.66, "hit"), (571.55, "thump"), (572.4, "swish"),
    (575.3, "swish"), (577.9, "swish"),
]
SHEET = [404.3, 405.6, 407.2, 409.6, 412.4, 413.6, 415.9, 417.6, 418.6, 420.4, 423.0, 426.6, 428.4, 430.0, 431.8,
         432.6, 434.6, 435.5, 453.8, 455.6, 460.2, 463.8, 466.4, 468.9, 471.9, 476.9, 477.6, 479.8,
         481.6, 484.6, 488.0, 491.2, 493.6,
         495.4, 497.4, 499.4, 500.8, 502.8, 503.8, 505.6, 508.2, 510.4, 511.6, 513.4, 515.2, 518.8, 519.6, 522.2,
         523.4, 526.4, 528.5, 529.6, 532.6, 534.2, 537.2, 540.4,
         543.0, 544.4, 546.2, 548.6, 551.2, 554.2, 555.6, 556.6, 559.2, 560.6, 562.2, 565.0, 566.4, 568.0, 569.1,
         569.9, 571.2, 573.0, 574.4, 576.6, 579.4]
