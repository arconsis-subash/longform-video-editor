"""Section 1, base 0 - 88.95: greeting, hook, the international comparison (r1), title card.

r1's beats are the approved demo (demo_cinedoc.py), reused as they are. The speaker's shots are not zoomed,
cropped or blurred: overlays sit beside him (clear areas: x < 640 and x > 1290 in the upper two thirds).
"""
from PIL import ImageDraw
from .common import *          # noqa: F401,F403
from . import common as K_
import demo_cinedoc as D

D.MAP, D.blurmap = K_.MAP, K_.blurmap          # one map cache for the whole video (and the 4K one at K=2)


def cam_hook(img, t):
    # 10.2-16.96  "a government employee would have to save 37 years of salary ... for one plot in Kathmandu"
    out = 16.8
    tag(img, 1300, 250, "नेपालको सरकारी कर्मचारी", t, 10.8, kind="paper", size=40, out=out)
    a = 1 - P(t, out, 0.15)
    if t >= 12.84 and a > 0:
        lay = new_layer()
        keyword(lay, (1296, 420), "३७ वर्ष", font("ne", 150), t, 12.84, anchor="lm", stroke=2)
        text(lay, (1304, 535), "को पूरा तलब", font("ne", 54), PAPER, "la", alpha=P(t, 13.42, 0.2), stroke=0.6,
             shadow=0.9)
        comp(img, fade(lay, a), 0, 0)
    tag(img, 1300, 640, "= काठमाडौंमा एउटा घडेरी", t, 15.4, kind="red", size=42, out=out)


def cam_gap(img, t):
    # 21.63-24.9  "salaries are not rising, so why does the price of land keep going up?"
    tag(img, 1300, 290, "तलब: उस्तै", t, 22.0, kind="paper", size=44, out=24.85)
    tag(img, 1300, 380, "जग्गाको भाउ: बढ्या बढ्यै", t, 23.1, kind="red", size=44, out=24.85)
    # 25.4-28.8  "in the last few years a different pattern has started"
    tag(img, 1300, 330, "नयाँ PATTERN", t, 27.7, kind="yellow", size=44, out=28.85)


def cam_chart(img, t):
    # 28.95-33.92  "prices climbed for years, then suddenly stalled" (his cut drops "but rising again")
    a = P(t, 29.3, 0.25) * (1 - P(t, 33.75, 0.15))
    if a > 0:
        lay = new_layer()
        soft_card(lay, (1290, 160, 1850, 520), alpha=0.88)
        d = ImageDraw.Draw(lay)
        for gy in (250, 340, 430):
            d.line([s(1325), s(gy), s(1815), s(gy)], fill=(255, 255, 255, 22), width=s(2))
        d.line([s(1325), s(480), s(1815), s(480)], fill=(255, 255, 255, 70), width=s(2))
        p0, p1, p2 = (1340, 455), (1600, 250), (1800, 250)

        def seg(a_, b_, p, col):
            if p <= 0:
                return
            e = (a_[0] + (b_[0] - a_[0]) * p, a_[1] + (b_[1] - a_[1]) * p)
            d.line([s(a_[0]), s(a_[1]), s(e[0]), s(e[1])], fill=col + (255,), width=s(8))
            d.ellipse([s(e[0] - 4), s(e[1] - 4), s(e[0] + 4), s(e[1] + 4)], fill=col + (255,))
        seg(p0, p1, P(t, 29.56, 2.2), PAPER)
        seg(p1, p2, P(t, 32.12, 1.2), RED_T)
        text(lay, (1700, 272), "थामियो", font("ne", 36), RED_T, "ma", alpha=P(t, 33.0, 0.2), stroke=0.5)
        comp(img, fade(lay, a), 0, 0)
        if a > 0.6:
            tag(img, 1268, 160, "घरको भाउ", t, 29.4, kind="paper", size=38, out=33.7)
    # 35.67-38.6  "how is that pattern taking shape?"
    tag(img, 1300, 330, "PATTERN कसरी बन्यो?", t, 36.1, kind="paper", size=40, out=38.55)


def cam_after(img, t):
    # 73.3-75.9  "that is the main subject of today's video"  (75.9-77.5 "let's begin" -> title card)
    tag(img, 1300, 330, "आजको मुख्य विषय", t, 74.0, kind="paper", size=42, out=75.85)
    # 83.1-87.35 (after the title card; his cut drops the first take of this line)
    # "first let's see the size of this problem; the numbers and stats will surprise you too"
    tag(img, 1300, 290, "पहिला: PROBLEM को SIZE", t, 83.35, kind="paper", size=40, out=87.3)
    tag(img, 1300, 380, "NUMBER र STAT", t, 84.75, kind="yellow", size=40, out=87.3)


INTRO_D = 3.25


def intro(lt):
    """Title card that sits in his cut after "आजको video": the question the film answers."""
    img = bg_chart(lt, INTRO_D, 1.06, 1.0, dx=-18)
    lay = new_layer()
    title(lay, "HUNGRY MIND  ·  DOCUMENTARY", lt, 0.1)
    tag(lay, 960, 372, "कमाइ कम, तर", lt, 0.25, kind="paper", size=50, anchor="m")
    keyword(lay, (960, 545), "जग्गाको भाउ आकाशमा", font("ne", 150), lt, 0.75, stroke=2)
    tag(lay, 960, 730, "किन?", lt, 1.5, kind="red", size=64, anchor="m")
    return finish(img, lay, lt, INTRO_D, z=0.035)


INTRO_SFX = [(-0.35, "riser"), (0.0, "flash"), (0.25, "swish"), (0.75, "hit"), (1.5, "thump")]

COVERS = [(38.95, 73.10, D.cover, "r1_intl_comparison")]
CAMS = [(10.2, 16.96, cam_hook), (21.6, 28.9, cam_gap), (28.9, 38.95, cam_chart), (73.1, 88.95, cam_after)]
SFX = [(10.8, "swish"), (12.84, "hit"), (15.4, "swish"), (22.0, "swish"), (23.1, "swish"), (27.7, "tick"),
       (29.3, "swish"), (32.12, "slide"), (33.0, "tick"), (36.1, "swish"), (74.0, "swish"), (83.35, "swish"),
       (84.75, "tick")] + [e for e in D.SFX if 37.8 <= e[0] < 73.1]
LEAKS = [38.95]
SHEET = [5.0, 11.5, 13.6, 16.2, 22.6, 24.2, 28.2, 30.4, 33.3, 37.0, 39.0, 41.8, 43.45, 45.6, 46.95, 50.4, 54.8,
         57.3, 60.4, 61.8, 65.6, 69.8, 72.8, 74.6, 76.6, 84.2, 86.6]
