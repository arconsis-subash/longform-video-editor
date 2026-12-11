"""Shared pieces for the full video in the cinematic-documentary look (see references/style_cinematic_documentary.md).

Everything is drawn in the 1920x1080 design space of tools/reference/cinedoc.py and rendered at K x that size
(env CINE_K: 1 for stills and previews, 2 for the 4K master). All times are BASE-CUT times (base/p1_graded.mp4).

A section file (sec1.py ... sec5.py) exports:
  COVERS = [(t0, t1, fn, name)]   fn(t) -> full frame (RGBA or RGB, W*K x H*K). Hides the camera completely.
  CAMS   = [(t0, t1, fn)]         fn(img, t) draws on the RGBA camera frame (tags, cards, keywords).
  SFX    = [(t, kind)]            kinds: the keys of cinedoc.SFX_LEVEL ("tickrun:1.2" sets a length).
  LEAKS  = [t]                    light-leak flash centred on a cut; only where a new chapter starts.
  SHEET  = [t, ...]               times worth a still (every beat and every build inside it).
"""
import os, sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

P1 = Path(__file__).resolve().parent.parent
PROJ = P1.parent
REPO = PROJ.parent.parent
sys.path.insert(0, str(REPO / "tools" / "reference"))
import cinedoc as C

C.K = int(os.environ.get("CINE_K", "1"))
C.FPS = FPS = 24
from cinedoc import (W, H, s, P, clamp, ease_out, ease_io, font, text, text_w, tag, title, credit, keyword, comp,   # noqa: E402,F401
                     fade, drift, push, grain, light_leak, soft_card, bar, pin, rrect, clipping_sprite, clipping,
                     BASE, RED, RED_T, YELLOW, PAPER, INK, DIM)

SRC = str(PROJ / "base" / "p1_graded.mp4")
ASSETS = P1 / "assets"
CACHE = PROJ / "work" / "cine_cache"
CACHE.mkdir(parents=True, exist_ok=True)
GEO = str(Path.home() / "hungrymind-shorts/assets/ne_50m_countries.geojson")
KTM = (85.32, 27.72)

# The creator's own final cut, as frames of the base cut that stay (measured by aligning his export with the
# delivered edit, 2026-12-10). Everything else is gone: put nothing important there.
KEEP = [(0, 163), (174, 407), (519, 814), (856, 1864), "intro", (1993, 6911), (6942, 8122), (8125, 10454),
        (10891, 12996), (13032, 18197), "outro"]
REMOVED = [(6.79, 7.25), (16.96, 21.63), (33.92, 35.67), (77.67, 83.04), (287.96, 289.25), (338.42, 338.54),
           (435.58, 453.79), (541.50, 543.00), (758.21, 758.54)]

# Reading stretches that must be fully hidden (eye-timed, from plan.py EDGES). Two edges moved for his cuts:
# r11 runs to the cut at 435.58 and r12 starts after it.
EDGES = {
    "r1_intl_comparison": (38.95, 73.1), "r2_income_numbers": (88.95, 123.3), "r3_28_percent": (141.55, 171.3),
    "r5_sticky_price": (178.75, 199.1), "r6_land_units": (206.35, 232.7),
    "r7_collateral": (239.75, 251.7), "r7b_hold_land": (254.95, 263.75), "r8_liberalisation": (272.15, 293.15),
    "r9_remittance": (308.35, 328.65), "r10_rental_yield": (338.55, 386.4), "r11_bank_lending": (403.75, 435.58),
    "r12_feedback_loop": (453.79, 480.3), "r13_tax": (494.55, 534.5),
    "r15_airport": (542.95, 573.3), "r17_five_costs": (580.35, 614.55),
    "r18_nrb_brake": (618.55, 639.25), "r19_plotting_ban": (641.35, 693.8),
    "r22_solutions": (702.3, 725.15),
}

_map = None
_blur = {}
_clips = {}


def MAP():
    """Relief map of Asia (lon 40-150, lat -5-52). .frame(lon, lat, ppd, blur_x) -> (img, proj)."""
    global _map
    if _map is None:
        _map = C.GeoMap(GEO, 40, 150, -5, 52, ppd=72, cache=CACHE / f"map_k{C.K}.png")
    return _map


def blurmap(lon=84.0, lat=24.0, ppd=44):
    """Out-of-focus, dark copy of the map: the shared backdrop for chart beats (8 % larger than the frame)."""
    key = (lon, lat, ppd)
    if key not in _blur:
        img, _ = MAP().frame(lon, lat, ppd)
        img = img.convert("RGB").filter(ImageFilter.GaussianBlur(s(16)))
        a = np.asarray(img, np.float32) * 0.5
        w, h = int(W * C.K * 1.08), int(H * C.K * 1.08)
        big = Image.fromarray(a.astype(np.uint8), "RGB").resize((w, h), Image.BICUBIC)
        b = np.asarray(big, np.float32) * C.vignette_mask(w, h, 0.45)
        _blur[key] = Image.fromarray(b.astype(np.uint8), "RGB")
    return _blur[key]


def new_layer():
    return Image.new("RGBA", (W * C.K, H * C.K), (0, 0, 0, 0))


def bg_chart(lt, dur, z0=1.0, z1=1.05, dx=20, dy=0):
    """Slowly drifting dark backdrop for a chart beat. lt = seconds into the beat, dur = its length."""
    return drift(blurmap(), lt, dur, z0, z1, dx=dx, dy=dy)


def bg_desk(lt, dur, z0=1.0, z1=1.06, dx=0, dy=-14):
    """Wooden desk for paper clippings and documents."""
    return drift(C.wood_bg(), lt, dur, z0, z1, dx=dx, dy=dy)


def finish(img, lay, lt, dur, z=0.022, cx=W / 2, cy=H / 2):
    """Put the graphics layer on its backdrop with the slow push every beat has."""
    img.alpha_composite(push(lay, 1 + z * clamp(lt / max(dur, 0.1)), cx, cy))
    return img


def map_labels(img, proj, a=0.55):
    for name, lon, lat in (("INDIA", 78.5, 21.5), ("CHINA", 101, 35.5), ("SRI LANKA", 83.6, 7.6)):
        x, y = proj(lon, lat)
        if 60 < x < W - 60 and 60 < y < H - 60:
            text(img, (x, y), name, font("capsm", 24), DIM, "mm", alpha=a, track=9)


def red_box(lay, cx, cy, txt, t, t0, w=580, h=250, size=150, face="serif", color=RED, fg=(255, 250, 240)):
    """The one big number of a beat: a solid box that lands with a small overshoot at t0."""
    pb = P(t, t0, 0.2)
    if pb <= 0:
        return
    e = ease_out(pb)
    box = Image.new("RGBA", (s(w), s(h)), color + (255,))
    text(box, (w / 2, h / 2 - h * 0.03), txt, font(face, size), fg, "mm")
    z = 1.14 - 0.14 * e
    bz = box.resize((int(box.width * z), int(box.height * z)), Image.BICUBIC)
    sh = Image.new("RGBA", (bz.width + s(80), bz.height + s(80)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([s(40), s(52), s(40) + bz.width, s(52) + bz.height], fill=(0, 0, 0, 150))
    comp(lay, fade(sh.filter(ImageFilter.GaussianBlur(s(16))), e), s(cx) - bz.width // 2 - s(40),
         s(cy) - bz.height // 2 - s(40))
    comp(lay, fade(bz, clamp(pb * 2)), s(cx) - bz.width // 2, s(cy) - bz.height // 2)


def hbar(lay, x, y, w, h, p, color=PAPER, track=True):
    """Horizontal bar growing from x to x + w*p (p 0-1), with a faint track behind it."""
    d = ImageDraw.Draw(lay)
    if track:
        d.rectangle([s(x), s(y), s(x + w), s(y + h)], fill=(255, 255, 255, 16))
    if p > 0:
        d.rectangle([s(x), s(y), s(x + w * ease_out(clamp(p))), s(y + h)], fill=color + (255,))


def clip(name, crop, width, mark=None, seed=3):
    """Torn-paper sprite of a real clipping in assets/ (cached). Use with cinedoc.clipping(lay, sprite, ...)."""
    key = (name, crop, width, mark, seed, C.K)
    if key not in _clips:
        _clips[key] = clipping_sprite(str(ASSETS / name), crop, width, seed=seed, mark=mark)
    return _clips[key]


def switch(beats):
    """[(t0, fn), ...] -> one fn(t) that shows the beat whose start is the latest one not after t (hard cuts)."""
    beats = sorted(beats, key=lambda b: b[0])

    def fn(t):
        cur = beats[0][1]
        for t0, f in beats:
            if t >= t0:
                cur = f
        return cur(t)
    return fn
