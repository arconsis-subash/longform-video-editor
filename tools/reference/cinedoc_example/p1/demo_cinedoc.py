"""45-second demo of the cinematic-documentary look on the land-price footage (base time 28.6 - 75.95 s).

Same footage, same words, same eye-timed cover (38.95 - 73.10) as plan.py's r1; only the graphics, transitions,
music and SFX change. The speaker's shots are not zoomed, cropped or blurred.

usage: demo_cinedoc.py still <t> [<t> ...]   -> stills in the scratch folder
       demo_cinedoc.py sheet                 -> contact sheet of every beat
       demo_cinedoc.py render                -> edited/demo_cinedoc.mp4 (1080p)
"""
import math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

REPO = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(REPO / "tools" / "reference"))
import cinedoc as C
from cinedoc import (W, H, s, P, clamp, ease_out, ease_io, font, text, tag, title, credit, keyword, comp, fade,
                     drift, push, grain, light_leak, soft_card, bar, pin, rrect, clipping_sprite, clipping,
                     BASE, RED, RED_T, YELLOW, PAPER, INK, DIM)

FPS = C.FPS = 24
PROJ = Path(__file__).resolve().parent.parent
SRC = str(PROJ / "base" / "p1_graded.mp4")
OUT = PROJ / "edited" / "demo_cinedoc.mp4"
ASSETS = Path(__file__).resolve().parent / "assets"
SCRATCH = Path("/private/tmp/claude-501/s/789136967218/scratchpad/demo")
SCRATCH.mkdir(parents=True, exist_ok=True)
GEO = str(Path.home() / "hungrymind-shorts/assets/ne_50m_countries.geojson")
# No music bed: the creator found the score misplaced in this demo (2026-12-10) and approved the look without it.
# To try a track again, set MUSIC to its path; BED_UNDER and MUSIC_ENV below then apply.
MUSIC = None
MUSIC_TRIED = str(Path.home() / "hungrymind-shorts/music/germany/Stake Out - Alex Jones _ Xander Jones.mp3")

T0, T1 = 28.60, 75.95
COVER = (38.95, 73.10)          # eye-timed edges of the reading stretch (plan.py EDGES r1)
KTM, CMB = (85.32, 27.72), (79.86, 6.93)
BEI, SHA, HKG = (116.40, 39.90), (121.47, 31.23), (114.17, 22.32)

_map = None


def MAP():
    global _map
    if _map is None:
        _map = C.GeoMap(GEO, 40, 150, -5, 52, ppd=72, cache=SCRATCH / "map_v2.png")
    return _map


_blur = None


def blurmap():
    """Out-of-focus, dark copy of the Nepal map: the shared backdrop for chart beats."""
    global _blur
    if _blur is None:
        img, proj = MAP().frame(84.0, 24.0, 44)
        img = img.convert("RGB").filter(ImageFilter.GaussianBlur(s(16)))
        a = np.asarray(img, np.float32) * 0.5
        w, h = int(W * C.K * 1.08), int(H * C.K * 1.08)
        big = Image.fromarray(a.astype(np.uint8), "RGB").resize((w, h), Image.BICUBIC)
        b = np.asarray(big, np.float32) * C.vignette_mask(w, h, 0.45)
        _blur = Image.fromarray(b.astype(np.uint8), "RGB")
    return _blur


def new_layer():
    return Image.new("RGBA", (W * C.K, H * C.K), (0, 0, 0, 0))


def map_labels(img, proj, a=0.55):
    for name, lon, lat in (("INDIA", 78.5, 21.5), ("CHINA", 101, 35.5), ("SRI LANKA", 83.6, 7.6)):
        x, y = proj(lon, lat)
        if 60 < x < W - 60 and 60 < y < H - 60:
            text(img, (x, y), name, font("capsm", 24), DIM, "mm", alpha=a, track=9)


# ------------------------------------------------------------------ speaker on camera

def cam_overlays(img, t):
    # 29.3-35.6  "prices climbed for years, suddenly stalled, but started rising again"
    a = P(t, 29.3, 0.25) * (1 - P(t, 35.4, 0.25))
    if a > 0:
        lay = new_layer()
        soft_card(lay, (1290, 160, 1850, 520), alpha=0.88)
        d = ImageDraw.Draw(lay)
        for gy in (250, 340, 430):
            d.line([s(1325), s(gy), s(1815), s(gy)], fill=(255, 255, 255, 22), width=s(2))
        d.line([s(1325), s(480), s(1815), s(480)], fill=(255, 255, 255, 70), width=s(2))
        p0, p1, p2, p3 = (1340, 455), (1560, 330), (1690, 330), (1800, 222)

        def seg(a_, b_, p, col):
            if p <= 0:
                return
            e = (a_[0] + (b_[0] - a_[0]) * p, a_[1] + (b_[1] - a_[1]) * p)
            d.line([s(a_[0]), s(a_[1]), s(e[0]), s(e[1])], fill=col + (255,), width=s(8))
            d.ellipse([s(e[0] - 4), s(e[1] - 4), s(e[0] + 4), s(e[1] + 4)], fill=col + (255,))
            return e
        seg(p0, p1, P(t, 29.56, 2.2), PAPER)
        seg(p1, p2, P(t, 32.12, 1.2), PAPER)
        e = seg(p2, p3, ease_out(P(t, 34.1, 0.8)), RED_T)
        if e and P(t, 34.1, 0.8) > 0.15:
            ang = math.atan2(p3[1] - p2[1], p3[0] - p2[0])
            hx, hy = e[0] + 10 * math.cos(ang), e[1] + 10 * math.sin(ang)
            pts = [(hx + 26 * math.cos(ang + k), hy + 26 * math.sin(ang + k)) for k in (0, 2.5, -2.5)]
            d.polygon([(s(x), s(y)) for x, y in pts], fill=RED_T + (255,))
        text(lay, (1625, 350), "थामियो", font("nem", 32), PAPER, "ma", alpha=P(t, 32.86, 0.25))
        text(lay, (1745, 205), "फेरि बढ्दै", font("ne", 34), YELLOW, "ra", alpha=P(t, 34.3, 0.25), stroke=0.5)
        comp(img, fade(lay, a), 0, 0)
        if a > 0.6:
            tag(img, 1268, 160, "घरको भाउ", t, 29.4, kind="paper", size=38, out=35.35)
    # 36.2-38.6
    tag(img, 1300, 330, "PATTERN कसरी बन्यो?", t, 36.2, kind="paper", size=40, out=38.55)
    # 74.0 - end
    tag(img, 1300, 330, "आजको मुख्य विषय", t, 74.0, kind="paper", size=42)


# ------------------------------------------------------------------ cover beats

def beat_a(t):
    """38.95-42.3  map: 'let's look at an international comparison ... in Kathmandu'"""
    p = ease_io((t - 38.95) / 3.35)
    img, proj = MAP().frame(88 - 2.4 * p, 24.6 + 2.7 * p, 40 + 18 * p)
    MAP().highlight(img, proj, "NPL", alpha=ease_out(P(t, 39.4, 0.45)))
    map_labels(img, proj)
    x, y = proj(83.6, 30.5)
    text(img, (x, y - 26), "NEPAL", font("caps", 46), PAPER, "ms", alpha=P(t, 39.6, 0.3), track=7)
    title(img, "INTERNATIONAL COMPARISON", t, 39.1)
    x, y = proj(*KTM)
    pin(img, x, y, t, 41.0)
    tag(img, x + 28, y + 2, "काठमाडौं", t, 41.05, kind="red", size=42)
    credit(img, "MAP: NATURAL EARTH")
    return img


def beat_b(t):
    """42.3-46.3  salary-year tiles: 'an average house costs 36.6 times the average income'"""
    lt = t - 42.3
    img = drift(blurmap(), lt, 4.0, 1.0, 1.05, dx=20)
    lay = new_layer()
    title(lay, "घरको भाउ  ÷  वार्षिक कमाइ", t, 42.4, face="ne", size=36)
    d = ImageDraw.Draw(lay)
    n = 36.6 * clamp((t - 43.3) / 1.25)
    x0, y0, sz, gap = 150, 340, 80, 14
    for i in range(37):
        a = P(t, 42.4 + i * 0.012, 0.15)
        if a <= 0:
            continue
        cx, cy = x0 + (i % 10) * (sz + gap), y0 + (i // 10) * (sz + gap)
        d.rectangle([s(cx), s(cy), s(cx + sz), s(cy + sz)], fill=(255, 255, 255, int(14 * a)),
                    outline=(255, 255, 255, int(70 * a)), width=s(2))
        f = clamp(n - i)
        if f > 0:
            d.rectangle([s(cx), s(cy), s(cx + sz * f), s(cy + sz)], fill=PAPER + (255,))
    al = P(t, 42.9, 0.3)
    if al > 0:
        d.rectangle([s(150), s(752), s(182), s(784)], fill=PAPER + (int(255 * al),))
        text(lay, (200, 768), "= १ वर्षको औसत कमाइ", font("nem", 32), PAPER, "lm", alpha=al * 0.85)
    pb = P(t, 43.3, 0.2)
    if pb > 0:
        e = ease_out(pb)
        box = Image.new("RGBA", (s(580), s(250)), RED + (255,))
        text(box, (290 / C.K * C.K, 118), "36.6×", font("serif", 150), (255, 250, 240), "mm")
        z = 1.14 - 0.14 * e
        bz = box.resize((int(box.width * z), int(box.height * z)), Image.BICUBIC)
        sh = Image.new("RGBA", (bz.width + s(80), bz.height + s(80)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([s(40), s(52), s(40) + bz.width, s(52) + bz.height], fill=(0, 0, 0, 150))
        comp(lay, fade(sh.filter(ImageFilter.GaussianBlur(s(16))), e), s(1490) - bz.width // 2 - s(40),
             s(465) - bz.height // 2 - s(40))
        comp(lay, fade(bz, clamp(pb * 2)), s(1490) - bz.width // 2, s(465) - bz.height // 2)
    text(lay, (1202, 652), "औसत income को", font("nem", 40), PAPER, "la", alpha=P(t, 44.6, 0.25), shadow=0.6)
    text(lay, (1200, 708), "३६.६ गुणा पैसा", font("ne", 58), PAPER, "la", alpha=P(t, 44.75, 0.25), stroke=0.6,
         shadow=0.6)
    credit(lay, "SOURCE: KATMANDU JOURNAL, OCT 2025")
    img.alpha_composite(push(lay, 1 + 0.022 * lt / 4.0))
    return img


CLIP = None


def beat_c(t):
    """46.3-48.6  the Republica headline on a desk: 'more than 36 years of full income'"""
    global CLIP
    if CLIP is None:
        CLIP = clipping_sprite(str(ASSETS / "republica_36years.jpg"), (162, 106, 612, 322), 1140, seed=3,
                               mark=(176, 213, 446, 252))
    lt = t - 46.3
    img = drift(C.wood_bg(), lt, 2.3, 1.0, 1.06, dy=-14)
    lay = new_layer()
    clipping(lay, CLIP, 930, 492, 1140, t, 46.3, angle=-2.4, sweep=46.72, sweep_d=0.55)
    lay = push(lay, 1 + 0.03 * clamp(lt / 2.3), 930, 500)
    tag(lay, 1010, 852, "३६ वर्षभन्दा बढीको पूरा कमाइ", t, 47.3, kind="red", size=46)
    credit(lay, "REPUBLICA")
    img.alpha_composite(lay)
    return img


def beat_d(t):
    """48.6-57.6  ratio ruler: under 3 affordable, over 5 severely unaffordable; then the scale pulls out to 36.6"""
    lt = t - 48.6
    img = drift(blurmap(), lt, 9.0, 1.05, 1.0, dx=-24)
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    title(lay, "PRICE-TO-INCOME RATIO", t, 48.7)
    zc = ease_io(P(t, 55.6, 0.9))
    ppu = 190 + (41 - 190) * zc
    X = lambda v: 180 + v * ppu
    y = 740
    right = 1840
    pl = ease_out(P(t, 48.7, 0.5))
    d.line([s(180), s(y), s(180 + (right - 180) * pl), s(y)], fill=PAPER + (230,), width=s(3))
    fnum = font("serifb", 28)
    for v in range(0, 41):
        x = X(v)
        if x > right or x > 180 + (right - 180) * pl:
            break
        major = v % 5 == 0
        a = 1.0 if major else clamp((ppu - 70) / 60)
        if a <= 0:
            continue
        d.line([s(x), s(y), s(x), s(y + (24 if major else 14))], fill=PAPER + (int(230 * a),), width=s(3))
        text(lay, (x, y + 56), str(v), fnum, PAPER, "mm", alpha=a * pl * (1.0 if major else 0.8))
    pa = ease_out(P(t, 49.6, 0.35))
    if pa > 0:
        d.rectangle([s(X(0)), s(y - 44), s(X(0) + (X(3) - X(0)) * pa), s(y - 10)], fill=PAPER + (255,))
    pr = ease_out(P(t, 52.8, 0.45))
    x5, xe = X(5), min(X(40), right)
    if pr > 0:
        d.rectangle([s(x5), s(y - 44), s(x5 + (xe - x5) * pr), s(y - 10)], fill=RED + (255,))
    fa = 1 - P(t, 55.6, 0.3)
    xa = (X(0) + X(3)) / 2
    text(lay, (xa, 505), "< 3", font("serif", 124), PAPER, "mm", alpha=P(t, 49.6, 0.25) * fa, shadow=0.5)
    text(lay, (xa, 622), "AFFORDABLE", font("caps", 46), PAPER, "mm", alpha=P(t, 51.5, 0.25) * fa, track=3)
    xr = (x5 + xe) / 2
    text(lay, (xr, 505), "> 5", font("serif", 124), RED_T, "mm", alpha=P(t, 52.8, 0.25), shadow=0.5)
    text(lay, (xr, 622), "SEVERELY UNAFFORDABLE", font("caps", 46), PAPER, "mm", alpha=P(t, 53.9, 0.25), track=3)
    pk = P(t, 56.7, 0.3)
    if pk > 0:
        xk = X(36.6)
        e = ease_out(pk)
        d.line([s(xk), s(y - 4), s(xk), s(y - 4 - 350 * e)], fill=YELLOW + (255,), width=s(5))
        d.ellipse([s(xk - 11), s(y - 11), s(xk + 11), s(y + 11)], fill=YELLOW + (255,))
        text(lay, (xk, 262 - 20 * (1 - e)), "36.6", font("serif", 112), YELLOW, "mm", alpha=pk, shadow=0.8,
             glow=YELLOW)
        tag(lay, xk, 360, "काठमाडौं", t, 56.78, kind="red", size=42, anchor="m")
    credit(lay, "SOURCE: KATMANDU JOURNAL, OCT 2025")
    img.alpha_composite(push(lay, 1 + 0.02 * clamp(lt / 9.0)))
    return img


CAM = [  # (time, lon, lat, ppd, whip-into-this-key?)
    (57.60, 80.0, 19.8, 30.5, False),
    (60.95, 80.0, 19.2, 32.5, False),
    (61.38, 117.0, 31.0, 34.0, True),
    (68.12, 118.2, 31.0, 36.0, False),
    (68.58, 89.5, 27.3, 58.0, True),
    (73.10, 89.3, 27.3, 61.5, False),
]


def cam(t):
    for (ta, loa, laa, pa, _), (tb, lob, lab, pb, whip) in zip(CAM, CAM[1:]):
        if ta <= t <= tb:
            p = (t - ta) / (tb - ta)
            if whip:
                e = ease_io(p)
                return loa + (lob - loa) * e, laa + (lab - laa) * e, pa + (pb - pa) * e - 5 * math.sin(math.pi * p), \
                    150 * math.sin(math.pi * p)
            return loa + (lob - loa) * p, laa + (lab - laa) * p, pa + (pb - pa) * p, 0
    return CAM[-1][1], CAM[-1][2], CAM[-1][3], 0


def bars(img, t, t1, h1, top1, tt1, t2, h2, top2, tt2, lab1, lab2, a, f1="ne", f2="ne"):
    """Price / income bar pair inside the right-hand card."""
    if a <= 0:
        return
    lay = new_layer()
    base = 800
    bar(lay, 1440, base, 140, h1, P(t, t1, 0.6), RED)
    bar(lay, 1650, base, 140, h2, P(t, t2, 0.6), PAPER)
    text(lay, (1510, base + 46), lab1, font(f1, 36), PAPER, "mm", alpha=P(t, t1, 0.25))
    text(lay, (1720, base + 46), lab2, font(f2, 36), PAPER, "mm", alpha=P(t, t2, 0.25))
    text(lay, (1510, base - h1 - 40), top1, font("ne", 36), RED_T, "mm", alpha=P(t, tt1, 0.25), stroke=0.4)
    text(lay, (1720, base - h2 - 40), top2, font("ne", 36), PAPER, "mm", alpha=P(t, tt2, 0.25), stroke=0.4)
    comp(img, fade(lay, a), 0, 0)


def beat_map(t):
    """57.6-73.1  Asia rank -> whip to Beijing / Shanghai / Hong Kong -> whip back to Nepal"""
    lon, lat, ppd, blur = cam(t)
    img, proj = MAP().frame(lon, lat, ppd, blur_x=blur)
    still = 1 - clamp(blur / 40)
    MAP().highlight(img, proj, "NPL", alpha=0.35 + 0.65 * still)
    if still > 0.5:
        map_labels(img, proj, 0.55 * still)
    kx, ky = proj(*KTM)
    # --- E: Asia rank
    aE = 1 - P(t, 60.8, 0.15)
    if aE > 0 and t < 61.0:
        lay = new_layer()
        title(lay, "ASIA  ·  HOUSING AFFORDABILITY", t, 57.7)
        pin(lay, kx, ky, t, 57.5)
        tag(lay, kx + 28, ky, "काठमाडौं", t, 57.62, kind="red", size=42)
        cx, cy = proj(*CMB)
        pin(lay, cx, cy, t, 58.5, color=(60, 56, 52))
        tag(lay, cx + 28, cy, "#1  COLOMBO", t, 58.55, kind="paper", face="caps", size=42, stroke=0)
        text(lay, (176, 420), "ASIA मा", font("ne", 62), PAPER, "la", alpha=P(t, 59.3, 0.2), stroke=0.6, shadow=0.9)
        keyword(lay, (168, 600), "#2", font("serif", 230), t, 59.3, anchor="lm")
        text(lay, (176, 745), "सबैभन्दा unaffordable शहर", font("nem", 40), PAPER, "la", alpha=P(t, 60.0, 0.25),
             shadow=0.9)
        comp(img, fade(lay, aE), 0, 0)
    # --- F: Beijing, Shanghai, Hong Kong
    aF = P(t, 61.3, 0.08) * (1 - P(t, 68.0, 0.12))
    if aF > 0:
        lay = new_layer()
        for (lo, la), name, tt in ((BEI, "BEIJING", 61.38), (SHA, "SHANGHAI", 62.34), (HKG, "HONG KONG", 62.92)):
            x, y = proj(lo, la)
            pin(lay, x, y, t, tt, color=(60, 56, 52))
            tag(lay, x + 28, y, name, t, tt + 0.05, kind="paper", face="caps", size=40, stroke=0)
        comp(img, fade(lay, aF), 0, 0)
    # --- right-hand card with the price / income bars (stays across the whip back to Nepal)
    ac = P(t, 64.3, 0.25)
    if ac > 0:
        soft_card(img, (1360, 250, 1850, 900), alpha=0.9, a=ac)
        gone = 1 - P(t, 67.95, 0.2)
        bars(img, t, 64.6, 400, "धेरै महँगो", 65.0, 66.6, 380, "उत्तिकै धेरै", 67.0, "घरको भाउ", "INCOME", gone,
             f2="caps")
        if gone > 0.5:
            tag(img, 1338, 250, "त्यहाँ", t, 64.35, kind="paper", size=38, out=67.9)
        back = P(t, 68.55, 0.1)
        bars(img, t, 69.1, 400, "उनीहरूको जस्तो", 69.5, 70.6, 40, "नेपालीको जस्तो", 70.9, "भाउ", "कमाइ", back)
        if back > 0:
            tag(img, 1338, 250, "हाम्रोमा", t, 68.6, kind="yellow", size=40)
    # --- G: back home
    if t >= 68.55:
        pin(img, kx, ky, t, 68.6)
        if t >= 68.65:
            ImageDraw.Draw(img).line([s(kx), s(ky), s(kx + 34), s(ky + 86)], fill=PAPER + (230,), width=s(3))
        tag(img, kx + 30, ky + 92, "काठमाडौं", t, 68.65, kind="red", size=42)
        keyword(img, (700, 810), "किन?", font("ne", 220), t, 72.4, stroke=2.5)
    credit(img, "MAP: NATURAL EARTH", alpha=still)
    return img


def cover(t):
    if t < 42.3:
        return beat_a(t)
    if t < 46.3:
        return beat_b(t)
    if t < 48.6:
        return beat_c(t)
    if t < 57.6:
        return beat_d(t)
    return beat_map(t)


def compose(base, t, i=0):
    """base: RGB 1080p camera frame (or None inside the cover). Returns the finished RGB frame."""
    if COVER[0] <= t < COVER[1]:
        frame = cover(t).convert("RGB")
    else:
        img = base.convert("RGBA")
        cam_overlays(img, t)
        frame = img.convert("RGB")
    frame = light_leak(frame, (t - (COVER[0] - 0.125)) / 0.30)     # section change: camera -> comparison
    return grain(frame, i)


# ------------------------------------------------------------------ sound

SFX = [
    (29.3, "swish"), (32.86, "tick"), (34.1, "slide"), (36.2, "swish"),
    (37.85, "riser"), (38.95, "flash"), (39.4, "thump"), (41.0, "tick"),
    (42.4, "swish"), (43.3, "hit"), (43.32, "tickrun:1.2"),
    (46.3, "paper"), (46.72, "pen"), (47.3, "swish"),
    (48.7, "swish"), (49.6, "tick"), (52.8, "thump"), (55.6, "whoosh"), (56.7, "hit"),
    (58.5, "tick"), (59.3, "thump"), (60.95, "whoosh"), (61.38, "tick"), (62.34, "tick"), (62.92, "tick"),
    (64.6, "slide"), (66.6, "slide"), (68.12, "whoosh"), (69.1, "slide"), (70.6, "tick"), (72.4, "hit"),
    (74.0, "swish"),
]
BED_UNDER = 16.0     # music this many dB under the speaking voice (reference: ~13, our old bed: 21)
MUSIC_ENV = [        # (base time, dB relative to the bed level); -99 = silence
    (28.6, -99), (29.5, 0), (37.6, 0), (38.95, 3.5), (40.2, 0.5), (42.45, 0), (43.05, -99),    # out before "36.6"
    (46.2, -99), (46.4, 0), (67.8, 0), (68.6, 2.0), (72.1, 2.0), (72.42, -99),                 # out on "why?"
    (73.2, -99), (73.6, -1.5), (75.0, -1.5), (75.95, -99),
]


def music_offset(mus, want):
    """Pick the track position whose biggest lift in energy lands `want` seconds after the start."""
    m = mus.mean(1)
    n = C.SR // 2
    e = 10 * np.log10(np.mean(m[:len(m) // n * n].reshape(-1, n) ** 2, 1) + 1e-9)
    best, at = -1e9, 0
    for k in range(int(want * 2) + 4, len(e) - int((T1 - T0 - want) * 2) - 8):
        lift = e[k:k + 6].mean() - e[k - 6:k].mean()
        if lift > best:
            best, at = lift, k
    return at / 2 - want, best


def build_audio(out_wav):
    dur = T1 - T0
    v = SCRATCH / "voice.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T0:.3f}", "-t", f"{dur:.3f}", "-i", SRC, "-vn", "-ac",
                    "1", "-ar", str(C.SR), str(v)], check=True)
    voice = C.read_wav(v)[:, 0]
    v_db = C.voice_level(voice)
    fx = C.mix_sfx([(t - T0, k) for t, k in SFX], dur, v_db)
    mix = (voice + fx[:len(voice)])[:, None] * np.ones((1, 2), np.float32)
    note = "no music"
    if MUSIC:
        mw = SCRATCH / "music.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", MUSIC, "-ac", "2", "-ar", str(C.SR), str(mw)],
                       check=True)
        mus = C.read_wav(mw)
        off, lift = music_offset(mus, COVER[0] - T0)
        seg = mus[int(off * C.SR):int(off * C.SR) + len(voice)]
        g = 10 ** ((v_db - BED_UNDER - C.rms_db(seg)) / 20)
        env = C.envelope([(t - T0, d) for t, d in MUSIC_ENV], dur)[:len(seg)]
        n = min(len(mix), len(seg), len(env))
        mix = mix[:n] + seg[:n] * (g * env[:n])[:, None]
        note = f"music from {off:.1f}s (lift {lift:.1f} dB at the section change), {BED_UNDER:.0f} dB under"
    pre = SCRATCH / "premix.wav"
    C.write_wav(pre, mix * 0.7)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(pre), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float(r.split("I:")[-1].split("LUFS")[0])
    gain = -16.0 - lufs
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.79:level=false", "-ar", str(C.SR), str(out_wav)],
                   check=True)
    print(f"voice {v_db:.1f} dBFS | {note} | premix {lufs:.1f} LUFS -> gain {gain:+.1f} dB")


# ------------------------------------------------------------------ render / stills

def cam_frame(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", SRC, "-frames:v", "1", "-vf",
                          f"scale={W * C.K}:{H * C.K}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return Image.frombuffer("RGB", (W * C.K, H * C.K), raw, "raw", "RGB", 0, 1)


def still(t):
    base = None if COVER[0] <= t < COVER[1] else cam_frame(t)
    return compose(base, t, int(t * FPS))


def render():
    dur = T1 - T0
    ow, oh = W * C.K, H * C.K
    tmp = SCRATCH / "demo_video.mp4"
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{T0:.3f}", "-t", f"{dur:.3f}", "-i", SRC, "-vf",
                            f"scale={ow}:{oh}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "23", "-preset", "slow",
                            "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    fs = ow * oh * 3
    n = int(round(dur * FPS))
    for i in range(n):
        raw = dec.stdout.read(fs)
        if len(raw) < fs:
            break
        t = T0 + i / FPS
        base = Image.frombuffer("RGB", (ow, oh), raw, "raw", "RGB", 0, 1)
        enc.stdin.write(compose(base, t, i).tobytes())
        if i % 120 == 0:
            print(f"  {t:6.1f}s", flush=True)
    enc.stdin.close()
    enc.wait()
    dec.kill()
    wav = SCRATCH / "demo_mix.wav"
    build_audio(wav)
    OUT.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(OUT)],
                   check=True)
    print("wrote", OUT)


SHEET_T = [30.4, 33.2, 34.9, 37.0, 38.95, 39.0, 40.2, 41.8, 42.8, 43.45, 44.0, 45.6, 46.42, 46.95, 48.2,
           50.4, 52.4, 54.8, 56.1, 57.3, 58.2, 60.4, 61.15, 61.8, 63.6, 65.6, 67.6, 68.35, 69.8, 71.4, 72.8, 74.6]

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    if cmd == "still":
        for a in sys.argv[2:]:
            p = SCRATCH / f"still_{float(a):.2f}.jpg"
            still(float(a)).save(p, quality=92)
            print(p)
    elif cmd == "sheet":
        ims = [still(t).resize((640, 360), Image.LANCZOS) for t in SHEET_T]
        for k in range(0, len(ims), 16):
            part = ims[k:k + 16]
            sh = Image.new("RGB", (4 * 640, 4 * 360), (0, 0, 0))
            for j, im in enumerate(part):
                sh.paste(im, ((j % 4) * 640, (j // 4) * 360))
                ImageDraw.Draw(sh).text(((j % 4) * 640 + 8, (j // 4) * 360 + 6), f"{SHEET_T[k + j]:.2f}",
                                        fill=(255, 255, 0))
            p = SCRATCH / f"sheet_{k // 16 + 1}.jpg"
            sh.save(p, quality=88)
            print(p)
    elif cmd == "audio":
        build_audio(SCRATCH / "demo_mix.wav")
    elif cmd == "render":
        render()
