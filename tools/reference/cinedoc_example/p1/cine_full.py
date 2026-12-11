"""The whole land-price video in the cinematic-documentary look, on the creator's own final cut.

Picture: base/p1_graded.mp4 (clean, graded), kept frames from cine/common.py KEEP. Sound: his voice + soft SFX,
no music (his verdict on the demo). Sections live in cine/sec1.py ... sec5.py; times are base-cut times.

  CINE_K=1 cine_full.py check                    gates: every reading stretch hidden, no overlapping covers
  CINE_K=1 cine_full.py still <t> [<t> ...]      stills in the scratch folder
  CINE_K=1 cine_full.py sheet <name> [t0 t1 step | secN]   contact sheet (a section's SHEET list, or a range)
  CINE_K=1 cine_full.py render <out.mp4> [t0 t1] 1080p preview of a base-time range (default: everything)
  CINE_K=2 cine_full.py render <out.mp4>         4K master
"""
import importlib, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cine import common as M
from cine.common import C, W, H, FPS, SRC, KEEP, EDGES, grain, light_leak

SCRATCH = Path("/private/tmp/claude-501/s/789136967218/scratchpad/rework")
SCRATCH.mkdir(parents=True, exist_ok=True)
OUT_DEFAULT = M.PROJ / "edited" / "p1_cinedoc.mp4"

SECS = []
for _n in ("sec1", "sec2", "sec3", "sec4", "sec5"):
    try:
        SECS.append(importlib.import_module(f"cine.{_n}"))
    except ModuleNotFoundError as e:
        if e.name != f"cine.{_n}":
            raise
COVERS = sorted([c for m in SECS for c in m.COVERS], key=lambda c: c[0])
CAMS = [c for m in SECS for c in getattr(m, "CAMS", [])]
SFX = [e for m in SECS for e in getattr(m, "SFX", [])]
LEAKS = [t for m in SECS for t in getattr(m, "LEAKS", [])]
_first, _last = SECS[0], SECS[-1]
INTRO_D = getattr(_first, "INTRO_D", 0.0)
OUTRO_D = max(getattr(m, "OUTRO_D", 0.0) for m in SECS)
_outro_mod = next((m for m in SECS if hasattr(m, "outro")), None)


def items(t0=None, t1=None):
    """Output frames in order: ("b", base_frame) | ("i", k) | ("o", k)."""
    out = []
    for k in KEEP:
        if k == "intro":
            out += [("i", j) for j in range(int(round(INTRO_D * FPS)))]
        elif k == "outro":
            out += [("o", j) for j in range(int(round(OUTRO_D * FPS)))] if _outro_mod else []
        else:
            out += [("b", f) for f in range(*k)]
    if t0 is not None:
        out = [x for x in out if x[0] == "b" and t0 <= x[1] / FPS < t1]
    return out


def cover_at(t):
    for c in COVERS:
        if c[0] <= t < c[1]:
            return c
    return None


def compose(kind, k, cam, i):
    """One finished RGB frame. cam: RGB camera frame at W*K x H*K, or None when a cover hides it."""
    if kind == "i":
        frame = _first.intro(k / FPS).convert("RGB")
        if k < 4:
            frame = light_leak(frame, 0.5 + (k + 1) / 8)
    elif kind == "o":
        frame = _outro_mod.outro(k / FPS).convert("RGB")
    else:
        t = k / FPS
        c = cover_at(t)
        if c:
            frame = c[2](t).convert("RGB")
        else:
            img = cam.convert("RGBA")
            for a, b, fn in CAMS:
                if a <= t < b:
                    fn(img, t)
            frame = img.convert("RGB")
        for L in LEAKS:
            p = (t - (L - 0.125)) / 0.30
            if 0 < p < 1:
                frame = light_leak(frame, p)
    return grain(frame, i)


def cam_frame(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f / FPS:.4f}", "-i", SRC, "-frames:v", "1", "-vf",
                          f"scale={W * C.K}:{H * C.K}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    return Image.frombuffer("RGB", (W * C.K, H * C.K), raw, "raw", "RGB", 0, 1)


def still(t):
    f = int(round(t * FPS))
    return compose("b", f, None if cover_at(f / FPS) else cam_frame(f), f)


# ------------------------------------------------------------------ gates

def check():
    ok = True
    kept = [k for k in KEEP if not isinstance(k, str)]
    for a, b in zip(COVERS, COVERS[1:]):
        if b[0] < a[1] - 1e-6:
            ok = False
            print(f"OVERLAP  {a[3]} ({a[0]}-{a[1]}) and {b[3]} ({b[0]}-{b[1]})")
    for name, (e0, e1) in EDGES.items():
        bare = [f for k0, k1 in kept for f in range(k0, k1) if e0 <= f / FPS < e1 and not cover_at(f / FPS)]
        if bare:
            ok = False
            print(f"UNCOVERED  {name}: {len(bare)} frames, {bare[0] / FPS:.2f}-{bare[-1] / FPS + 1 / FPS:.2f}")
    for t, kind in SFX:
        if kind.split(":")[0] not in C.SFX_LEVEL:
            ok = False
            print(f"UNKNOWN SFX {kind} at {t}")
    n = len(items())
    cov = sum(1 for x in items() if x[0] == "b" and cover_at(x[1] / FPS))
    print(f"{len(SECS)} sections, {len(COVERS)} covers, {len(CAMS)} camera overlays, {len(SFX)} sfx, "
          f"{len(LEAKS)} leaks | output {n / FPS:.1f} s, speaker on camera {100 * (1 - cov / n):.0f} %")
    print("check:", "PASS" if ok else "FAIL")
    return ok


# ------------------------------------------------------------------ sound

def build_audio(its, out_wav, tmp):
    sr = C.SR
    v = tmp / "voice_full.wav"
    if not v.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vn", "-ac", "1", "-ar", str(sr), str(v)],
                       check=True)
    voice = C.read_wav(v)[:, 0]
    spf = sr // FPS
    runs, pos = [], {}                       # runs of consecutive base frames; pos: base frame -> output index
    for i, (kind, k) in enumerate(its):
        if kind == "b":
            pos[k] = i
            if runs and runs[-1][0] == "b" and runs[-1][2] == k:
                runs[-1][2] = k + 1
            else:
                runs.append(["b", k, k + 1, i])
        elif runs and runs[-1][0] == kind:
            runs[-1][2] += 1
        else:
            runs.append([kind, 0, 1, i])
    out = np.zeros(len(its) * spf, np.float32)
    fade_n = int(0.012 * sr)
    ramp = np.linspace(0, 1, fade_n, dtype=np.float32)
    ev = []
    for kind, a, b, i0 in runs:
        if kind == "b":
            piece = voice[a * spf:b * spf].copy()
            piece = np.pad(piece, (0, (b - a) * spf - len(piece)))
            piece[:fade_n] *= ramp
            piece[-fade_n:] *= ramp[::-1]
            out[i0 * spf:i0 * spf + len(piece)] = piece
        else:
            for lt, k in getattr(_first if kind == "i" else _outro_mod, "INTRO_SFX" if kind == "i" else "OUTRO_SFX", []):
                ev.append((i0 / FPS + lt, k))
    for t, k in SFX:
        f = int(t * FPS)
        if f in pos:
            ev.append((pos[f] / FPS + (t - f / FPS), k))
    total = len(out) / sr
    v_db = C.voice_level(voice)
    fx = C.mix_sfx([e for e in ev if e[0] >= 0], total, v_db)
    mix = (out + fx[:len(out)])[:, None] * np.ones((1, 2), np.float32)
    pre = tmp / "premix.wav"
    C.write_wav(pre, mix * 0.7)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(pre), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    lufs = float(r.split("I:")[-1].split("LUFS")[0])
    gain = -16.0 - lufs
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.79:level=false", "-ar", str(sr), str(out_wav)], check=True)
    print(f"voice {v_db:.1f} dBFS | {len(ev)} sfx | no music | premix {lufs:.1f} LUFS -> gain {gain:+.1f} dB")


# ------------------------------------------------------------------ render

def enc_args(out):
    ow, oh = W * C.K, H * C.K
    head = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}", "-r", str(FPS),
            "-i", "-"]
    if C.K >= 2:
        return head + ["-c:v", "hevc_videotoolbox", "-b:v", "28M", "-tag:v", "hvc1", "-pix_fmt", "yuv420p", str(out)]
    return head + ["-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(out)]


def render_chunk(its, i0, out):
    """Frames its[...] (output indices start at i0) -> one video-only file."""
    ow, oh = W * C.K, H * C.K
    fs = ow * oh * 3
    enc = subprocess.Popen(enc_args(out), stdin=subprocess.PIPE)
    dec, dec_at = None, -1
    for j, (kind, k) in enumerate(its):
        cam = None
        if kind == "b" and not cover_at(k / FPS):
            if dec is None or dec_at != k:
                if dec:
                    dec.kill()
                dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{k / FPS:.4f}", "-i", SRC, "-vf",
                                        f"scale={ow}:{oh}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                       stdout=subprocess.PIPE)
            raw = dec.stdout.read(fs)
            dec_at = k + 1
            cam = Image.frombuffer("RGB", (ow, oh), raw, "raw", "RGB", 0, 1)
        enc.stdin.write(compose(kind, k, cam, i0 + j).tobytes())
    if dec:
        dec.kill()
    enc.stdin.close()
    enc.wait()


def render(out, t0=None, t1=None, jobs=None):
    out = Path(out)
    its = items(t0, t1)
    tmp = SCRATCH / f"render_{out.stem}"
    tmp.mkdir(exist_ok=True)
    jobs = jobs or (8 if C.K >= 2 else 6)
    size = max(48, min(360, len(its) // (jobs * 3) + 1))
    chunks = [(a, min(a + size, len(its))) for a in range(0, len(its), size)]
    rng = [] if t0 is None else [f"{t0}", f"{t1}"]
    procs, done = [], 0
    pending = list(enumerate(chunks))
    while pending or procs:
        while pending and len(procs) < jobs:
            n, (a, b) = pending.pop(0)
            p = subprocess.Popen([sys.executable, __file__, "chunk", str(tmp / f"c{n:04d}.mp4"), str(a), str(b)] + rng)
            procs.append((n, p))
        for n, p in list(procs):
            if p.poll() is not None:
                procs.remove((n, p))
                done += 1
                if p.returncode:
                    sys.exit(f"chunk {n} failed")
                if done % 5 == 0 or done == len(chunks):
                    print(f"  {done}/{len(chunks)} chunks", flush=True)
        subprocess.run(["sleep", "0.5"])
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{tmp / f'c{n:04d}.mp4'}'\n" for n in range(len(chunks))))
    wav = tmp / "mix.wav"
    build_audio(its, wav, SCRATCH)
    out.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags",
                    "+faststart", "-shortest", str(out)], check=True)
    for n in range(len(chunks)):
        (tmp / f"c{n:04d}.mp4").unlink(missing_ok=True)
    print("wrote", out, f"({len(its) / FPS:.1f} s)")


def sheet(name, times):
    ims = [still(t).resize((640, 360), Image.LANCZOS) for t in times]
    paths = []
    for k in range(0, len(ims), 16):
        part = ims[k:k + 16]
        sh = Image.new("RGB", (4 * 640, ((len(part) + 3) // 4) * 360), (0, 0, 0))
        for j, im in enumerate(part):
            sh.paste(im, ((j % 4) * 640, (j // 4) * 360))
            ImageDraw.Draw(sh).text(((j % 4) * 640 + 8, (j // 4) * 360 + 6), f"{times[k + j]:.2f}", fill=(255, 255, 0))
        p = SCRATCH / f"sheet_{name}_{k // 16 + 1}.jpg"
        sh.save(p, quality=88)
        paths.append(p)
        print(p)
    return paths


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    a = sys.argv[2:]
    if cmd == "check":
        sys.exit(0 if check() else 1)
    elif cmd == "still":
        for x in a:
            p = SCRATCH / f"still_{float(x):.2f}.jpg"
            still(float(x)).save(p, quality=92)
            print(p)
    elif cmd == "sheet":
        if len(a) >= 3:
            st = float(a[3]) if len(a) > 3 else 2.0
            ts = [float(a[1]) + i * st for i in range(int((float(a[2]) - float(a[1])) / st) + 1)]
        else:
            ts = importlib.import_module(f"cine.{a[1] if len(a) > 1 else a[0]}").SHEET
        sheet(a[0], ts)
    elif cmd == "chunk":
        its = items(*(float(x) for x in a[3:5])) if len(a) > 3 else items()
        render_chunk(its[int(a[1]):int(a[2])], int(a[1]), a[0])
    elif cmd == "render":
        render(a[0] if a else OUT_DEFAULT, *(float(x) for x in a[1:3]))
