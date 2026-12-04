# Technical reference (what worked on the Model Deployment series)

The reference scripts in `tools/reference/` are the real code from that series. Their paths and episode names are
hard-coded; copy them into the new project's work folder and change the constants at the top.

## Formats
- Source: iPhone 4K HEVC .MOV, 30 fps, plus a separate lav mic track (.m4a).
- Every render: 3840×2160, 30 fps, `hevc_videotoolbox -b:v 20M–24M -tag:v hvc1 -pix_fmt yuv420p`, AAC 256k,
  `-movflags +faststart`.
- The creator's own DaVinci exports come back at 24 fps h264 .mov. Take chapter times and comparisons from those, not
  from our files.
- Voice loudness: `highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11`. Check every output with
  `ffmpeg -i f -af ebur128 -f null -` (target about −16 LUFS).
- Python: PIL + numpy + scipy + mlx-whisper (word timestamps). The system python3 has no numpy; use a venv.

## Sync (camera ↔ mic)
- Downmix both to mono at 8 kHz and cross-correlate (scipy.signal.correlate) a 60 s window. The offset becomes
  `video_t = mic_t + off` per camera clip.
- Several clips: work out each clip's offset on its own. Clip 2 of the series started at mic 1239.297 s.
- Check after cutting: `reference/check.py N` cross-correlates every rendered segment against the camera audio. The
  median should be about 0 ms, and the worst segment should stay within ±1 frame.

## Transcribe
- `mlx_whisper` large-v3-turbo with `word_timestamps=True` on the mic track gives `[{"w","s","e"}]` in mic seconds.
- Whisper hides retakes inside one stretched word (an "and" that lasts 3 s). Any word longer than 0.8 s is
  suspect: re-transcribe that window, or look at the mic energy.
- Split into episodes at topic changes in the transcript ("so in this video…", "that's all for this video").

## Cut list (`build.py`)
- `pN_keep.json`: `{"keep": [[i0, i1], ...]}` inclusive word-index spans. Optional extras:
  - `force_times` (mic-second spans to add)
  - `drop_times` (mic-second spans to remove)
  - `tighten` (bool)
  - `energy_edges` (bool)
- Cut points snap to the quietest 10 ms frame (mic RMS < 40 dB). They never reach into a neighbouring dropped take.
- Every joint gets a 15 ms audio fade. Video snaps to whole frames.
- **Pacing (his target):** gaps between sentences about 0.2–0.4 s, some joins back-to-back, never a clipped word.
  The old defaults (`PAUSE_KEEP 0.45`, edge caps 0.16/0.29) were too loose. Use about 0.25 s total.
- Framing alternates between WIDE (1.4×) and TIGHT (1.68×) at cuts, after at least 3 s on one framing. This hides
  jump cuts that overlays don't cover.

## Grade (option "C, moody premium", approved)
```
crop=2742:1542:564:270 (1.4x, hides table/chair), split →
 background: scale=686:386,gblur=sigma=6,scale back,curves=master='0/0.04 0.5/0.47 1/0.88',hue=s=0.85
 maskedmerge with a feathered static mask (mask.png: white = background)  → wrinkles softened, face untouched
 curves=master='0/0 0.3/0.22 0.7/0.72 1/0.95',colorchannelmixer=rr=1.02:bb=0.97,hue=s=0.85,
 colorbalance=rs=-0.04:bs=0.04:rm=0.04,vignette=PI/3.5, scale=3840:2160:flags=lanczos,unsharp=5:5:0.7
```
For a new set or lighting, make 3–4 graded stills (A–D), let him choose, then build the mask from a frame with him
in the chair.

## Overlay engine (`reference/explainer.py`)
- `Scene(t0, t1, draw_fn, kind="full"|"corner"|…, name, tin, tout)`. `draw_fn(img, lt, dur)` draws on a 4K RGBA
  canvas, in logical 1920-wide coordinates scaled by `s()`.
- Helpers: `Draw` (alpha wrapper; for arcs use `d.d.arc`), `rrect`, `pill`, `paper_card`, `tape`, `tear_mask`
  (paper wipe), `heading`, `full_bg` (dark grid), `check_mark`, `stamp`, `highlight_box`, `ken_burns`, `credit`,
  `prog`/`ease_out`/`ease_back`/`ease_in_out`.
- `run(src, out, scenes, zooms, events, start, end, preview_scale, remap)` composites over the graded base cut and
  mixes the voice with SFX.
- SFX: `sfx(kind)` generates whoosh, pop, paper, tick, stamp, rise and similar sounds. `mix_sfx(events, total,
  gain_db=-17)` keeps them subtle.
- Zooms: `[(t0, t1, z)]`, a slow push-in to z (1.04–1.08) and back out.
- Plans (`reference/plan_example.py`): `at("word", after=t)` finds word times. `@add(t0, t1)` registers a scene.
  `chain()` hands one full scene to the next with a single paper wipe. Modes: `still t…`, `list`,
  `render [start end]`.
- If the base cut changes after a plan exists, save `segs_old.json`/`segs_new.json` and render with
  `remap=load_remap(folder)`. The plan keeps its timeline.
- Caption panels behind text: about 90% opacity, or the shirt print shows through.

## Standalone animations (`reference/animation_example.py`)
- One file per line: `frame(t)` (pure function of time), `EVENTS` for SFX, modes `still t…` and `render`.
- t=0 is the first spoken word. Take each element's time from whisper word times of HIS final cut, so every
  element lands on the word that names it.
- Lengths in the series ran 8.6–18.6 s. Output: `~/Desktop/<series> final/animations/<name>.mp4`.

## Series packaging (`reference/brand.py`, `assemble.py`, `spoken_intro.py`)
- Intro, 7 s: grid background, "A SERIES BY …", a short pipeline motif, a paper title card at the music drop
  (4.0 s), episode pills, then a paper tear into the first frame of the next clip.
- Outro, 9 s: "Thanks for watching!", the episode list with ticks, a NEXT EPISODE card (the last episode says
  "THAT'S THE SERIES"), a SUBSCRIBE pill, the name, then fade to black.
- Spoken intro: episode 1's opening (up to "So let's dive into the video.") is re-rendered with an `EP=N` label
  and put before episodes 2–N.
- Assembly: concat demuxer with `-c:v copy`. The music bed is normalised to −18 LUFS: intro from 7.4 s into the
  track, fading out under the voice at 7.0–8.2 s; outro from 40 s into the track (the track's own ending was a soft
  fade at −29.5 LUFS, too quiet).
- Music that worked: "Intergalactic" by Alex Jones & Xander Jones (YouTube Audio Library). Credit it in the
  description.

## YouTube package
- Title ≤ 100 characters: question or benefit first, then `| <Series> Ep N`. Give two shorter alternatives.
- Description:
  - a hook question
  - two lines on what the episode covers
  - "In this episode:" bullets
  - chapters (start 0:00, at least 3, each at least 10 s long, timed on HIS export)
  - the next episode
  - the series list
  - a one-line bio and a comment question
  - credits (music)
  - three hashtags
- Tags: comma-separated, under 500 characters (about 380 is good).
- Spell names right where auto-captions mishear them ("arconsis" became ArcGIS; "KV cache" became KivyCast).
- Thumbnails at 1280×720, two concepts:
  - **Bold:** small kicker, a huge outlined caps line, the key word on a yellow block, one concrete visual of the
    episode's idea.
  - **Minimal:** dark flat panel, 2–3 short words in white with one in orange, a thin line, one small subtitle.
- In both, his face sits in the right third and no text touches it. Choose the frame by looking at 10–20 candidates:
  smiling, eyes into the lens, not mid-word, not blinking.
