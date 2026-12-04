"""Build one tightened, graded part from its keep spans.

usage: build.py N [--plan-only]
Inputs: pN_words.json, pN_keep.json ({"keep": [[i0, i1], ...]} word-index spans, inclusive).
Output: ~/Desktop/Model deployment final/<name>.mp4
"""
import json, subprocess, sys, os, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
HOME = Path.home()
M4A = HOME / "Desktop/Model deployment.m4a"
OUT = HOME / "Desktop/Model deployment final"
FPS = 30
NAMES = {1: "1 - Model selection and quantization", 2: "2 - What happens when a prompt comes in",
         3: "3 - vLLM serving engine", 4: "4 - Kubernetes, KServe, Knative and Kubeflow",
         5: "5 - Speculative decoding and NCM"}
SRC = {1: ("IMG_8966", 11.055), 2: ("IMG_8966", 11.055), 3: ("IMG_8967", -1239.297),
       4: ("IMG_8967", -1239.297), 5: ("IMG_8967", -1239.297)}   # video_t = m4a_t + off

LEAD, TAIL, MAX_GAP = 0.12, 0.25, 0.7      # pause kept before / after speech; longer gaps inside a span are cut
PAUSE_MAX, PAUSE_KEEP = 0.6, 0.45           # real silences longer than this (measured on the audio) shrink to this
MIN_HOLD = 3.0                               # seconds before the zoom may switch again

# 16 kHz mono mic track for snapping cut points to real speech energy
with wave.open(str(HERE.parent / "m16.wav")) as w:
    PCM = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
SR = 16000


def level(t):
    s = PCM[int(t * SR):int(t * SR) + 160]
    return 20 * np.log10(np.sqrt((s ** 2).mean()) + 1) if len(s) else 0


THR = 40
ENERGY_EDGES = False


def snap(t, lo, hi, prefer):
    """Cut point in [lo, hi]: the quiet 10 ms frame nearest to `prefer`, else the quietest frame."""
    ts = np.arange(lo, hi, 0.01)
    lv = np.array([level(x) for x in ts])
    quiet = ts[lv < THR]
    return float(quiet[np.argmin(abs(quiet - prefer))]) if len(quiet) else float(ts[np.argmin(lv)])


def edges(W, i0, i1):
    """Real start/end of speech for words i0..i1, never reaching into the neighbouring words."""
    s, e = W[i0]["s"], W[i1]["e"]
    # whisper sometimes stretches a word over a pause (e.g. "and" lasting 3 s): pull the edge in
    lo_cap = hi_cap = None
    if W[i0]["e"] - s > 0.8:
        lo_cap, s = s, W[i0]["e"] - 0.4
        if ENERGY_EDGES:             # speech starts after the last 0.25 s quiet run before the word's end
            t = W[i0]["e"] - 0.25
            while t > lo_cap and not all(level(t - k * 0.01) < THR for k in range(25)):
                t -= 0.01
            s = max(lo_cap, t)
    if e - W[i1]["s"] > 0.8:
        hi_cap, e = e, W[i1]["s"] + 0.5
        if ENERGY_EDGES:             # speech ends where the first 0.25 s quiet run after the word's start begins
            t = W[i1]["s"] + 0.25
            while t < hi_cap + 0.3 and not all(level(t + k * 0.01) < THR for k in range(25)):
                t += 0.01
            e = min(hi_cap + 0.3, t)
    lo = max(s - 0.3, W[i0 - 1]["e"] - 0.05) if i0 > 0 else s - 0.3
    hi = min(e + 0.4, W[i1 + 1]["s"] + 0.05) if i1 + 1 < len(W) else e + 0.4
    if lo_cap is not None:
        lo = max(lo, lo_cap)
    if hi_cap is not None:
        hi = min(hi, hi_cap)
    lo, hi = min(lo, s - 0.07), max(hi, e + 0.07)    # windows must stay non-empty after energy edges
    s = snap(s, lo, s + 0.06, s - 0.3)          # earliest quiet point before the first word
    e = snap(e, e - 0.06, hi, e + 0.4)          # latest quiet point after the last word
    # pad with pause, but only over audio that stays quiet (never into a dropped take)
    a = s
    while a > s - LEAD and a > lo and level(a - 0.01) < THR:
        a -= 0.01
    b = e
    while b < e + TAIL and b < hi and level(b) < THR:
        b += 0.01
    return [a, b]


def shrink_pauses(rs):
    """Split ranges at quiet runs longer than PAUSE_MAX so each leaves a natural PAUSE_KEEP pause."""
    out = []
    for a, b in rs:
        t, quiet0, start = a, None, a
        while t < b:
            if level(t) < THR:
                if quiet0 is None:
                    quiet0 = t
            else:
                if quiet0 is not None and t - quiet0 > PAUSE_MAX and quiet0 > a + 0.05:
                    keep_tail = PAUSE_KEEP * 0.55
                    out.append([start, quiet0 + keep_tail])
                    start = t - (PAUSE_KEEP - keep_tail)
                quiet0 = None
            t += 0.01
        out.append([start, b])
    # cap the silence each range keeps at its edges, so joins sound like a natural breath (~0.45 s total)
    capped = []
    for a, b in out:
        t = a
        while t < b - 0.2 and level(t) < THR:
            t += 0.01
        a = max(a, t - 0.16)
        t = b
        while t > a + 0.2 and level(t - 0.01) < THR:
            t -= 0.01
        b = min(b, t + 0.29)
        capped.append([a, b])
    return [r for r in capped if r[1] - r[0] > 0.15]


def ranges(n):
    W = json.load(open(HERE / f"p{n}_words.json"))
    global ENERGY_EDGES
    K = json.load(open(HERE / f"p{n}_keep.json"))
    keep = K["keep"]
    ENERGY_EDGES = K.get("energy_edges", False)
    # hand fixes in m4a seconds, for takes whisper hid inside one stretched word
    pad = [list(r) for r in K.get("force_times", [])]
    for i0, i1 in keep:
        j = i0
        for i in range(i0, i1):
            if W[i + 1]["s"] - W[i]["e"] > MAX_GAP:
                pad.append(edges(W, j, i))
                j = i + 1
        pad.append(edges(W, j, i1))
    pad.sort()
    merged = [pad[0]]
    for s, e in pad[1:]:
        if s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    if K.get("tighten", True):
        merged = shrink_pauses(merged)
    for ds, de in K.get("drop_times", []):
        out = []
        for s, e in merged:
            if s < ds:
                out.append([s, min(e, ds)])
            if e > de:
                out.append([max(s, de), e])
        merged = out
    return merged


def frames(n, rs):
    """Snap to whole video frames; return [(video_frame_start, frame_count, m4a_start)]."""
    off = SRC[n][1]
    segs = []
    for s, e in rs:
        k0, k1 = round((s + off) * FPS), round((e + off) * FPS)
        if k1 - k0 >= 6:
            segs.append((k0, k1 - k0, k0 / FPS - off))
    return segs


WIDE = (2742, 1542, 564, 270)               # 1.4x framing in the 4K source
TIGHT = (2286, 1286, 228, 0)              # extra 1.2x punch-in, taken from inside the wide crop


def vf(tight):
    cw, ch, cx, cy = WIDE
    g = (f"[0]crop={cw}:{ch}:{cx}:{cy},split[s][b];"
         f"[b]scale=686:386,gblur=sigma=6,scale={cw}:{ch}:flags=bicubic,"
         f"curves=master='0/0.04 0.5/0.47 1/0.88',hue=s=0.85[bb];"
         f"[1]format=gray,scale={cw}:{ch}[m];"
         f"[bb][s][m]maskedmerge,"
         f"curves=master='0/0 0.3/0.22 0.7/0.72 1/0.95',colorchannelmixer=rr=1.02:bb=0.97,hue=s=0.85,"
         f"colorbalance=rs=-0.04:bs=0.04:rm=0.04,vignette=PI/3.5")
    if tight:
        tw, th, tx, ty = TIGHT
        g += f",crop={tw}:{th}:{tx}:{ty}"
    return g + ",scale=3840:2160:flags=lanczos,unsharp=5:5:0.7,format=yuv420p"


def main():
    n = int(sys.argv[1])
    segs = frames(n, ranges(n))
    work = HERE / f"p{n}_segs"
    work.mkdir(exist_ok=True)
    # zoom plan: switch framing at a cut once the current framing has held MIN_HOLD seconds
    tight, held, plan = False, 0.0, []
    for k0, nf, _ in segs:
        if plan and held >= MIN_HOLD:
            tight, held = not tight, 0.0
        plan.append(tight)
        held += nf / FPS
    total = sum(nf for _, nf, _ in segs) / FPS
    print(f"part {n}: {len(segs)} segments, {total/60:.1f} min (was {(json.load(open(HERE/f'p{n}_words.json'))[-1]['e']-json.load(open(HERE/f'p{n}_words.json'))[0]['s'])/60:.1f})")
    if "--plan-only" in sys.argv:
        return
    vid = HOME / "Downloads" / f"{SRC[n][0]}.MOV"

    def render(i):
        k0, nf, _ = segs[i]
        f = work / f"{k0}_{nf}_{int(plan[i])}.mp4"
        if f.exists() and f.stat().st_size > 0:
            return
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{k0/FPS:.4f}", "-i", str(vid),
                        "-loop", "1", "-i", str(HERE.parent / "grade/mask.png"),
                        "-filter_complex", vf(plan[i]), "-frames:v", str(nf), "-an", "-r", str(FPS),
                        "-c:v", "hevc_videotoolbox", "-b:v", "20M", "-tag:v", "hvc1", str(f) + ".tmp.mp4"],
                       check=True)
        os.rename(str(f) + ".tmp.mp4", f)

    with ThreadPoolExecutor(3) as ex:
        list(ex.map(render, range(len(segs))))

    # audio: exact same durations from the mic track, 15 ms fades at every joint, then loudness-normalised
    parts = []
    for i, (k0, nf, a) in enumerate(segs):
        d = nf / FPS
        parts.append(f"[0]atrim=start={a:.5f}:duration={d:.5f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.015,afade=t=out:st={d-0.015:.5f}:d=0.015[a{i}]")
    graph = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(len(segs))) + \
        f"concat=n={len(segs)}:v=0:a=1,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[out]"
    (work / "agraph.txt").write_text(graph)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(M4A), "-filter_complex_script", str(work / "agraph.txt"),
                    "-map", "[out]", "-c:a", "pcm_s16le", str(work / "audio.wav")], check=True)
    (work / "list.txt").write_text("".join(f"file '{k0}_{nf}_{int(plan[i])}.mp4'\n" for i, (k0, nf, _) in enumerate(segs)))
    OUT.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"),
                    "-i", str(work / "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest",
                    str(OUT / f"{NAMES[n]}.mp4")], check=True)
    print("done", NAMES[n])


if __name__ == "__main__":
    main()
