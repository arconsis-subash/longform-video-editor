"""Dense explainer beats (data-explainer style) for the long-form overlay engine.

Builds on ~/longform-video-editor/tools/reference/explainer.py. Every function here returns a draw function
`fn(img, lt, dur)` that a plan registers as a Scene:

    import beats as B
    B.set_theme("dark")                                   # or "light"
    add(at("studiert"), at("Bachelor"), kind="overlay")(B.keyword("studiert"))
    add(t0, t1, kind="full", tin=0, tout=0)(B.bar_chart([...], [...], highlight=5, delta="+29%"))

Coordinates are 1920x1080 design units (scaled to 4K by explainer.s()). Local times (`lt`) inside a beat are
seconds since the scene's t0, so pass word times as `at("word") - t0`.

Speaker blur behind a beat: give the Scene `blur=<px>` (the plan template's add() does this); run() in
explainer.py blurs the base frame while such a scene is active.
"""
import math, subprocess, sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ENGINE = Path.home() / "longform-video-editor/tools/reference"
sys.path.insert(0, str(ENGINE))
from explainer import (W, H, K, FPS, s, font, clamp, ease_out, ease_in_out, ease_back, prog, text_size,  # noqa: E402
                       Draw, rrect, paste_scaled, load_image, _composite, WHITE)

# ---------- theme ----------

THEMES = {
    "dark": dict(bg=(13, 11, 12), grid=(255, 255, 255, 9), glow=(110, 28, 24), accent=(242, 122, 38),
                 alert=(228, 58, 58), good=(60, 190, 110), text=(246, 244, 240), sub=(176, 170, 164),
                 card=(250, 250, 248), card_ink=(28, 28, 30), card_sub=(120, 120, 126), glass=(255, 255, 255, 26)),
    "light": dict(bg=(236, 237, 240), grid=(0, 0, 0, 11), glow=None, accent=(38, 116, 240),
                  alert=(228, 58, 58), good=(52, 176, 96), text=(22, 24, 28), sub=(112, 116, 126),
                  card=(255, 255, 255), card_ink=(24, 26, 30), card_sub=(126, 130, 140), glass=(255, 255, 255, 190)),
}
T = dict(THEMES["dark"])
_theme = "dark"


def set_theme(name, **over):
    """Pick the one theme for the whole video ("dark" or "light"); override single colours with keywords."""
    global _theme
    _theme = name
    T.clear()
    T.update(THEMES[name])
    T.update(over)
    _bg_cached.cache_clear()


# ---------- fonts and text ----------

@lru_cache(maxsize=64)
def ffont(kind, size):
    """kind: 'key' heavy italic, 'keyb' bold italic, 'serif', 'serifb', 'type' typewriter, or an Inter weight."""
    lib = Path.home() / "Library/Fonts"
    sysf = Path("/System/Library/Fonts/Supplemental")
    table = {
        "key": [lib / "InterDisplay-BlackItalic.otf", lib / "Inter-BlackItalic.otf"],
        "keyb": [lib / "InterDisplay-BoldItalic.otf", lib / "Inter-BoldItalic.otf"],
        "serif": [sysf / "Times New Roman.ttf", Path("/System/Library/Fonts/Times.ttc")],
        "serifb": [sysf / "Times New Roman Bold.ttf", Path("/System/Library/Fonts/Times.ttc")],
        "type": [sysf / "American Typewriter.ttc", Path("/System/Library/Fonts/Courier.ttc"), sysf / "Courier New.ttf"],
    }
    for p in table.get(kind, []):
        if p.exists():
            return ImageFont.truetype(str(p), s(size))
    return font(kind if kind not in table else "Black", size)


def soft_text(img, xy, runs, f, alpha=1.0, anchor="ls", glow=14, glow_alpha=0.75, scale=1.0, tracking=0):
    """Text with a soft dark glow. runs: str or [(text, colour), ...] drawn as one line.
    xy is design units; anchor as PIL ('ls' left-baseline, 'ms' centre-baseline, 'rs' right-baseline)."""
    if alpha <= 0:
        return
    if isinstance(runs, str):
        runs = [(runs, T["text"])]
    widths = [f.getlength(t) + s(tracking) * len(t) for t, _ in runs]
    tw = int(sum(widths))
    asc, desc = f.getmetrics()
    pad = s(glow) * 3 + 4
    tile = Image.new("RGBA", (tw + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    x = pad
    for (t, c), wdt in zip(runs, widths):
        if tracking:
            for ch in t:
                d.text((x, pad + asc), ch, font=f, fill=tuple(c[:3]) + (255,), anchor="ls")
                x += f.getlength(ch) + s(tracking)
        else:
            d.text((x, pad + asc), t, font=f, fill=tuple(c[:3]) + (255,), anchor="ls")
            x += wdt
    if glow:
        a = tile.getchannel("A").filter(ImageFilter.GaussianBlur(s(glow) / 2))
        sh = Image.new("RGBA", tile.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * glow_alpha)))
        sh.alpha_composite(tile)
        tile = sh
    if scale != 1.0:
        tile = tile.resize((max(1, int(tile.width * scale)), max(1, int(tile.height * scale))), Image.BICUBIC)
    if alpha < 1:
        tile.putalpha(tile.getchannel("A").point(lambda v: int(v * alpha)))
    cx = {"l": 0, "m": 0.5, "r": 1}[anchor[0]]
    x0 = s(xy[0]) - int(tile.width * cx)
    y0 = s(xy[1]) - int((pad + asc) * scale)
    _composite(img, tile, x0, y0)


def wrap(txt, f, width):
    out, line = [], ""
    for w in txt.split():
        t = (line + " " + w).strip()
        if f.getlength(t) <= s(width):
            line = t
        else:
            out.append(line)
            line = w
    if line:
        out.append(line)
    return out


def _in_out(lt, dur, tin=0.18, tout=0.15):
    return clamp(lt / tin if tin else 1) * clamp((dur - lt) / tout if tout else 1)


# ---------- backgrounds, cards, shadows ----------

@lru_cache(maxsize=4)
def _bg_cached(theme):
    img = Image.new("RGBA", (W, H), T["bg"] + (255,))
    d = Draw(img)
    step = 48
    for x in range(0, 1921, step):
        d.line([s(x), 0, s(x), H], fill=T["grid"], width=2)
    for y in range(0, 1081, step):
        d.line([0, s(y), W, s(y)], fill=T["grid"], width=2)
    yy, xx = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    nx, ny = xx / (W / 8) - 0.5, yy / (H / 8) - 0.5
    r = np.sqrt(nx ** 2 * 1.2 + ny ** 2 * 2.0)
    if T["glow"]:
        g = np.clip((r - 0.25) / 0.45, 0, 1) ** 1.4
        glow = np.zeros((H // 8, W // 8, 4), np.uint8)
        glow[..., :3] = T["glow"]
        glow[..., 3] = (g * 150).astype(np.uint8)
        img.alpha_composite(Image.fromarray(glow, "RGBA").resize((W, H), Image.BICUBIC))
    vig = np.zeros((H // 8, W // 8, 4), np.uint8)
    vig[..., 3] = (np.clip((r - 0.35) / 0.5, 0, 1) ** 2 * (170 if _theme == "dark" else 40)).astype(np.uint8)
    img.alpha_composite(Image.fromarray(vig, "RGBA").resize((W, H), Image.BICUBIC))
    return img


def bg(img):
    """Theme background (grid + edge glow + vignette) for full-screen beats."""
    img.alpha_composite(_bg_cached(_theme))


@lru_cache(maxsize=32)
def _shadow(w, h, r, blur):
    pad = blur * 3
    m = Image.new("L", (w + 2 * pad, h + 2 * pad), 0)
    ImageDraw.Draw(m).rounded_rectangle([pad, pad, pad + w, pad + h], radius=r, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    out.putalpha(m.point(lambda v: int(v * 0.55)))
    return out, pad


def card(img, sprite, cx, cy, w, lt=99.0, t_in=0.0, radius=22, tilt=0.0, push=0.03, dur=4.0, alpha=1.0,
         border=None):
    """A rounded card with a drop shadow that slides up and fades in at t_in, then pushes in slowly.
    sprite: RGBA image fitted to width w (design units). tilt: degrees of rotation."""
    p = ease_out(prog(lt, t_in, 0.28))
    if p <= 0 or alpha <= 0:
        return
    z = 1 + push * ease_in_out((lt - t_in) / max(dur, 0.1))
    ww = s(w * z)
    hh = int(sprite.height * ww / sprite.width)
    sp = sprite.resize((ww, hh), Image.LANCZOS)
    r = s(radius)
    m = Image.new("L", (ww, hh), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, ww - 1, hh - 1], radius=r, fill=255)
    sp.putalpha(Image.fromarray(np.minimum(np.array(sp.getchannel("A")), np.array(m))))
    if border:
        ImageDraw.Draw(sp).rounded_rectangle([0, 0, ww - 1, hh - 1], radius=r, outline=border, width=s(2))
    sh, pad = _shadow(ww, hh, r, s(18))
    tile = Image.new("RGBA", sh.size, (0, 0, 0, 0))
    tile.alpha_composite(sh, (0, s(10)))
    tile.alpha_composite(sp, (pad, pad))
    a = p * alpha
    if a < 1:
        tile.putalpha(tile.getchannel("A").point(lambda v: int(v * a)))
    if tilt:
        tile = tile.rotate(tilt, resample=Image.BICUBIC, expand=True)
    y = cy + 36 * (1 - p)
    _composite(img, tile, s(cx) - tile.width // 2, s(y) - tile.height // 2)


def panel(w, h, fill=None, radius=22):
    """Blank card sprite (design units) to draw charts and text on; returns (sprite, Draw)."""
    im = Image.new("RGBA", (s(w), s(h)), (fill or T["card"]) + (255,))
    return im, Draw(im)


def source(img, text, alpha=1.0):
    """Tiny source line bottom-right; every borrowed visual gets one."""
    soft_text(img, (1890, 1062), [(text, (210, 206, 200) if _theme == "dark" else (90, 94, 104))],
              ffont("Medium", 17), alpha=alpha * 0.85, anchor="rs", glow=4, glow_alpha=0.6)


# ---------- media ----------

def clip_frames(path, out_dir=None, fps=FPS, width=1280, start=0.0, length=None):
    """Extract a video clip to JPEG frames once (cached). Returns the folder for frame_at()."""
    path = Path(path)
    out = Path(out_dir) if out_dir else path.parent / f"{path.stem}_frames{width}"
    if not out.exists() or not any(out.iterdir()):
        out.mkdir(parents=True, exist_ok=True)
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", str(path)]
        if length:
            cmd += ["-t", f"{length}"]
        cmd += ["-vf", f"fps={fps},scale={width}:-2", "-q:v", "3", str(out / "f_%05d.jpg")]
        subprocess.run(cmd, check=True)
    return out


@lru_cache(maxsize=96)
def _frame(folder, i):
    files = sorted(Path(folder).glob("f_*.jpg"))
    return Image.open(files[min(i, len(files) - 1)]).convert("RGBA")


def frame_at(folder, lt, fps=FPS):
    return _frame(str(folder), max(0, int(lt * fps)))


def media(src, lt):
    """src: image path, frame folder (from clip_frames) or a ready RGBA Image."""
    if isinstance(src, Image.Image):
        return src
    p = Path(src)
    return frame_at(p, lt) if p.is_dir() else load_image(str(p))


# ================= beats =================

def keyword(runs, x=None, y=700, size=96, accent=None, kind="key", tin=0.16, tout=0.14, anchor=None, upper=False):
    """Overlay: one or two words popping over the speaker on the spoken word.
    runs: 'text' or [(text, colour)]; accent=word index (or list) to colour in the theme accent.
    x=None centres it. Keep it off the face: default sits low-left or centred low."""
    def fn(img, lt, dur):
        r = runs.upper() if upper and isinstance(runs, str) else runs
        if isinstance(r, str):
            words = r.split(" ")
            acc = accent if isinstance(accent, (list, tuple)) else ([accent] if accent is not None else [])
            r = [(w + (" " if i < len(words) - 1 else ""), T["accent"] if i in acc else WHITE)
                 for i, w in enumerate(words)]
        p = prog(lt, 0, tin)
        a = _in_out(lt, dur, tin, tout)
        sc = 1.18 - 0.18 * ease_back(p, 2.2) if p < 1 else 1.0
        anc = anchor or ("ms" if x is None else "ls")
        soft_text(img, (960 if x is None else x, y), r, ffont(kind, size), alpha=a, anchor=anc, scale=sc, glow=16)
    return fn


def tag(text, x=40, y=1030, size=46):
    """Overlay: a persistent label bottom-left (e.g. 'Meinung' / 'Opinion') held for a whole stretch."""
    def fn(img, lt, dur):
        a = _in_out(lt, dur, 0.25, 0.25)
        soft_text(img, (x, y), [(text, WHITE)], ffont("key", size), alpha=a, glow=12)
    return fn


def question_fill(char="?", count=12, y=620, size=150, stagger=0.035):
    """Overlay: a row of question marks filling the frame left to right."""
    def fn(img, lt, dur):
        f = ffont("key", size)
        step = 1920 / count
        for i in range(count):
            p = prog(lt, i * stagger, 0.16)
            if p > 0:
                soft_text(img, (step * (i + 0.5), y), [(char, WHITE)], f, anchor="ms",
                          alpha=p * _in_out(lt, dur, 0.01, 0.15), scale=1.25 - 0.25 * ease_back(p), glow=18)
    return fn


def roman(n):
    return ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][n]


@lru_cache(maxsize=2)
def _warm_texture():
    rng = np.random.default_rng(3)
    small = rng.normal(0, 1, (H // 16, W // 16)).astype(np.float32)
    big = np.array(Image.fromarray(((small - small.min()) / np.ptp(small) * 255).astype(np.uint8))
                   .resize((W // 4, H // 4), Image.BICUBIC)).astype(np.float32) / 255
    fine = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32) * 0.06
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
    r = np.sqrt(((xx / (W / 4)) - 0.5) ** 2 * 1.3 + ((yy / (H / 4)) - 0.55) ** 2 * 2.2)
    lum = np.clip(0.55 - r * 0.9 + (big - 0.5) * 0.35 + fine, 0, 1)
    rgb = np.stack([lum * 150 + 18, lum * 92 + 12, lum * 48 + 10], -1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, "RGB").resize((W, H), Image.BICUBIC).convert("RGBA")


def metal_text(img, xy, txt, size, lt, kind="key", anchor="ms", scale=1.0, alpha=1.0):
    """Silver/metallic italic headline (vertical gradient + soft shadow), for title and chapter cards."""
    f = ffont(kind, size)
    tw = int(f.getlength(txt)) + s(20)
    asc, desc = f.getmetrics()
    m = Image.new("L", (tw, asc + desc), 0)
    ImageDraw.Draw(m).text((s(10), asc), txt, font=f, fill=255, anchor="ls")
    g = np.linspace(0, 1, m.height, dtype=np.float32)[:, None]
    shine = 0.5 + 0.5 * np.cos((g - 0.45) * 5.5)
    col = np.zeros((m.height, tw, 4), np.uint8)
    for i, (lo, hi) in enumerate(((150, 250), (146, 246), (142, 240))):
        col[..., i] = (lo + (hi - lo) * shine).astype(np.uint8)
    col[..., 3] = np.array(m)
    tile = Image.fromarray(col, "RGBA")
    pad = s(30)
    out = Image.new("RGBA", (tile.width + 2 * pad, tile.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh.putalpha(Image.new("L", out.size, 0))
    sm = Image.new("L", out.size, 0)
    sm.paste(m, (pad + s(3), pad + s(5)))
    sh.putalpha(sm.filter(ImageFilter.GaussianBlur(s(8))).point(lambda v: int(v * 0.8)))
    out.alpha_composite(sh)
    out.alpha_composite(tile, (pad, pad))
    if scale != 1:
        out = out.resize((int(out.width * scale), int(out.height * scale)), Image.BICUBIC)
    if alpha < 1:
        out.putalpha(out.getchannel("A").point(lambda v: int(v * alpha)))
    cx = {"l": 0, "m": 0.5, "r": 1}[anchor[0]]
    _composite(img, out, s(xy[0]) - int(out.width * cx), s(xy[1]) - int((pad + asc) * scale))


def chapter(n, title, label="Kapitel", numeral="roman", size=92):
    """Full: 'Kapitel II: Die Ursachen' in metallic italic on a warm dark texture, slow push-in.
    numeral="arabic" gives 'Flag 1: --enforce-eager' (better for numbered tech items)."""
    num = roman(n) if numeral == "roman" else str(n)

    def fn(img, lt, dur):
        img.alpha_composite(_warm_texture())
        z = 1.0 + 0.05 * ease_in_out(lt / max(dur, 0.1))
        a = ease_out(prog(lt, 0.05, 0.4)) * _in_out(lt, dur, 0.01, 0.3)
        metal_text(img, (960, 570), f"{label} {num}: {title}", size, lt, scale=z, alpha=a)
    return fn


def title_card(title, subtitle=None, image=None, sub_t=0.5):
    """Full: video title in big metallic italic over a darkened warm photo, serif subtitle below."""
    def fn(img, lt, dur):
        if image:
            src = load_image(str(image))
            z = 1.0 + 0.06 * ease_in_out(lt / max(dur, 0.1))
            cw, ch = src.width / z, src.height / z
            fr = src.resize((W, H), Image.BICUBIC,
                            box=((src.width - cw) / 2, (src.height - ch) / 2, (src.width + cw) / 2, (src.height + ch) / 2))
            fr = Image.blend(fr.convert("RGB"), Image.new("RGB", (W, H), (40, 22, 10)), 0.45).convert("RGBA")
            img.alpha_composite(fr)
            img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 70)))
        else:
            img.alpha_composite(_warm_texture())
        a = ease_out(prog(lt, 0.1, 0.45))
        metal_text(img, (960, 560), title, 104, lt, alpha=a, scale=1 + 0.03 * ease_in_out(lt / max(dur, 0.1)))
        if subtitle:
            soft_text(img, (960, 650), [(subtitle, (238, 232, 222))], ffont("serif", 48), anchor="ms",
                      alpha=ease_out(prog(lt, sub_t, 0.4)), glow=8)
    return fn


def glitch(text, size=110, y=560, settle=0.45, collage=(), seed=1):
    """Full on theme bg: dramatic serif caps with RGB split and jitter that settles; optional photo collage
    [(path, cx, cy, w, t_in, tilt)] around it."""
    rng = np.random.default_rng(seed)
    jit = rng.normal(0, 1, (400, 3))

    def fn(img, lt, dur):
        bg(img)
        for (p, cx, cy, w, t_in, tilt) in collage:
            card(img, load_image(str(p)), cx, cy, w, lt, t_in, radius=6, tilt=tilt, dur=dur)
        f = ffont("type", size)
        lines = text.split("\n")
        k = int(lt * 30) % 400
        amp = (1 - ease_out(prog(lt, 0, settle))) * 18 + 2
        for li, ln in enumerate(lines):
            yy = y + (li - (len(lines) - 1) / 2) * size * 1.15
            for ci, col in enumerate(((255, 40, 40), (40, 255, 230), T["text"])):
                dx = jit[k, ci] * amp if ci < 2 else 0
                soft_text(img, (960 + dx, yy + jit[k, 2] * amp * 0.3 * (ci < 2)), [(ln, col)], f, anchor="ms",
                          alpha=(0.55 if ci < 2 else 1) * _in_out(lt, dur, 0.05, 0.15), glow=0 if ci < 2 else 10,
                          tracking=6)
    return fn


def icon_tiles(items, y=560, tile=240, gap=120, label_size=38, upper=True):
    """Full on theme bg: 2-4 glass tiles, each popping in on its word.
    items: [(label, icon_path_or_None, t_in), ...] icon_path should be a white line icon PNG with alpha."""
    def fn(img, lt, dur):
        bg(img)
        n = len(items)
        total = n * tile + (n - 1) * gap
        x0 = 960 - total / 2 + tile / 2
        for i, (label, icon, t_in) in enumerate(items):
            p = prog(lt, t_in, 0.3)
            if p <= 0:
                continue
            cx = x0 + i * (tile + gap)
            spr = Image.new("RGBA", (s(tile), s(tile)), (0, 0, 0, 0))
            d = Draw(spr)
            d.rounded_rectangle([0, 0, s(tile) - 1, s(tile) - 1], radius=s(26), fill=(150, 80, 60, 120)
                                if _theme == "dark" else (255, 255, 255, 230), outline=(255, 255, 255, 60), width=s(2))
            if icon:
                ic = load_image(str(icon))
                ic = ic.resize((s(tile * 0.55), int(ic.height * s(tile * 0.55) / ic.width)), Image.LANCZOS)
                spr.alpha_composite(ic, ((spr.width - ic.width) // 2, (spr.height - ic.height) // 2))
            else:          # no icon yet: the label's initial as a placeholder glyph
                d.d.text((spr.width // 2, spr.height // 2), label[:1].upper(), font=ffont("key", tile * 0.45),
                         fill=(255, 255, 255, 230) if _theme == "dark" else T["accent"] + (255,), anchor="mm")
            paste_scaled(img, spr, cx, y, ease_back(p), min(1, p * 2.5))
            soft_text(img, (cx, y - tile / 2 - 26), [(label.upper() if upper else label, T["text"])], ffont("key", label_size),
                      anchor="ms", alpha=min(1, p * 2), glow=8)
    return fn


def phone_clip(src, words=(), x=470, w=330, tilt=-2.0, credit=None, word_x=1080, word_y=560, word_size=58):
    """Full on theme bg: a vertical social clip card on the left, the spoken words beside it.
    words: [(lt, 'text', accent_bool), ...] each replaces the previous (karaoke style)."""
    def fn(img, lt, dur):
        bg(img)
        im = media(src, lt)
        if im.width / im.height > 9 / 16:          # crop a landscape source to a 9:16 phone frame
            cw = int(im.height * 9 / 16)
            im = im.crop(((im.width - cw) // 2, 0, (im.width + cw) // 2, im.height))
        card(img, im, x, 540, w, lt, 0.0, radius=26, tilt=tilt, dur=dur)
        cur = [wd for wd in words if wd[0] <= lt]
        if cur:
            _, txt, acc = cur[-1]
            soft_text(img, (word_x, word_y), [(txt, T["accent"] if acc else WHITE)], ffont("key", word_size),
                      anchor="ls", glow=10)
        if credit:
            source(img, credit)
    return fn


def float_card(src, w=1200, cx=960, cy=540, tilt=0.0, credit=None, t_in=0.0, on_bg=True, caption=None):
    """Full (on_bg) or overlay: a screenshot, photo or clip on a floating card with shadow and slow push-in."""
    def fn(img, lt, dur):
        if on_bg:
            bg(img)
        card(img, media(src, lt), cx, cy, w, lt, t_in, tilt=tilt, dur=dur)
        if caption:
            soft_text(img, (cx, cy + 460), [(caption, T["text"])], ffont("keyb", 36), anchor="ms",
                      alpha=ease_out(prog(lt, t_in + 0.3, 0.3)), glow=8)
        if credit:
            source(img, credit)
    return fn


def article(src, marks=(), w=1250, credit=None, crop=None, push=0.06, color=(255, 214, 0)):
    """Full: article/headline screenshot on a card; a yellow highlighter sweeps each mark on its word.
    marks: [(x0, y0, x1, y1, t), ...] in fractions of the (cropped) screenshot."""
    def fn(img, lt, dur):
        bg(img)
        im = load_image(str(src))
        if crop:
            im = im.crop((int(crop[0] * im.width), int(crop[1] * im.height),
                          int(crop[2] * im.width), int(crop[3] * im.height)))
        im = im.copy()
        hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(hl)
        for (x0, y0, x1, y1, t) in marks:
            p = ease_out(prog(lt, t, 0.45))
            if p > 0:
                xa, xb = x0 * im.width, x0 * im.width + (x1 - x0) * im.width * p
                d.rectangle([xa, y0 * im.height, xb, y1 * im.height], fill=color + (110,))
        im = Image.alpha_composite(im, hl)
        card(img, im, 960, 540, w, lt, 0.0, push=push, dur=dur)
        if credit:
            source(img, credit)
    return fn


def big_number(value, sub=None, t_count=0.1, count=True, w=820, h=320, label=None):
    """Full: white card with one huge figure counting up and a small breakdown line.
    value: number (formatted with dots) or a ready string like '$4.000.000'."""
    def fmt(v):
        return f"{int(v):,}".replace(",", ".")

    def fn(img, lt, dur):
        bg(img)
        sp, d = panel(w, h)
        if isinstance(value, (int, float)) and count:
            v = value * ease_out(prog(lt, t_count, 0.9))
            txt = fmt(v)
        else:
            txt = str(value)
        if label:
            d.d.text((s(w / 2), s(64)), label, font=ffont("Medium", 24), fill=T["card_sub"], anchor="ms")
        d.d.text((s(w / 2), s(h / 2 + 36)), txt, font=ffont("Bold", 92), fill=T["card_ink"], anchor="ms")
        if sub:
            d.d.text((s(w / 2), s(h / 2 + 100)), sub, font=ffont("Medium", 26), fill=T["accent"], anchor="ms")
        card(img, sp, 960, 540, w, lt, 0.0, dur=dur, push=0.02)
    return fn


def bar_chart(labels, values, highlight=None, delta=None, delta_t=1.2, title=None, unit="", w=1300, h=640,
              tilt=-3.0, credit=None, stagger=0.06, fmt="{:,.0f}"):
    """Full: white chart card, bars grow one after another, the key bar in red, a big red delta pops after."""
    def fn(img, lt, dur):
        bg(img)
        sp, d = panel(w, h)
        n = len(values)
        top = max(values) * 1.15
        x0, x1, y0, y1 = 70, w - 40, 110, h - 80
        bw = (x1 - x0) / n * 0.62
        if title:
            d.d.text((s(40), s(64)), title, font=ffont("Bold", 32), fill=T["card_ink"], anchor="ls")
        d.line([s(x0), s(y1), s(x1), s(y1)], fill=(210, 210, 214), width=s(2))
        for i, (lab, v) in enumerate(zip(labels, values)):
            p = ease_out(prog(lt, 0.15 + i * stagger, 0.5))
            cx = x0 + (i + 0.5) * (x1 - x0) / n
            bh = (y1 - y0) * v / top * p
            col = T["alert"] if i == highlight else (156, 156, 162)
            d.rectangle([s(cx - bw / 2), s(y1 - bh), s(cx + bw / 2), s(y1)], fill=col)
            if p > 0.6:
                d.d.text((s(cx), s(y1 - bh - 12)), fmt.format(v).replace(",", ".") + unit,
                         font=ffont("SemiBold", 24), fill=T["alert"] if i == highlight else T["card_ink"], anchor="ms")
            d.d.text((s(cx), s(y1 + 40)), str(lab), font=ffont("Medium", 24), fill=T["card_sub"], anchor="ms")
        card(img, sp, 960, 560, w, lt, 0.0, tilt=tilt, dur=dur)
        if delta:
            p = prog(lt, delta_t, 0.3)
            if p > 0:
                soft_text(img, (1340, 300), [(delta, T["alert"])], ffont("key", 84), anchor="ms",
                          scale=1.3 - 0.3 * ease_back(p), alpha=min(1, p * 2), glow=22, glow_alpha=0.5)
        if credit:
            source(img, credit)
    return fn


def hbars(labels, values, highlight=(), title=None, w=1100, h=700, credit=None, unit="%", t0=0.15, stagger=0.05):
    """Full: ranked horizontal bars (largest first), highlighted rows in red."""
    order = sorted(range(len(values)), key=lambda i: -values[i])

    def fn(img, lt, dur):
        bg(img)
        sp, d = panel(w, h)
        if title:
            d.d.text((s(40), s(62)), title, font=ffont("Bold", 32), fill=T["card_ink"], anchor="ls")
        n = len(order)
        rowh = (h - 120) / n
        lx, bx0, bx1 = 40, w * 0.45, w - 90
        top = max(values)
        for r, i in enumerate(order):
            y = 100 + r * rowh + rowh / 2
            p = ease_out(prog(lt, t0 + r * stagger, 0.45))
            col = T["alert"] if i in highlight else (150, 150, 158)
            d.d.text((s(bx0 - 16), s(y)), labels[i], font=ffont("Medium", 24), fill=T["card_ink"], anchor="rm")
            d.rectangle([s(bx0), s(y - rowh * 0.3), s(bx0 + (bx1 - bx0) * values[i] / top * p), s(y + rowh * 0.3)],
                        fill=col)
            if p > 0.7:
                d.d.text((s(bx0 + (bx1 - bx0) * values[i] / top * p + 10), s(y)), f"{values[i]:g}{unit}",
                         font=ffont("SemiBold", 22), fill=T["card_sub"], anchor="lm")
        card(img, sp, 960, 540, w, lt, 0.0, dur=dur)
        if credit:
            source(img, credit)
    return fn


def line_chart(xs, series, mark=None, title=None, w=1300, h=620, draw_t=(0.2, 1.4), credit=None, yfmt="{:.1f}%"):
    """Full: lines draw left to right, end labels, one point marked with a red glow.
    series: [(name, values, colour_or_None)], mark: (series_idx, x_idx, label, t)."""
    def fn(img, lt, dur):
        bg(img)
        sp, d = panel(w, h)
        if title:
            d.d.text((s(40), s(62)), title, font=ffont("Bold", 32), fill=T["card_ink"], anchor="ls")
        allv = [v for _, vs, _ in series for v in vs]
        lo, hi = min(allv) * 0.85, max(allv) * 1.1
        x0, x1, y0, y1 = 80, w - 230, 100, h - 70
        X = lambda i: x0 + (x1 - x0) * i / (len(xs) - 1)
        Y = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo)
        for i, xv in enumerate(xs):
            if len(xs) <= 12 or i % max(1, len(xs) // 8) == 0:
                d.d.text((s(X(i)), s(y1 + 34)), str(xv), font=ffont("Medium", 22), fill=T["card_sub"], anchor="ms")
        p = ease_in_out(prog(lt, draw_t[0], draw_t[1]))
        for si, (name, vs, col) in enumerate(series):
            col = col or ((60, 60, 66) if si == 0 else (150, 150, 158))
            k = p * (len(vs) - 1)
            pts = [(s(X(i)), s(Y(v))) for i, v in enumerate(vs) if i <= k]
            j = int(k)
            if j < len(vs) - 1:
                f = k - j
                pts.append((s(X(j + f)), s(Y(vs[j] + (vs[j + 1] - vs[j]) * f))))
            if len(pts) > 1:
                d.line(pts, fill=col, width=s(4), joint="curve")
            if p >= 1:
                d.d.text((s(x1 + 14), s(Y(vs[-1]))), f"{yfmt.format(vs[-1])}  {name}", font=ffont("SemiBold", 22),
                         fill=col, anchor="lm")
        if mark:
            si, xi, lab, t = mark
            q = prog(lt, t, 0.35)
            if q > 0:
                mx, my = X(xi), Y(series[si][1][xi])
                glow = Image.new("RGBA", sp.size, (0, 0, 0, 0))
                ImageDraw.Draw(glow).ellipse([s(mx - 40), s(my - 40), s(mx + 40), s(my + 40)], fill=T["alert"] + (150,))
                glow = glow.filter(ImageFilter.GaussianBlur(s(16)))
                glow.putalpha(glow.getchannel("A").point(lambda v: int(v * q)))
                sp.alpha_composite(glow)
                d.d.text((s(mx), s(my - 38)), lab, font=ffont("Bold", 26), fill=T["alert"], anchor="ms")
        card(img, sp, 960, 540, w, lt, 0.0, dur=dur)
        if credit:
            source(img, credit)
    return fn


def _person(d, cx, cy, size, col):
    r = size * 0.2
    d.ellipse([s(cx - r), s(cy - size * 0.5), s(cx + r), s(cy - size * 0.5 + 2 * r)], fill=col)
    d.rounded_rectangle([s(cx - size * 0.3), s(cy - size * 0.05), s(cx + size * 0.3), s(cy + size * 0.5)],
                        radius=s(size * 0.18), fill=col)


def people(n, k, label=None, t_k=0.6, size=120, gap=60, y=500, stagger=0.07):
    """Full: a row of n pictogram people popping in; the last k turn red at t_k; label pops under."""
    def fn(img, lt, dur):
        bg(img)
        total = n * size + (n - 1) * gap
        for i in range(n):
            p = prog(lt, i * stagger, 0.25)
            if p <= 0:
                continue
            cx = 960 - total / 2 + size / 2 + i * (size + gap)
            red = i >= n - k and lt >= t_k
            spr = Image.new("RGBA", (s(size * 1.4), s(size * 1.4)), (0, 0, 0, 0))
            _person(Draw(spr), size * 0.7, size * 0.7, size, (T["alert"] if red else T["text"]) + (255,))
            paste_scaled(img, spr, cx, y, ease_back(p), min(1, p * 2))
        if label:
            soft_text(img, (960, y + 170), [(label, T["text"])], ffont("key", 64), anchor="ms",
                      alpha=ease_out(prog(lt, t_k, 0.3)), glow=10)
    return fn


def definition(term, body, w=1100, t_body=0.25, credit=None):
    """Overlay (use with blur): a glass panel with the term in bold and a short definition."""
    def fn(img, lt, dur):
        f = ffont("Regular", 30)
        lines = wrap(body, f, w - 80)
        h = 120 + len(lines) * 44
        a = _in_out(lt, dur, 0.25, 0.2)
        x0, y0 = 960 - w / 2, 540 - h / 2
        d = Draw(img)
        d.rounded_rectangle([s(x0), s(y0), s(x0 + w), s(y0 + h)], radius=s(18),
                            fill=(20, 18, 18, int(200 * a)) if _theme == "dark" else (255, 255, 255, int(235 * a)),
                            outline=(255, 255, 255, int(40 * a)), width=s(2))
        col = T["text"] if _theme == "dark" else T["card_ink"]
        soft_text(img, (x0 + 40, y0 + 68), [(term, col)], ffont("Bold", 38), alpha=a, glow=0)
        for i, ln in enumerate(lines):
            soft_text(img, (x0 + 40, y0 + 120 + i * 44), [(ln, col)], f,
                      alpha=a * ease_out(prog(lt, t_body + i * 0.05, 0.3)), glow=0)
        if credit:
            source(img, credit, a)
    return fn


def compare(left, right, t_right=1.0, w=1400, h=600, people=True):
    """Full: two columns on one card. left/right = (title, [lines], colour_or_None). Right side appears at t_right."""
    hh = h if people else min(h, 380)

    def fn(img, lt, dur):
        bg(img)
        sp, d = panel(w, hh)
        d.line([s(w / 2), s(50), s(w / 2), s(hh - 50)], fill=(222, 222, 226), width=s(2))
        for side, (title, lines, col), t in ((0, left, 0.15), (1, right, t_right)):
            p = ease_out(prog(lt, t, 0.35))
            if p <= 0:
                continue
            cx = w * (0.25 + 0.5 * side)
            c = (col or T["card_ink"]) + (int(255 * p),)
            ty = 270 if people else 140
            if people:
                _person(d, cx, 150, 110, c)
            d.d.text((s(cx), s(ty)), title, font=ffont("Bold", 40 if not people else 36), fill=c, anchor="ms")
            for i, ln in enumerate(lines):
                d.d.text((s(cx), s(ty + 70 + i * 52)), ln, font=ffont("Medium", 28), fill=T["card_sub"] + (int(255 * p),),
                         anchor="ms")
        card(img, sp, 960, 540, w, lt, 0.0, dur=dur)
    return fn


def logo_wall(paths, blur=10, alpha=0.55):
    """Overlay (use with blur on the speaker): big brand logos scattered behind/around the speaker, softened."""
    pos = [(330, 300), (1590, 300), (300, 800), (1620, 790), (960, 160)]

    def fn(img, lt, dur):
        a = _in_out(lt, dur, 0.3, 0.3) * alpha
        for i, p in enumerate(paths[:5]):
            im = load_image(str(p))
            im = im.resize((s(520), int(im.height * s(520) / im.width)), Image.LANCZOS)
            im = im.filter(ImageFilter.GaussianBlur(s(blur) / 4))
            q = ease_out(prog(lt, i * 0.12, 0.4))
            paste_scaled(img, im, *pos[i], scale=1.0 + 0.04 * lt / max(dur, 0.1), alpha=a * q)
    return fn


def broll(src, credit=None, push=(1.0, 1.06)):
    """Full: full-frame B-roll photo or clip with a slow push-in (cinematic, 1-3 s)."""
    def fn(img, lt, dur):
        im = media(src, lt).convert("RGB")
        z = push[0] + (push[1] - push[0]) * ease_in_out(lt / max(dur, 0.1))
        tw, th = im.width / z, im.height / z
        r = W / H
        if tw / th > r:
            tw = th * r
        else:
            th = tw / r
        fr = im.resize((W, H), Image.BICUBIC, box=((im.width - tw) / 2, (im.height - th) / 2,
                                                  (im.width + tw) / 2, (im.height + th) / 2))
        img.paste(fr.convert("RGBA"), (0, 0))
        if credit:
            source(img, credit)
    return fn


def stamp_stack(papers=3, word="ABSAGE", t_stamp=0.5):
    """Overlay (use with blur): papers fly in and a red stamp word lands on the top one."""
    def fn(img, lt, dur):
        for i in range(papers):
            p = ease_out(prog(lt, i * 0.08, 0.3))
            if p <= 0:
                continue
            sp = Image.new("RGBA", (s(300), s(380)), (248, 248, 246, 255))
            dd = ImageDraw.Draw(sp)
            for k in range(9):
                dd.rectangle([s(36), s(70 + k * 30), s(264 - (k % 3) * 40), s(78 + k * 30)], fill=(205, 205, 205))
            paste_scaled(img, sp, 1450 + i * 26 + 300 * (1 - p), 520 - i * 20, 1.0, p, angle=-6 + i * 5)
        q = prog(lt, t_stamp, 0.18)
        if q > 0:
            f = ffont("Black", 52)
            st = Image.new("RGBA", (s(300), s(110)), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([s(6), s(6), st.width - s(6), st.height - s(6)], radius=s(10),
                                 outline=(222, 40, 40, 255), width=s(5))
            sd.text((st.width // 2, st.height // 2), word, font=f, fill=(222, 40, 40, 255), anchor="mm")
            i = papers - 1
            paste_scaled(img, st, 1450 + i * 26, 520 - i * 20, 1.6 - 0.6 * ease_out(q), min(1, q * 2), angle=8)
    return fn


def terminal(lines, w=1300, h=560, title="bash", cps=45, x=960, y=540, font_size=30, credit=None):
    """Full: a terminal window on the theme bg; each line types out from its time.
    lines: [(text, t_in, colour_or_None), ...]; text starting with '$ ' gets a green prompt."""
    def fn(img, lt, dur):
        bg(img)
        sp, d = panel(w, h, fill=(24, 24, 28))
        d.rectangle([0, 0, s(w), s(46)], fill=(40, 40, 46))
        for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))):
            d.ellipse([s(22 + i * 30), s(15), s(38 + i * 30), s(31)], fill=c)
        d.d.text((s(w / 2), s(24)), title, font=ffont("Medium", 18), fill=(150, 150, 158), anchor="mm")
        f = ffont("mono", font_size)
        yy = 90
        for text, t_in, col in lines:
            if lt < t_in:
                break
            n = int((lt - t_in) * cps) + 1
            shown = text[:n]
            xx = 36
            if shown.startswith("$ "):
                d.d.text((s(xx), s(yy)), "$", font=f, fill=(80, 210, 120), anchor="ls")
                xx += font_size * 1.2
                shown = shown[2:]
            d.d.text((s(xx), s(yy)), shown, font=f, fill=col or (226, 226, 230), anchor="ls")
            if n < len(text) or (int(lt * 2) % 2 == 0 and (text, t_in, col) == lines[-1]):
                cx = s(xx) + int(f.getlength(shown)) + s(4)
                d.rectangle([cx, s(yy - font_size * 0.8), cx + s(font_size * 0.55), s(yy + 4)], fill=(226, 226, 230))
            yy += font_size * 1.55
        card(img, sp, x, y, w, lt, 0.0, dur=dur, push=0.02)
        if credit:
            source(img, credit)
    return fn


def stack_bar(segments, title=None, w=1400, h=330, y=540, credit=None, note=None, note_t=None):
    """Full: one horizontal stacked bar (e.g. GPU memory) whose parts slide in on their words.
    segments: [(label, fraction, colour_or_None, t_in), ...] fractions of the full bar (no fake numbers needed)."""
    def fn(img, lt, dur):
        bg(img)
        sp, d = panel(w, h)
        if title:
            d.d.text((s(40), s(62)), title, font=ffont("Bold", 32), fill=T["card_ink"], anchor="ls")
        x0, x1, y0, y1 = 40, w - 40, 110, 210
        d.rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], radius=s(12), fill=(232, 232, 236))
        cur = x0
        for i, (lab, frac, col, t_in) in enumerate(segments):
            p = ease_out(prog(lt, t_in, 0.45))
            if p <= 0:
                cur += (x1 - x0) * frac
                continue
            seg_w = (x1 - x0) * frac * p
            col = col or [(120, 120, 128), (165, 165, 172), (200, 200, 206)][i % 3]
            d.rectangle([s(cur), s(y0), s(cur + seg_w), s(y1)], fill=col)
            if p > 0.5:
                d.d.text((s(cur + (x1 - x0) * frac / 2), s(y1 + 44)), lab, font=ffont("SemiBold", 26),
                         fill=col if col == T["alert"] else T["card_ink"], anchor="ms")
            cur += (x1 - x0) * frac
        if note and note_t is not None:
            q = ease_out(prog(lt, note_t, 0.3))
            if q > 0:
                d.d.text((s(w / 2), s(h - 30)), note, font=ffont("Medium", 24), fill=T["card_sub"] + (int(255 * q),),
                         anchor="ms")
        card(img, sp, 960, y, w, lt, 0.0, dur=dur)
        if credit:
            source(img, credit)
    return fn


def statement(lines, size=86, y=None, gap=1.35, kind="key"):
    """Full on theme bg: one to three big lines, each popping in on its word.
    lines: [(runs, t_in), ...] runs as in keyword() ('text' or [(text, colour), ...])."""
    def fn(img, lt, dur):
        bg(img)
        n = len(lines)
        y0 = (y if y is not None else 560) - (n - 1) * size * gap / 2
        for i, (runs, t_in) in enumerate(lines):
            p = prog(lt, t_in, 0.2)
            if p <= 0:
                continue
            r = [(runs, T["text"])] if isinstance(runs, str) else runs
            soft_text(img, (960, y0 + i * size * gap), r, ffont(kind, size), anchor="ms", alpha=min(1, p * 2),
                      scale=1.15 - 0.15 * ease_back(p, 2.0), glow=16)
    return fn


SFX_FOR = {  # suggested explainer.sfx kinds per beat
    "keyword": "pop", "tag": None, "question_fill": "tick", "chapter": "rise", "title_card": "rise",
    "glitch": "type:0.5", "icon_tiles": "pop", "phone_clip": "whoosh", "float_card": "whoosh", "article": "paper",
    "big_number": "rise", "bar_chart": "whoosh", "hbars": "whoosh", "line_chart": "whoosh", "people": "pop",
    "definition": "whoosh", "compare": "whoosh", "terminal": "type:1.2", "statement": "pop", "stack_bar": "whoosh", "logo_wall": "whoosh", "broll": None, "stamp_stack": "stamp",
}
