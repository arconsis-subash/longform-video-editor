"""Build the release version of one episode: music intro + spoken series intro (eps 2-5) + episode + music outro.

usage: assemble.py EP     -> ~/Desktop/Model deployment final/release/<name>.mp4
"""
import subprocess, sys, wave
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent
PY = sys.executable
ED = Path.home() / "Desktop/Model deployment final/edited"
OUT = Path.home() / "Desktop/Model deployment final/release"
TRACK = Path.home() / "hungrymind-shorts/music/tech/Intergalactic - Alex Jones _ Xander Jones.mp3"
NAMES = {1: "1 - Model selection and quantization", 2: "2 - What happens when a prompt comes in",
         3: "3 - vLLM serving engine", 4: "4 - Kubernetes, KServe, Knative and Kubeflow",
         5: "5 - Speculative decoding and NCM"}
SR = 48000
INTRO_LEN, OUTRO_LEN = 7.0, 9.0
INTRO_AT, OUTRO_AT = 7.4, 40.0         # where each part starts in the track (intro: hit lands 4 s in)


def sh(*a):
    subprocess.run(a, check=True)


def frame(src, out, last=False):
    sh("ffmpeg", "-v", "error", "-y", *(["-sseof", "-0.1"] if last else []), "-i", str(src), "-frames:v", "1",
       "-update", "1", str(out))


def audio(src):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le",
                          "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def nframes(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", str(src)], capture_output=True, text=True)
    return int(r.stdout.strip())


def music():
    wav = P / "music_norm.wav"
    if not wav.exists():
        sh("ffmpeg", "-v", "error", "-y", "-i", str(TRACK), "-af", "loudnorm=I=-18:TP=-2:LRA=11", "-ac", "1",
           "-ar", str(SR), str(wav))
    with wave.open(str(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def ramp(n, a, b):
    return np.linspace(a, b, max(n, 1), dtype=np.float32)[:n]


def main():
    ep = int(sys.argv[1])
    work = P / f"ep{ep}"
    work.mkdir(exist_ok=True)
    episode = ED / f"{NAMES[ep]}.mp4"
    spoken = P / f"spoken_intro_ep{ep}.mp4" if ep > 1 else None
    first = spoken or episode
    frame(first, work / "after.png")
    frame(episode, work / "before.png", last=True)
    intro, outro = work / "intro.mp4", work / "outro.mp4"
    for kind, nb, f in (("intro", "after.png", intro), ("outro", "before.png", outro)):
        if not f.exists():
            sh(PY, str(P / "brand.py"), kind, str(ep), str(work / nb), str(f))
    clips = [intro] + ([spoken] if spoken else []) + [episode, outro]

    # audio: each clip's own track cut to its exact video length, then the music bed on top
    parts = []
    for c in clips:
        n = round(nframes(c) / 30 * SR)
        a = audio(c)[:n]
        parts.append(np.pad(a, (0, n - len(a))))
    mix = np.concatenate(parts)
    m = music()
    i_n = int((INTRO_LEN + 1.2) * SR)
    bed = m[int(INTRO_AT * SR):int(INTRO_AT * SR) + i_n].copy()
    env = np.ones(i_n, np.float32)
    env[:int(0.3 * SR)] = ramp(int(0.3 * SR), 0, 1)
    k0 = int((INTRO_LEN - 0.6) * SR)              # duck as the tear opens, gone 1.2 s into the speech
    env[k0:] = ramp(i_n - k0, 1, 0) ** 2
    mix[:i_n] += bed * env
    o_n = len(parts[-1])
    o0 = len(mix) - o_n
    bed = m[int(OUTRO_AT * SR):int(OUTRO_AT * SR) + o_n]
    env = np.ones(len(bed), np.float32)
    env[:int(0.5 * SR)] = ramp(int(0.5 * SR), 0, 1)
    env[-int(0.9 * SR):] = ramp(int(0.9 * SR), 1, 0)
    mix[o0:o0 + len(bed)] += bed * env
    wav = work / "mix.wav"
    with wave.open(str(wav), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

    (work / "list.txt").write_text("".join(f"file '{c}'\n" for c in clips))
    OUT.mkdir(exist_ok=True)
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "list.txt"), "-i", str(wav),
       "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0", "-c:a", "aac", "-b:a", "256k",
       "-movflags", "+faststart", str(OUT / f"{NAMES[ep]}.mp4"))
    print("done", ep, f"{len(mix) / SR / 60:.2f} min")


if __name__ == "__main__":
    main()
