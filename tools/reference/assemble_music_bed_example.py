"""Release version of one Second Brain episode: music intro + [spoken intro] + episode + music outro,
with "Grey" (Oak Studios) as a very soft continuous bed.

usage: assemble.py EP BODY.mp4 OUT.mp4 [--spoken SPOKEN_INTRO.mp4]

- Grabs the first/last frame of BODY fresh and (re)renders series/intro_epN.mp4 / outro_epN.mp4 via brand.py
  when the frame or brand.py changed.
- Video: concat demuxer, -c:v copy (all clips checked for the same codec/size/fps/pix_fmt first).
- Music: the track is only played, looped with crossfades and faded (CC BY-ND: no edit to the track itself).
  Intro/outro music-only parts at MUSIC_LUFS; under the episode BED_UNDER dB under the voice, ducked DUCK_DB
  more while he speaks. Final mix normalised to -16 LUFS integrated, true peak <= -1.5 dBTP.
- Afterwards: loudness of the release, bed-vs-voice level in a speech section, join frames -> series/stills/.
Credit: Music: Grey, composed and recorded by Oak Studios. https://youtu.be/kn07AS_PNtk |
        Creative Commons - Attribution ND 4.0
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

P = Path(__file__).resolve().parent
PY = sys.executable
TRACK = Path.home() / "hungrymind-shorts/music/story/oak-studios-grey.mp3"
SR, FPS = 48000, 30
INTRO_LEN, OUTRO_LEN = 7.0, 9.0
DROP = 3.8                    # brand.py: title card time in the intro
HIT = 16.38                   # track time of the clean arrival (dip to -27 dB, then -16 dB; spectral-flux onset)
INTRO_AT = HIT - DROP         # track position at intro t=0
OUTRO_HIT = 51.10             # loud steady stretch 51-60 s (not the soft fade-out ending at 150 s+)
OUTRO_AT = OUTRO_HIT - 0.5    # hit lands as the outro's tear completes
LOOP0, LOOP1 = 20.5, 146.0    # bed loops inside the track body (before its fade-out), crossfaded
XF = 3.0                      # loop crossfade (s)
MUSIC_LUFS = -20.0            # intro / outro music-only parts
BED_UNDER = 26.0              # bed loudness below the voice (dB) in pauses
DUCK_DB = 3.0                 # extra duck while he speaks
TARGET_I, TARGET_TP = -16.0, -1.5


def sh(*a):
    subprocess.run([str(x) for x in a], check=True)


def probe(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=codec_name,codec_tag_string,profile,width,height,r_frame_rate,pix_fmt",
                        "-of", "json", str(src)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["streams"][0]


def nframes(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", str(src)], capture_output=True, text=True)
    return int(r.stdout.strip())


def grab(src, out, last=False):
    if last:      # keep overwriting -> the very last decoded frame
        sh("ffmpeg", "-v", "error", "-y", "-sseof", "-1", "-i", src, "-update", "1", "-q:v", "1", out)
    else:
        sh("ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", "1", "-update", "1", out)


def audio(src):
    """Stereo float32 [n, 2] at SR."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le",
                          "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def ebur(x, peak=False):
    """(integrated LUFS, true peak dBTP or None) of a float32 [n, 2] array, via ffmpeg ebur128."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128" + ("=peak=true" if peak else ""), "-f", "null", "-"],
                       input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True)
    return parse_ebur(r.stderr.decode())


def parse_ebur(txt):
    k = txt.rfind("Summary:")
    if k < 0:
        raise RuntimeError("ebur128 gave no summary:\n" + txt[-1500:])
    tail = txt[k:]
    i = float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", tail).group(1))
    m = re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", tail)
    return i, (float(m.group(1)) if m else None)


def ebur_file(src):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True)
    return parse_ebur(r.stderr.decode())


def db(v):
    return 10 ** (v / 20)


def cos_ramp(n):
    return (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, max(n, 1)))).astype(np.float32)[:n]


def load_track():
    return audio(TRACK)


def music_stream(trk, total, outro0):
    """Continuous bed: track from INTRO_AT, looping LOOP1 -> LOOP0 with XF crossfades; jumps (crossfaded) so the
    outro starts at OUTRO_AT. Returns [total, 2]."""
    out = np.zeros((total, 2), np.float32)
    xf = int(XF * SR)
    pieces = []                                  # (out_start, track_start, length) in samples
    o, ts = 0, int(INTRO_AT * SR)
    j_out = outro0 - int(1.2 * SR)               # crossfade into the outro section during the episode's last second
    while o < j_out:
        ln = min(int(LOOP1 * SR) - ts, j_out - o)
        pieces.append((o, ts, ln))
        o += ln
        ts = int(LOOP0 * SR)
    pieces.append((j_out, int((OUTRO_AT - 1.2) * SR), total - j_out))
    for k, (o, ts, ln) in enumerate(pieces):
        pre = xf // 2 if k else 0
        post = xf // 2 if k < len(pieces) - 1 else 0
        a, b = ts - pre, ts + ln + post
        seg = trk[max(0, a):min(len(trk), b)]
        seg = np.pad(seg, ((max(0, -a), max(0, b - len(trk))), (0, 0)))
        env = np.ones(len(seg), np.float32)
        if pre:                                  # equal-power crossfade
            env[:2 * pre] = np.sin(np.linspace(0, np.pi / 2, 2 * pre)) if 2 * pre <= len(env) else 1
        if post:
            env[-2 * post:] *= np.cos(np.linspace(0, np.pi / 2, 2 * post))
        o0 = o - pre
        s0 = max(0, -o0)
        e = min(len(seg), total - o0)
        out[o0 + s0:o0 + e] += (seg * env[:, None])[s0:e]
    return out


def speech_duck(v, hop=480):
    """Per-sample duck gain in dB (0 .. -DUCK_DB) from the voice envelope: attack 0.15 s, release 0.6 s, 0.3 s hold."""
    m = v.mean(1)
    n = len(m) // hop
    rms = np.sqrt((m[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    sp = 20 * np.log10(rms) > -40
    hold = int(0.3 * SR / hop)
    sp = np.convolve(sp.astype(float), np.ones(2 * hold + 1), "same") > 0
    tgt = np.where(sp, -DUCK_DB, 0.0)
    g = np.zeros(n)
    aa, ar = np.exp(-hop / SR / 0.15), np.exp(-hop / SR / 0.6)
    cur = 0.0
    for i in range(n):
        c = aa if tgt[i] < cur else ar
        cur = c * cur + (1 - c) * tgt[i]
        g[i] = cur
    gs = np.interp(np.arange(len(m)), np.arange(n) * hop + hop / 2, g).astype(np.float32)
    return gs, sp, hop


def first_speech(v, thr=-38):
    m = v.mean(1)
    hop = 480
    n = len(m) // hop
    rms = 20 * np.log10(np.sqrt((m[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12))
    for i in range(n - 10):
        if (rms[i:i + 10] > thr).sum() >= 6:
            return i * hop
    return 0


def stamp_of(f):
    st = f.stat()
    return (st.st_size, st.st_mtime_ns)


def wait_stable(f, secs=5):
    """Refuse to read a body that another render is still writing (size/mtime moving or no moov atom)."""
    import time
    a = stamp_of(f)
    time.sleep(secs)
    b = stamp_of(f)
    ok = subprocess.run(["ffprobe", "-v", "error", str(f)], capture_output=True).returncode == 0
    if a != b or not ok:
        raise SystemExit(f"{f} is still being written (or unreadable); run again when it is finished")
    return b


def brand_clip(kind, ep, frame_png):
    out = P / f"{kind}_ep{ep}.mp4"
    key = hashlib.sha1(np.asarray(Image.open(frame_png).convert("RGB")).tobytes() +
                       (P / "brand.py").read_bytes()).hexdigest()
    kf = P / f"ep{ep}" / f"{kind}.key"
    if out.exists() and kf.exists() and kf.read_text() == key:
        print(f"{kind}: up to date")
        return out
    print(f"{kind}: rendering")
    sh(PY, P / "brand.py", kind, ep, frame_png, out)
    kf.write_text(key)
    return out


def join_sheet(release, joins, out):
    """Frames either side of every join, with black / duplicate checks."""
    tiles, notes = [], []
    tmp = out.parent / "_j.png"
    for name, t in joins:
        pair = []
        for k, tt in (("before", t - 1 / FPS), ("after", t)):
            sh("ffmpeg", "-v", "error", "-y", "-ss", f"{tt + 0.5 / FPS:.4f}", "-i", release, "-frames:v", "1",
               "-update", "1", tmp)
            pair.append(Image.open(tmp).convert("RGB").resize((640, 360), Image.LANCZOS))
        a, b = (np.asarray(x, np.float32) for x in pair)
        luma = [float(x.mean()) for x in (a, b)]
        diff = float(np.abs(a - b).mean())
        notes.append({"join": name, "t": round(t, 3), "luma_before": round(luma[0], 1),
                      "luma_after": round(luma[1], 1), "mean_abs_diff": round(diff, 2),
                      "black": min(luma) < 12, "duplicate": diff < 0.5})
        tiles.append((name, t, pair))
    tmp.unlink(missing_ok=True)
    sheet = Image.new("RGB", (1280, 400 * len(tiles)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(str(Path.home() / "Library/Fonts/Inter-Bold.otf"), 22)
    for i, (name, t, (a, b)) in enumerate(tiles):
        sheet.paste(a, (0, 400 * i + 40))
        sheet.paste(b, (640, 400 * i + 40))
        d.text((10, 400 * i + 8), f"{name}  @ {t:.3f}s   (left: last frame before | right: first frame after)",
               font=f, fill=(240, 220, 120))
    sheet.save(out, quality=88)
    return notes


def main():
    args = sys.argv[1:]
    spoken = None
    if "--spoken" in args:
        k = args.index("--spoken")
        spoken = Path(args[k + 1]).resolve()
        del args[k:k + 2]
    ep, body, out = int(args[0]), Path(args[1]).resolve(), Path(args[2]).resolve()
    work = P / f"ep{ep}"
    work.mkdir(exist_ok=True)
    body_stamp = wait_stable(body)
    first = spoken or body
    grab(first, work / "after.png")
    grab(body, work / "before.png", last=True)
    intro = brand_clip("intro", ep, work / "after.png")
    outro = brand_clip("outro", ep, work / "before.png")
    clips = [intro] + ([spoken] if spoken else []) + [body, outro]

    ref = probe(body)
    for c in clips:
        p = probe(c)
        if p != ref:
            raise SystemExit(f"format mismatch: {c}\n{p}\nvs body {ref}")

    # ---- audio: each clip's own track cut/padded to its exact video length
    lens = [round(nframes(c) / FPS * SR) for c in clips]
    parts = []
    for c, n in zip(clips, lens):
        a = audio(c)[:n]
        parts.append(np.pad(a, ((0, n - len(a)), (0, 0))))
    voice = np.concatenate(parts)
    total = len(voice)
    starts = np.cumsum([0] + lens)
    i0, o0 = int(starts[1]), int(starts[-2])          # end of intro, start of outro
    speech = voice[i0:o0]

    trk = load_track()
    l_intro = ebur(trk[int(INTRO_AT * SR):int((INTRO_AT + INTRO_LEN) * SR)])[0]
    l_outro = ebur(trk[int(OUTRO_AT * SR):int((OUTRO_AT + OUTRO_LEN - 0.9) * SR)])[0]
    l_loop = ebur(trk[int(LOOP0 * SR):int(LOOP1 * SR)])[0]
    v_i = ebur(speech)[0]
    g_intro, g_outro = MUSIC_LUFS - l_intro, MUSIC_LUFS - l_outro
    g_bed = (v_i - BED_UNDER) - l_loop
    print(f"track LUFS intro {l_intro:.1f} outro {l_outro:.1f} loop {l_loop:.1f}; voice {v_i:.1f} -> "
          f"gains intro {g_intro:+.1f} bed {g_bed:+.1f} outro {g_outro:+.1f} dB")

    bed = music_stream(trk, total, o0)
    # gain curve in dB
    gdb = np.full(total, g_bed, np.float32)
    duck, sp_mask, hop = speech_duck(speech)
    gdb[i0:o0] += duck
    w0 = i0 + first_speech(speech)
    r0, r1 = i0 - int(0.6 * SR), max(w0 + int(1.2 * SR), i0 + int(0.8 * SR))   # fade under the first words
    gdb[:r0] = g_intro
    gdb[r0:r1] = g_intro + (gdb[r0:r1] - g_intro) * cos_ramp(r1 - r0)
    q0, q1 = o0 - int(0.3 * SR), o0 + int(0.7 * SR)                            # rise as the outro tears in
    gdb[q1:] = g_outro
    gdb[q0:q1] = gdb[q0:q1] + (g_outro - gdb[q0:q1]) * cos_ramp(q1 - q0)
    amp = db(gdb)
    amp[:int(0.6 * SR)] *= cos_ramp(int(0.6 * SR))                             # soft start
    nf = int(0.9 * SR)
    amp[-nf:] *= 1 - cos_ramp(nf)                                              # fade with the picture
    music = bed * amp[:, None]
    mix = voice + music
    for nm, arr in (("voice", voice), ("music", music)):
        if not np.isfinite(arr).all():
            raise SystemExit(f"non-finite samples in {nm}")

    # ---- loudness: linear gain to -16 LUFS, then make sure true peak stays <= -1.5 (after AAC)
    m_i, m_tp = ebur(mix, peak=True)
    g = TARGET_I - m_i
    if m_tp + g > TARGET_TP - 0.3:
        print(f"warning: true peak {m_tp + g:.2f} after gain; limiting")
    mix *= db(g)
    wav = work / "mix.f32"
    out.parent.mkdir(parents=True, exist_ok=True)
    (work / "list.txt").write_text("".join(f"file '{c}'\n" for c in clips))
    for attempt in range(3):
        wav.write_bytes(np.clip(mix, -1, 1).astype(np.float32).tobytes())
        lim = [] if m_tp + g <= TARGET_TP - 0.3 else ["-af", f"alimiter=limit={db(TARGET_TP - 0.6):.4f}:level=false"]
        sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", work / "list.txt",
           "-f", "f32le", "-ar", SR, "-ac", 2, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *lim,
           "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out)
        f_i, f_tp = ebur_file(out)
        if f_tp <= TARGET_TP:
            break
        mix *= db(TARGET_TP - 0.2 - f_tp)
        print(f"true peak {f_tp:.2f} > {TARGET_TP}; trimming and re-encoding")
    wav.unlink()
    if stamp_of(body) != body_stamp:
        raise SystemExit(f"{body} changed during assembly; run again")

    # ---- checks
    vdur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                 "stream=duration", "-of", "csv=p=0", str(out)], capture_output=True,
                                text=True).stdout)
    adur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                 "stream=duration", "-of", "csv=p=0", str(out)], capture_output=True,
                                text=True).stdout)
    # bed vs voice in the densest 30 s speech section of the episode (both measured on their own, final gain)
    win = 30 * SR
    dens = np.convolve(sp_mask.astype(float), np.ones(win // hop), "valid")
    k = int(np.argmax(dens)) * hop
    a, b = i0 + k, i0 + k + win
    vv = ebur(voice[a:b] * db(g))[0]
    bb = ebur(music[a:b] * db(g))[0]
    pa, pb = i0 + int(0.5 * SR), o0 - int(0.5 * SR)
    pause_rel = None
    sp_full = np.repeat(sp_mask, hop)[:pb - pa - 0]
    m_s = music[i0:i0 + len(sp_full)].mean(1)
    if (~sp_full).sum() > 0.3 * SR and sp_full.sum() > SR:
        lvl = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
        pause_rel = lvl(m_s[~sp_full]) - lvl(m_s[sp_full])
    names = ["intro"] + (["spoken intro"] if spoken else []) + ["episode", "outro"]
    joins = [(f"{names[j]} -> {names[j + 1]}", starts[j + 1] / SR) for j in range(len(clips) - 1)]
    stills = P / "stills"
    stills.mkdir(exist_ok=True)
    notes = join_sheet(out, joins, stills / f"joins_ep{ep}.jpg")
    rep = {"release": str(out), "video_s": round(vdur, 3), "audio_s": round(adur, 3),
           "integrated_LUFS": f_i, "true_peak_dBTP": f_tp,
           "speech_section_s": [round(a / SR, 1), round(b / SR, 1)], "voice_LUFS": round(vv, 1),
           "bed_LUFS": round(bb, 1), "bed_under_voice_dB": round(vv - bb, 1),
           "bed_pause_vs_speech_dB": round(float(pause_rel), 1) if pause_rel is not None else None,
           "speech_fraction": round(float(sp_mask.mean()), 3),
           "joins": notes}
    (work / "report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
