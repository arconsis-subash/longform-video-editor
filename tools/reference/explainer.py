"""Explainer overlays for the Model Deployment series: data animations, paper cards, text pop-ups, zooms and SFX.

A plan module (e.g. p1/plan.py) builds a list of scenes on the episode's word timings; run() then decodes the graded
4K episode, draws every active scene on each frame, applies push-in zooms, mixes generated SFX under the voice
and writes the final video.

Scene kinds:
  "full"    covers the whole frame (base video hidden); enters/leaves with a torn-paper wipe.
  "overlay" draws on top of the base video (lower thirds, pills, captions).
Every scene's draw(img, lt, dur) gets a 3840x2160 RGBA canvas; all coordinates below are in 1920x1080 design
units and scaled by K.
"""
import json, math, random, subprocess, wave
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
W, H, K, FPS = 3840, 2160, 2, 30
SR = 48000

# palette tuned to grade C (warm, muted, dark)
BG = (17, 15, 14)
PANEL = (30, 27, 25)
PAPER = (238, 231, 216)
INK = (33, 28, 24)
ORANGE = (236, 140, 62)
TEAL = (78, 186, 170)
RED = (214, 84, 66)
YELLOW = (246, 206, 92)
WHITE = (245, 242, 236)
GREY = (150, 144, 136)
DIM = (92, 88, 82)


# ---------- basics ----------

def s(v):
    return int(round(v * K))


@lru_cache(maxsize=128)
def font(weight, size):
    if weight == "mono":
        return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", s(size))
    if weight == "hand":
        for p in ("/System/Library/Fonts/Supplemental/Chalkboard.ttc", "/System/Library/Fonts/Noteworthy.ttc"):
            if Path(p).exists():
                return ImageFont.truetype(p, s(size))
    return ImageFont.truetype(str(Path.home() / f"Library/Fonts/Inter-{weight}.otf"), s(size))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def ease_back(x, k=1.7):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def prog(lt, t0, d=0.35):
    """0..1 progress of an element that starts at local time t0."""
    return clamp((lt - t0) / d)


def text_size(txt, f):
    b = f.getbbox(txt)
    return b[2] - b[0], b[3] - b[1]


def draw_text(img, xy, txt, f, fill=WHITE, anchor="la", alpha=1.0, shadow=False):
    if alpha <= 0 or not txt:
        return
    x, y = s(xy[0]), s(xy[1])
    probe = ImageDraw.Draw(img)
    b = probe.textbbox((x, y), txt, font=f, anchor=anchor)
    m = s(6)
    x0, y0 = b[0] - m, b[1] - m
    tile = Image.new("RGBA", (b[2] - b[0] + 2 * m, b[3] - b[1] + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    if shadow:
        d.text((x - x0 + s(2), y - y0 + s(3)), txt, font=f, fill=(0, 0, 0, int(150 * alpha)), anchor=anchor)
    d.text((x - x0, y - y0), txt, font=f, fill=fill[:3] + (int(255 * alpha),), anchor=anchor)
    _composite(img, tile, x0, y0)


def _composite(img, tile, x0, y0):
    """alpha_composite a tile at (x0, y0), clipped to the canvas."""
    x0, y0 = int(x0), int(y0)
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(tile.width, img.width - x0), min(tile.height, img.height - y0)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    if (cx0, cy0, cx1, cy1) != (0, 0, tile.width, tile.height):
        tile = tile.crop((cx0, cy0, cx1, cy1))
    img.alpha_composite(tile, (x0 + cx0, y0 + cy0))


class Draw:
    """ImageDraw stand-in that alpha-blends semi-transparent shapes (PIL overwrites RGBA pixels instead)."""

    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img)

    @staticmethod
    def _opaque(*cols):
        return all(c is None or len(c) < 4 or c[3] == 255 for c in cols)

    def _shape(self, method, xy, pad, **kw):
        if self._opaque(kw.get("fill"), kw.get("outline")):
            getattr(self.d, method)(xy, **kw)
            return
        pts = xy if isinstance(xy[0], (tuple, list)) else [(xy[i], xy[i + 1]) for i in range(0, len(xy), 2)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = int(min(xs)) - pad, int(min(ys)) - pad
        tile = Image.new("RGBA", (int(max(xs)) - x0 + pad + 1, int(max(ys)) - y0 + pad + 1), (0, 0, 0, 0))
        shifted = [(p[0] - x0, p[1] - y0) for p in pts]
        if method in ("rectangle", "rounded_rectangle", "ellipse"):
            shifted = [shifted[0][0], shifted[0][1], shifted[1][0], shifted[1][1]]
        getattr(ImageDraw.Draw(tile), method)(shifted, **kw)
        _composite(self.img, tile, x0, y0)

    def rectangle(self, xy, **kw):
        self._shape("rectangle", xy, 2 + kw.get("width", 0), **kw)

    def rounded_rectangle(self, xy, **kw):
        self._shape("rounded_rectangle", xy, 2 + kw.get("width", 0), **kw)

    def ellipse(self, xy, **kw):
        self._shape("ellipse", xy, 2 + kw.get("width", 0), **kw)

    def polygon(self, xy, **kw):
        self._shape("polygon", xy, 2, **kw)

    def line(self, xy, **kw):
        w = kw.get("width", 1)
        if self._opaque(kw.get("fill")):
            self.d.line(xy, **kw)
            return
        self._shape("line", xy, w + 2, **kw)


def rrect(d, box, r, fill=None, outline=None, width=0):
    if box[2] - box[0] < 1 or box[3] - box[1] < 1:
        return
    r = min(r, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2)
    d.rounded_rectangle([s(box[0]), s(box[1]), s(box[2]), s(box[3])], radius=s(r), fill=fill, outline=outline,
                        width=s(width) if width else 0)


def with_alpha(c, a):
    return c[:3] + (int(255 * clamp(a)),)


def paste_scaled(img, sprite, cx, cy, scale=1.0, alpha=1.0, angle=0.0):
    """Paste an RGBA sprite centred at design (cx, cy)."""
    if alpha <= 0 or scale <= 0.01:
        return
    sp = sprite
    if scale != 1.0:
        sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.BICUBIC)
    if angle:
        sp = sp.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = sp.getchannel("A").point(lambda v: int(v * alpha))
        sp = sp.copy()
        sp.putalpha(a)
    img.alpha_composite(sp, (s(cx) - sp.width // 2, s(cy) - sp.height // 2))


# ---------- paper ----------

@lru_cache(maxsize=1)
def paper_texture():
    rng = np.random.default_rng(7)
    small = rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32)
    big = np.array(Image.fromarray(((small - small.min()) / np.ptp(small) * 255).astype(np.uint8)).resize(
        (W, H), Image.BICUBIC), np.float32) / 255 - 0.5
    fine = rng.normal(0, 1, (H, W)).astype(np.float32)
    v = 1 + big * 0.06 + fine * 0.018
    base = np.array(PAPER, np.float32)[None, None, :] * v[..., None]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB")
    # a few soft fibres
    d = ImageDraw.Draw(img)
    r = random.Random(3)
    for _ in range(900):
        x, y = r.randrange(W), r.randrange(H)
        l, a = r.uniform(10, 60), r.uniform(0, math.pi)
        c = int(r.uniform(205, 228))
        d.line([x, y, x + l * math.cos(a), y + l * math.sin(a)], fill=(c, c - 6, c - 16), width=1)
    return img.convert("RGBA")


def torn_poly(w, h, seed, jag=7):
    """Polygon of a w x h rectangle (design units) with torn, irregular edges."""
    r = random.Random(seed)
    pts = []
    step = 18
    for x in range(0, int(w) + 1, step):
        pts.append((x, r.uniform(0, jag)))
    for y in range(0, int(h) + 1, step):
        pts.append((w - r.uniform(0, jag), y))
    for x in range(int(w), -1, -step):
        pts.append((x, h - r.uniform(0, jag)))
    for y in range(int(h), -1, -step):
        pts.append((r.uniform(0, jag), y))
    return pts


@lru_cache(maxsize=64)
def paper_card(w, h, seed=1, color=None):
    """RGBA torn-paper card of w x h design units with a soft drop shadow."""
    pad = 30
    cw, ch = s(w + 2 * pad), s(h + 2 * pad)
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).polygon([(s(x + pad), s(y + pad)) for x, y in torn_poly(w, h, seed)], fill=255)
    tex = paper_texture().crop((0, 0, cw, ch)) if color is None else Image.new("RGBA", (cw, ch), color + (255,))
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sm = mask.filter(ImageFilter.GaussianBlur(s(9))).point(lambda v: int(v * 0.55))
    shadow.paste((0, 0, 0, 255), (s(6), s(10)), sm)
    card.alpha_composite(shadow)
    face = tex.copy()
    face.putalpha(mask)
    card.alpha_composite(face)
    return card


def tape(img, cx, cy, angle=-8, w=90):
    t = Image.new("RGBA", (s(w), s(26)), (240, 226, 180, 150))
    paste_scaled(img, t, cx, cy, 1.0, 1.0, angle)


# ---------- full-scene transitions ----------

@lru_cache(maxsize=4)
def tear_edge(seed):
    r = random.Random(seed)
    return [r.uniform(-1, 1) for _ in range(H // 24 + 2)]


def tear_mask(p, seed=5, direction=1):
    """L mask that reveals the new scene from the left with a ragged paper edge; p in 0..1."""
    m = Image.new("L", (W, H), 0)
    if p <= 0:
        return m
    if p >= 1:
        return Image.new("L", (W, H), 255)
    jag = tear_edge(seed)
    edge = -300 + (W + 600) * ease_in_out(p)
    pts = [(0, 0)]
    for i, j in enumerate(jag):
        y = min(H, i * 24)
        pts.append((edge + j * 60 + math.sin(y / 170) * 40, y))
    pts += [(0, H)]
    if direction < 0:
        pts = [(W - x, y) for x, y in pts]
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


# ---------- scenes ----------

class Scene:
    def __init__(self, t0, t1, draw, kind="full", name="", tin=0.45, tout=0.4):
        self.t0, self.t1, self.fn, self.kind, self.name = t0, t1, draw, kind, name
        self.tin, self.tout = tin, tout

    def active(self, t):
        return self.t0 <= t < self.t1


def full_bg(img, color=BG):
    img.paste(color + (255,), (0, 0, W, H))
    # faint grid for a "data" feel
    d = Draw(img)
    for x in range(0, 1921, 60):
        d.line([s(x), 0, s(x), H], fill=(255, 255, 255, 7), width=2)
    for y in range(0, 1081, 60):
        d.line([0, s(y), W, s(y)], fill=(255, 255, 255, 7), width=2)


def heading(img, lt, kicker, title, x=120, y=110):
    a = ease_out(prog(lt, 0.1, 0.4))
    draw_text(img, (x, y - 10 * (1 - a)), kicker.upper(), font("Bold", 26), ORANGE, alpha=a)
    draw_text(img, (x, y + 36 - 10 * (1 - a)), title, font("Black", 60), WHITE, alpha=a)


def pill(text, size=34, bg=ORANGE, fg=INK, padx=26, pady=14, weight="Bold", icon=None):
    f = font(weight, size)
    tw, th = text_size(text, f)
    w = tw + s(padx) * 2 + (s(size * 1.1) if icon else 0)
    h = s(size) + s(pady) * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=bg + (255,))
    x = s(padx)
    if icon:
        d.text((x, h // 2), icon, font=font("Black", size), fill=fg, anchor="lm")
        x += s(size * 1.1)
    d.text((x, h // 2), text, font=f, fill=fg, anchor="lm")
    return im


def pop_in(img, sprite, cx, cy, lt, t0, d=0.35, angle=0.0):
    p = prog(lt, t0, d)
    if p <= 0:
        return
    paste_scaled(img, sprite, cx, cy, ease_back(p), min(1, p * 2.5), angle)


def check_mark(d, cx, cy, size, color, p=1.0, width=7):
    pts = [(cx - size * 0.45, cy), (cx - size * 0.12, cy + size * 0.33), (cx + size * 0.5, cy - size * 0.38)]
    l1 = math.dist(pts[0], pts[1])
    l2 = math.dist(pts[1], pts[2])
    tot = (l1 + l2) * clamp(p)
    seg = [pts[0]]
    if tot <= l1:
        f = tot / l1
        seg.append((pts[0][0] + (pts[1][0] - pts[0][0]) * f, pts[0][1] + (pts[1][1] - pts[0][1]) * f))
    else:
        f = (tot - l1) / l2
        seg += [pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * f, pts[1][1] + (pts[2][1] - pts[1][1]) * f)]
    d.line([(s(x), s(y)) for x, y in seg], fill=color, width=s(width), joint="curve")


def stamp(img, text, cx, cy, lt, t0, color=RED, angle=-9, size=54):
    p = prog(lt, t0, 0.25)
    if p <= 0:
        return
    f = font("Black", size)
    tw, th = text_size(text, f)
    w, h = tw + s(60), s(size) + s(44)
    sp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    d.rounded_rectangle([s(4), s(4), w - s(4), h - s(4)], radius=s(10), outline=color + (235,), width=s(6))
    d.text((w // 2, h // 2), text, font=f, fill=color + (235,), anchor="mm")
    # ink speckle so it reads as a rubber stamp
    a = np.array(sp)
    rng = np.random.default_rng(len(text))
    holes = rng.random(a.shape[:2]) < 0.06
    a[..., 3][holes] = (a[..., 3][holes] * 0.3).astype(np.uint8)
    sp = Image.fromarray(a)
    scale = 1.6 - 0.6 * ease_out(p)
    paste_scaled(img, sp, cx, cy, scale, min(1, p * 1.5), angle)


def highlight_box(img, box, lt, t0, color=YELLOW, label=None, label_side="right", width=5):
    """Animated marker box drawn around a region (design units) with an optional label pill."""
    p = prog(lt, t0, 0.4)
    if p <= 0:
        return
    d = Draw(img)
    x0, y0, x1, y1 = box
    # fill tint + outline that draws on clockwise
    d.rectangle([s(x0), s(y0), s(x1), s(y1)], fill=color + (int(45 * p),))
    per = 2 * ((x1 - x0) + (y1 - y0))
    L = per * ease_out(p)
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    acc = 0
    path = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        seg = math.dist(a, b)
        if acc + seg <= L:
            path.append(b)
            acc += seg
        else:
            f = (L - acc) / seg
            path.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            break
    d.line([(s(x), s(y)) for x, y in path], fill=color + (255,), width=s(width))
    if label:
        sp = pill(label, 28, color, INK)
        lw = sp.width / K
        if label_side == "right":
            cx, cy = x1 + 20 + lw / 2, (y0 + y1) / 2
        elif label_side == "left":
            cx, cy = x0 - 20 - lw / 2, (y0 + y1) / 2
        elif label_side == "inside":
            cx, cy = x1 - 30 - lw / 2, (y0 + y1) / 2
        elif label_side == "below":
            cx, cy = max((x0 + x1) / 2, x0 + lw / 2), y1 + 34
        else:
            cx, cy = max((x0 + x1) / 2, x0 + lw / 2), y0 - 34
        pop_in(img, sp, cx, cy, lt, t0 + 0.15)


@lru_cache(maxsize=16)
def load_image(path, w=None, h=None):
    im = Image.open(path).convert("RGBA")
    if w and h:
        im = im.resize((w, h), Image.LANCZOS)
    return im


def ken_burns(img, path, lt, dur, z0=1.0, z1=1.08, cx=0.5, cy=0.5, crop=None):
    """Full-frame photo with a slow push-in. crop=(x0,y0,x1,y1) in source fractions."""
    src = load_image(path)
    if crop:
        src = src.crop((int(crop[0] * src.width), int(crop[1] * src.height),
                        int(crop[2] * src.width), int(crop[3] * src.height)))
    z = z0 + (z1 - z0) * ease_in_out(lt / max(dur, 0.01))
    cw, ch = src.width / z, src.height / z
    x0 = clamp(cx * src.width - cw / 2, 0, src.width - cw)
    y0 = clamp(cy * src.height - ch / 2, 0, src.height - ch)
    fr = src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    img.paste(fr, (0, 0))


def vignette_band(img, y0=760, strength=200):
    """Dark gradient at the bottom so lower-third text reads over the video."""
    h = H - s(y0)
    g = np.linspace(0, 1, h, dtype=np.float32) ** 1.6 * strength
    band = np.zeros((h, W, 4), np.uint8)
    band[..., 3] = g[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(band, "RGBA"), (0, s(y0)))


def credit(img, text):
    draw_text(img, (1870, 1030), text, font("Medium", 22), (230, 224, 214), anchor="rs", alpha=0.9, shadow=True)


# ---------- SFX (generated, no licences needed) ----------

def _env(n, a, r):
    e = np.ones(n, np.float32)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def _bandnoise(n, lo, hi, rng):
    x = rng.normal(0, 1, n).astype(np.float32)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, n).astype(np.float32)


def sfx(kind, seed=0):
    rng = np.random.default_rng(seed)
    if kind == "whoosh":
        n = int(0.55 * SR)
        x = _bandnoise(n, 300, 6000, rng)
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 2
        # moving band: crossfade low and high noise
        hi = _bandnoise(n, 2500, 9000, rng)
        y = x * env * (1 - t) + hi * env * t
        return y / (np.abs(y).max() + 1e-6) * 0.5
    if kind == "pop":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        f = 520 + 520 * np.exp(-t * 40)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38)
        return y.astype(np.float32) * 0.45
    if kind == "tick":
        n = int(0.16 * SR)
        t = np.arange(n) / SR
        y = (np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 55) + 0.6 * np.sin(2 * np.pi * 1760 * (t - 0.05)) *
             np.exp(-np.clip(t - 0.05, 0, None) * 60) * (t > 0.05))
        return y.astype(np.float32) * 0.3
    if kind == "paper":
        n = int(0.42 * SR)
        x = _bandnoise(n, 1200, 9000, rng)
        am = np.repeat(rng.uniform(0.2, 1, n // 400 + 1), 400)[:n]
        y = x * am * _env(n, 0.02, 0.2)
        return y / (np.abs(y).max() + 1e-6) * 0.35
    if kind == "stamp":
        n = int(0.35 * SR)
        t = np.arange(n) / SR
        y = np.sin(2 * np.pi * 85 * t) * np.exp(-t * 18) + _bandnoise(n, 200, 2500, rng) * np.exp(-t * 40) * 0.6
        return (y / (np.abs(y).max() + 1e-6) * 0.6).astype(np.float32)
    if kind == "type":
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        y = _bandnoise(n, 1500, 7000, rng) * np.exp(-t * 120)
        return y / (np.abs(y).max() + 1e-6) * 0.18
    if kind == "rise":
        n = int(0.9 * SR)
        t = np.linspace(0, 1, n)
        f = 180 + 520 * t ** 2
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * t ** 2 * 0.15 + _bandnoise(n, 2000, 8000, rng) * t ** 3 * 0.25
        return y.astype(np.float32) * _env(n, 0.0, 0.05)
    raise ValueError(kind)


def mix_sfx(events, total, gain_db=-17):
    """events: [(time, kind)]. Returns a mono float32 track at SR."""
    out = np.zeros(int((total + 2) * SR), np.float32)
    g = 10 ** (gain_db / 20)
    for i, (t, kind) in enumerate(events):
        if kind.startswith("type:"):          # type:<seconds>  -> run of key clicks
            dur = float(kind.split(":")[1])
            rng = random.Random(i)
            tt = t
            while tt < t + dur:
                y = sfx("type", rng.randrange(1000))
                k = int(tt * SR)
                out[k:k + len(y)] += y[:len(out) - k] * g
                tt += rng.uniform(0.06, 0.13)
            continue
        y = sfx(kind, i)
        k = int(t * SR)
        if k < 0 or k >= len(out):
            continue
        out[k:k + len(y)] += y[:len(out) - k] * g
    return out


# ---------- zoom ----------

def zoom_amount(zooms, t):
    """zooms: [(t0, t1, z)] smooth push-in to z and back out at the end."""
    return zoom_params(zooms, t)[0]


def zoom_params(zooms, t):
    """(z, cx, cy) at time t. A zoom is (t0, t1, z) - a smooth push-in and out - or (t0, t1, z, cx, cy, "hold"):
    a framing crop that holds z from the first frame (cut in, no ramp) with a slow 3 % drift, centred on (cx, cy)."""
    z, cx, cy = 1.0, 0.5, 0.40
    for zm in zooms:
        t0, t1, zz = zm[:3]
        if not (t0 <= t <= t1):
            continue
        if len(zm) >= 6 and zm[5] == "hold":
            zh = zz * (1 + 0.03 * ease_in_out(clamp((t - t0) / max(t1 - t0, 0.1))))
            if zh > z:
                z, cx, cy = zh, zm[3], zm[4]
            continue
        ramp = min(1.0, (t - t0) / 0.6, (t1 - t) / 0.4) if (t1 - t0) > 1.2 else 1.0
        zr = 1 + (zz - 1) * ease_in_out(clamp(ramp))
        if zr > z:
            z, cx, cy = zr, (zm[3] if len(zm) > 3 else 0.5), (zm[4] if len(zm) > 4 else 0.40)
    return z, cx, cy


def zoom_frame(fr, z, cx=0.5, cy=0.40):
    if z <= 1.0005:
        return fr
    cw, ch = W / z, H / z
    x0 = clamp(cx * W - cw / 2, 0, W - cw)
    y0 = clamp(cy * H - ch / 2, 0, H - ch)
    return fr.resize((W, H), Image.BICUBIC if z > 1.3 else Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


# ---------- remap (when the base cut changes after a plan was written) ----------

class Remap:
    """Maps the new episode timeline to the one a plan was written on, through m4a time.
    segs_*.json: [[start_in_episode, duration, m4a_start], ...]."""

    def __init__(self, old, new):
        self.old, self.new = old, new

    @staticmethod
    def _map(t, src, dst):
        for st, d, a in src:
            if st <= t < st + d:
                m = a + (t - st)
                break
        else:
            st, d, a = src[-1]
            m = a + (t - st)
        best = None
        for st, d, a in dst:
            if a <= m < a + d:
                return st + (m - a)
            dist = min(abs(m - a), abs(m - (a + d)))
            if best is None or dist < best[0]:
                best = (dist, st + (0 if m < a else d - 1e-3))
        return best[1]

    def to_old(self, t):
        return self._map(t, self.new, self.old)

    def to_new(self, t):
        return self._map(t, self.old, self.new)


def load_remap(folder):
    o, n = Path(folder) / "segs_old.json", Path(folder) / "segs_new.json"
    if o.exists() and n.exists():
        return Remap(json.load(open(o)), json.load(open(n)))
    return None


# ---------- render ----------

def run(src, out, scenes, zooms, events, start=0.0, end=None, preview_scale=1.0, remap=None):
    """Composite scenes over src (graded 4K episode) and write out (video + mixed audio)."""
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json",
                                       src], capture_output=True, text=True).stdout)
    total = float(probe["format"]["duration"])
    end = total if end is None else min(end, total)
    ow, oh = int(W * preview_scale) // 2 * 2, int(H * preview_scale) // 2 * 2
    tmp_v = Path(out).with_suffix(".video.mp4")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", src,
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}",
                            "-r", str(FPS), "-i", "-", "-c:v", "hevc_videotoolbox", "-b:v", "24M" if preview_scale == 1
                            else "6M", "-tag:v", "hvc1", "-pix_fmt", "yuv420p", str(tmp_v)], stdin=subprocess.PIPE)
    n_frames = int(round((end - start) * FPS))
    fs = W * H * 3
    for i in range(n_frames):
        raw = dec.stdout.read(fs)
        if len(raw) < fs:
            break
        t_new = start + i / FPS
        t = remap.to_old(t_new) if remap else t_new      # scenes, zooms and words live on the plan's timeline
        base = Image.frombuffer("RGB", (W, H), raw, "raw", "RGB", 0, 1)
        act = [sc for sc in scenes if sc.active(t)]
        if not act and zoom_amount(zooms, t) <= 1.0005:
            frame = base
        else:
            base = zoom_frame(base, *zoom_params(zooms, t))
            blurred = [sc for sc in act if getattr(sc, "blur", 0)]
            if blurred:    # speaker blurred behind an overlay beat (definition cards, paper stacks, logo walls)
                ramp = min(clamp((t - sc.t0) / 0.2) * clamp((sc.t1 - t) / 0.2) for sc in blurred)
                if ramp > 0:
                    base = base.filter(ImageFilter.GaussianBlur(s(max(sc.blur for sc in blurred)) * ramp))
            frame = base.convert("RGBA")
            for sc in sorted(act, key=lambda c: c.kind != "full"):
                lt, dur = t - sc.t0, sc.t1 - sc.t0
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                sc.fn(layer, lt, dur)
                if sc.kind == "full":
                    p_in = clamp(lt / sc.tin) if sc.tin else 1
                    p_out = clamp((sc.t1 - t) / sc.tout) if sc.tout else 1
                    if p_in < 1:
                        m = tear_mask(p_in, seed=hash(sc.name) % 97)
                    elif p_out < 1:
                        m = tear_mask(p_out, seed=hash(sc.name) % 97 + 1, direction=-1)
                    else:
                        m = None
                    if m is not None:
                        a = Image.fromarray(np.minimum(np.array(layer.getchannel("A")), np.array(m)))
                        layer.putalpha(a)
                frame.alpha_composite(layer)
            frame = frame.convert("RGB")
        if preview_scale != 1:
            frame = frame.resize((ow, oh), Image.BILINEAR)
        enc.stdin.write(frame.tobytes())
        if i % 300 == 0:
            print(f"  {t_new:7.1f}s / {end:.1f}s", flush=True)
    enc.stdin.close()
    enc.wait()
    dec.wait()

    # audio: original voice + SFX
    vo = Path(out).with_suffix(".voice.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", src,
                    "-vn", "-ac", "1", "-ar", str(SR), str(vo)], check=True)
    with wave.open(str(vo)) as w:
        voice = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if remap:
        events = [(remap.to_new(t), k) for t, k in events]
    fx = mix_sfx([(t - start, k) for t, k in events if start <= t < end], end - start)[:len(voice)]
    mixed = np.clip(voice + fx[:len(voice)], -1, 1)
    mx = Path(out).with_suffix(".mix.wav")
    with wave.open(str(mx), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mixed * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp_v), "-i", str(mx), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest",
                    str(out)], check=True)
    for p in (tmp_v, vo, mx):
        p.unlink(missing_ok=True)
