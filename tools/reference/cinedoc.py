"""Cinematic-documentary graphics kit (look described in references/style_cinematic_documentary.md).

Design space is 1920x1080; everything is drawn at K x that size (K=1 -> 1080p, K=2 -> 4K).
Three colours (dark base, one accent, one highlighter), two type families, grain on every frame.
Beats are built from: textured backgrounds, a relief-style map with a moving camera, torn-paper clippings on a
wood desk with a highlighter sweep, tags that wipe in behind a red edge, glow keywords, tile grids, a tick ruler
and bar cards. Sound: synthesised soft SFX set relative to the voice level, and a music bed with an envelope.
"""
import json, math, random, subprocess, wave
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from scipy import ndimage

W, H = 1920, 1080
K = 1
FPS = 24
SR = 48000

BASE = (20, 19, 18)
RED = (190, 38, 36)
RED_T = (232, 66, 56)        # the accent for text and thin marks on the dark base
YELLOW = (255, 220, 56)
PAPER = (238, 230, 212)
INK = (24, 22, 20)
DIM = (158, 152, 142)

SUP = "/System/Library/Fonts/Supplemental/"
FACES = {
    "caps": (SUP + "Futura.ttc", "Condensed ExtraBold"),      # heavy Latin caps: labels, keywords
    "capsm": (SUP + "Futura.ttc", "Medium"),                  # small tracked titles, credits
    "serif": (SUP + "SuperClarendon.ttc", "Black"),           # numbers, dates
    "serifb": (SUP + "SuperClarendon.ttc", "Bold"),
    "ne": ("/System/Library/Fonts/Kohinoor.ttc", "Bold"),     # Devanagari display
    "nem": ("/System/Library/Fonts/Kohinoor.ttc", "Medium"),
    "nes": (SUP + "DevanagariMT.ttc", "Bold"),                # Devanagari serif
}


def s(v):
    return int(round(v * K))


@lru_cache(maxsize=None)
def _face_index(path, style):
    for i in range(24):
        try:
            f = ImageFont.truetype(path, 20, index=i)
        except Exception:
            break
        if f.getname()[1] == style:
            return i
    raise ValueError(f"{style} not in {path}")


@lru_cache(maxsize=256)
def font(face, size):
    path, style = FACES[face]
    return ImageFont.truetype(path, s(size), index=_face_index(path, style))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def P(t, t0, d=0.3):
    """0..1 progress of something that starts at t0 and takes d seconds."""
    return clamp((t - t0) / d) if d else float(t >= t0)


def comp(img, tile, x0, y0):
    x0, y0 = int(x0), int(y0)
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(tile.width, img.width - x0), min(tile.height, img.height - y0)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    if (cx0, cy0, cx1, cy1) != (0, 0, tile.width, tile.height):
        tile = tile.crop((cx0, cy0, cx1, cy1))
    img.alpha_composite(tile, (x0 + cx0, y0 + cy0))


def fade(tile, a):
    if a >= 0.999:
        return tile
    t = tile.copy()
    t.putalpha(t.getchannel("A").point(lambda v: int(v * a)))
    return t


# ---------- text ----------

def text(img, xy, txt, f, fill=PAPER, anchor="la", alpha=1.0, stroke=0, shadow=0.0, glow=None, track=0):
    """Draw txt at design xy. stroke thickens (fake heavier weight), shadow = soft dark halo strength 0..1,
    glow = colour of a soft glow, track = extra letter spacing in design px (Latin only)."""
    if alpha <= 0 or not txt:
        return (0, 0, 0, 0)
    x, y = s(xy[0]), s(xy[1])
    sw = s(stroke)
    if track:
        return _tracked(img, (x, y), txt, f, fill, anchor, alpha, s(track))
    probe = ImageDraw.Draw(img)
    b = probe.textbbox((x, y), txt, font=f, anchor=anchor, stroke_width=sw)
    m = s(40 if (glow or shadow) else 6)
    x0, y0 = b[0] - m, b[1] - m
    size = (b[2] - b[0] + 2 * m, b[3] - b[1] + 2 * m)
    tile = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.text((x - x0, y - y0), txt, font=f, fill=fill[:3] + (255,), anchor=anchor, stroke_width=sw,
           stroke_fill=fill[:3] + (255,))
    if shadow or glow:
        a = tile.getchannel("A")
        under = Image.new("RGBA", size, (0, 0, 0, 0))
        if shadow:
            sh = a.filter(ImageFilter.GaussianBlur(s(12))).point(lambda v: min(255, int(v * 1.6 * shadow)))
            under.paste((0, 0, 0, 255), (0, s(3)), sh)
        if glow:
            gl = a.filter(ImageFilter.GaussianBlur(s(16))).point(lambda v: min(255, int(v * 0.75)))
            g = Image.new("RGBA", size, glow[:3] + (0,))
            g.putalpha(gl)
            under.alpha_composite(g)
        under.alpha_composite(tile)
        tile = under
    comp(img, fade(tile, alpha), x0, y0)
    return b


def _tracked(img, xy, txt, f, fill, anchor, alpha, tr):
    ws = [f.getlength(c) for c in txt]
    total = sum(ws) + tr * (len(txt) - 1)
    x, y = xy
    if anchor[0] == "m":
        x -= total / 2
    elif anchor[0] == "r":
        x -= total
    asc, desc = f.getmetrics()
    tile = Image.new("RGBA", (int(total) + 8, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    cx = 4
    for c, w in zip(txt, ws):
        d.text((cx, 4), c, font=f, fill=fill[:3] + (255,))
        cx += w + tr
    yy = y - 4 - (asc if anchor[1] in "sb" else (asc + desc) / 2 if anchor[1] == "m" else 0)
    comp(img, fade(tile, alpha), x - 4, yy)
    return (int(x), int(yy), int(x + total), int(yy + asc + desc))


def text_w(txt, f, stroke=0):
    b = f.getbbox(txt, stroke_width=s(stroke))
    return (b[2] - b[0]) / K


def keyword(img, xy, txt, f, t, t0, color=YELLOW, anchor="mm", stroke=0):
    """Heavy glowing keyword that pops on its word (scale settles from 1.12 in 5 frames)."""
    p = P(t, t0, 0.2)
    if p <= 0:
        return
    text(img, xy, txt, f, color, anchor, alpha=ease_out(p), stroke=stroke, shadow=0.9, glow=color)


# ---------- tags ----------

@lru_cache(maxsize=128)
def _tag_sprite(txt, kind, face, size, stroke):
    f = font(face, size)
    b = f.getbbox(txt, anchor="ls", stroke_width=s(stroke))
    asc, desc = f.getmetrics()
    px, py = s(size * 0.42), s(size * 0.22)
    edge = s(9) if kind == "paper" else 0
    w = b[2] - b[0] + 2 * px + edge
    h = int(size * K * 1.18) + 2 * py
    bg, fg = (PAPER, INK) if kind == "paper" else ((RED, (255, 250, 240)) if kind == "red" else (YELLOW, INK))
    tile = Image.new("RGBA", (w, h), bg + (255,))
    d = ImageDraw.Draw(tile)
    base_y = py + int(size * K * 0.90)
    d.text((px - b[0], base_y), txt, font=f, fill=fg + (255,), anchor="ls", stroke_width=s(stroke),
           stroke_fill=fg + (255,))
    if edge:
        d.rectangle([w - edge, 0, w, h], fill=RED + (255,))
    return tile


def tag(img, x, y, txt, t, t0, kind="paper", face="ne", size=40, anchor="l", stroke=0.6, out=None):
    """Label box that wipes in left-to-right behind a red leading edge. kind: paper | red | yellow.
    (x, y) is the left-middle (anchor 'l'), middle ('m') or right-middle ('r'). Returns its box in design px."""
    p = ease_out(P(t, t0, 0.22))
    if out is not None:
        p *= 1 - ease_io(P(t, out, 0.18))
    sp = _tag_sprite(txt, kind, face, size, stroke)
    w, h = sp.width, sp.height
    x0 = s(x) - (w // 2 if anchor == "m" else w if anchor == "r" else 0)
    y0 = s(y) - h // 2
    box = (x0 / K, y0 / K, (x0 + w) / K, (y0 + h) / K)
    if p <= 0:
        return box
    vis = max(2, int(w * p))
    sh = Image.new("RGBA", (vis + s(40), h + s(40)), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([s(20), s(24), s(20) + vis, s(24) + h], fill=(0, 0, 0, 120))
    comp(img, sh.filter(ImageFilter.GaussianBlur(s(9))), x0 - s(20), y0 - s(20))
    comp(img, sp.crop((0, 0, vis, h)), x0, y0)
    if p < 1:
        lead = Image.new("RGBA", (s(10), h), RED + (255,))
        comp(img, lead, x0 + vis - s(5), y0)
    return box


def title(img, txt, t, t0, y=92, face="capsm", size=30, color=PAPER, track=5):
    """Small tracked title at the top centre with a thin rule under it."""
    p = ease_out(P(t, t0, 0.3))
    if p <= 0:
        return
    f = font(face, size)
    if face.startswith("ne"):
        text(img, (W / 2, y), txt, f, color, "mm", alpha=p, shadow=0.7)
        half = text_w(txt, f) / 2
    else:
        text(img, (W / 2, y), txt, f, color, "mm", alpha=p, track=track)
        half = (sum(f.getlength(c) for c in txt) / K + track * (len(txt) - 1)) / 2
    d = ImageDraw.Draw(img)
    hw = (half * 0.5) * p
    d.line([s(W / 2 - hw), s(y + size * 0.95), s(W / 2 + hw), s(y + size * 0.95)], fill=RED + (int(255 * p),),
           width=s(3))


def credit(img, txt, alpha=1.0):
    text(img, (W - 44, H - 40), txt, font("capsm", 20), (220, 214, 204), "rs", alpha=0.8 * alpha, track=2)


# ---------- textures ----------

def _resize_f(a, w, h):
    return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), Image.BICUBIC), np.float32)


def fractal(w, h, seed=1, octaves=(64, 32, 16, 8, 4), rough=0.9):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    for o in octaves:
        out += _resize_f(rng.normal(0, 1, (max(2, h // o), max(2, w // o))), w, h) * (o / octaves[0]) ** rough
    return out / (np.abs(out).max() + 1e-6)


@lru_cache(maxsize=4)
def vignette_mask(w, h, corner=0.5, power=2.2):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)) / math.sqrt(2)
    return (1 - (1 - corner) * np.clip(r, 0, 1) ** power)[..., None]


@lru_cache(maxsize=2)
def charcoal_bg(seed=3, margin=1.08):
    w, h = int(W * K * margin), int(H * K * margin)
    n = fractal(w, h, seed, (160, 80, 20, 5), 0.8)
    v = 1 + n * 0.22
    a = np.array(BASE, np.float32)[None, None, :] * 1.5 * v[..., None]
    a *= vignette_mask(w, h, 0.42)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


@lru_cache(maxsize=2)
def wood_bg(seed=4, margin=1.10):
    w, h = int(W * K * margin), int(H * K * margin)
    rng = np.random.default_rng(seed)
    a = _resize_f(rng.normal(0, 1, (h // 4, max(2, w // 240))), w, h)          # long streaks along x
    b = _resize_f(rng.normal(0, 1, (h // 2, max(2, w // 70))), w, h) * 0.6
    c = ndimage.uniform_filter1d(rng.normal(0, 1, (h, w)).astype(np.float32), 40 * K, axis=1) * 2.2
    v = a + b + c
    v = (v - v.mean()) / (v.std() + 1e-6)
    v = 1 / (1 + np.exp(-v * 1.1))
    dark, mid = np.array((46, 24, 13), np.float32), np.array((124, 70, 38), np.float32)
    img = dark + (mid - dark) * v[..., None]
    plank = int(h / 3.6)
    for yy in range(plank // 2, h, plank):                                      # seams between planks
        img[yy - 2 * K:yy + 2 * K] *= 0.35
        img[yy + 2 * K:yy + 9 * K] *= 0.8
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    spot = np.exp(-(((x - w * 0.42) / (w * 0.55)) ** 2 + ((y - h * 0.4) / (h * 0.6)) ** 2))
    img *= (0.5 + 0.75 * spot)[..., None]
    img *= vignette_mask(w, h, 0.4)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def drift(bg, t, dur, z0=1.0, z1=1.04, dx=0.0, dy=0.0):
    """Slow push / slide over a background that is larger than the frame. Returns an RGBA frame."""
    p = clamp(t / dur) if dur else 0
    z = z0 + (z1 - z0) * p
    cw, ch = W * K / z, H * K / z
    mx, my = bg.width - cw, bg.height - ch
    cx = bg.width / 2 + dx * p * K
    cy = bg.height / 2 + dy * p * K
    x0 = clamp(cx - cw / 2, 0, mx)
    y0 = clamp(cy - ch / 2, 0, my)
    return bg.resize((W * K, H * K), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")


def push(layer, z, cx=W / 2, cy=H / 2):
    """Scale a full-frame RGBA layer by z around (cx, cy) design px. Use for slow push-ins on foreground art."""
    if abs(z - 1) < 1e-4:
        return layer
    a = 1 / z
    return layer.transform(layer.size, Image.AFFINE, (a, 0, s(cx) * (1 - a), 0, a, s(cy) * (1 - a)), Image.BICUBIC)


_GRAIN = []


def grain(frame, i, sigma=3.2):
    """Add film grain to an RGB PIL frame (same noise on all channels, a new field each frame)."""
    if not _GRAIN:
        rng = np.random.default_rng(11)
        gw, gh = int(W * K / 1.7), int(H * K / 1.7)          # soft-edged grain: reads as film and compresses well
        for _ in range(7):
            g = Image.fromarray(rng.normal(0, sigma * 1.9, (gh, gw)).astype(np.float32), "F")
            _GRAIN.append(np.asarray(g.resize((W * K, H * K), Image.BILINEAR)).astype(np.int16)[..., None])
    a = np.asarray(frame, np.int16) + _GRAIN[i % len(_GRAIN)]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


@lru_cache(maxsize=1)
def _leak_img():
    x = np.linspace(0, 1, W * K, dtype=np.float32)[None, :]
    y = np.linspace(0, 1, H * K, dtype=np.float32)[:, None]
    stops = [(0.0, (255, 104, 12)), (0.28, (255, 172, 34)), (0.5, (255, 228, 118)), (0.64, (255, 246, 206)),
             (0.8, (255, 190, 60)), (1.0, (255, 104, 12))]
    v = np.mod(x + 0.12 * np.sin(y * 3.1), 1.0)          # periodic, so sliding it never shows a seam
    out = np.zeros((H * K, W * K, 3), np.float32)
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        m = (v >= a) & (v <= b)
        f = ((v - a) / (b - a))[..., None]
        out = np.where(m[..., None], np.array(ca, np.float32) * (1 - f) + np.array(cb, np.float32) * f, out)
    return out / 255.0


def light_leak(frame, p):
    """Warm light-leak flash. p runs 0..1 across the transition (peak at 0.5). Screen-blends over an RGB frame."""
    if p <= 0 or p >= 1:
        return frame
    a = 0.92 * math.sin(math.pi * p) ** 0.8
    leak = np.roll(_leak_img(), int((p - 0.5) * W * K * 0.9), axis=1) * a
    f = np.asarray(frame, np.float32) / 255.0
    return Image.fromarray(((1 - (1 - f) * (1 - leak)) * 255).astype(np.uint8), "RGB")


# ---------- shapes ----------

def rrect(img, box, r, fill, outline=None, width=0):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([s(v) for v in box], s(r), fill=fill, outline=outline, width=s(width) if width else 0)


def soft_card(img, box, alpha=0.86, r=18, a=1.0):
    """Dark card with a soft shadow and a hairline border (film-frame feel) at design box."""
    x0, y0, x1, y1 = [s(v) for v in box]
    m = s(46)
    tile = Image.new("RGBA", (x1 - x0 + 2 * m, y1 - y0 + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle([m, m + s(10), tile.width - m, tile.height - m + s(10)], s(r), fill=(0, 0, 0, 150))
    tile = tile.filter(ImageFilter.GaussianBlur(s(16)))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle([m, m, tile.width - m, tile.height - m], s(r), fill=(26, 24, 23, int(255 * alpha)),
                        outline=(255, 255, 255, 46), width=s(2))
    comp(img, fade(tile, a), x0 - m, y0 - m)


def bar(img, x, y_base, w, h, p, color):
    """Vertical bar growing from y_base. p 0..1."""
    hh = h * ease_out(p)
    if hh < 1:
        return
    d = ImageDraw.Draw(img)
    d.rectangle([s(x), s(y_base - hh), s(x + w), s(y_base)], fill=color + (255,))
    d.rectangle([s(x), s(y_base - hh), s(x + w), s(y_base - hh) + s(5)], fill=(255, 255, 255, 70))


# ---------- map ----------

class GeoMap:
    """Relief-style dark map with a moving camera. Equirectangular, x squeezed by cos(lat_c)."""

    def __init__(self, geojson, lon0, lon1, lat0, lat1, ppd=72, cache=None, lat_c=28.0):
        self.lon0, self.lon1, self.lat0, self.lat1, self.ppd = lon0, lon1, lat0, lat1, ppd * K
        self.kx = math.cos(math.radians(lat_c))
        self.w = int((lon1 - lon0) * self.kx * self.ppd)
        self.h = int((lat1 - lat0) * self.ppd)
        self.feats = {}
        for ft in json.load(open(geojson))["features"]:
            g = ft["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            rings = [np.array(p[0], np.float32) for p in polys]
            rings = [r for r in rings if r[:, 0].max() > lon0 - 5 and r[:, 0].min() < lon1 + 5 and
                     r[:, 1].max() > lat0 - 5 and r[:, 1].min() < lat1 + 5]
            if rings:
                self.feats[ft["properties"]["ADM0_A3"]] = rings
        cache = Path(cache) if cache else None
        if cache and cache.exists():
            self.img = Image.open(cache).convert("RGB")
            self.img.load()
        else:
            self.img = self._render()
            if cache:
                self.img.save(cache)

    def mxy(self, lon, lat):
        return (lon - self.lon0) * self.kx * self.ppd, (self.lat1 - lat) * self.ppd

    def _render(self):
        w, h = self.w, self.h
        mask = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(mask)
        for rings in self.feats.values():
            for r in rings:
                d.polygon([self.mxy(x, y) for x, y in r], fill=255)
        m = np.asarray(mask, np.float32) / 255
        mb = ndimage.gaussian_filter(m, 5 * K)
        edge = np.roll(mb, (4 * K, 4 * K), (0, 1)) - np.roll(mb, (-4 * K, -4 * K), (0, 1))     # lit from the NW
        n = fractal(w, h, 5, (420, 200, 90, 40, 16), 1.1)
        fine = fractal(w, h, 6, (10, 4), 0.6)
        relief = np.roll(n, (5 * K, 5 * K), (0, 1)) - np.roll(n, (-5 * K, -5 * K), (0, 1))
        land = 62 + edge * 150 + relief * 260 + n * 16 + fine * 3
        coast = ndimage.gaussian_filter(m, 26 * K)
        sea = 15 + coast * 22 + fractal(w, h, 9, (300, 90), 0.8) * 3
        g = np.where(m > 0.5, land, sea)
        rgb = np.stack([g * 1.0, g * 0.965, g * 0.92], -1)
        rgb[m <= 0.5] *= np.array([0.86, 0.98, 1.12], np.float32)                               # cold sea
        img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
        lines = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(lines)
        for rings in self.feats.values():
            for r in rings:
                d.line([self.mxy(x, y) for x, y in r], fill=(255, 255, 255, 70), width=max(1, 2 * K))
        img.alpha_composite(lines)
        return img.convert("RGB")

    def frame(self, lon, lat, ppd, blur_x=0):
        """RGBA frame centred on (lon, lat) at ppd design px per degree of latitude, plus the projector."""
        z = ppd * K / self.ppd
        cw, ch = W * K / z, H * K / z
        cx, cy = self.mxy(lon, lat)
        x0 = clamp(cx - cw / 2, 0, self.w - cw)
        y0 = clamp(cy - ch / 2, 0, self.h - ch)
        img = self.img.resize((W * K, H * K), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        if blur_x > 1:
            img = Image.fromarray(ndimage.uniform_filter1d(np.asarray(img), int(blur_x * K), axis=1), "RGB")

        def proj(lo, la):
            mx, my = self.mxy(lo, la)
            return (mx - x0) * z / K, (my - y0) * z / K
        return img.convert("RGBA"), proj

    def highlight(self, img, proj, code, color=RED, alpha=1.0, outline=PAPER):
        """Fill one country with the accent and a light outline (antialiased), on a frame from frame()."""
        if alpha <= 0:
            return
        pts = [[proj(x, y) for x, y in r] for r in self.feats[code]]
        xs = [p[0] for r in pts for p in r]
        ys = [p[1] for r in pts for p in r]
        bx0, by0 = max(-50, min(xs) - 30), max(-50, min(ys) - 30)
        bx1, by1 = min(W + 50, max(xs) + 30), min(H + 50, max(ys) + 30)
        if bx1 <= bx0 or by1 <= by0:
            return
        q = 2
        tw, th = int((bx1 - bx0) * K * q), int((by1 - by0) * K * q)
        fill = Image.new("L", (tw, th), 0)
        line = Image.new("L", (tw, th), 0)
        for r in pts:
            rr = [((x - bx0) * K * q, (y - by0) * K * q) for x, y in r]
            ImageDraw.Draw(fill).polygon(rr, fill=255)
            ImageDraw.Draw(line).line(rr + rr[:1], fill=255, width=int(3.2 * K * q))
        size = (tw // q, th // q)
        fill, line = fill.resize(size, Image.LANCZOS), line.resize(size, Image.LANCZOS)
        glow = fill.filter(ImageFilter.GaussianBlur(s(18))).point(lambda v: int(v * 0.55 * alpha))
        tile = Image.new("RGBA", size, color + (0,))
        tile.putalpha(glow)
        body = Image.new("RGBA", size, color + (0,))
        body.putalpha(fill.point(lambda v: int(v * 0.86 * alpha)))
        tile.alpha_composite(body)
        ol = Image.new("RGBA", size, outline + (0,))
        ol.putalpha(line.point(lambda v: int(v * alpha)))
        tile.alpha_composite(ol)
        comp(img, tile, s(bx0), s(by0))


def pin(img, x, y, t, t0, color=RED, r=11):
    """City dot with a ring that pulses once when it lands."""
    p = P(t, t0, 0.25)
    if p <= 0:
        return
    d = ImageDraw.Draw(img)
    pr = P(t, t0, 0.7)
    if 0 < pr < 1:
        rr = r + 46 * ease_out(pr)
        d.ellipse([s(x - rr), s(y - rr), s(x + rr), s(y + rr)], outline=color + (int(220 * (1 - pr)),), width=s(4))
    k = r * (1.5 - 0.5 * ease_out(p))
    d.ellipse([s(x - k - 4), s(y - k - 4), s(x + k + 4), s(y + k + 4)], fill=(255, 250, 240, int(255 * p)))
    d.ellipse([s(x - k), s(y - k), s(x + k), s(y + k)], fill=color + (int(255 * p),))


# ---------- newspaper clipping ----------

CLIP_Q = 1.35      # sprites are built this much larger than shown: head-room for the drop-in scale

@lru_cache(maxsize=8)
def clipping_sprite(path, crop, width, seed=3, mark=None):
    """Torn-paper clipping from a real screenshot. crop/mark are source px boxes; width is the design width.
    Returns (sprite, marked_sprite or None, mark box in sprite px)."""
    src = Image.open(path).convert("RGB").crop(crop)
    q = CLIP_Q
    w = int(width * K * q)
    h = int(w * src.height / src.width)
    up = src.resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3 * K, percent=140, threshold=2))
    a = np.asarray(up, np.float32) / 255
    rng = np.random.default_rng(seed)
    tone = np.array((240, 229, 204), np.float32) * (1 + fractal(w, h, seed, (90, 24, 4), 0.7) * 0.07)[..., None]
    tone += rng.normal(0, 2.2, (h, w, 1))
    page = np.clip(tone * a, 0, 255)
    pad = int(26 * K * q)
    full = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    r = random.Random(seed)
    step, jag = int(16 * K * q), 8 * K * q
    pts = [(x, r.uniform(0, jag)) for x in range(0, w + 1, step)] + \
          [(w - r.uniform(0, jag), y) for y in range(0, h + 1, step)] + \
          [(x, h - r.uniform(0, jag)) for x in range(w, -1, -step)] + \
          [(r.uniform(0, jag), y) for y in range(h, -1, -step)]
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    sh = Image.new("L", full.size, 0)
    sh.paste(mask, (pad + int(8 * K), pad + int(14 * K)))
    shadow = Image.new("RGBA", full.size, (0, 0, 0, 0))
    shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(int(14 * K * q))).point(lambda v: int(v * 0.7)))
    full.alpha_composite(shadow)

    def face(arr):
        f = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
        f.putalpha(mask)
        out = full.copy()
        out.alpha_composite(f, (pad, pad))
        return out
    plain = face(page)
    if not mark:
        return plain, None, None
    k = w / src.width
    mb = [int((mark[0] - crop[0]) * k), int((mark[1] - crop[1]) * k), int((mark[2] - crop[0]) * k),
          int((mark[3] - crop[1]) * k)]
    hl = page.copy()
    hl[mb[1]:mb[3], mb[0]:mb[2]] *= np.array([1.0, 0.91, 0.30], np.float32)      # marker ink: multiply
    marked = face(hl)
    return plain, marked, (mb[0] + pad, mb[1] + pad, mb[2] + pad, mb[3] + pad)


def clipping(img, sprite_set, cx, cy, width, t, t0, angle=-2.5, sweep=None, sweep_d=0.6):
    """Drop a clipping onto the desk at t0 (falls from 1.3x, settles in 7 frames). sweep = time the highlighter
    starts crossing the marked box."""
    plain, marked, mb = sprite_set
    p = P(t, t0, 0.3)
    if p <= 0:
        return
    e = ease_out(p)
    sp = plain
    if marked is not None and sweep is not None and t > sweep:
        ps = ease_io(P(t, sweep, sweep_d))
        sp = plain.copy()
        x1 = mb[0] + int((mb[2] - mb[0]) * ps)
        sp.paste(marked.crop((mb[0], mb[1], x1, mb[3])), (mb[0], mb[1]))
    z = (1.3 - 0.3 * e) / CLIP_Q
    ang = angle + (1 - e) * 7
    sp = sp.resize((max(2, int(sp.width * z)), max(2, int(sp.height * z))), Image.BICUBIC)
    sp = sp.rotate(ang, Image.BICUBIC, expand=True)
    comp(img, fade(sp, clamp(p * 2.5)), s(cx) - sp.width // 2, s(cy) - sp.height // 2 - s(60 * (1 - e)))


# ---------- sound ----------

def _env(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def _noise(n, lo, hi, rng):
    X = np.fft.rfft(rng.normal(0, 1, n).astype(np.float32))
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n).astype(np.float32)


# level of each sound relative to the voice's RMS while speaking (dB)
SFX_LEVEL = {"hit": -7, "thump": -11, "whoosh": -13, "swish": -17, "tick": -18, "tickrun": -24, "paper": -13,
             "pen": -19, "riser": -13, "flash": -13, "slide": -16}


def sfx(kind, seed=0):
    rng = np.random.default_rng(seed)
    if kind in ("hit", "thump"):
        n = int((1.5 if kind == "hit" else 0.7) * SR)
        t = np.arange(n) / SR
        f = 36 + (34 if kind == "hit" else 44) * np.exp(-t * 9)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (3.0 if kind == "hit" else 7.5))
        y += _noise(n, 40, 320, rng) * np.exp(-t * 16) * 0.5
        return y * _env(n, 0.003, 0.2)
    if kind == "whoosh":
        n = int(0.5 * SR)
        t = np.linspace(0, 1, n)
        e = np.sin(np.pi * t) ** 2
        return (_noise(n, 180, 1800, rng) * (1 - t) + _noise(n, 900, 5000, rng) * t) * e
    if kind == "swish":
        n = int(0.24 * SR)
        t = np.linspace(0, 1, n)
        return _noise(n, 1400, 6500, rng) * np.sin(np.pi * t ** 0.6) ** 2
    if kind == "tick":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        return np.sin(2 * np.pi * 980 * t) * np.exp(-t * 85) + _noise(n, 1500, 5000, rng) * np.exp(-t * 300) * 0.5
    if kind.startswith("tickrun"):
        dur = float(kind.split(":")[1]) if ":" in kind else 1.2
        n = int((dur + 0.1) * SR)
        y = np.zeros(n, np.float32)
        tt, i = 0.0, 0
        while tt < dur:
            m = int(0.05 * SR)
            t = np.arange(m) / SR
            k = int(tt * SR)
            y[k:k + m] += np.sin(2 * np.pi * (820 + 500 * tt / dur) * t) * np.exp(-t * 130)
            tt += 0.055
            i += 1
        return y
    if kind == "paper":
        n = int(0.4 * SR)
        t = np.arange(n) / SR
        am = np.repeat(rng.uniform(0.2, 1, n // 300 + 1), 300)[:n]
        y = _noise(n, 900, 7000, rng) * am * _env(n, 0.01, 0.25) * 0.6
        return y + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 22) * 1.2
    if kind == "pen":
        n = int(0.6 * SR)
        t = np.arange(n) / SR
        return _noise(n, 2200, 6500, rng) * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * t)) * _env(n, 0.05, 0.12)
    if kind == "riser":
        n = int(1.1 * SR)
        t = np.linspace(0, 1, n)
        f = 180 + 700 * t ** 2
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 + _noise(n, 700, 8000, rng)) * t ** 2.6 * _env(n, 0, 0.02)
    if kind == "flash":
        n = int(0.45 * SR)
        t = np.arange(n) / SR
        return _noise(n, 2500, 11000, rng) * np.exp(-t * 11) + np.sin(2 * np.pi * 60 * t) * np.exp(-t * 14)
    if kind == "slide":
        n = int(0.5 * SR)
        t = np.linspace(0, 1, n)
        return _noise(n, 150, 900, rng) * np.sin(np.pi * t) ** 1.5 * (0.5 + t)
    raise ValueError(kind)


def rms_db(x):
    return 20 * math.log10(float(np.sqrt(np.mean(np.square(x)))) + 1e-9)


def voice_level(voice):
    """RMS (dBFS) of the voice over the frames where he is speaking."""
    n = SR // 20
    fr = voice[:len(voice) // n * n].reshape(-1, n)
    e = 10 * np.log10(np.mean(fr ** 2, 1) + 1e-12)
    return float(10 * np.log10(np.mean(10 ** (e[e > np.percentile(e, 90) - 18] / 10))))


def mix_sfx(events, total, v_db, trim=0.0):
    out = np.zeros(int((total + 2) * SR), np.float32)
    for i, (t, kind) in enumerate(events):
        y = sfx(kind, i).astype(np.float32)
        name = kind.split(":")[0]
        loud = y[np.abs(y) > np.abs(y).max() * 0.1]
        g = 10 ** ((v_db + SFX_LEVEL[name] + trim - rms_db(loud)) / 20)
        k = int(t * SR)
        if 0 <= k < len(out):
            y = y[:len(out) - k]
            out[k:k + len(y)] += y * g
    return out[:int(total * SR)]


def envelope(points, total):
    """points: [(time, dB)] with -99 for silence; linear in dB between points. Returns linear gain at SR."""
    ts = np.array([p[0] for p in points], np.float32)
    db = np.array([p[1] for p in points], np.float32)
    x = np.arange(int(total * SR)) / SR
    g = 10 ** (np.interp(x, ts, db) / 20)
    g[np.interp(x, ts, db) < -60] = 0
    return g.astype(np.float32)


def read_wav(path):
    with wave.open(str(path)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return a.reshape(-1, w.getnchannels())


def write_wav(path, a):
    with wave.open(str(path), "w") as w:
        w.setnchannels(a.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
