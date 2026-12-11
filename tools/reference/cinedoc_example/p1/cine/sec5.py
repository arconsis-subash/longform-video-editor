"""Section 5, base 580.35 - 758.2 and the outro card: the five costs (r17), why the market stalled (r18 NRB brake,
r19 plotting ban / buyers gone / auctions / recovery / where we stand), possible fixes (r22), closing.

Facts, numbers, sources and word times are those of the old plan.py beats (r17 - r22); only the look is new.
The speaker's shots are not zoomed, cropped or blurred: tags sit on the dark wall to his right (x 1290-1880).
"""
from .common import *          # noqa: F401,F403

WHITE = (255, 250, 240)
GREY = (150, 144, 136)


# ------------------------------------------------------------------ small helpers

def _bg(lt, dur, v=0, rev=False):
    """Drifting dark backdrop; v picks one of two map crops, rev flips the drift so neighbours differ."""
    b = blurmap() if v == 0 else blurmap(97.0, 31.0, 40)
    return drift(b, lt, dur, 1.05 if rev else 1.0, 1.0 if rev else 1.05, dx=-22 if rev else 22, dy=0)


def _d(lay):
    return ImageDraw.Draw(lay)


def _rgba(c, a=1.0):
    return tuple(c[:3]) + (int(255 * clamp(a)),)


def _line(d, pts, col, w, a=1.0):
    d.line([(s(x), s(y)) for x, y in pts], fill=_rgba(col, a), width=max(1, s(w)), joint="curve")
    if w >= 5:                                              # round caps, so corners of outlines close cleanly
        r = s(w) / 2
        for x, y in pts:
            d.ellipse([s(x) - r, s(y) - r, s(x) + r, s(y) + r], fill=_rgba(col, a))


def _dash(d, p0, p1, col, w, a=1.0, on=22, off=14, p=1.0):
    """Dashed line from p0 towards p1; p (0-1) is how much of it is drawn."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    if L <= 0 or p <= 0:
        return p0
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    k, end = 0.0, L * clamp(p)
    while k < end:
        e = min(k + on, end)
        _line(d, [(p0[0] + ux * k, p0[1] + uy * k), (p0[0] + ux * e, p0[1] + uy * e)], col, w, a)
        k += on + off
    return p0[0] + ux * end, p0[1] + uy * end


def _poly(d, pts, col, a=1.0, w=6, dashed=False):
    for p0, p1 in zip(pts, pts[1:]):
        if dashed:
            _dash(d, p0, p1, col, w, a, 20, 13)
        else:
            _line(d, [p0, p1], col, w, a)


def _tri(d, cx, cy, r, col, a=1.0, ang=90):
    """Solid arrow head centred on (cx, cy) pointing along ang (degrees, 90 = down, -90 = up)."""
    pts = []
    for k in (0, 2.45, -2.45):
        aa = math.radians(ang) + k
        pts.append((s(cx + r * math.cos(aa)), s(cy + r * math.sin(aa))))
    d.polygon(pts, fill=_rgba(col, a))


def house(d, cx, base, w, col, a=1.0, lw=6, dashed=False):
    h, roof = w * 0.5, w * 0.4
    _poly(d, [(cx - w / 2, base), (cx - w / 2, base - h), (cx, base - h - roof), (cx + w / 2, base - h),
              (cx + w / 2, base), (cx - w / 2, base)], col, a, lw, dashed)
    _poly(d, [(cx - w * 0.09, base), (cx - w * 0.09, base - h * 0.5), (cx + w * 0.09, base - h * 0.5),
              (cx + w * 0.09, base)], col, a, lw, dashed)


def factory(d, cx, base, w, col, a=1.0, lw=6):
    h = w * 0.36
    x0 = cx - w / 2
    pts = [(x0, base), (x0, base - h)]
    for i in range(3):
        xa = x0 + w * 0.26 * i
        pts += [(xa + w * 0.26, base - h - w * 0.2), (xa + w * 0.26, base - h)]
    pts += [(x0 + w, base - h), (x0 + w, base), (x0, base)]
    _poly(d, pts, col, a, lw)
    xc = x0 + w * 0.86
    _poly(d, [(xc, base - h), (xc, base - h - w * 0.42), (xc + w * 0.1, base - h - w * 0.42), (xc + w * 0.1, base - h)],
          col, a, lw)


def bank(d, cx, base, w, col, a=1.0, lw=6):
    h = w * 0.42
    x0, x1 = cx - w / 2, cx + w / 2
    _poly(d, [(x0, base - h), (cx, base - h - w * 0.28), (x1, base - h), (x0, base - h)], col, a, lw)
    for i in range(4):
        x = x0 + w * (0.14 + 0.24 * i)
        _line(d, [(x, base - h + w * 0.05), (x, base - w * 0.06)], col, lw, a)
    _line(d, [(x0, base), (x1, base)], col, lw, a)


def plot(d, cx, base, w, col, a=1.0, lw=6):
    h = w * 0.62
    x0, y0 = cx - w / 2, base - h
    _poly(d, [(x0, base), (x0, y0), (x0 + w, y0), (x0 + w, base), (x0, base)], col, a, lw)
    for k in (1, 2):
        _dash(d, (x0 + w * k / 3, y0), (x0 + w * k / 3, base), col, max(2, lw - 2), a, 14, 10)
    _dash(d, (x0, y0 + h / 2), (x0 + w, y0 + h / 2), col, max(2, lw - 2), a, 14, 10)


def person(d, cx, base, h, col, a=1.0):
    r = h * 0.17
    d.ellipse([s(cx - r), s(base - h), s(cx + r), s(base - h + 2 * r)], fill=_rgba(col, a))
    d.rounded_rectangle([s(cx - h * 0.27), s(base - h + 2 * r + h * 0.05), s(cx + h * 0.27), s(base)], s(h * 0.14),
                        fill=_rgba(col, a))


def stamp(lay, cx, cy, txt, t, t0, angle=-9, size=110, color=RED, face="ne"):
    """Stamp-like red label: lands large and a little rotated on its word."""
    p = P(t, t0, 0.16)
    if p <= 0:
        return
    f = font(face, size)
    w, h = text_w(txt, f, 1) + size * 0.9, size * 1.6
    tile = Image.new("RGBA", (s(w + 20), s(h + 20)), (0, 0, 0, 0))
    ImageDraw.Draw(tile).rounded_rectangle([s(10), s(10), s(w + 10), s(h + 10)], s(10), fill=color + (238,),
                                           outline=WHITE + (255,), width=s(5))
    text(tile, (w / 2 + 10, h / 2 + 10 - size * 0.05), txt, f, WHITE, "mm", stroke=1)
    z = 1.6 - 0.6 * ease_out(p)
    tile = tile.resize((int(tile.width * z), int(tile.height * z)), Image.BICUBIC).rotate(angle, Image.BICUBIC,
                                                                                         expand=True)
    sh = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    sh.putalpha(tile.getchannel("A").filter(ImageFilter.GaussianBlur(s(10))).point(lambda v: int(v * 0.6)))
    comp(lay, fade(sh, clamp(p * 2)), s(cx) - tile.width // 2 + s(6), s(cy) - tile.height // 2 + s(12))
    comp(lay, fade(tile, clamp(p * 2)), s(cx) - tile.width // 2, s(cy) - tile.height // 2)


def dir_tag(img, x, y, word, t, t0, up=False, size=46, out=None):
    """Tag with a solid arrow in front of it: red and down for 'fell', yellow and up for 'rising'."""
    a = P(t, t0, 0.15) * (1 - (P(t, out, 0.15) if out else 0))
    if a > 0:
        _tri(_d(img), x + size * 0.36, y, size * 0.48, YELLOW if up else RED_T, a, -90 if up else 90)
    return tag(img, x + size * 0.95, y, word, t, t0 + 0.04, kind="yellow" if up else "red", size=size, out=out)


def ring(lay, cx, cy, r, w, frac, color, a=1.0, start=-90):
    """Arc of a ring (frac 0-1 of the circle), drawn at double size and reduced for a clean edge."""
    if frac <= 0 or a <= 0:
        return
    R, Wd = s(r) * 2, s(w) * 2
    tile = Image.new("RGBA", (2 * R + 8, 2 * R + 8), (0, 0, 0, 0))
    ImageDraw.Draw(tile).arc([4, 4, 2 * R + 4, 2 * R + 4], start, start + 360 * min(frac, 1.0), fill=_rgba(color, a),
                             width=Wd)
    tile = tile.resize((tile.width // 2, tile.height // 2), Image.LANCZOS)
    comp(lay, tile, s(cx) - tile.width // 2, s(cy) - tile.height // 2)


def reason(lay, n, t, t0, x=150, y=250, anchor="l"):
    return tag(lay, x, y, f"कारण {n}", t, t0, kind="red", size=46, anchor=anchor)


# ------------------------------------------------------------------ r17: five costs (580.35 - 614.55)

R17 = (580.35, 614.55)
COST_CUT = [584.40, 588.50, 595.15, 602.80, 608.40, 611.95]


def strip(lay, cur, t, t_in):
    """Five small numbered squares: which cost we are on."""
    a = P(t, t_in, 0.3)
    if a <= 0:
        return
    d = _d(lay)
    sz, gap, y = 58, 18, 938
    x0 = 960 - (5 * sz + 4 * gap) / 2
    for i in range(5):
        x = x0 + i * (sz + gap)
        if i + 1 < cur:
            d.rectangle([s(x), s(y), s(x + sz), s(y + sz)], fill=_rgba(PAPER, 0.85 * a))
            fg = INK
        elif i + 1 == cur:
            d.rectangle([s(x), s(y), s(x + sz), s(y + sz)], fill=_rgba(RED, a))
            fg = WHITE
        else:
            d.rectangle([s(x), s(y), s(x + sz), s(y + sz)], fill=(255, 255, 255, int(14 * a)),
                        outline=(255, 255, 255, int(80 * a)), width=s(2))
            fg = GREY
        text(lay, (x + sz / 2, y + sz / 2 - 2), str(i + 1), font("serifb", 30), fg, "mm", alpha=a)


def r17_open(t):
    """580.35-584.4  'in short, land prices make the country pay in five ways'"""
    lt = t - R17[0]
    img = _bg(lt, 4.05, 0)
    lay = new_layer()
    tag(lay, 960, 300, "छोटकरीमा", t, 580.30, kind="paper", size=50, anchor="m")
    text(lay, (960, 430), "जग्गाको भाउले देशलाई", font("ne", 68), PAPER, "mm", alpha=P(t, 581.44, 0.25), stroke=0.6,
         shadow=0.8)
    keyword(lay, (960, 610), "५ तरिकाले", font("ne", 190), t, 582.52, stroke=2.5)
    text(lay, (960, 790), "मूल्य तिराइरहेको छ", font("nem", 56), PAPER, "mm", alpha=P(t, 583.44, 0.25), shadow=0.8)
    strip(lay, 0, t, 582.6)
    return finish(img, lay, lt, 4.05, z=0.03)


def _cost1(lay, t):
    x = 560
    for word, tt, face in (("सडक", 584.80, "ne"), ("अस्पताल", 585.32, "ne"), ("AIRPORT", 585.98, "caps")):
        b = tag(lay, x, 310, word, t, tt, kind="paper", face=face, size=60, stroke=0.6 if face == "ne" else 0)
        x = b[2] + 28
    text(lay, (560, 500), "PUBLIC PROJECT", font("caps", 160), PAPER, "lm", alpha=P(t, 586.66, 0.2), shadow=0.7)
    keyword(lay, (558, 710), "महँगो र ढिलो", font("ne", 164), t, 587.44, anchor="lm", stroke=2.5)


def _cost2(lay, t):
    x = 560
    for word, tt in (("FACTORY", 589.30), ("BUSINESS", 590.06), ("SKILL", 590.84)):
        b = tag(lay, x, 310, word, t, tt, kind="paper", face="caps", size=60, stroke=0)
        x = b[2] + 28
    text(lay, (564, 432), "मा जानुपर्ने पैसा", font("nem", 52), PAPER, "lm", alpha=P(t, 591.20, 0.2), shadow=0.8)
    a = P(t, 591.6, 0.2)
    if a > 0:
        d = _d(lay)
        for k in range(3):
            _tri(d, 630 + k * 190, 510, 22, RED_T, a * P(t, 591.6 + k * 0.06, 0.15), 90)
    tag(lay, 560, 630, "जग्गामा थुनिन्छ", t, 591.78, kind="red", size=104, stroke=1.2)
    tag(lay, 560, 812, "PRODUCTIVE INVESTMENT कम", t, 593.56, kind="yellow", size=60)


def _cost3(lay, t):
    d = _d(lay)
    base = 800
    hA = 170 + 310 * ease_io(P(t, 597.50, 1.3))
    pa, pb = P(t, 596.24, 0.3), P(t, 598.54, 0.3)
    bar(lay, 600, base, 210, hA, pa, PAPER)
    bar(lay, 930, base, 210, 170, pb, GREY)
    text(lay, (705, base + 44), "जग्गा हुने", font("ne", 40), PAPER, "mm", alpha=pa)
    text(lay, (1035, base + 44), "जग्गा नहुने", font("ne", 40), PAPER, "mm", alpha=pb)
    text(lay, (705, base - hA - 40), "सम्पत्ति आफैं बढ्छ", font("ne", 38), YELLOW, "mm", alpha=P(t, 597.74, 0.25),
         stroke=0.4, shadow=0.8)
    text(lay, (1035, base - 170 - 40), "झन् पछि पर्छ", font("ne", 38), PAPER, "mm", alpha=P(t, 599.40, 0.25),
         stroke=0.4, shadow=0.8)
    pg = ease_out(P(t, 600.26, 0.4))
    if pg > 0:
        x, y0, y1 = 1230, base - 480, base - 170
        ym = (y0 + y1) / 2
        _line(d, [(x, ym - (ym - y0) * pg), (x, ym + (y1 - ym) * pg)], RED_T, 6)
        _tri(d, x, ym - (ym - y0) * pg, 16, RED_T, 1, -90)
        _tri(d, x, ym + (y1 - ym) * pg, 16, RED_T, 1, 90)
        _dash(d, (1140, y0), (x + 30, y0), RED_T, 3, 0.8 * pg, 10, 8)
        _dash(d, (1140, y1), (x + 30, y1), RED_T, 3, 0.8 * pg, 10, 8)
    tag(lay, 1290, 425, "धनी–गरिबको खाडल", t, 600.26, kind="red", size=52)
    tag(lay, 1290, 535, "झन् फराकिलो", t, 602.00, kind="yellow", size=52)


def _cost4(lay, t):
    tag(lay, 560, 310, "युवा", t, 604.10, kind="paper", size=60)
    text(lay, (560, 470), "आफ्नै घर", font("ne", 112), PAPER, "lm", alpha=P(t, 605.50, 0.2), stroke=1, shadow=0.8)
    keyword(lay, (558, 690), "सपना मात्र", font("ne", 172), t, 606.44, anchor="lm", stroke=2)
    a = P(t, 605.50, 0.5)
    if a > 0:
        dream = 1 - 0.55 * P(t, 606.44, 0.6)
        house(_d(lay), 1530, 800, 440, PAPER, a * dream, 7, dashed=True)


def _city_rank():
    rk = {}
    cells = [(c, r) for c in range(14) for r in range(5)]
    cells.sort(key=lambda p: (math.hypot((p[0] - 2.4) * 0.8, p[1] - 2.2), (p[0] * 7 + p[1] * 3) % 5))
    for i, c in enumerate(cells):
        rk[c] = i
    return rk


_RANK = _city_rank()


def _cost5(lay, t):
    d = _d(lay)
    a = P(t, 608.56, 0.25)
    n = 6 + 40 * ease_io(clamp((t - 609.16) / 2.7))
    sz, gap, x0, y0 = 80, 9, 560, 262
    for (c, r), k in _RANK.items():
        ai = a * P(t, 608.56 + (c + r) * 0.012, 0.15)
        if ai <= 0:
            continue
        x, y = x0 + c * (sz + gap), y0 + r * (sz + gap)
        f = clamp(n - k) if t >= 609.16 else 0.0
        d.rectangle([s(x), s(y), s(x + sz), s(y + sz)], fill=_rgba(PAPER, 0.82 * ai))
        if f > 0:
            d.rectangle([s(x), s(y), s(x + sz), s(y + sz)], fill=_rgba(RED, f))
    b = tag(lay, 560, 800, "शहर फैलिँदै", t, 609.16, kind="red", size=56)
    b = tag(lay, b[2] + 70, 800, "खेतीयोग्य जमिन", t, 610.36, kind="paper", size=56)
    tag(lay, b[2] + 14, 800, "घट्दै", t, 611.36, kind="yellow", size=56)


def _cost_beat(n, body):
    t0, t1 = COST_CUT[n - 1], COST_CUT[n]

    def fn(t):
        lt = t - t0
        img = _bg(lt, t1 - t0, n % 2, rev=n % 2 == 0)
        lay = new_layer()
        title(lay, "जग्गाको भाउको मूल्य  ·  ५ तरिका", t, t0 - 1, face="ne", size=34)
        red_box(lay, 310, 500, str(n), t, t0, w=320, h=410, size=270)      # lands with the cut
        body(lay, t)
        strip(lay, n, t, t0 - 1)
        return finish(img, lay, lt, t1 - t0)
    return fn


def r17_twist(t):
    """611.95-614.55  'now the story takes its main twist'"""
    lt = t - 611.95
    img = _bg(lt, 2.6, 0, rev=True)
    lay = new_layer()
    tag(lay, 960, 330, "अब यो कहानीमा", t, 611.90, kind="paper", size=50, anchor="m")
    text(lay, (960, 470), "एउटा मुख्य", font("ne", 84), PAPER, "mm", alpha=P(t, 613.20, 0.2), stroke=0.8, shadow=0.8)
    keyword(lay, (960, 700), "TWIST", font("caps", 280), t, 613.90)
    return finish(img, lay, lt, 2.6, z=0.045)


# ------------------------------------------------------------------ r18: NRB brake (618.55 - 639.25)

R18 = (618.55, 639.25)


def r18_a(t):
    """618.55-621.0  'the first reason: Nepal Rastra Bank'"""
    lt = t - R18[0]
    img = _bg(lt, 2.45, 1)
    lay = new_layer()
    reason(lay, "१", t, 618.60, 960, 320, "m")
    text(lay, (960, 500), "NEPAL RASTRA BANK", font("caps", 132), PAPER, "mm", alpha=P(t, 619.80, 0.2), shadow=0.8)
    keyword(lay, (960, 710), "BRAKE", font("caps", 200), t, 620.40)
    return finish(img, lay, lt, 2.45, z=0.035)


def r18_b(t):
    """621.0-627.6  policy rate raised to 9.5 % around 2023 -> bank loans dearer"""
    lt = t - 621.0
    img = _bg(lt, 6.6, 0, rev=True)
    lay = new_layer()
    d = _d(lay)
    title(lay, "POLICY RATE  ·  2023", t, 620.7)
    x, y0, ppu = 400, 830, 56                      # gauge: 0-10 %
    pl = ease_out(P(t, 620.75, 0.5))
    if pl > 0:
        _line(d, [(x, y0), (x, y0 - 10 * ppu * pl)], PAPER, 3, 0.9)
        for v in range(0, 11, 2):
            if v * ppu <= 10 * ppu * pl + 1:
                _line(d, [(x - 22, y0 - v * ppu), (x, y0 - v * ppu)], PAPER, 3, 0.9)
                text(lay, (x - 40, y0 - v * ppu), f"{v}", font("serifb", 30), PAPER, "rm", alpha=pl)
        text(lay, (x - 40, y0 - 10 * ppu - 52), "%", font("serifb", 30), PAPER, "rm", alpha=pl)
    pr = ease_io(P(t, 622.10, 1.0))
    if pr > 0:
        v = 9.5 * pr
        d.rectangle([s(x + 30), s(y0 - v * ppu), s(x + 230), s(y0)], fill=RED + (255,))
        d.rectangle([s(x + 30), s(y0 - v * ppu), s(x + 230), s(y0 - v * ppu) + s(5)], fill=(255, 255, 255, 70))
        _dash(d, (x + 230, y0 - 9.5 * ppu), (930, y0 - 9.5 * ppu), RED_T, 3, P(t, 623.0, 0.2), 12, 9)
    tag(lay, 985, 300, "2023 तिर", t, 621.22, kind="paper", size=46)
    red_box(lay, 1305, 480, "9.5%", t, 623.00, w=640, h=260, size=170)
    text(lay, (989, 680), "POLICY RATE बढाइयो", font("ne", 46), PAPER, "lm", alpha=P(t, 623.9, 0.25), stroke=0.5,
         shadow=0.8)
    tag(lay, 985, 790, "LOAN को ब्याज महँगो", t, 625.70, kind="yellow", size=52)
    return finish(img, lay, lt, 6.6)


def r18_c(t):
    """627.6-633.7  real-estate lending capped at 25 % of a bank's total loans"""
    lt = t - 627.6
    img = _bg(lt, 6.1, 1)
    lay = new_layer()
    title(lay, "REAL ESTATE LENDING  ·  LIMIT", t, 627.3)
    cx, cy, r, w = 560, 560, 270, 74
    ring(lay, cx, cy, r, w, ease_io(P(t, 627.25, 0.8)), (255, 255, 255), 0.13)
    ring(lay, cx, cy, r, w, 0.25 * ease_out(P(t, 631.50, 0.7)), RED)
    text(lay, (cx, cy - 8), "25%", font("serif", 150), PAPER, "mm", alpha=P(t, 631.50, 0.2), shadow=0.6)
    text(lay, (cx, cy + 92), "कुल LOAN को", font("nem", 38), PAPER, "mm", alpha=P(t, 632.30, 0.25))
    text(lay, (cx, cy - 122), "बैंकको कुल LOAN", font("nem", 32), GREY, "mm",
         alpha=P(t, 628.9, 0.3) * (1 - P(t, 631.3, 0.2)))
    tag(lay, 1010, 380, "REAL ESTATE मा दिने LOAN", t, 628.60, kind="paper", size=48)
    text(lay, (1014, 520), "कुल LOAN को", font("ne", 60), PAPER, "lm", alpha=P(t, 632.30, 0.25), stroke=0.6,
         shadow=0.8)
    keyword(lay, (1010, 650), "यतिमै सीमित", font("ne", 124), t, 632.80, anchor="lm", stroke=2)
    return finish(img, lay, lt, 6.1)


def _loop_ring(lay, cx, cy, r, col, ccw):
    """Five arcs between the five nodes; the arrow head sits at the end the flow runs towards."""
    q = 2
    R = s(r) * q
    m = s(40) * q
    tile = Image.new("RGBA", (2 * R + 2 * m, 2 * R + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    c = R + m
    for i in range(5):
        a0 = -90 + i * 72 + 15
        a1 = a0 + 42
        d.arc([m, m, 2 * R + m, 2 * R + m], a0, a1, fill=col + (255,), width=s(9) * q)
        ah = math.radians(a0 if ccw else a1)
        hx, hy = c + R * math.cos(ah), c + R * math.sin(ah)
        tang = ah + (-math.pi / 2 if ccw else math.pi / 2)
        hr = s(22) * q
        d.polygon([(hx + hr * math.cos(tang + k), hy + hr * math.sin(tang + k)) for k in (0, 2.45, -2.45)],
                  fill=col + (255,))
    tile = tile.resize((tile.width // q, tile.height // q), Image.LANCZOS)
    comp(lay, tile, s(cx) - tile.width // 2, s(cy) - tile.height // 2)


def r18_d(t):
    """633.7-639.25  result: the section-5 loop starts turning backwards"""
    lt = t - 633.7
    img = _bg(lt, 5.55, 0)
    lay = new_layer()
    title(lay, "परिणाम", t, 633.4, face="ne", size=36)
    cx, cy, r = 560, 570, 270
    T = 636.44
    back = t >= T
    ang = -90 + 70 * (min(t, T) - 634.0) - 110 * max(0.0, t - T)          # the dot that runs round the loop
    a = P(t, 633.55, 0.2)
    if a > 0:
        ring_l = new_layer()
        _loop_ring(ring_l, cx, cy, r, RED_T if back else PAPER, back)
        d = _d(ring_l)
        dx, dy = cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang))
        glow = Image.new("RGBA", (s(120), s(120)), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([s(38), s(38), s(82), s(82)], fill=YELLOW + (255,))
        glow = glow.filter(ImageFilter.GaussianBlur(s(10)))
        ImageDraw.Draw(glow).ellipse([s(46), s(46), s(74), s(74)], fill=YELLOW + (255,))
        comp(ring_l, glow, s(dx) - s(60), s(dy) - s(60))
        for i in range(5):
            ang = math.radians(-90 + i * 72)
            x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
            d.rectangle([s(x - 30), s(y - 30), s(x + 30), s(y + 30)], fill=PAPER + (255,))
            text(ring_l, (x, y - 2), str(i + 1), font("serifb", 32), INK, "mm")
        comp(lay, fade(ring_l, a), 0, 0)
        text(lay, (cx, cy - 26), "LOOP", font("caps", 96), PAPER, "mm", alpha=a, shadow=0.6)
        text(lay, (cx, cy + 50), "SECTION 5", font("capsm", 28), GREY, "mm", alpha=a * P(t, 634.8, 0.25), track=5)
    tag(lay, 1010, 380, "SECTION 5 को LOOP", t, 634.80, kind="paper", size=46)
    keyword(lay, (1008, 520), "उल्टो घुम्यो", font("ne", 124), t, T, anchor="lm", stroke=2)
    tag(lay, 1010, 690, "LOAN महँगो", t, 637.34, kind="red", size=48)
    tag(lay, 1010, 790, "मान्छेसँग पैसा कम", t, 638.40, kind="red", size=48)
    return finish(img, lay, lt, 5.55)


# ------------------------------------------------------------------ r19: plotting ban ... solutions? (641.35 - 693.8)

R19 = (641.35, 693.8)
_sheet = {}


def _paper_sheet(w, h):
    key = (w, h, C.K)
    if key not in _sheet:
        rng = np.random.default_rng(5)
        tone = np.array(PAPER, np.float32) * (1 + C.fractal(s(w), s(h), 9, (90, 24, 4), 0.7) * 0.06)[..., None]
        tone += rng.normal(0, 2.0, (s(h), s(w), 1))
        _sheet[key] = Image.fromarray(np.clip(tone, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return _sheet[key].copy()


def r19_a(t):
    """641.35-649.6  second reason: the government stopped plotting (splitting big land into small lots)"""
    lt = t - R19[0]
    img = _bg(lt, 8.25, 1, rev=True)
    lay = new_layer()
    reason(lay, "२", t, 641.25, 150, 250)
    text(lay, (150, 400), "PLOTTING मा", font("ne", 84), PAPER, "lm", alpha=P(t, 642.48, 0.2), stroke=0.8, shadow=0.8)
    keyword(lay, (148, 550), "प्रतिबन्ध", font("ne", 140), t, 643.02, anchor="lm", stroke=2)
    tag(lay, 150, 720, "कित्ताकाट", t, 644.42, kind="paper", size=50)
    text(lay, (154, 810), "ठूलो जग्गा, साना PLOT मा टुक्रा", font("nem", 38), PAPER, "lm", alpha=P(t, 645.42, 0.25),
         shadow=0.8)
    a = P(t, 642.55, 0.3)
    if a > 0:
        w, h = 760, 500
        sh = _paper_sheet(w, h)
        d = ImageDraw.Draw(sh)
        m = 46
        d.rectangle([s(m), s(m), s(w - m), s(h - m)], outline=INK + (255,), width=s(6))
        pc = P(t, 645.42, 1.6)
        if pc > 0:
            for i in range(1, 5):
                x = m + (w - 2 * m) * i / 5
                _dash(d, (x, m), (x, h - m), INK, 4, 0.9, 16, 10, p=clamp(pc * 1.4 - i * 0.08))
            for j in range(1, 3):
                y = m + (h - 2 * m) * j / 3
                _dash(d, (m, y), (w - m, y), INK, 4, 0.9, 16, 10, p=clamp(pc * 1.4 - 0.3 - j * 0.1))
        e = ease_out(a)
        sp = sh.rotate(-3.5 + (1 - e) * 5, Image.BICUBIC, expand=True)
        shd = Image.new("RGBA", sp.size, (0, 0, 0, 0))
        shd.putalpha(sp.getchannel("A").filter(ImageFilter.GaussianBlur(s(14))).point(lambda v: int(v * 0.6)))
        cx, cy = 1380, 520 - 40 * (1 - e)
        comp(lay, fade(shd, a), s(cx) - sp.width // 2 + s(8), s(cy) - sp.height // 2 + s(16))
        comp(lay, fade(sp, a), s(cx) - sp.width // 2, s(cy) - sp.height // 2)
    stamp(lay, 1380, 520, "रोकियो", t, 647.64, angle=-9, size=130)
    tag(lay, 1380, 870, "PLOTTING BUSINESS ठप्प", t, 648.06, kind="red", size=46, anchor="m")
    return finish(img, lay, lt, 8.25)


def r19_b(t):
    """649.6-655.25  land deals fell across the country, and so did the state's revenue (Kantipur headline)"""
    lt = t - 649.6
    img = bg_desk(lt, 5.65)
    lay = new_layer()
    sp = clip("kantipur_declining.jpg", (160, 76, 640, 300), 900, mark=(172, 168, 340, 212), seed=3)
    clipping(lay, sp, 600, 500, 900, t, 649.45, angle=2.2, sweep=651.0, sweep_d=0.5)
    lay = push(lay, 1 + 0.03 * clamp(lt / 5.65), 600, 500)
    tag(lay, 1160, 330, "देशभर जग्गा कारोबार", t, 649.90, kind="paper", size=46)
    dir_tag(lay, 1160, 425, "घट्यो", t, 651.26, up=False, size=50)
    tag(lay, 1160, 610, "सरकारको राजस्व", t, 653.02, kind="paper", size=46)
    dir_tag(lay, 1160, 705, "घट्यो", t, 654.00, up=False, size=50)
    credit(lay, "KANTIPUR  ·  SOURCE: FISCAL NEPAL, OCT 2025")
    img.alpha_composite(lay)
    return img


def r19_c(t):
    """655.25-660.3  third reason, the simplest: prices rose so far that buyers disappeared"""
    lt = t - 655.25
    img = _bg(lt, 5.05, 0)
    lay = new_layer()
    d = _d(lay)
    reason(lay, "३", t, 655.02, 150, 250)
    text(lay, (430, 250), "सबैभन्दा सरल", font("ne", 54), PAPER, "lm", alpha=P(t, 655.50, 0.2), stroke=0.5, shadow=0.8)
    base = 860
    pb = P(t, 656.38, 1.2)
    bar(lay, 190, base, 200, 480, pb, RED)
    text(lay, (290, base + 44), "भाउ", font("ne", 42), PAPER, "mm", alpha=P(t, 656.38, 0.25))
    if pb > 0.2:
        _tri(d, 470, base - 480 * ease_out(pb) + 20, 30, RED_T, clamp(pb * 2), -90)
        _line(d, [(470, base - 480 * ease_out(pb) + 40), (470, base - 40)], RED_T, 8, clamp(pb * 2))
    ap = P(t, 655.45, 0.3)
    k = 0
    for r_ in range(2):
        for c_ in range(8):
            x, y = 700 + c_ * 138, 520 + r_ * 230
            keep = k in (3, 12)
            gone = 0.0 if keep else P(t, 657.86 + ((k * 5) % 16) * 0.055, 0.25)
            person(d, x, y, 180, PAPER if (keep or gone < 1) else GREY, ap * (1 - 0.86 * gone))
            k += 1
    tag(lay, 1183, 258, "किन्ने मान्छे", t, 655.60, kind="paper", size=46, anchor="m")
    b = tag(lay, 700 - 69, 850, "किन्ने मान्छे नै घटे", t, 658.20, kind="red", size=54)
    tag(lay, b[2] + 40, 850, "बजार थामियो", t, 659.72, kind="yellow", size=54)
    return finish(img, lay, lt, 5.05)


def r20_a(t):
    """660.3-666.0  fourth reason: banks began auctioning collateral"""
    lt = t - 660.3
    img = _bg(lt, 5.7, 1, rev=True)
    lay = new_layer()
    reason(lay, "४", t, 660.15, 150, 250)
    text(lay, (150, 410), "बैंकले धितो", font("ne", 90), PAPER, "lm", alpha=P(t, 661.18, 0.2), stroke=0.8, shadow=0.8)
    keyword(lay, (148, 590), "लिलाम", font("ne", 190), t, 662.04, anchor="lm", stroke=2.5)
    a = P(t, 661.74, 0.35)
    if a > 0:
        d = _d(lay)
        plot(d, 1400, 790, 560, PAPER, a * 0.9, 6)
        house(d, 1400, 690, 250, PAPER, a, 7)
    tag(lay, 1400, 300, "LOAN तिर्न नसक्नेको जग्गा", t, 662.94, kind="paper", size=46, anchor="m")
    stamp(lay, 1400, 600, "लिलाममा", t, 665.32, angle=-8, size=110)
    credit(lay, "SOURCE: BIZNESS NEWS")
    return finish(img, lay, lt, 5.7)


def r20_b(t):
    """666.0-676.4  put up below market price, and still nobody bought: demand had dried up"""
    lt = t - 666.0
    img = _bg(lt, 10.4, 0)
    lay = new_layer()
    d = _d(lay)
    title(lay, "लिलामको भाउ", t, 665.7, face="ne", size=36)
    base = 820
    _line(d, [(170, base), (750, base)], PAPER, 3, 0.6)
    for bx, bh in ((210, 440), (510, 280)):                 # empty outlines first, so the cut never lands on nothing
        d.rectangle([s(bx), s(base - bh), s(bx + 200), s(base)], fill=(255, 255, 255, 12), outline=(255, 255, 255, 60),
                    width=s(2))
    p1, p2 = P(t, 666.60, 0.5), P(t, 667.38, 0.5)
    bar(lay, 210, base, 200, 440, p1, PAPER)
    bar(lay, 510, base, 200, 280, p2, RED)
    text(lay, (310, base + 46), "बजार भाउ", font("ne", 40), PAPER, "mm", alpha=P(t, 666.60, 0.25))
    text(lay, (610, base + 46), "लिलामको भाउ", font("ne", 40), PAPER, "mm", alpha=P(t, 667.38, 0.25))
    if p2 > 0.6:
        _dash(d, (410, base - 440), (760, base - 440), PAPER, 3, 0.7, 12, 9, p=P(t, 667.7, 0.3))
    tag(lay, 610, base - 280 - 56, "सस्तोमा", t, 667.50, kind="yellow", size=44, anchor="m")
    text(lay, (964, 310), "तर अचम्मको कुरा", font("nem", 46), PAPER, "lm", alpha=P(t, 668.54, 0.25), shadow=0.8)
    text(lay, (962, 430), "सस्तोमा पनि", font("ne", 84), PAPER, "lm", alpha=P(t, 669.26, 0.2), stroke=0.8, shadow=0.8)
    keyword(lay, (960, 580), "किन्ने मान्छे भेटिएनन्", font("ne", 96), t, 670.36, color=RED_T, anchor="lm", stroke=1.5)
    tag(lay, 960, 730, "बजारमा DEMAND सुक्यो", t, 672.50, kind="yellow", size=50)
    tag(lay, 960, 850, "तर कथा यहीँ सकिँदैन", t, 674.90, kind="paper", size=46)
    credit(lay, "SOURCE: BIZNESS NEWS")
    return finish(img, lay, lt, 10.4)


def r21_a(t):
    """676.4-685.9  Sept 2026, The Kathmandu Post: signs of recovery; bank credit and deals rising again"""
    lt = t - 676.4
    img = bg_desk(lt, 9.5, 1.06, 1.0, dx=14, dy=10)
    lay = new_layer()
    sp = clip("kpost_recovery.jpg", (25, 205, 520, 368), 1010, mark=(41, 276, 166, 309), seed=21)
    clipping(lay, sp, 620, 520, 1010, t, 676.25, angle=-2.0, sweep=680.84, sweep_d=0.5)
    lay = push(lay, 1 + 0.03 * clamp(lt / 9.5), 620, 520)
    tag(lay, 110, 200, "SEPT 2026  ·  THE KATHMANDU POST", t, 676.45, kind="paper", face="caps", size=40, stroke=0)
    tag(lay, 1240, 360, "BANK CREDIT", t, 681.74, kind="paper", face="caps", size=50, stroke=0)
    dir_tag(lay, 1240, 458, "बढ्दै", t, 682.68, up=True, size=50)
    tag(lay, 1240, 640, "कारोबार", t, 682.98, kind="paper", size=50)
    dir_tag(lay, 1240, 738, "फेरि बढ्दै", t, 683.56, up=True, size=50)
    credit(lay, "SOURCE: THE KATHMANDU POST, SEPT 2026")
    img.alpha_composite(lay)
    return img


def r21_b(t):
    """685.9-691.35  the true picture: 40 years uphill, the government braked, now everyone waits: up or down?"""
    lt = t - 685.9
    img = _bg(lt, 5.45, 1)
    lay = new_layer()
    d = _d(lay)
    title(lay, "अहिलेको सही तस्बिर", t, 685.6, face="ne", size=36)
    _line(d, [(170, 860), (170 + 1580 * ease_out(P(t, 685.5, 0.5)), 860)], PAPER, 3, 0.5)
    A, B, Cc = (200, 840), (1000, 380), (1300, 380)
    p = ease_io(P(t, 686.32, 1.1))
    if p > 0:
        e = (A[0] + (B[0] - A[0]) * p, A[1] + (B[1] - A[1]) * p)
        _line(d, [A, e], PAPER, 10)
        d.ellipse([s(e[0] - 9), s(e[1] - 9), s(e[0] + 9), s(e[1] + 9)], fill=PAPER + (255,))
    tag(lay, 300, 480, "४० वर्ष उकालो", t, 686.60, kind="paper", size=50)
    pb = ease_out(P(t, 688.06, 0.2))
    if pb > 0:
        d.rectangle([s(B[0] - 9), s(B[1] - 150 * pb), s(B[0] + 9), s(B[1] + 150 * pb)], fill=RED + (255,))
    tag(lay, 1000, 180, "सरकारको BRAKE", t, 688.06, kind="red", size=48, anchor="m")
    pf = ease_out(P(t, 688.40, 0.6))
    if pf > 0:
        _line(d, [B, (B[0] + (Cc[0] - B[0]) * pf, B[1])], PAPER, 10)
    text(lay, (1150, 440), "सबै पर्खिरहेका छन्", font("nem", 36), PAPER, "mm", alpha=P(t, 689.14, 0.25), shadow=0.8)
    pu, pd = P(t, 690.14, 0.35), P(t, 690.70, 0.35)
    if pu > 0:
        e = _dash(d, Cc, (1600, 220), YELLOW, 8, 1, 24, 14, p=ease_out(pu))
        _tri(d, e[0], e[1], 22, YELLOW, 1, math.degrees(math.atan2(220 - Cc[1], 1600 - Cc[0])))
    if pd > 0:
        e = _dash(d, Cc, (1600, 560), RED_T, 8, 1, 24, 14, p=ease_out(pd))
        _tri(d, e[0], e[1], 22, RED_T, 1, math.degrees(math.atan2(560 - Cc[1], 1600 - Cc[0])))
    tag(lay, 1500, 150, "फेरि उकालो?", t, 690.30, kind="yellow", size=48)
    tag(lay, 1500, 640, "कि ओरालो?", t, 690.84, kind="red", size=48)
    return finish(img, lay, lt, 5.45)


def r21_c(t):
    """691.35-693.8  'so what could the solution be?'"""
    lt = t - 691.35
    img = _bg(lt, 2.45, 0, rev=True)
    lay = new_layer()
    text(lay, (960, 350), "यसको", font("ne", 76), PAPER, "mm", alpha=P(t, 691.20, 0.2), stroke=0.7, shadow=0.8)
    keyword(lay, (960, 540), "समाधान?", font("ne", 220), t, 691.90, stroke=2.5)
    tag(lay, 960, 760, "के हुन सक्छ?", t, 692.28, kind="paper", size=56, anchor="m")
    return finish(img, lay, lt, 2.45, z=0.04)


# ------------------------------------------------------------------ r22: possible fixes (702.3 - 725.15)

R22 = (702.3, 725.15)
FIX = [  # (card lands, outcome lands, icon, label lines, outcome lines)
    (702.30, 702.80, plot, ("धेरै जग्गा होल्ड", "गर्नेलाई बढी TAX"), ("होल्ड गरेर राख्न", "महँगो परोस्")),
    (703.94, 707.90, factory, ("उत्पादनमा लगानी", "गर्नेलाई INCENTIVE"), ("पैसा माटोबाट", "काममा जाओस्")),
    (710.64, 714.00, house, ("AFFORDABLE", "HOUSING SCHEME"), ("जागिरेले पनि", "घर किन्न सकोस्")),
    (716.50, 720.00, bank, ("बैंकको COLLATERAL", "नियम कडा"), ("LOAN: भाउमा होइन,", "तिर्ने क्षमतामा")),
]


def r22(t):
    lt = t - R22[0]
    img = _bg(lt, 22.85, 1)
    lay = new_layer()
    title(lay, "सम्भावित उपाय  ·  बहसका लागि", t, 701.9, face="ne", size=36)
    cw, ch, gap, y0 = 432, 640, 22, 172
    x0 = 960 - (4 * cw + 3 * gap) / 2
    back = P(t, 724.0, 0.3)
    for i, (tin, tsub, icon, lab, sub) in enumerate(FIX):
        a = P(t, tin, 0.25) if i else 1.0
        if a <= 0:
            continue
        dim = 1 - 0.34 * (P(t, FIX[i + 1][0], 0.3) if i < 3 else 0.0) * (1 - back)
        x = x0 + i * (cw + gap)
        soft_card(lay, (x, y0, x + cw, y0 + ch), alpha=0.9, a=a)
        tile = Image.new("RGBA", (s(cw), s(ch)), (0, 0, 0, 0))
        d = ImageDraw.Draw(tile)
        d.rectangle([s(16), 0, s(cw - 16), s(6)], fill=RED + (255,))
        d.rectangle([s(26), s(34), s(100), s(108)], fill=RED + (255,))
        text(tile, (63, 69), str(i + 1), font("serifb", 48), WHITE, "mm")
        icon(d, cw / 2 + 34, 262, 216 if icon is not plot else 236, PAPER, 0.95, 7)
        text(tile, (cw / 2, 356), lab[0], font("ne", 42), PAPER, "mm", stroke=0.4)
        text(tile, (cw / 2, 414), lab[1], font("ne", 42), PAPER, "mm", stroke=0.4)
        ps = P(t, tsub, 0.25)
        if ps > 0:
            d.line([s(60), s(476), s(60 + (cw - 120) * ease_out(ps)), s(476)], fill=(255, 255, 255, 70), width=s(2))
            text(tile, (cw / 2, 526), sub[0], font("ne", 38), YELLOW, "mm", alpha=ps)
            text(tile, (cw / 2, 580), sub[1], font("ne", 38), YELLOW, "mm", alpha=ps)
        comp(lay, fade(tile, a * dim), s(x), s(y0) - int(s(18) * (1 - ease_out(a))))
    tag(lay, 960, 905, "तपाईंलाई कुन ठीक लाग्छ?", t, 724.00, kind="yellow", size=56, anchor="m")
    return finish(img, lay, lt, 22.85, z=0.02)


# ------------------------------------------------------------------ speaker on camera

def cam_stall(img, t):
    # 614.55-618.55  "the price that rose for 40 years suddenly stalled. But why?"
    tag(img, 1300, 330, "अचानक थामियो", t, 617.04, kind="red", size=46, out=618.40)


def cam_rate(img, t):
    # 639.25-641.35  "... and after that the price stalls"
    tag(img, 1300, 330, "भाउ थामियो", t, 640.10, kind="red", size=46, out=641.22)


def cam_options(img, t):
    # 693.8-702.3  "there are some options, only as an argument. First: more tax on whoever holds a lot of land"
    tag(img, 1300, 330, "विकल्प — बहसका लागि", t, 693.95, kind="paper", size=42, out=695.70)
    tag(img, 1300, 290, "उपाय १", t, 695.84, kind="paper", size=44, out=702.15)
    tag(img, 1300, 380, "जग्गा होल्ड गर्नेलाई बढी TAX", t, 697.28, kind="red", size=40, out=702.15)


def cam_close(img, t):
    # 725.15-729.1  "which of these seems right to you? write it in the comments"
    tag(img, 1300, 290, "तपाईंलाई कुन ठीक लाग्छ?", t, 725.30, kind="yellow", size=42, out=729.05)
    tag(img, 1300, 380, "COMMENT मा लेख्नुस्", t, 727.60, kind="paper", size=42, out=729.05)
    # 729.1-738.3  "Kathmandu's land price was not pushed up by people living here but by money earned abroad"
    tag(img, 1300, 290, "भाउ कसले बढायो?", t, 730.40, kind="paper", size=44, out=738.20)
    tag(img, 1300, 380, "विदेशबाट आएको कमाइ", t, 733.92, kind="red", size=44, out=738.20)
    # 747.3-750.4  "how did you find today's video? tell me in the comments"
    tag(img, 1300, 330, "VIDEO कस्तो लाग्यो?", t, 747.50, kind="paper", size=44, out=750.40)


# ------------------------------------------------------------------ outro card

OUTRO_D = 5.5
SOURCES = "SOURCES:  KATMANDU JOURNAL  ·  REPUBLICA  ·  THE KATHMANDU POST  ·  NEPALI TIMES  ·  KANTIPUR  ·  " \
          "FISCAL NEPAL  ·  BIZNESS NEWS"


def outro(lt):
    img = _bg(lt, OUTRO_D, 0, rev=True)
    lay = new_layer()
    title(lay, "HUNGRY MIND", lt, 0.1, track=9)
    tag(lay, 960, 290, "हेर्नुभएकोमा धन्यवाद", lt, 0.25, kind="paper", size=50, anchor="m")
    keyword(lay, (960, 480), "भाउ फेरि उकालो, कि ओरालो?", font("ne", 108), lt, 0.80, stroke=1.5)
    text(lay, (960, 640), "COMMENT मा लेख्नुस्", font("nem", 48), PAPER, "mm", alpha=P(lt, 1.5, 0.25), shadow=0.8)
    tag(lay, 960, 780, "SUBSCRIBE", lt, 2.1, kind="red", face="caps", size=60, anchor="m", stroke=0)
    text(lay, (960, 985), SOURCES, font("capsm", 20), (220, 214, 204), "mm", alpha=0.8 * P(lt, 2.7, 0.4), track=2)
    img = finish(img, lay, lt, OUTRO_D, z=0.03).convert("RGB")
    k = clamp((lt - (OUTRO_D - 0.6)) / 0.5)
    if k > 0:
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), k)
    return img


OUTRO_SFX = [(0.0, "swish"), (0.25, "swish"), (0.8, "hit"), (2.1, "tick")]


# ------------------------------------------------------------------ exports

_r17 = switch([(R17[0], r17_open)] + [(COST_CUT[i], _cost_beat(i + 1, b)) for i, b in
                                       enumerate((_cost1, _cost2, _cost3, _cost4, _cost5))] + [(611.95, r17_twist)])
_r18 = switch([(R18[0], r18_a), (621.0, r18_b), (627.6, r18_c), (633.7, r18_d)])
_r19 = switch([(R19[0], r19_a), (649.6, r19_b), (655.25, r19_c), (660.3, r20_a), (666.0, r20_b), (676.4, r21_a),
               (685.9, r21_b), (691.35, r21_c)])

COVERS = [(R17[0], R17[1], _r17, "r17_five_costs"), (R18[0], R18[1], _r18, "r18_nrb_brake"),
          (R19[0], R19[1], _r19, "r19_plotting_ban"), (R22[0], R22[1], r22, "r22_solutions")]
CAMS = [(614.55, 618.55, cam_stall), (639.25, 641.35, cam_rate), (693.8, 702.3, cam_options),
        (725.15, 758.3, cam_close)]
SFX = [
    # r17
    (580.48, "swish"), (582.52, "hit"), (584.42, "thump"), (584.80, "tick"), (585.32, "tick"), (585.98, "tick"),
    (587.44, "swish"), (588.52, "thump"), (589.30, "tick"), (590.06, "tick"), (590.84, "tick"), (591.78, "slide"),
    (593.56, "swish"), (595.17, "thump"), (597.50, "slide"), (600.26, "swish"), (602.00, "tick"),
    (602.82, "thump"), (604.10, "swish"), (606.44, "hit"), (608.42, "thump"), (609.16, "tickrun:2.4"),
    (611.36, "swish"), (612.04, "swish"), (613.05, "riser"), (613.90, "hit"),
    # camera, r18
    (617.04, "swish"), (618.55, "flash"), (618.86, "swish"), (620.40, "hit"), (621.22, "swish"), (622.10, "slide"),
    (623.00, "hit"), (625.70, "swish"), (628.60, "swish"), (631.50, "thump"), (632.80, "swish"), (634.80, "swish"),
    (636.44, "whoosh"), (637.34, "tick"), (638.40, "tick"), (640.10, "swish"),
    # r19 - r21
    (641.66, "swish"), (643.02, "thump"), (643.40, "paper"), (645.42, "pen"), (647.64, "hit"), (648.06, "swish"),
    (649.6, "paper"), (651.00, "pen"), (651.26, "tick"), (653.02, "swish"), (654.00, "tick"),
    (655.02, "swish"), (656.38, "slide"), (657.86, "tickrun:0.9"), (658.20, "swish"), (659.72, "tick"),
    (660.40, "swish"), (662.04, "hit"), (662.94, "swish"), (665.32, "thump"),
    (666.60, "slide"), (667.38, "slide"), (667.50, "tick"), (669.26, "swish"), (670.36, "hit"), (672.50, "swish"),
    (674.90, "swish"), (676.4, "paper"), (680.84, "pen"), (681.74, "swish"), (682.68, "tick"), (682.98, "swish"),
    (683.56, "tick"), (686.32, "slide"), (688.06, "thump"), (690.14, "swish"), (690.70, "swish"), (691.90, "hit"),
    # camera, r22, closing
    (693.95, "swish"), (695.84, "tick"), (697.28, "swish"), (702.80, "tick"), (703.94, "thump"), (707.90, "tick"),
    (710.64, "thump"), (714.00, "tick"), (716.50, "thump"), (720.00, "tick"), (724.00, "swish"),
    (725.30, "swish"), (727.60, "tick"), (730.40, "swish"), (733.92, "swish"), (747.50, "swish"),
]
LEAKS = [618.55]
SHEET = [580.9, 582.2, 583.9, 584.7, 586.3, 587.2, 588.3, 589.0, 591.0, 592.6, 594.6, 596.0, 598.3, 600.0, 602.5,
         603.4, 605.9, 607.6, 608.8, 610.0, 611.7, 612.6, 614.3, 617.6, 618.6, 619.2, 620.8, 621.6, 622.6, 624.5,
         627.2, 628.3, 630.6, 632.0, 633.4, 634.4, 636.2, 637.0, 639.0, 640.8, 642.0, 643.3, 645.0, 646.6, 648.9,
         649.9, 651.6, 654.8, 655.8, 657.4, 658.6, 660.1, 661.6, 663.6, 665.8, 667.0, 668.0, 669.8, 671.2, 675.6,
         677.0, 679.4, 681.2, 683.0, 685.4, 686.9, 688.3, 689.8, 691.2, 692.6, 694.6, 698.0, 701.0, 702.5, 705.0,
         708.6, 711.6, 715.0, 718.0, 721.5, 724.6, 726.2, 728.3, 732.0, 736.0, 748.6]
