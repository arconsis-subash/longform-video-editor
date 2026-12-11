---
name: cinedoc-edit
description: Edit the creator's Nepali talking-head documentaries for the HungryMind channel in the approved cinematic documentary ("cinedoc") look, and publish them. Covers taking HIS cut as the base, hiding every script-reading stretch behind word-timed full-frame beats (maps, clippings on a desk, charts, real credited photos), tags beside him on camera, vertical reels cut from the long video, HungryMind thumbnails, YouTube upload, scheduling, English captions, replacing a video, and the Facebook page. Use when he hands over a Nepali recording or his final export, asks for the documentary look, wants reels or Shorts from a long video, wants a published video reworked, or asks to upload, schedule, caption or replace a HungryMind video.
---

# Cinedoc edit (HungryMind Nepali documentaries)

The creator records Nepali explainers for his channel HungryMind: he talks to the camera and reads parts of
his script from a screen. He approved this look on 2026-12-10 ("perfect, thats how i want the video to be edited")
and the first full video in it ("perfekt. Thats a great work"). This skill is the whole path from his cut to the
published video and its reels. It was written so that nothing depends on old chats.

Read before every project, in this order:
1. `references/lessons.md` (repo root): every piece of his feedback on these videos, with dates and his words.
2. `references/style_cinematic_documentary.md`: the look, measured against his reference, and what he approved.
3. `tools/reference/cinedoc_example/README.md`: the working code of the first video (engine, sections, reel,
   thumbnails, uploaders, captions). Copy it into the new project and change it; do not start from nothing.

All paths here are from the repo root (the folder with `CLAUDE.md`). Python: `.venv/bin/python3`.

## Who does what
- **He cuts.** Whisper's Nepali text is too garbled for retake or sentence decisions, and every automated cut
  failed. Wait for his chopped cut. Never cut, trim or reorder his speech. Anything he says off-script stays.
- **We do:** colour grade, covers over the reading stretches, tags beside him on camera, sound effects, title and
  outro cards, the YouTube package, reels, uploads and captions.
- **After delivery he cuts again.** A rework always starts from HIS final export (see Rework).

## Phases
| # | Phase | Agent | Output | Gate |
|---|-------|-------|--------|------|
| 1 | Intake: his cut, mic sync, script, transcript for timing | `lf-ingest-sync` (sync and transcript only, no cut list) | `base/p1_graded.mp4`, `work/script.txt`, word times | sync within 1 frame |
| 2 | Grade | `lf-grade-frame` | graded base cut | he picks from stills on a new set; same set = same grade |
| 3 | Reading stretches | main session | `EDGES` in `p1/cine/common.py` | face crops before, inside and after every stretch |
| 4 | Material | main session | `p1/assets/` + `credits.txt` | his OK for each batch of downloads |
| 5 | Covers, tags, SFX, cards | `lf-cinedoc-designer` | `p1/cine/secN.py`, `edited/p1_cinedoc.mp4` | `cine_full.py check` PASS, sheets looked at |
| 6 | Review | `lf-edit-reviewer` (tell it this skill's rules apply) | PASS or fix list | PASS before he sees anything |
| 7 | Package: title, description, chapters, tags, thumbnail | `lf-youtube-packager` + Thumbnails below | `youtube/package.md`, thumbnail | chapters timed on the final file |
| 8 | Reels | `lf-reel-maker` | `edited/reel_<key>.mp4` | he sees each reel before it is published |
| 9 | Publish | `lf-publisher` | upload records in `youtube/` | private first; public only on his word |

A one-off video is its own pilot: finish the first section, review it, send him a small preview, then do the rest.

## Rules for his footage
- No zoom, crop or blur on his shots in the long video. Colour grade only, on the full frame, with a light
  vignette. A crop is allowed only to remove floor or stand at the edge (about 1.1x at most).
- Keep the human bits: reactions, laughs, gestures.
- On camera, graphics sit beside him, never on him. Check where he is in each shot (in the first video the clear
  area was x > 1290 in the upper two thirds).

## Covers (the reading stretches)
- Full-frame graphics go ONLY where he reads the script. Where he talks to the camera his footage plays.
- Finding them: this creator reads with a still head and moves when he talks, so `tools/gaze_scan.py` "away" spans
  are inverted for him. Use head motion from the gaze CSV (std of yaw + pitch over about 3 s: low = reading), then
  confirm with face crops.
- Edges come from his eyes, not from the words: the cover is fully on about 0.2 s before the eyes drop and leaves
  only when the eyes are steadily back on the lens. He often glances down again for 0.5 to 1.5 s after a stretch:
  check face crops for 2 to 3 s past every end, frame by frame, in the finished file.
- If his face would show for under about 3 s between two covers, join them and add a beat for those words.
- Every second of a cover shows what he is saying at that second. No leftover slide, no empty screen over a second.

## The look (details in the style file)
- Three colours: dark base, one accent (red), one highlighter (yellow). Heavy caps and a serif; Devanagari in
  Kohinoor (Inter has no Devanagari glyphs).
- Labels, not sentences: 1 to 4 words, one big number per image. Longer lines belong in his voice.
- Real material in a physical place: clippings on a wooden desk with a highlighter sweep, photos in a frame,
  maps with a moving camera, charts on a dark blurred backdrop. Every borrowed image has a source credit.
- A new image every 3 to 8 s inside a cover (2 to 4 s in the hook). Nothing stands still: slow push or drift.
- Hard cuts between beats. The light-leak flash only where a chapter starts.
- Grain on every frame, camera shots included, so it reads as one film.
- Short title card after his "let's start the video" line; outro card at the end (thanks, a comment question,
  subscribe, sources).

## Sound
- **No music bed.** He removed it from the demo ("background score is misplaced"). Ask before adding any music.
- **Few sound effects.** His words after the full video: "dont overuse SFX. its disturbing at some point." That
  video had 429 sounds in 734 s. Sound only section changes, the key number or headline of a beat, and clippings.
  Small builds (tiles, bars, list items, tags) stay silent. Well under half that density, and no run of sounds
  closer than about 2 s apart.
- Voice is the mic track. Final mix about -16 LUFS, peaks under -1.5 dBTP (the engine does this).

## Pictures from the web
- His words: "use more visuals/footages from google too, if it makes sense." Mix real photos and footage of the
  thing he is talking about into the covers, not only generated charts and maps.
- Only where the picture shows what the sentence says. Credit on screen. Prefer free material (Wikimedia, official
  sites, own screenshots of headlines at 2x). No TV news clips, film scenes or other YouTubers' footage.
- Ask him before each batch of downloads (file names, sources, sizes).

## Facts
Every number on screen is traced to a named source and matches what he says. Where sources conflict, leave it off.
Mark simplified figures as approximate. Use Nepal's official outline for a Nepal map.

## Timing
Transcribe the cut itself with mlx-whisper (`mlx-community/whisper-large-v3-turbo`, `language="ne"`, word
timestamps) in windows of 15 s or less, so segments keep their timing. The Nepali text is rough, but numbers and
English loanwords are reliable anchors. Each number, label and list item appears on the word that names it.
Meaning comes from `work/script.txt`, not from the transcript.

## Engine (copy from `tools/reference/cinedoc_example/`)
```bash
CINE_K=1 .venv/bin/python3 projects/<name>/p1/cine_full.py check
CINE_K=1 .venv/bin/python3 projects/<name>/p1/cine_full.py sheet <name> sec2
CINE_K=1 .venv/bin/python3 projects/<name>/p1/cine_full.py still 93.7 120.5
CINE_K=1 .venv/bin/python3 projects/<name>/p1/cine_full.py render <preview.mp4> 88 240
CINE_K=2 .venv/bin/python3 projects/<name>/p1/cine_full.py render
```
- `p1/cine/common.py`: `SRC` (graded base cut), `KEEP` (base frames that stay, plus `"intro"` and `"outro"`),
  `EDGES` (reading stretches), shared helpers (map, backdrops, red number box, clippings).
- `p1/cine/secN.py`, one per script section, exports `COVERS`, `CAMS`, `SFX`, `LEAKS`, `SHEET`. All times are
  base-cut seconds. Section 1 also holds the title card, the last section the outro.
- `K=1` draws 1080p for stills and previews, `K=2` the 4K master (HEVC, about 28 Mbit/s).

## Gates before he sees anything
1. `check` prints PASS: no reading frame uncovered, no overlapping covers, every sound name known.
2. A contact sheet of every section, opened and looked at: layout, Devanagari glyphs, clippings not cut mid-word,
   nothing on his face, credits present.
3. Face crops at both edges of every cover in the rendered file.
4. Loudness and length measured on the rendered file. Count the sounds per minute.
5. Review comes back PASS.
Say plainly what was not checked. Sound effects and music cannot be heard from here: levels are measured only.

## Delivery
- Master to `~/Desktop/<Series> final/`; keep his own export untouched beside it. Add a 1080p H.264 copy (Facebook
  and quick sharing).
- Send a small preview (480p, under 30 MiB): larger files do not reach him remotely.

## Rework of a published video
He cuts further after delivery. Align his export with the delivered file (audio cross-correlation; offsets are
whole frames), turn what he removed into `KEEP` and `REMOVED`, and render from the clean base cut with that list.
Then re-check every overlay against the removed spans: his cuts can remove the word a beat was built on.

## Reels (vertical, 1080x1920)
- Cut from the clean base cut, never from an export with overlays burned in.
- Structure: on-camera hook (the strongest spoken line, its key number on screen from frame 1), light-leak, the
  data stretch as full-frame graphics, a 1.8 s end card pointing to the full video. No music.
- Pieces join only at pauses; no word is trimmed inside a piece. The 9:16 crop of his shot is accepted for reels.
- Text between y 250 and 1500, credits at y 1552. Start a camera piece on open eyes.
- Example: `tools/reference/cinedoc_example/p1/reel_tax.py`.

## Thumbnails
- Long video: two faces (a second person left, his green-screen photo right, "a little close up"), a red rising
  arrow, and a Devanagari question at the bottom with the key phrase in yellow on a red slab. He rejected solo
  text-and-stat variants. Make one, not a set, unless he asks. Example: `youtube/thumbnail.py`.
- Reels: his cut-out, a yellow key phrase, the headline on a red slab, all text inside the centre 4:5.
  Example: `youtube/shorts/thumb_short.py`.
- Ask for or reuse his green-screen photos; do not use video frames.

## Publishing
- Sign-in: the YouTube API sign-in lives in `~/hungrymind-shorts` (`google_api.py`; run the uploaders with
  `~/hungrymind-shorts/.venv-tts/bin/python`). Never print or copy anything from its `secrets/` folder.
- **Upload as private. Make public only when he says so for that video.** A "make it live" covers one item.
- Long video: title, description with chapters timed on the final file, tags under 500 characters, thumbnail,
  English captions. No music credit when there is no music.
- Captions: he asked for them in English. Write them by hand from the script and the transcript (two lines of 42
  characters at most, nothing over the title card), upload with `captions().insert`.
- Reels: YouTube Shorts on HungryMind only. Nepal topics stay off Instagram. Reels of a batch he has seen and
  liked go one per day, each with its thumbnail, private with `publishAt` (19:00 Nepal time was our choice from
  his channel config; he has not confirmed the hour).
- "Replace the video": YouTube cannot swap a file. Upload the new version with the old one's title, tags,
  thumbnail and description (chapters re-timed), leave the old one private, point the Shorts' links at the new
  id, and tell him the link changes.
- Title or thumbnail tests (Test & compare) exist only in YouTube Studio, in a signed-in browser.
- Facebook page (Hungry Mind): there is no sign-in for it here, and a browser extension can attach only 10 MB.
  Prepare the 1080p file and the post text; he drops the file in himself. Say this before offering to upload.

## Feedback
After every piece of feedback, add it to `references/lessons.md` with the date and his words, and fix this file
or the agent it concerns in the same turn. The skill and agents must always be enough to redo the work without
the chat.
