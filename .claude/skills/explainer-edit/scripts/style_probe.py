"""Study a reference video's editing: cut pacing, contact sheets, hook sheet, clean transcript.

usage: style_probe.py <youtube-url-or-file> <out_dir> [--sub-lang de-orig]

Writes into out_dir: <id>.mp4, cuts.txt, stats.txt, sheet_NN.jpg (1 frame / 4 s), hook.jpg (first 48 s, 1 frame /
1.6 s), transcript.txt. Open the sheets and the hook and note every beat type (see references/style.md).
Downloads go into their own folder; nothing in it is executed.
"""
import re, statistics, subprocess, sys
from pathlib import Path

YTDLP = str(Path.home() / "hungrymind-shorts/.venv-tts/bin/yt-dlp")


def main():
    src, out = sys.argv[1], Path(sys.argv[2])
    lang = sys.argv[sys.argv.index("--sub-lang") + 1] if "--sub-lang" in sys.argv else "de-orig,en-orig,en"
    out.mkdir(parents=True, exist_ok=True)
    if src.startswith("http"):
        subprocess.run([YTDLP, "-q", "-f", "bv*[height<=720]+ba/b[height<=720]", "--merge-output-format", "mp4",
                        "--write-auto-subs", "--sub-langs", lang, "--sub-format", "vtt",
                        "-o", str(out / "ref.%(ext)s"), src], check=False)
        video = out / "ref.mp4"
    else:
        video = Path(src)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", "select='gt(scene,0.3)',showinfo", "-an",
                        "-f", "null", "-"], capture_output=True, text=True)
    cuts = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    (out / "cuts.txt").write_text("\n".join(f"{c:.2f}" for c in cuts))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(video)], capture_output=True, text=True).stdout)
    shots = [b - a for a, b in zip([0.0] + cuts, cuts + [dur])]
    hook = [c for c in cuts if c < 50]
    stats = (f"duration {dur:.0f}s  cuts {len(cuts)}  median shot {statistics.median(shots):.2f}s  "
             f"mean {statistics.mean(shots):.2f}s  cuts in first 50s {len(hook)}")
    (out / "stats.txt").write_text(stats + "\n")
    print(stats)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-vf", "fps=1/4,scale=320:-1,tile=6x5",
                    str(out / "sheet_%02d.jpg")])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "48", "-i", str(video), "-vf",
                    "fps=1/1.6,scale=320:-1,tile=6x5", "-frames:v", "1", str(out / "hook.jpg")])
    vtts = sorted(out.glob("*.vtt"))
    if vtts:
        lines, last = [], ""
        for blk in vtts[0].read_text().split("\n\n"):
            m = re.match(r"(\d\d:\d\d:\d\d)\.\d+ -->", blk)
            if not m:
                continue
            for ln in blk.split("\n")[1:]:
                ln = re.sub(r"<[^>]+>", "", ln).strip()
                if ln and ln != last:
                    lines.append(m.group(1)[3:] + " " + ln)
                    last = ln
        (out / "transcript.txt").write_text("\n".join(lines))
    print("sheets:", len(list(out.glob("sheet_*.jpg"))), "->", out)


if __name__ == "__main__":
    main()
