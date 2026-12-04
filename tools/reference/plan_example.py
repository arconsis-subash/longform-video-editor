"""Part 2 - What happens when a prompt comes in: overlay plan on the final episode's word timings.

usage: plan.py still <t> [<t> ...]      -> stills/t_<t>.jpg (quick visual check)
       plan.py list                     -> scene list
       plan.py render [start end]       -> ~/Desktop/Model deployment final/edited/2 - ....mp4
"""
import json, math, random, subprocess, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from explainer import *          # noqa: F401,F403
import explainer as X

P = Path(__file__).resolve().parent
A = P.parent / "assets"
SRC = str(Path.home() / "Desktop/Model deployment final/2 - What happens when a prompt comes in.mp4")
OUT = Path.home() / "Desktop/Model deployment final/edited/2 - What happens when a prompt comes in.mp4"
WORDS = json.load(open(P / "words.json"))
VIOLET = (196, 150, 230)


def at(word, after=0.0):
    """Start time of the first word starting with `word` (case-insensitive) at or after `after`."""
    w0 = word.lower()
    for w in WORDS:
        if w["s"] >= after - 0.05 and w["w"].lower().strip(".,?!").startswith(w0):
            return w["s"]
    raise KeyError(f"{word} after {after}")


scenes, events, zooms = [], [], []


def add(t0, t1, kind="full", name="", tin=0.45, tout=0.4):
    def deco(fn):
        sc = Scene(t0, t1, fn, kind, name or fn.__name__, tin, tout)
        scenes.append(sc)
        if kind == "full":
            events.append((t0, "whoosh"))
        return fn
    return deco


def chain():
    """Hand the last two full scenes over with one paper wipe instead of flashing the video between them.
    The earlier scene is held until the new one has fully wiped in, so the new scene keeps its own t0 (its
    word-synced local times stay exact)."""
    a, b = scenes[-2], scenes[-1]
    assert a.kind == b.kind == "full", (a.name, b.name)
    a.tout = 0
    a.t1 = b.t0 + b.tin
    events[:] = [(t, k) for t, k in events if not (k == "whoosh" and abs(t - b.t0) < 0.01)]
    events.append((b.t0, "paper"))


def strip(img, lt, title, sub, x=80, y=850, w=600, seed=3, sub_color=(150, 84, 30), sub_t=0.0):
    """Torn-paper lower third sliding in from the left (sub line can appear later at sub_t)."""
    p = ease_out(prog(lt, 0.0, 0.5))
    card = paper_card(w, 128, seed)
    cx = x + w / 2 - (1 - p) * (w + 120)
    paste_scaled(img, card, cx, y + 64, 1.0, 1.0, -1.5)
    draw_text(img, (cx - w / 2 + 34, y + 28), title, font("Black", 44), INK, alpha=p)
    draw_text(img, (cx - w / 2 + 36, y + 84), sub, font("Bold", 22), sub_color,
              alpha=p * ease_out(prog(lt, sub_t, 0.35)))


def backing(img, y0, y1, w, a, cx=960):
    """Soft dark panel behind a caption so it reads over the shirt print."""
    if a <= 0:
        return
    rrect(Draw(img), (cx - w / 2, y0, cx + w / 2, y1), 28, fill=(10, 9, 8, int(225 * a)))


def out_fade(lt, dur, d=0.35):
    return clamp((dur - lt) / d)


def faded(img, a, fn):
    """Draw fn(layer) and composite it at opacity a."""
    if a <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fn(layer)
    if a < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(layer)


cpill = lru_cache(maxsize=256)(pill)


def chip(img, text, cx, cy, p=1.0, bg=PAPER, fg=INK, size=40, angle=0.0, pop=True):
    """Token chip (rounded pill) centred at design (cx, cy); p is its 0..1 entry progress."""
    if p <= 0:
        return
    sp = cpill(text, size, bg, fg, 22, 12, "Bold")
    paste_scaled(img, sp, cx, cy, ease_back(p) if pop else 1.0, min(1, p * 2.5), angle)


def chip_w(text, size=40):
    return cpill(text, size, PAPER, INK, 22, 12, "Bold").width / K


def arrow(d, x0, y0, x1, y1, col, width=5, head=18):
    d.line([s(x0), s(y0), s(x1), s(y1)], fill=col, width=s(width))
    ang = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1, y1), (x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45)),
           (x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))]
    d.polygon([(s(x), s(y)) for x, y in pts], fill=col)


def heading2(img, lt, kicker, title, t_k=0.1, t_t=0.1, x=120, y=110):
    """heading() with the kicker and title appearing at their own local times."""
    a = ease_out(prog(lt, t_k, 0.4))
    b = ease_out(prog(lt, t_t, 0.4))
    draw_text(img, (x, y - 10 * (1 - a)), kicker.upper(), font("Bold", 26), ORANGE, alpha=a)
    draw_text(img, (x, y + 36 - 10 * (1 - b)), title, font("Black", 60), WHITE, alpha=b)


def swap_title(img, lt, kicker, titles, x=120, y=110, t_k=0.1):
    """Kicker plus a title that changes on cue. titles: [(local_t, text), ...] in order."""
    a = ease_out(prog(lt, t_k, 0.4))
    draw_text(img, (x, y - 10 * (1 - a)), kicker.upper(), font("Bold", 26), ORANGE, alpha=a)
    for i, (t, txt) in enumerate(titles):
        nxt = titles[i + 1][0] if i + 1 < len(titles) else 1e9
        pin = ease_out(prog(lt, t, 0.4))
        pout = 1 - prog(lt, nxt - 0.2, 0.2)
        al = pin * pout
        if al > 0:
            draw_text(img, (x, y + 36 - 10 * (1 - pin)), txt, font("Black", 60), WHITE, alpha=al)


# ======================================================================
# A. series strip, then chapter card
T = 0.0
@add(0.0, 3.35, "overlay", tin=0, tout=0)
def series_strip(img, lt, dur, T=T):
    def f(L):
        vignette_band(L, 760, 150)
        strip(L, lt, "MODEL DEPLOYMENT", "SERIES  ·  EPISODE 2", w=620)
    faded(img, out_fade(lt, dur), f)
events.append((0.0, "paper"))

T = 2.9
@add(T, at("first") , name="chapter")
def chapter(img, lt, dur, T=T):
    img.paste(paper_texture(), (0, 0))
    d = Draw(img)
    p1 = ease_out(prog(lt, 0.25, 0.5))
    draw_text(img, (160, 290), "EPISODE 2", font("Black", 34), (176, 96, 34), alpha=p1)
    for i, txt in enumerate(["What happens when", "a prompt comes in"]):
        p = ease_out(prog(lt, 0.35 + i * 0.25, 0.45))
        draw_text(img, (160 - 40 * (1 - p), 350 + i * 130), txt, font("Black", 120), INK, alpha=p)
    pu = prog(lt, 1.0, 0.6)
    if pu > 0:
        d.line([s(160), s(630), s(160 + 1000 * ease_out(pu)), s(622)], fill=ORANGE + (255,), width=s(10))
    for j, (lbl, wd, y) in enumerate([("follow one request", "follow", 750),
                                      ("through a decoder-only model", "decoder", 810)]):
        p = ease_out(prog(lt, at(wd) - T, 0.4))
        draw_text(img, (164, y), "→ " + lbl, font("Medium", 38), (90, 80, 70), alpha=p)
events.append((2.9, "paper"))

# ======================================================================
# B. tokenizer: text -> tokens -> IDs
TOKS = [("Explain", "849"), ("token", "11241"), ("izers", "12509"), ("!", "30")]
TXT = "Explain tokenizers!"
T = at("first")
@add(T, 12.07, name="tokenizer")
def tokenizer(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=6: at(w, after) - T
    swap_title(img, lt, "Step 1", [(r("input"), "Input text"), (r("tokenizer"), "Tokenizer")])
    d = Draw(img)
    # input text box
    pa = ease_out(prog(lt, r("input"), 0.35))
    rrect(d, (560, 280, 1360, 400), 22, fill=PANEL + (int(255 * pa),), outline=(110, 104, 96, int(255 * pa)), width=2)
    draw_text(img, (580, 252), "input text", font("Medium", 24), GREY, alpha=pa)
    n = int(len(TXT) * clamp((lt - r("input") - 0.1) / 0.9))
    cur = "▌" if (n < len(TXT) and int(lt * 3) % 2 == 0) else ""
    draw_text(img, (960, 340), TXT[:n] + cur, font("mono", 52), WHITE, "mm", pa)
    # tokenizer box
    pt = ease_out(prog(lt, r("tokenizer"), 0.4))
    if pt > 0:
        arrow(d, 960, 412, 960, 468, (200, 194, 186, int(255 * pt)), 5, 16)
        busy = r("converts") < lt < r("token", 10.8)
        rrect(d, (720, 480, 1200, 590), 22, fill=PANEL + (int(255 * pt),), outline=ORANGE + (int(255 * pt),), width=4)
        draw_text(img, (960, 535), "Tokenizer", font("Black", 48), WHITE, "mm", pt)
        if busy:
            for k in range(3):
                on = 0.5 + 0.5 * math.sin(lt * 10 - k)
                d.ellipse([s(1130 + k * 18), s(560), s(1142 + k * 18), s(572)], fill=ORANGE + (int(255 * on),))
    # chips
    pc0 = r("converts")
    if lt > pc0:
        arrow(d, 960, 602, 960, 652, (200, 194, 186, int(255 * ease_out(prog(lt, pc0, 0.3)))), 5, 16)
    ws = [chip_w(t, 46) for t, _ in TOKS]
    gap = 36
    x = 960 - (sum(ws) + gap * (len(ws) - 1)) / 2
    for i, ((tok, tid), w) in enumerate(zip(TOKS, ws)):
        cx = x + w / 2
        chip(img, tok, cx, 720, prog(lt, pc0 + 0.2 + i * 0.15, 0.35), PAPER, INK, 46)
        pi = prog(lt, r("token", 10.8) + i * 0.15, 0.35)
        if pi > 0:
            draw_text(img, (cx, 800 + 10 * (1 - ease_out(pi))), tid, font("mono", 40), TEAL, "ma", ease_out(pi))
        x += w + gap
    draw_text(img, (960, 880), "token IDs  ·  illustrative", font("Medium", 26), GREY, "ma",
              ease_out(prog(lt, r("ids", 11), 0.4)))
events.append((at("input"), "type:0.9"))
events.append((at("tokenizer"), "pop"))
for i in range(4):
    events.append((at("converts") + 0.2 + i * 0.15, "pop"))
chain()

# C. token pieces over camera
T = 12.07
@add(T, 21.67, "overlay", tin=0, tout=0)
def token_pieces(img, lt, dur, T=T):
    r = lambda w, after=12: at(w, after) - T
    a = out_fade(lt, dur)
    def f(L):
        pc = ease_out(prog(lt, r("not"), 0.4))
        vignette_band(L, 700, int(190 * pc))
        backing(L, 790, 1030, 1160, pc)
        draw_text(L, (960, 806), "A token is not always a whole word", font("Black", 40), WHITE, "ma", pc)
        sp_tok = prog(lt, r("smaller"), 0.45)
        sp_pun = prog(lt, r("punctuations"), 0.45)
        gaps = [24, 30 * ease_out(sp_tok), 30 * ease_out(sp_pun)]
        ws = [chip_w(t, 40) for t, _ in TOKS]
        tot = sum(ws) + sum(gaps)
        x = 960 - tot / 2
        cols = [PAPER, PAPER, ORANGE if sp_tok > 0.3 else PAPER, YELLOW if sp_pun > 0.3 else PAPER]
        cols[0] = TEAL if prog(lt, r("whole"), 0.3) > 0.3 else PAPER
        centers = []
        for i, ((tok, _), w) in enumerate(zip(TOKS, ws)):
            if i:
                x += gaps[i - 1] if i - 1 < len(gaps) else 0
            centers.append(x + w / 2)
            chip(L, tok, x + w / 2, 905, prog(lt, r("not") + 0.1, 0.35), cols[i], INK, 40)
            x += w
        fl = font("Medium", 26)
        draw_text(L, (centers[0], 965), "whole word", fl, TEAL, "ma", ease_out(prog(lt, r("whole"), 0.35)))
        pb = ease_out(prog(lt, r("breaking"), 0.4))
        mid = (centers[1] + centers[2]) / 2
        po = 1 - prog(lt, r("breaking"), 0.2)                 # old label fully gone before the new one
        pb = ease_out(prog(lt, r("breaking") + 0.2, 0.3))
        draw_text(L, (centers[2], 965), "part of a word", fl, ORANGE, "ma", ease_out(sp_tok) * po)
        draw_text(L, (mid, 965), "1 word → 2 tokens", fl, ORANGE, "ma", pb)
        draw_text(L, (centers[3] + ws[3] / 2 + 18, 905), "punctuation", fl, YELLOW, "lm", ease_out(sp_pun))
        if pb > 0:
            dd = Draw(L)
            y = 940
            x0, x1 = centers[1] - ws[1] / 2, centers[2] + ws[2] / 2
            dd.line([s(x0), s(y), s(x0 + (x1 - x0) * pb), s(y)], fill=ORANGE + (255,), width=s(3))
    faded(img, a, f)
for wd in ("not", "whole", "smaller", "punctuations", "breaking"):
    events.append((at(wd, 12), "pop"))

# ======================================================================
# D. transformer -> scores -> sampling -> append -> repeat
T = 21.67
CANDS = [("A", 0.41), ("Sure", 0.24), ("Token", 0.18), ("In", 0.09)]
@add(T, 36.47, name="transformer")
def transformer(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=21.5: at(w, after) - T
    swap_title(img, lt, "Step 2", [(r("ids", 22), "Token IDs go in"), (r("transformer"), "Transformer → next token")])
    d = Draw(img)
    # sequence column
    pse = ease_out(prog(lt, r("ids", 22), 0.4))
    draw_text(img, (300, 290), "sequence", font("Medium", 24), GREY, "ma", pse)
    draw_text(img, (300, 830), "IDs illustrative", font("Medium", 24), GREY, "ma", pse)
    seq = list(TOKS)
    t_app = r("appends")
    for i, (tok, tid) in enumerate(seq):
        y = 360 + i * 84
        p = prog(lt, r("ids", 22) + i * 0.12, 0.35)
        if p <= 0:
            continue
        a = min(1, p * 2.5)
        rrect(d, (150, y - 32, 450, y + 32), 16, fill=PAPER + (int(255 * a),))
        draw_text(img, (176, y), tok, font("Bold", 34), INK, "lm", a)
        draw_text(img, (430, y), tid, font("mono", 28), (40, 120, 110), "rm", a)
    # appended token flies in
    pf = ease_in_out(prog(lt, t_app, 0.7))
    if pf > 0:
        y_end = 360 + 4 * 84
        x = 1400 + (300 - 1400) * pf
        y = 420 + (y_end - 420) * pf
        if pf < 1:
            chip(img, "A", x, y, 1, YELLOW, INK, 34, pop=False)
        else:
            rrect(d, (150, y_end - 32, 450, y_end + 32), 16, fill=YELLOW + (255,))
            draw_text(img, (176, y_end), "A", font("Bold", 34), INK, "lm")
            draw_text(img, (430, y_end), "new", font("Bold", 24), INK, "rm")
    # transformer block
    pt = ease_out(prog(lt, r("transformer"), 0.4))
    if pt > 0:
        arrow(d, 470, 486, 560, 486, (200, 194, 186, int(255 * pt)), 5, 16)
        rrect(d, (580, 300, 1000, 760), 26, fill=PANEL + (int(255 * pt),), outline=TEAL + (int(255 * pt),), width=4)
        busy = (r("transformer") < lt < r("scores") + 0.6) or lt > r("repeats")
        for k in range(6):
            y = 326 + k * 62
            on = (0.5 + 0.5 * math.sin(lt * 8 - k * 0.9)) if busy else 0.15
            rrect(d, (620, y, 960, y + 44), 10, fill=(int(50 + 28 * on), int(70 + 100 * on), int(66 + 90 * on),
                                                       int(255 * pt)))
        draw_text(img, (790, 742), "Transformer", font("Black", 36), WHITE, "ms", pt)
    # scores
    ps = ease_out(prog(lt, r("scores"), 0.4))
    if ps > 0:
        arrow(d, 1010, 486, 1090, 486, (200, 194, 186, int(255 * ps)), 5, 16)
        draw_text(img, (1120, 290), "next-token scores  ·  illustrative", font("Medium", 24), GREY, alpha=ps)
        chosen = prog(lt, r("chooses"), 0.35)
        for i, (tok, pr) in enumerate(CANDS):
            y = 360 + i * 110
            pg = ease_out(clamp((lt - r("scores") - i * 0.12) / 0.8))
            draw_text(img, (1120, y + 30), tok, font("Bold", 34), WHITE, "lm", ps)
            L = 470 * pr / 0.41 * pg
            col = YELLOW if (i == 0 and chosen > 0) else ORANGE
            if L > 2:
                rrect(d, (1260, y + 8, 1260 + L, y + 52), 10, fill=col + (255,))
            draw_text(img, (1260 + L + 16, y + 30), f"{pr:.2f}", font("mono", 28), GREY, "lm", pg)
        if chosen > 0:
            rrect(d, (1104, 352, 1840, 428), 14, outline=YELLOW + (int(255 * chosen),), width=4)
    pm = ease_out(prog(lt, r("sampling"), 0.4))
    if pm > 0:
        sp = cpill("sampling settings · temperature, top-p", 28, PAPER, INK)
        paste_scaled(img, sp, 1470, 830, ease_back(pm), pm)
    pr_ = ease_out(prog(lt, r("repeats"), 0.4))
    if pr_ > 0:
        sp = cpill("↻  append, then repeat for the next token", 32, YELLOW, INK)
        paste_scaled(img, sp, 790, 950, ease_back(pr_), pr_)
for wd in ("transformer", "scores", "sampling", "chooses", "appends", "repeats"):
    events.append((at(wd, 21.5), "pop" if wd != "appends" else "whoosh"))

# E. autoregressive over camera
T = 36.47
@add(T, 48.9, "overlay", tin=0, tout=0)
def autoreg(img, lt, dur, T=T):
    r = lambda w, after=36: at(w, after) - T
    def f(L):
        vignette_band(L, 720, 190)
        strip(L, lt - r("autoregressive"), "Autoregressive", "EACH NEW TOKEN DEPENDS ON THE ONES BEFORE",
              w=720, seed=12, sub_t=r("one", 38.5) - r("autoregressive"))
        d = Draw(L)
        xs = [1060, 1360, 1660]
        p50 = prog(lt, r("50th"), 0.35)
        p49 = prog(lt, r("49th"), 0.35)
        chip(L, "token 48", xs[0], 950, p49, (70, 66, 60), WHITE, 32)
        chip(L, "token 49", xs[1], 950, p49, PAPER, INK, 32)
        chip(L, "token 50" if p49 > 0 else "token 50 ?", xs[2], 950, p50, YELLOW, INK, 32)
        if p49 > 0:
            e = ease_out(prog(lt, r("49th") + 0.2, 0.4))
            for xa, xb in ((xs[0], xs[1]), (xs[1], xs[2])):
                arrow(d, xa + 95, 950, xa + 95 + (xb - xa - 190) * e, 950, WHITE + (int(255 * e),), 4, 14)
        pl = ease_out(prog(lt, r("limitation"), 0.4))
        if pl > 0:
            sp = cpill("sequential → a key limit on serving speed", 28, ORANGE, INK)
            paste_scaled(L, sp, 1360, 862, ease_back(pl), pl)
    faded(img, out_fade(lt, dur), f)
events.append((at("autoregressive", 36), "paper"))
for wd in ("50th", "49th", "limitation"):
    events.append((at(wd, 36), "pop"))

# F. prefill and decode intro
T = 48.96
@add(T, 55.57, "overlay", tin=0, tout=0)
def pd_intro(img, lt, dur, T=T):
    r = lambda w, after=48.9: at(w, after) - T
    def f(L):
        pa = ease_out(prog(lt, r("prefill"), 0.4))
        vignette_band(L, 700, int(190 * pa))
        backing(L, 830, 1020, 820, pa)
        chip(L, "Prefill", 760, 895, prog(lt, r("prefill"), 0.35), ORANGE, INK, 48)
        pdc = prog(lt, r("decode"), 0.35)
        draw_text(L, (960, 895), "→", font("Black", 56), WHITE, "mm", ease_out(pdc))
        chip(L, "Decode", 1160, 895, pdc, TEAL, INK, 48)
        draw_text(L, (960, 975), "the two phases of inference serving", font("Medium", 30), (225, 220, 212), "ma",
                  ease_out(prog(lt, r("important"), 0.4)))
    faded(img, out_fade(lt, dur), f)
zooms.append((48.96, 55.5, 1.06))
for wd in ("prefill", "decode"):
    events.append((at(wd, 48.9), "pop"))


def timeline(img, lt, y, prefill_p, n_dec, a=1.0, x0=120):
    """Slim request timeline: one wide prefill block, then one tick per decode step."""
    d = Draw(img)
    draw_text(img, (x0, y - 34), "request timeline", font("Medium", 24), GREY, alpha=a)
    L = 520 * prefill_p
    if L > 2:
        rrect(d, (x0, y, x0 + L, y + 44), 10, fill=ORANGE + (int(255 * a),))
        if prefill_p > 0.6:
            draw_text(img, (x0 + 18, y + 22), "prefill · all prompt tokens", font("Bold", 24), INK, "lm", a)
    for k in range(n_dec):
        x = x0 + 536 + k * 56
        rrect(d, (x, y, x + 44, y + 44), 10, fill=TEAL + (int(255 * a),))


# G. prefill (full)
T = 55.57
@add(T, 64.35, name="prefill")
def prefill(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=55.5: at(w, after) - T
    heading2(img, lt, "Phase 1", "Prefill", 0.1, r("prefill") if r("prefill") > 0 else 0.1)
    d = Draw(img)
    # GPU compute block
    rrect(d, (1240, 300, 1800, 780), 26, fill=PANEL + (255,), outline=ORANGE + (255,), width=4)
    draw_text(img, (1520, 330), "GPU compute", font("Black", 38), WHITE, "ma")
    par = prog(lt, r("calculations"), 0.3)
    tp = r("process")
    for i, (tok, _) in enumerate(TOKS):
        y = 430 + i * 90
        mv = ease_in_out(prog(lt, tp, 1.1))
        x = 300 + (1080 - 300) * mv
        d.line([s(420), s(y), s(1240), s(y)], fill=(70, 66, 60, 255), width=s(3))
        chip(img, tok, x, y, prog(lt, 0.2 + i * 0.08, 0.3), PAPER, INK, 36, pop=False)
        on = (0.55 + 0.45 * math.sin(lt * 9)) if par > 0 else (0.25 if mv >= 1 else 0.1)
        rrect(d, (1300, y - 26, 1740, y + 26), 10, fill=(int(60 + 176 * on), int(56 + 84 * on), 46, 255))
    pk = ease_out(prog(lt, r("known"), 0.4))
    draw_text(img, (120, 300), "the prompt is known up front", font("Bold", 30), YELLOW, alpha=pk)
    pc = ease_out(prog(lt, r("calculations"), 0.4))
    draw_text(img, (1520, 830), "many calculations at once", font("Bold", 32), WHITE, "ma", pc)
    stamp(img, "IN PARALLEL", 1520, 920, lt, r("parallel"), YELLOW, -4, 46)
    timeline(img, lt, 960, ease_out(prog(lt, tp, 1.1)), 0, ease_out(prog(lt, 0.3, 0.4)), x0=120)
events.append((at("known", 55.5), "pop"))
events.append((at("calculations", 55.5), "pop"))
events.append((at("parallel", 55.5), "stamp"))

# H. long document vs short question (over camera)
T = 63.9
@add(T, 71.27, "overlay", tin=0, tout=0)
def prefill_work(img, lt, dur, T=T):
    r = lambda w, after=63.5: at(w, after) - T
    def f(L):
        t_l = max(r("long"), 64.4 - T)
        pa = ease_out(prog(lt, t_l, 0.4))
        vignette_band(L, 700, int(190 * pa))
        backing(L, 790, 1030, 1320, pa)
        d = Draw(L)
        draw_text(L, (320, 808), "PREFILL WORK", font("Bold", 26), ORANGE, alpha=pa)
        draw_text(L, (620, 892), "long document", font("Bold", 32), WHITE, "rm", pa)
        pl = ease_out(clamp((lt - t_l) / 1.2))
        if pl > 0.01:
            rrect(d, (650, 868, 650 + 950 * pl, 916), 12, fill=ORANGE + (255,))
        ps = ease_out(prog(lt, r("short", 68), 0.5))
        draw_text(L, (620, 972), "short question", font("Bold", 32), WHITE, "rm", ps)
        if ps > 0.01:
            rrect(d, (650, 948, 650 + 110 * ps, 996), 12, fill=ORANGE + (255,))
    faded(img, out_fade(lt, dur), f)
events.append((at("long", 63.5), "pop"))
events.append((at("short", 68), "pop"))

# I. decode (full)
T = 71.27
OUT_TOKS = ["A", "tokenizer", "splits", "text", "into", "small", "pieces", "…"]
@add(T, 78.57, name="decode")
def decode(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=70: at(w, after) - T
    heading2(img, lt, "Phase 2", "Decode")
    d = Draw(img)
    rrect(d, (120, 300, 560, 700), 26, fill=PANEL + (255,), outline=TEAL + (255,), width=3)
    draw_text(img, (340, 326), "GPU memory", font("Black", 36), WHITE, "ma")
    draw_text(img, (340, 374), "model weights", font("Medium", 26), GREY, "ma")
    for i in range(5):
        for j in range(4):
            rrect(d, (170 + i * 74, 440 + j * 56, 230 + i * 74, 480 + j * 56), 6, fill=TEAL + (200,))
    rrect(d, (1360, 300, 1800, 700), 26, fill=PANEL + (255,), outline=ORANGE + (255,), width=3)
    draw_text(img, (1580, 326), "GPU compute", font("Black", 36), WHITE, "ma")
    rrect(d, (560, 460, 1360, 540), 40, fill=(34, 31, 29, 255), outline=(110, 104, 96, 255), width=3)
    step = 0.85
    t0 = r("predicts") - 0.2
    k = int((lt - t0) // step) + 1 if lt > t0 else 0
    ph = ((lt - t0) % step) / step if lt > t0 else 0
    # one packet of weights per step travels through the pipe, then the token pops out
    if lt > t0:
        x = 560 + 800 * ease_in_out(clamp(ph / 0.7))
        for m in range(4):
            rrect(d, (x - 40 + m * 12, 478, x + m * 12, 522), 6, fill=TEAL + (255,))
        on = clamp(1 - abs(ph - 0.8) / 0.2)
        for i in range(6):
            for j in range(4):
                d.rectangle([s(1410 + i * 62), s(420 + j * 60), s(1458 + i * 62), s(464 + j * 60)],
                            fill=(int(60 + 176 * on), int(56 + 84 * on), 46, 255))
    n = min(k, len(OUT_TOKS))
    x = 120
    for i in range(n):
        w = chip_w(OUT_TOKS[i], 32)
        chip(img, OUT_TOKS[i], x + w / 2, 800, prog(lt, t0 + i * step + step * 0.8, 0.3), YELLOW, INK, 32)
        x += w + 14
    draw_text(img, (120, 744), "output, one token per step", font("Medium", 24), GREY, alpha=ease_out(prog(lt, t0, 0.3)))
    ps = ease_out(prog(lt, r("sequential"), 0.4))
    draw_text(img, (960, 580), "sequential: step 2 waits for step 1", font("Bold", 30), YELLOW, "ma", ps)
    pa = ease_out(prog(lt, r("access"), 0.4))
    draw_text(img, (960, 410), "each step reads a lot of model data", font("Bold", 30), WHITE, "ma", pa)
    timeline(img, lt, 960, 1.0, min(n, 20), 1.0)
events.append((at("sequential", 70), "pop"))
events.append((at("access", 70), "pop"))

# J. TTFT / TPOT over camera
T = 78.57
@add(T, 89.8, "overlay", tin=0, tout=0)
def ttft(img, lt, dur, T=T):
    r = lambda w, after=78.5: at(w, after) - T
    def f(L):
        pa = ease_out(prog(lt, r("two"), 0.4))
        vignette_band(L, 680, int(200 * pa))
        backing(L, 770, 1030, 1560, pa)
        tf = r("time", 82)
        kick = pa * (1 - prog(lt, tf - 0.3, 0.3))
        draw_text(L, (960, 800), "2 NUMBERS THAT MATTER", font("Black", 40), YELLOW, "ma", kick)
        d = Draw(L)
        y = 935
        pt = ease_out(prog(lt, r("two") + 0.3, 0.5))
        # request dot + prefill block + first token + decode tokens
        d.ellipse([s(272), s(y - 14), s(300), s(y + 14)], fill=WHITE + (int(255 * pt),))
        draw_text(L, (286, 970), "request", font("Medium", 24), GREY, "ma", pt)
        if pt > 0.02:
            rrect(d, (310, y - 22, 310 + 450 * pt, y + 22), 10, fill=ORANGE + (255,))
        if pt > 0.6:
            draw_text(L, (330, y), "prefill", font("Bold", 24), INK, "lm", pt)
        pf = prog(lt, r("first"), 0.35)
        nd = int(clamp((lt - r("first") - 0.3) / 0.25, 0, 10))
        for kk in range(nd + (1 if pf > 0 else 0)):
            x = 790 + kk * 88
            rrect(d, (x - 30, y - 22, x + 30, y + 22), 10, fill=(YELLOW if kk == 0 else TEAL) + (255,))
        draw_text(L, (790, 970), "first token", font("Medium", 24), YELLOW, "ma", ease_out(pf))
        # brackets
        pb = ease_out(prog(lt, tf, 0.4))
        if pb > 0:
            d.line([s(286), s(885), s(286), s(895), s(790), s(895), s(790), s(885)], fill=YELLOW + (int(255 * pb),),
                   width=s(3))
            draw_text(L, (538, 850), "time to first token  (TTFT)", font("Bold", 28), YELLOW, "ma", pb)
        pp = ease_out(prog(lt, r("time", 85), 0.4))
        if pp > 0:
            xa, xb = 966, 1054
            d.line([s(xa), s(885), s(xa), s(895), s(xb), s(895), s(xb), s(885)], fill=TEAL + (int(255 * pp),),
                   width=s(3))
            draw_text(L, (1010, 850), "time per output token  (TPOT)", font("Bold", 28), TEAL, "la", pp)
    faded(img, out_fade(lt, dur), f)
events.append((at("two", 78.5), "pop"))
events.append((at("time", 82), "pop"))
events.append((at("time", 85), "pop"))

# K. two workloads stress the system differently
T = 89.8
@add(T, 99.17, name="workloads")
def workloads(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=89.5: at(w, after) - T
    swap_title(img, lt, "Two workloads", [(0.1, "Same model, two requests"), (r("trace"), "Different stress")])
    d = Draw(img)
    rows = [("Long prompt · short answer", r("long"), 820, 3, "→ heavy prefill  ·  watch TTFT", ORANGE),
            ("Short prompt · long answer", r("short", 91.5), 150, 15, "→ many decode steps  ·  watch TPOT", TEAL)]
    for k, (lbl, t, pre, ndec, note, col) in enumerate(rows):
        y = 380 + k * 250
        p = ease_out(prog(lt, t, 0.4))
        if p <= 0:
            continue
        draw_text(img, (120, y - 66), lbl, font("Bold", 38), WHITE, alpha=p)
        pg = ease_out(clamp((lt - t) / 1.0))
        L = pre * pg
        if L > 2:
            rrect(d, (120, y, 120 + L, y + 64), 12, fill=ORANGE + (255,))
        nd = int(ndec * clamp((lt - t - 0.6) / 1.0))
        for j in range(nd):
            x = 120 + pre + 16 + j * 50
            rrect(d, (x, y, x + 40, y + 64), 8, fill=TEAL + (255,))
        draw_text(img, (1500, y + 32), note.split("·")[0].strip(), font("Bold", 30), col, "lm",
                  ease_out(prog(lt, r("trace"), 0.4)))
        draw_text(img, (1528, y + 74), note.split("·")[1].strip(), font("Medium", 26), GREY, "lm",
                  ease_out(prog(lt, r("trace"), 0.4)))
    pl = ease_out(prog(lt, r("long") + 0.4, 0.4))
    if pl > 0:
        rrect(d, (120, 880, 160, 910), 6, fill=ORANGE + (int(255 * pl),))
        draw_text(img, (172, 895), "prefill", font("Medium", 26), GREY, "lm", pl)
        rrect(d, (300, 880, 330, 910), 6, fill=TEAL + (int(255 * pl),))
        draw_text(img, (342, 895), "decode steps  ·  illustrative", font("Medium", 26), GREY, "lm", pl)
    pm = ease_out(prog(lt, r("measure"), 0.4))
    if pm > 0:
        sp = cpill("measure both, not just the total response time", 32, YELLOW, INK)
        paste_scaled(img, sp, 1260, 980, ease_back(pm), pm)
for wd, af in (("long", 89.5), ("short", 91.5), ("trace", 89.5), ("measure", 89.5)):
    events.append((at(wd, af), "pop"))

# ======================================================================
# L. attention & KV cache strip
T = 99.17
@add(T, 103.57, "overlay", tin=0, tout=0)
def attn_strip(img, lt, dur, T=T):
    r = lambda w, after=99: at(w, after) - T
    def f(L):
        vignette_band(L, 760, 150)
        strip(L, lt - r("attention"), "Attention", "& THE KV CACHE  (KEY-VALUE CACHE)", w=620, seed=21,
              sub_t=r("kvcass") - r("attention"))
    faded(img, out_fade(lt, dur), f)
events.append((at("attention", 99), "paper"))

# M. the attention paper
ATT = str(A / "arxiv_attention.png")
T = 103.57
AX0, AY0, AX1, AY1, SC_A = 0, 95, 1570, 400, 1.13      # source crop (design units) and display scale
APX, APY = 73, 230


@lru_cache(maxsize=1)
def attn_crop():
    c = load_image(ATT).crop((AX0 * 2, AY0 * 2, AX1 * 2, AY1 * 2))
    return c.resize((s((AX1 - AX0) * SC_A), s((AY1 - AY0) * SC_A)), Image.LANCZOS)


def bright_box(img, box, lt, t0, color, label=None, side="right"):
    """highlight_box plus a stronger marker fill."""
    p = prog(lt, t0, 0.4)
    if p > 0:
        x0, y0, x1, y1 = box
        Draw(img).rectangle([s(x0), s(y0), s(x1), s(y1)], fill=color + (int(70 * p),))
    highlight_box(img, box, lt, t0, color, label, side, 4)


@add(T, 107.37, name="attn_paper")
def attn_paper(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=103: at(w, after) - T
    d = Draw(img)
    cw, ch = (AX1 - AX0) * SC_A, (AY1 - AY0) * SC_A
    rrect(d, (APX - 14, APY - 14, APX + cw + 14, APY + ch + 14), 16, fill=(255, 255, 255, 255))
    img.alpha_composite(attn_crop(), (s(APX), s(APY)))
    g = lambda x0, y0, x1, y1: (APX + (x0 - AX0) * SC_A, APY + (y0 - AY0) * SC_A,
                                APX + (x1 - AX0) * SC_A, APY + (y1 - AY0) * SC_A)
    bright_box(img, g(18, 128, 392, 166), lt, 0.25, ORANGE, "Vaswani et al., 2017 · the Transformer paper", "right")
    bright_box(img, g(1104, 249, 1421, 276), lt, r("allows"), YELLOW)
    draw_text(img, (APX, APY + ch + 36), "arXiv:1706.03762  ·  Attention Is All You Need", font("Medium", 24), GREY)
    ppl = ease_out(prog(lt, r("earlier"), 0.4))
    if ppl > 0:
        sp = cpill("attention: each token can use information from earlier positions", 34, YELLOW, INK)
        paste_scaled(img, sp, 960, 820, ease_back(ppl), ppl)
events.append((at("earlier", 103), "pop"))

# N. queries, keys, values
T = 107.37
QK_TOK = ["A", "tokenizer", "splits", "text", "into", "small"]
QK_W = [0.06, 0.34, 0.12, 0.16, 0.05, 0.27]
QX = [220 + i * 240 for i in range(6)]
@add(T, 121.67, name="qkv")
def qkv(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=107: at(w, after) - T
    a = ease_out(prog(lt, r("attention"), 0.4))
    draw_text(img, (120, 100), "INSIDE ONE ATTENTION LAYER", font("Bold", 26), ORANGE, alpha=a)
    x = 120
    for wd, txt, col in (("queries", "Queries", YELLOW), ("keys", "  ·  Keys", ORANGE), ("values", "  ·  Values", TEAL)):
        p = ease_out(prog(lt, r(wd), 0.35))
        draw_text(img, (x, 136), txt, font("Black", 60), col, alpha=p)
        x += text_size(txt, font("Black", 60))[0] / K + 6
    d = Draw(img)
    pv, pk, pq = prog(lt, r("values"), 0.35), prog(lt, r("keys"), 0.35), prog(lt, r("query"), 0.35)
    for i, tok in enumerate(QK_TOK):
        cx = QX[i]
        cur = i == len(QK_TOK) - 1
        chip(img, tok, cx, 340, prog(lt, 0.3 + i * 0.08, 0.3), YELLOW if cur else PAPER, INK, 32)
        if pv > 0:
            rrect(d, (cx - 44, 420, cx + 44, 480), 10, fill=TEAL + (int(255 * min(1, pv * 2.5)),))
            draw_text(img, (cx, 450), "V", font("Black", 32), INK, "mm", min(1, pv * 2.5))
        if pk > 0:
            rrect(d, (cx - 44, 510, cx + 44, 570), 10, fill=ORANGE + (int(255 * min(1, pk * 2.5)),))
            draw_text(img, (cx, 540), "K", font("Black", 32), INK, "mm", min(1, pk * 2.5))
    pcur = ease_out(prog(lt, r("current"), 0.4))
    draw_text(img, (QX[-1], 278), "current position", font("Bold", 24), YELLOW, "ms", pcur)
    qx, qy = QX[-1], 770
    if pq > 0:
        rrect(d, (qx - 50, qy - 40, qx + 50, qy + 40), 12, fill=YELLOW + (int(255 * min(1, pq * 2.5)),))
        draw_text(img, (qx, qy), "Q", font("Black", 40), INK, "mm", min(1, pq * 2.5))
    # query compares against every key
    pc = prog(lt, r("compares"), 0.6)
    for i in range(6):
        e = ease_out(clamp(pc * 1.6 - i * 0.12))
        if e <= 0:
            continue
        x1, y1 = QX[i], 576
        xe, ye = qx + (x1 - qx) * e, qy - 44 + (y1 - qy + 44) * e
        d.line([s(qx), s(qy - 44), s(xe), s(ye)], fill=YELLOW + (int(90 + 165 * QK_W[i] / 0.34),),
               width=s(2 + 9 * QK_W[i]))
        if e >= 1:
            draw_text(img, (x1 - 50, 540), f"{QK_W[i]:.2f}", font("mono", 22), YELLOW, "rm", 1)
    # values gathered (weighted) into the output
    pg = prog(lt, r("gathers") - 0.6, 1.0)
    ox, oy = 1720, 770
    po = ease_out(prog(lt, r("values", 118), 0.4))
    if po > 0:
        rrect(d, (ox - 110, oy - 50, ox + 110, oy + 50), 14, fill=PANEL + (int(255 * po),), outline=TEAL + (int(255 * po),),
              width=3)
        draw_text(img, (ox, oy - 12), "gathered", font("Bold", 26), WHITE, "mm", po)
        draw_text(img, (ox, oy + 18), "information", font("Bold", 26), WHITE, "mm", po)
    if 0 < pg < 1:
        for i in range(6):
            e = ease_in_out(clamp(pg * 1.3 - i * 0.05))
            ex = ox - 140
            x = QX[i] + (ex - QX[i]) * e
            y = 450 + (oy - 450) * e
            fa = (0.3 + 0.7 * QK_W[i] / 0.34) * (1 - clamp((e - 0.85) / 0.15))
            if fa > 0:
                rrect(d, (x - 22, y - 16, x + 22, y + 16), 6, fill=TEAL + (int(255 * fa),))
    # legend
    fl = font("Bold", 30)
    for k, (lab, txt, col, wd, af) in enumerate([("Q", "query: what the current position is looking for", YELLOW, "query", 111),
                                                 ("K", "keys: what it compares against", ORANGE, "keys", 115),
                                                 ("V", "values: the information it gathers", TEAL, "values", 118)]):
        p = ease_out(prog(lt, r(wd, af), 0.4))
        y = 690 + k * 64
        draw_text(img, (120, y), lab, font("Black", 34), col, "lm", p)
        draw_text(img, (170, y), txt, fl, WHITE, "lm", p)
    draw_text(img, (120, 900), "scores · illustrative", font("Medium", 24), DIM, "lm", ease_out(prog(lt, r("compares"), 0.4)))
for wd, af in (("queries", 107), ("keys", 107), ("values", 107), ("query", 111), ("keys", 115), ("values", 118)):
    events.append((at(wd, af), "pop"))
chain()

# O. simplified, over camera
T = 121.67
@add(T, 127.1, "overlay", tin=0, tout=0)
def simplified(img, lt, dur, T=T):
    r = lambda w, after=121: at(w, after) - T
    def f(L):
        p = ease_out(prog(lt, r("simplified"), 0.4))
        vignette_band(L, 700, int(190 * p))
        backing(L, 860, 1010, 1080, p)
        draw_text(L, (960, 878), "A simplified view", font("Black", 52), WHITE, "ma", p, True)
        draw_text(L, (960, 950), "but enough to understand inference", font("Medium", 32), YELLOW, "ma",
                  ease_out(prog(lt, r("enough"), 0.4)), True)
    faded(img, out_fade(lt, dur), f)
zooms.append((121.67, 127.0, 1.05))
events.append((at("simplified", 121), "pop"))

# ======================================================================
# P. without vs with a KV cache
T = 127.1
SENT = ["The", "cat", "sat", "on", "the", "mat"]


def kv_panel(img, lt, x0, title, col, t_title, t_rows, cached, t_count):
    d = Draw(img)
    pa = ease_out(prog(lt, t_title, 0.4))
    if pa <= 0:
        return
    rrect(d, (x0, 290, x0 + 820, 910), 26, fill=PANEL + (int(255 * pa),), outline=col + (int(255 * pa),), width=3)
    draw_text(img, (x0 + 410, 312), title, font("Black", 40), col, "ma", pa)
    cw = 108
    gx = x0 + 130
    for j, tok in enumerate(SENT):
        draw_text(img, (gx + j * cw + cw / 2 - 4, 395), tok, font("mono", 26), WHITE, "mm", pa)
    computed = 0
    for i in range(6):
        pr = prog(lt, t_rows + i * 0.8, 0.3)
        if pr <= 0:
            break
        y = 430 + i * 64
        draw_text(img, (x0 + 30, y + 26), f"step {i + 1}", font("Medium", 24), GREY, "lm", pr)
        for j in range(i + 1):
            x = gx + j * cw
            new = (j == i) or not cached
            if new:
                computed += 1
                c = TEAL if cached else RED
                flash = clamp(1 - (lt - t_rows - i * 0.8) / 0.6)
                rrect(d, (x, y, x + cw - 12, y + 52), 8, fill=tuple(int(v + (255 - v) * 0.4 * flash) for v in c) + (int(255 * pr),))
                draw_text(img, (x + (cw - 12) / 2, y + 26), "K V", font("Bold", 22), INK, "mm", pr)
            else:
                rrect(d, (x, y, x + cw - 12, y + 52), 8, fill=(48, 44, 41, int(255 * pr)),
                      outline=(120, 114, 106, int(255 * pr)), width=2)
                draw_text(img, (x + (cw - 12) / 2, y + 26), "K V", font("Bold", 22), GREY, "mm", pr)
    pc = ease_out(prog(lt, t_count, 0.4))
    draw_text(img, (x0 + 410, 856), f"K/V computed: {computed}", font("Black", 36), col, "mm", pc)


@add(T, 150.87, name="kv_cache")
def kv_cache(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=127: at(w, after) - T
    heading2(img, lt, "KV cache", "Generating one token at a time", 0.1, r("generating"))
    t_wo = r("without")
    # intro: the sentence grows token by token
    pi = 1 - prog(lt, t_wo, 0.3)
    if pi > 0:
        x = 960 - 6 * 130 / 2
        for j, tok in enumerate(SENT):
            chip(img, tok, x + j * 130 + 65, 560, prog(lt, r("one") + j * 0.25, 0.3) * pi, YELLOW if j == 5 else PAPER,
                 INK, 40)
    kv_panel(img, lt, 100, "Without a cache", RED, t_wo, t_wo + 0.4, False, r("waste"))
    kv_panel(img, lt, 1000, "With a KV cache", TEAL, r("kbcas"), r("kbcas") + 0.4, True, r("new", 140))
    pw = ease_out(prog(lt, r("waste"), 0.4))
    if pw > 0:
        sp = cpill("recomputed every step = wasted work", 28, RED, WHITE)
        paste_scaled(img, sp, 510, 980, ease_back(pw), pw)
    pr = ease_out(prog(lt, r("re", 143), 0.4))
    if pr > 0:
        sp = cpill("new token: compute 1 new K/V · reuse the stored ones", 28, TEAL, INK)
        paste_scaled(img, sp, 1410, 980, ease_back(pr), pr * (1 - prog(lt, r("still") - 0.2, 0.25)))
    # attention still looks back at every earlier position (last row)
    pa = prog(lt, r("still"), 0.8)
    if pa > 0:
        d = Draw(img)
        y = 430 + 5 * 64
        pulse = 0.75 + 0.25 * math.sin(lt * 6)
        for j in range(5, -1, -1):
            e = ease_out(clamp(pa * 1.5 - (5 - j) * 0.1))
            if e <= 0:
                continue
            x = 1130 + j * 108
            rrect(d, (x - 4, y - 4, x + 100, y + 56), 10, outline=YELLOW + (int(255 * e * pulse),), width=4)
        pt = ease_out(prog(lt, r("still") + 0.3, 0.4))
        sp = cpill("still attends to all earlier positions", 28, YELLOW, INK)
        paste_scaled(img, sp, 1410, 980, ease_back(pt), pt * (1 - prog(lt, r("avoids") - 0.2, 0.25)))
    pv = ease_out(prog(lt, r("avoids"), 0.4))
    if pv > 0:
        sp = cpill("…but skips recomputing their key/value projections", 28, TEAL, INK)
        paste_scaled(img, sp, 1410, 980, ease_back(pv), pv)
for wd, af in (("without", 127), ("waste", 127), ("kbcas", 127), ("re", 143), ("still", 127), ("avoids", 127)):
    events.append((at(wd, af), "pop"))

# Q. the trade-off: memory grows (over camera)
T = 150.87
@add(T, 160.87, "overlay", tin=0, tout=0)
def kv_growth(img, lt, dur, T=T):
    r = lambda w, after=150.5: at(w, after) - T
    def f(L):
        pa = ease_out(prog(lt, r("trade"), 0.4))
        vignette_band(L, 680, int(200 * pa))
        backing(L, 780, 1030, 1600, pa)
        draw_text(L, (200, 800), "The trade-off: memory", font("Black", 40), WHITE, alpha=pa)
        draw_text(L, (1720, 812), "KV cache grows with the conversation", font("Bold", 28), YELLOW, "ra",
                  ease_out(prog(lt, r("grows"), 0.4)))
        d = Draw(L)
        y0, y1 = 880, 950
        rrect(d, (200, y0, 1400, y1), 14, outline=(150, 144, 136, int(255 * ease_out(prog(lt, r("grows"), 0.4)))),
              width=3)
        p1 = ease_out(clamp((lt - r("1000")) / 0.9))
        if p1 > 0.01:
            rrect(d, (204, y0 + 4, 204 + 594 * p1, y1 - 4), 12, fill=ORANGE + (255,))
            draw_text(L, (230, (y0 + y1) / 2), "1,000 prompt tokens", font("Bold", 28), INK, "lm", p1)
        p2 = ease_out(clamp((lt - r("1000", 157)) / 0.9))
        if p2 > 0.01:
            rrect(d, (802, y0 + 4, 802 + 594 * p2, y1 - 4), 12, fill=TEAL + (255,))
            draw_text(L, (828, (y0 + y1) / 2), "+ 1,000 output tokens", font("Bold", 28), INK, "lm", p2)
        p3 = ease_out(prog(lt, r("2000"), 0.4))
        draw_text(L, (1430, (y0 + y1) / 2), "= 2,000", font("Black", 48), YELLOW, "lm", p3)
        draw_text(L, (800, 990), "keys & values stored for every token", font("Medium", 28), (225, 220, 212), "ma",
                  ease_out(prog(lt, r("key", 159), 0.4)))
    faded(img, out_fade(lt, dur), f)
for wd, af in (("trade", 150.5), ("1000", 150.5), ("1000", 157), ("2000", 150.5)):
    events.append((at(wd, af), "pop"))

# R. the memory maths (full)
T = 160.87
FACT = [("2", "keys + values", ("key", 165.5)), ("32", "layers", ("32", 160)), ("8", "KV heads", ("8", 165)),
        ("128", "head dim", ("128", 166)), ("2 B", "BF16 value", ("bf16", 169))]
@add(T, 185.1, name="kv_math")
def kv_math(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=160.5: at(w, after) - T
    heading2(img, lt, "Concrete example · hypothetical model", "KV cache for one request", r("concrete"),
             r("hypothetical"))
    d = Draw(img)
    for i, (val, lab, (wd, af)) in enumerate(FACT):
        x = 120 + i * 270
        p = prog(lt, at(wd, af) - T, 0.35)
        if p <= 0:
            continue
        a = min(1, p * 2.5)
        if i:
            draw_text(img, (x - 25, 370), "×", font("Black", 48), GREY, "mm", a)
        card = paper_card(210, 140, 30 + i)
        paste_scaled(img, card, x + 105, 370, ease_back(p), a, (-2, 1, -1, 2, -1)[i])
        draw_text(img, (x + 105, 352), val, font("Black", 60), INK, "mm", a)
        draw_text(img, (x + 105, 412), lab, font("Bold", 24), (110, 100, 90), "mm", a)
    t_pt = r("bf16") + 0.6
    pp = ease_out(prog(lt, t_pt, 0.4))
    draw_text(img, (1450, 352), "= 128 KiB", font("Black", 60), YELLOW, "lm", pp)
    draw_text(img, (1452, 412), "per token (131,072 bytes)", font("Medium", 24), GREY, "lm", pp)
    draw_text(img, (120, 480), "bytes per token = 2 × layers × KV heads × head dim × bytes per value", font("Medium", 26),
              GREY, alpha=pp)
    # x 4096 tokens
    pt = ease_out(prog(lt, r("4096"), 0.4))
    if pt > 0:
        draw_text(img, (120, 580), "128 KiB  ×  4,096 tokens", font("Black", 52), WHITE, "lm", pt)
        ph = ease_out(prog(lt, r("half"), 0.5))
        draw_text(img, (860, 580), "=  512 MiB  ≈  half a GB per request", font("Black", 52), YELLOW, "lm", ph)
    # 10 requests
    t10 = r("taint", 177)
    if lt > t10:
        draw_text(img, (120, 690), "10 requests of that length", font("Bold", 32), WHITE, alpha=ease_out(prog(lt, t10, 0.4)))
        for k in range(10):
            pk = ease_out(prog(lt, t10 + 0.3 + k * 0.15, 0.3))
            if pk <= 0:
                continue
            x = 120 + k * 136
            rrect(d, (x, 740, x + 122, 740 + 120 * pk), 12, fill=ORANGE + (255,))
            if pk > 0.7:
                draw_text(img, (x + 61, 800), "0.5 GB", font("Bold", 24), INK, "mm", pk)
        p5 = ease_out(prog(lt, r("5", 179), 0.4))
        draw_text(img, (1520, 790), "≈ 5 GB", font("Black", 72), YELLOW, "lm", p5)
        draw_text(img, (1524, 850), "just for the cache", font("Bold", 28), WHITE, "lm",
                  ease_out(prog(lt, r("cache", 181), 0.4)))
    stamp(img, "EXACT SIZE DEPENDS ON THE ARCHITECTURE", 960, 960, lt, r("depends", 182), RED, -2, 36)
for wd, af in (("32", 160), ("8", 165), ("key", 165.5), ("128", 166), ("bf16", 169), ("4096", 160.5),
               ("half", 160.5), ("taint", 177), ("5", 179)):
    events.append((at(wd, af), "pop"))
events.append((at("depends", 182), "stamp"))

# S. grouped-query attention
GQA = str(A / "arxiv_gqa.png")
T = 185.1


@lru_cache(maxsize=1)
def gqa_crop():
    src = load_image(GQA)
    c = src.crop((0, 95 * 2, 1560 * 2, 330 * 2))
    return c.resize((s(1560 * 1.15), s(235 * 1.15)), Image.LANCZOS)


@add(T, 191.07, name="gqa")
def gqa(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=185: at(w, after) - T
    d = Draw(img)
    px, py, sc = 63, 70, 1.15
    rrect(d, (px - 14, py - 14, px + 1560 * sc + 14, py + 235 * sc + 14), 16, fill=(255, 255, 255, 255))
    img.alpha_composite(gqa_crop(), (s(px), s(py)))
    g = lambda x0, y0, x1, y1: (px + x0 * sc, py + (y0 - 95) * sc, px + x1 * sc, py + (y1 - 95) * sc)
    highlight_box(img, g(18, 128, 1340, 166), lt, r("grouped"), ORANGE, None)
    highlight_box(img, g(433, 276, 693, 299), lt, r("grouped") + 0.4, YELLOW, None)
    draw_text(img, (px, 378), "arXiv:2305.13245  ·  Ainslie et al., 2023", font("Medium", 24), GREY, alpha=1)
    # diagram
    panels = [("Multi-head attention", "32 query heads · 32 KV heads", 32, 0.3, 60),
              ("Grouped-query attention", "32 query heads share 8 KV heads", 8, r("reduce"), 990)]
    for title, sub, nkv, t, x0 in panels:
        p = ease_out(prog(lt, t, 0.4))
        if p <= 0:
            continue
        col = TEAL if nkv == 8 else GREY
        rrect(d, (x0, 430, x0 + 870, 1010), 22, fill=PANEL + (int(255 * p),), outline=col + (int(255 * p),), width=3)
        draw_text(img, (x0 + 30, 450), title, font("Black", 36), WHITE, alpha=p)
        draw_text(img, (x0 + 30, 498), sub, font("Medium", 26), GREY, alpha=p)
        qs, step = 20, 25
        qy0, ky0 = 590, 760
        draw_text(img, (x0 + 35, qy0 - 34), "query heads", font("Medium", 24), YELLOW, alpha=p)
        for q in range(32):
            x = x0 + 35 + q * step
            rrect(d, (x, qy0, x + qs, qy0 + 44), 5, fill=YELLOW + (int(255 * p),))
        pl = ease_out(prog(lt, r("fewer") if nkv == 8 else t + 0.3, 0.5))
        for kv in range(nkv):
            members = [kv] if nkv == 32 else list(range(kv * 4, kv * 4 + 4))
            kx = x0 + 35 + (members[0] + members[-1]) / 2 * step
            rrect(d, (kx, ky0, kx + qs, ky0 + 44), 5, fill=ORANGE + (int(255 * p),))
            for q in members:
                qx = x0 + 35 + q * step + qs / 2
                d.line([s(qx), s(qy0 + 46), s(kx + qs / 2), s(ky0 - 2)], fill=(220, 214, 200, int(140 * pl)),
                       width=s(2))
        draw_text(img, (x0 + 35, ky0 + 56), "KV heads · what gets cached", font("Medium", 24), ORANGE, alpha=p)
        if nkv == 8:
            draw_text(img, (x0 + 30, 930), "→ 4× fewer KV heads = 4× smaller KV cache", font("Bold", 30), TEAL,
                      alpha=ease_out(prog(lt, r("heads", 190), 0.4)))
        else:
            draw_text(img, (x0 + 30, 930), "every query head has its own K and V", font("Bold", 30), GREY, alpha=p)
for wd, af in (("grouped", 185), ("reduce", 185), ("fewer", 185)):
    events.append((at(wd, af), "pop"))
chain()

# T. loads fine, then OOM under load
T = 191.07
@add(T, 205.13, name="oom")
def oom(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=191: at(w, after) - T
    swap_title(img, lt, "Under load", [(r("why"), "Why this matters"), (r("out", 196), "Starts fine, then out of memory")],
               t_k=r("load"))
    d = Draw(img)
    x0, x1, y0, y1 = 160, 1560, 360, 500
    pa = ease_out(prog(lt, r("why"), 0.4))
    rrect(d, (x0 - 8, y0 - 8, x1 + 8, y1 + 8), 20, outline=(200, 194, 186, int(255 * pa)), width=4)
    draw_text(img, (x0, y0 - 52), "GPU memory", font("Bold", 32), WHITE, alpha=pa)
    draw_text(img, (x1, y1 + 18), "illustrative", font("Medium", 24), DIM, "ra", pa)
    pw = ease_out(clamp((lt - r("start")) / 0.8))
    wl = (x1 - x0) * 0.55 * pw
    if wl > 2:
        rrect(d, (x0, y0, x0 + wl, y1), 14, fill=TEAL + (255,))
        draw_text(img, (x0 + 28, (y0 + y1) / 2), "model weights", font("Black", 36), INK, "lm", pw)
    pok = prog(lt, r("successfully"), 0.35)
    if pok > 0:
        sp = cpill("✓ model loaded", 30, TEAL, INK)
        paste_scaled(img, sp, x0 + (x1 - x0) * 0.55 - 110, y0 - 40, ease_back(pok), min(1, pok * 2.5))
    # requests arrive, KV cache grows past the end
    t_g = r("successfully") + 0.6
    t_oom = r("out", 196)
    pg = ease_in_out(clamp((lt - t_g) / (t_oom - t_g)))
    nusers = int(1 + 9 * pg) if lt > t_g else 0
    kl = (x1 - x0) * 0.55 * pg
    if kl > 2:
        kx0 = x0 + wl + 6
        kx1 = min(kx0 + kl, x1)
        rrect(d, (kx0, y0, kx1, y1), 14, fill=ORANGE + (255,))
        if kx1 - kx0 > 240:
            draw_text(img, (kx0 + 24, (y0 + y1) / 2), "KV cache", font("Black", 36), INK, "lm")
        if kx0 + kl > x1:
            rrect(d, (x1 + 12, y0, min(kx0 + kl, 1800), y1), 14, fill=RED + (255,))
    for u in range(nusers):
        cx = x0 + 30 + u * 70
        d.ellipse([s(cx - 14), s(560), s(cx + 14), s(588)], fill=WHITE + (230,))
        d.rounded_rectangle([s(cx - 22), s(594), s(cx + 22), s(630)], radius=s(14), fill=WHITE + (230,))
    if nusers:
        draw_text(img, (x0 + 30 + nusers * 70, 595), f"{nusers} concurrent request{'s' if nusers > 1 else ''}",
                  font("Bold", 28), GREY, "lm")
    stamp(img, "OUT OF MEMORY", 1480, 280, lt, t_oom + 0.4, RED, -6, 50)
    # the two tests
    p1 = prog(lt, r("loading"), 0.4)
    if p1 > 0:
        a = min(1, p1 * 2.5)
        rrect(d, (120, 700, 760, 920), 24, fill=PANEL + (int(255 * a),), outline=TEAL + (int(255 * a),), width=3)
        draw_text(img, (160, 730), "Test 1", font("Bold", 26), TEAL, alpha=a)
        draw_text(img, (160, 772), "the weights load", font("Black", 40), WHITE, alpha=a)
        check_mark(d, 680, 790, 60, TEAL + (255,), prog(lt, r("loading") + 0.3, 0.35), 8)
        draw_text(img, (160, 846), "only the first test", font("Medium", 28), GREY, alpha=ease_out(prog(lt, r("only"), 0.4)))
    p2 = prog(lt, r("real"), 0.4)
    if p2 > 0:
        a = min(1, p2 * 2.5)
        rrect(d, (820, 700, 1800, 920), 24, fill=PANEL + (int(255 * a),), outline=ORANGE + (int(255 * a),), width=3)
        draw_text(img, (860, 730), "The real test", font("Bold", 26), ORANGE, alpha=a)
        draw_text(img, (860, 772), "run it like production", font("Black", 40), WHITE, alpha=a)
        chip(img, "representative prompt lengths", 1080, 870, prog(lt, r("representative"), 0.35), ORANGE, INK, 26)
        chip(img, "concurrent users", 1505, 870, prog(lt, r("concurrent"), 0.35), ORANGE, INK, 26)
events.append((at("successfully", 191), "tick"))
events.append((at("out", 196) + 0.4, "stamp"))
events.append((at("loading", 191) + 0.3, "tick"))
for wd in ("real", "representative", "concurrent"):
    events.append((at(wd, 191), "pop"))
chain()

# U. context windows have a cost (over camera)
T = 205.13
@add(T, 208.63, "overlay", tin=0, tout=0)
def ctx_caption(img, lt, dur, T=T):
    r = lambda w, after=205: at(w, after) - T
    def f(L):
        p = ease_out(prog(lt, r("context"), 0.4))
        vignette_band(L, 700, int(190 * p))
        backing(L, 860, 1000, 1000, p)
        draw_text(L, (960, 900), "Context windows have a cost", font("Black", 60), WHITE, "ma", p, True)
    faded(img, 1.0, f)
events.append((at("context", 205), "pop"))

# V. supported context != cheap
T = 208.63
@add(T, 218.87, name="ctx_cost")
def ctx_cost(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=208.5: at(w, after) - T
    swap_title(img, lt, "Context windows have a cost", [(r("supporting"), "Supported isn't the same as cheap")], t_k=0.1)
    d = Draw(img)
    # left: one long request
    pl = ease_out(prog(lt, r("supporting"), 0.4))
    rrect(d, (120, 290, 920, 900), 26, fill=PANEL + (int(255 * pl),), outline=ORANGE + (int(255 * pl),), width=3)
    draw_text(img, (160, 316), "Longer request", font("Black", 38), WHITE, alpha=pl)
    draw_text(img, (160, 368), "is supported, but not cheap", font("Medium", 28), GREY, alpha=pl)
    for k, (lab, frac, t) in enumerate([("short request", 0.12, r("supporting") + 0.3), ("long request", 1.0, r("longer", 210.5))]):
        y = 470 + k * 150
        p = ease_out(clamp((lt - t) / 0.9))
        draw_text(img, (160, y), lab, font("Bold", 28), WHITE, alpha=ease_out(prog(lt, t, 0.3)))
        if p > 0.01:
            rrect(d, (160, y + 44, 160 + 700 * frac * p, y + 96), 10, fill=ORANGE + (255,))
    pc = ease_out(prog(lt, r("cheap"), 0.4))
    draw_text(img, (160, 790), "→ more prefill work", font("Bold", 30), YELLOW, alpha=pc)
    draw_text(img, (160, 836), "→ more KV-cache memory", font("Bold", 30), YELLOW, alpha=pc)
    # right: many users at that length
    pr = ease_out(prog(lt, r("advertising"), 0.4))
    rrect(d, (1000, 290, 1800, 900), 26, fill=PANEL + (int(255 * pr),), outline=RED + (int(255 * pr),), width=3)
    draw_text(img, (1040, 316), "Huge max context", font("Black", 38), WHITE, alpha=pr)
    draw_text(img, (1040, 368), "≠ memory for many users at that length", font("Medium", 28), GREY, alpha=pr)
    bx0, by0, bx1, by1 = 1040, 440, 1760, 700
    pg = ease_out(prog(lt, r("gp"), 0.4))
    rrect(d, (bx0, by0, bx1, by1), 16, outline=(200, 194, 186, int(255 * pg)), width=3)
    draw_text(img, (bx0, by1 + 16), "GPU memory for the KV cache", font("Medium", 24), GREY, alpha=pg)
    nreq = 2 + int(4 * ease_out(prog(lt, r("high", 217), 0.9)))
    pfirst = ease_out(prog(lt, r("serve"), 0.4))
    for k in range(nreq if pfirst > 0 else 0):
        y = by0 + 14 + k * 58
        fits = k < 2
        if fits:
            rrect(d, (bx0 + 14, y, bx1 - 14, y + 46), 10, fill=ORANGE + (int(255 * pfirst),))
            draw_text(img, (bx0 + 34, y + 23), f"user {k + 1} · max-length request", font("Bold", 24), INK, "lm", pfirst)
        else:
            e = ease_out(prog(lt, r("high", 217) + (k - 2) * 0.2, 0.3))
            yy = by1 + 60 + (k - 2) * 0  # spill below the box, side by side
            xx = bx0 + (k - 2) * 182
            rrect(d, (xx, 790, xx + 170, 836), 10, fill=RED + (int(255 * e),))
            draw_text(img, (xx + 85, 813), f"user {k + 1}", font("Bold", 24), WHITE, "mm", e)
    pn = ease_out(prog(lt, r("concurrency"), 0.4))
    draw_text(img, (1040, 860), "high concurrency: doesn't fit", font("Bold", 28), RED, alpha=pn)
    draw_text(img, (1760, 860), "illustrative", font("Medium", 22), DIM, "ra", pn)
for wd, af in (("cheap", 208.5), ("advertising", 208.5), ("high", 217), ("concurrency", 208.5)):
    events.append((at(wd, af), "pop"))

# W. monitoring dashboard
T = 218.87
TILES = [("TTFT", "time to first token", ("time", 221), YELLOW),
         ("TPOT", "time per output token", ("time", 222.4), TEAL),
         ("Throughput", "tokens per second", ("throughput", 223), ORANGE),
         ("KV cache", "cache utilization", ("cache", 224.5), VIOLET),
         ("Queue", "requests waiting", ("queuing", 225), WHITE),
         ("GPU memory", "memory in use", ("gpu", 226), RED)]
rngm = random.Random(9)
SPARK = [[rngm.uniform(0.2, 0.8) for _ in range(24)] for _ in TILES]


@add(T, 228.1, name="monitoring")
def monitoring(img, lt, dur, T=T):
    full_bg(img)
    r = lambda w, after=218.5: at(w, after) - T
    heading2(img, lt, "Monitoring inference", "Start with these", r("monitoring"), r("start"))
    d = Draw(img)
    for i, (title, sub, (wd, af), col) in enumerate(TILES):
        c, rw = i % 3, i // 3
        x, y = 120 + c * 570, 300 + rw * 320
        p = prog(lt, at(wd, af) - T, 0.35)
        if p <= 0:
            continue
        a = min(1, p * 2.5)
        tile = Image.new("RGBA", (s(540), s(290)), (0, 0, 0, 0))
        dt = ImageDraw.Draw(tile)
        dt.rounded_rectangle([0, 0, s(540) - 1, s(290) - 1], radius=s(22), fill=PANEL + (255,), outline=col + (255,),
                             width=s(3))
        dt.text((s(30), s(26)), title, font=font("Black", 44), fill=WHITE)
        dt.text((s(32), s(86)), sub, font=font("Medium", 28), fill=GREY)
        vals = SPARK[i]
        shift = int(lt * 3)
        pts = [(s(30 + k * 20.5), s(260 - 110 * vals[(k + shift) % 24])) for k in range(24)]
        dt.line(pts, fill=col + (255,), width=s(4), joint="curve")
        paste_scaled(img, tile, x + 270, y + 145, ease_back(p), a)
    draw_text(img, (1800, 970), "charts illustrative", font("Medium", 22), DIM, "ra",
              ease_out(prog(lt, at("time", 221) - T, 0.4)))
for wd, af in [t[2] for t in TILES]:
    events.append((at(wd, af), "pop"))
chain()

# ======================================================================
# X. managing it yourself -> vLLM next, recap
T = 228.1
@add(T, 235.2, "overlay", tin=0, tout=0)
def manage_q(img, lt, dur, T=T):
    r = lambda w, after=227.5: at(w, after) - T
    def f(L):
        p = ease_out(prog(lt, r("wondering"), 0.4))
        vignette_band(L, 700, int(190 * p))
        backing(L, 860, 1000, 1060, p)
        draw_text(L, (960, 900), "Managing all of this yourself?", font("Black", 56), WHITE, "ma", p, True)
    faded(img, out_fade(lt, dur), f)
zooms.append((228.1, 235.1, 1.04))
events.append((at("wondering", 227.5), "pop"))

T = at("vlm", 232) - 0.2
@add(T, 246.6, "overlay", tin=0, tout=0)
def next_ep(img, lt, dur, T=T):
    a = out_fade(lt, dur, 0.5)
    pc = ease_out(prog(lt, 0, 0.5))
    card = paper_card(560, 300, 91)
    cx = 1560 + (1 - pc) * 800
    paste_scaled(img, card, cx, 520, 1.0, a, 2)
    tape(img, cx, 375, -6, 140)
    draw_text(img, (cx - 230, 420), "NEXT EPISODE", font("Black", 28), (176, 96, 34), alpha=a)
    draw_text(img, (cx - 230, 466), "vLLM:", font("Black", 56), INK, alpha=a)
    draw_text(img, (cx - 230, 540), "the serving engine", font("Black", 44), INK, alpha=a)
events.append((at("vlm", 232) - 0.2, "paper"))

T = at("hope", 235) - 0.2
RECAP = [("Tokens, prefill & decode", ("understood", 236)), ("What a KV cache is", ("kvcache", 237)),
         ("Why it matters", ("matters", 239.5)), ("Fits in the GPU, still OOM", ("out", 243))]
@add(T, 246.6, "overlay", tin=0, tout=0)
def recap(img, lt, dur, T=T):
    a = out_fade(lt, dur, 0.5)
    pc = ease_out(prog(lt, 0, 0.45))
    card = paper_card(580, 460, 81)
    cx = 380 - (1 - pc) * 700
    paste_scaled(img, card, cx, 560, 1.0, a, -2)
    draw_text(img, (cx - 240, 370), "In this episode", font("Black", 40), INK, alpha=a)
    d = Draw(img)
    for k, (lbl, (wd, af)) in enumerate(RECAP):
        y = 450 + k * 84
        p = prog(lt, at(wd, af) - T, 0.35)
        check_mark(d, cx - 215, y + 22, 40, (40, 140, 90, int(255 * a)), p, 7)
        draw_text(img, (cx - 170, y), lbl, font("Bold", 32), INK, alpha=a * min(1, p * 2 + 0.25))
for lbl, (wd, af) in RECAP:
    events.append((at(wd, af), "tick"))
events.append((at("hope", 235) - 0.2, "paper"))

zooms.append((0.0, 2.9, 1.04))

# ======================================================================
def still(t):
    out = P / "stills"
    out.mkdir(exist_ok=True)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", SRC, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    base = X.zoom_frame(Image.frombuffer("RGB", (W, H), raw, "raw", "RGB", 0, 1), X.zoom_amount(zooms, t))
    fr = base.convert("RGBA")
    for sc in sorted([c for c in scenes if c.active(t)], key=lambda c: c.kind != "full"):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lt, dur = t - sc.t0, sc.t1 - sc.t0
        sc.fn(layer, lt, dur)
        if sc.kind == "full":
            p_in = clamp(lt / sc.tin) if sc.tin else 1
            p_out = clamp((sc.t1 - t) / sc.tout) if sc.tout else 1
            m = None
            if p_in < 1:
                m = X.tear_mask(p_in, seed=hash(sc.name) % 97)
            elif p_out < 1:
                m = X.tear_mask(p_out, seed=hash(sc.name) % 97 + 1, direction=-1)
            if m is not None:
                layer.putalpha(Image.fromarray(np.minimum(np.array(layer.getchannel("A")), np.array(m))))
        fr.alpha_composite(layer)
    fr.convert("RGB").resize((1280, 720), Image.LANCZOS).save(out / f"t_{t:06.1f}.jpg", quality=85)


if __name__ == "__main__":
    if sys.argv[1] == "still":
        for t in sys.argv[2:]:
            still(float(t))
    elif sys.argv[1] == "list":
        tot = 0
        for sc in sorted(scenes, key=lambda c: c.t0):
            print(f"{sc.t0:7.2f}-{sc.t1:7.2f}  {sc.kind:7s} {sc.name}")
        iv = sorted((sc.t0, sc.t1) for sc in scenes if sc.kind == "full")
        cov, cur = 0, None
        for a, b in iv:
            if cur and a <= cur[1]:
                cur[1] = max(cur[1], b)
            else:
                if cur:
                    cov += cur[1] - cur[0]
                cur = [a, b]
        cov += cur[1] - cur[0]
        print(f"full-screen coverage: {cov:.1f}s = {cov / 246.6 * 100:.0f}%")
    else:
        OUT.parent.mkdir(exist_ok=True)
        a = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
        b = float(sys.argv[3]) if len(sys.argv) > 3 else None
        out = OUT if len(sys.argv) <= 2 else P / f"preview_{a:.0f}_{b:.0f}.mp4"
        run(SRC, str(out), scenes, zooms, sorted(events), a, b)
        print("wrote", out)
