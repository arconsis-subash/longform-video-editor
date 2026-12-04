---
name: longform-edit
description: Edit the creator's long-form talking-head recordings (tech talks, series episodes) into finished YouTube videos. Covers ingest + mic sync, retake/silence cutting, color grade, covering every look-away with overlays, animations, SFX, series intro/outro, and the YouTube package (title, description, chapters, tags, thumbnails). Use when he hands over raw camera clips and/or a mic track, asks to cut, grade, add overlays or animations to a recording, asks for an animation for a spoken line, or asks for title/description/thumbnail of a long video.
---

# Long-form video editing

The creator records himself on an iPhone (4K, 30 fps) with a separate lav mic. He wants **professional, clean,
commercial explainer videos**. He finishes the final cut himself in DaVinci, so every hand-off must be easy to
re-cut. His exact prompts are in `references/prompts.md`, and the technical recipes are in `references/tech.md`.
Read both before starting a project.

## Common mistakes (check for these on every video)
1. **Look-aways left visible.** Any moment where he isn't looking into the camera must be hidden by a full-screen
   overlay: the opening, the whole body, and the **transitions** too (see rule 4). Measure it with
   `tools/gaze_scan.py`; don't judge it by eye.
2. **Parts that made sense were cut.** A dropped stretch is fine only if it is a retake, filler, or a truly
   redundant recap. `tools/cut_audit.py` flags every dropped sentence the kept text never says. Each one is kept,
   or dropped only after a listen proves it is redundant.
3. **Abrupt sentences.** Every kept span starts at the beginning of a sentence and ends at its end. No half
   sentences, no clipped first or last words, no "…and" endings.
4. **Look-aways inside transitions.** When one section or overlay hands over to the next (a paper wipe, an overlay
   fading out, a section change, a cut back to camera), his face must not show while he is still looking away or
   only turning back to the lens. Hide those frames by extending the **previous section's animation**: hold or
   continue its last scene until he is back on the lens, or chain it straight into the next scene. Never fill the
   gap with a new unrelated visual, and never let a few frames of him looking away flash between two overlays.

## Phases and who does them
Each phase has a specialised agent in `.claude/agents/`. Run them in order. Hand-offs are files in the project's
work folder, never memory.

| # | Phase | Agent | Output | Gate before the next phase |
|---|-------|-------|--------|-------------------------|
| 1 | Ingest, sync, transcribe, split into episodes | `lf-ingest-sync` | offsets.json, words.json, episodes.json | sync check ≤ 1 frame; episode boundaries at topic changes |
| 2 | Cut retakes, silence, pacing | `lf-cut-editor` | pN_keep.json, base cut pN.mp4 | `cut_audit.py` clean or every flag answered; gaps 0.2–0.4 s |
| 3 | Grade and framing | `lf-grade-frame` | grade options → chosen filter + mask | The creator picks an option (show stills first) |
| 4 | Coverage scan | `lf-coverage-scout` | coverage.json (look-aways, jump cuts, odd actions) | list is complete; opening seconds and transitions included |
| 5 | Overlays, animations, SFX, zooms | `lf-overlay-designer` | pN/plan.py, edited/pN.mp4 | `gaze_scan --covered` reports 0 uncovered, transitions included |
| 6 | Independent review | `lf-edit-reviewer` | PASS / fix list | PASS before anything goes to the creator |
| 7 | Series intro/outro, spoken intro, music | `lf-series-packager` | release/*.mp4 | loudness about −16 LUFS, no black frames at joins |
| 8 | YouTube package | `lf-youtube-packager` | title/description/tags .txt, thumbnail (conference-talk style) | chapters timed on HIS final export |
| — | Animation for one spoken line (any time) | `lf-animation-maker` | animations/<name>.mp4 | facts checked; elements land on their words |

**Pilot first:** for any new project, series or recording setup, run phases 2–6 on one episode first (normally
the first one he recorded), send it, wait for approval, then do the rest. Feedback on any episode or video applies
to every later one, in this project and in future projects, without being asked again. A one-off video with no
episodes is its own pilot.

## Rules from his prompts
- **Audio:** always the mic track, never the camera audio. About −16 LUFS, TP −1.5.
- **Retakes:** keep the best *complete* take, where he finishes the sentence without stumbling. If the best take of
  a sentence is weaker but is the only complete one, keep it. Completeness beats polish.
- **Pacing:** tight but natural. Sentence gaps about 0.2–0.4 s, some joins back-to-back. Never cut a word or a
  breath in half. No unnatural gaps.
- **Recaps:** drop a spoken recap only when it repeats the point made just before it (for example a "the main
  idea is simple…" summary right before the outro that restates the last section). A summary that adds structure
  stays.
- **Grade:** professional, clean, commercial. Crop in until the room clutter disappears. Soften and reduce contrast
  in the backdrop only.
- **Coverage:** every look-away, every jump cut that the framing switch doesn't hide, and every odd action (adjusting
  the mic, reaching off-screen, laughing at a mistake) gets a full-screen visual.
  - Visuals: a real-data animation, a real screenshot of the site, docs or repo, a real photo (Wikimedia, credited),
    or a generated image when nothing real exists.
  - It covers the whole look-away plus about 0.25 s either side.
  - Transitions count: scan the frames around every overlay start/end, wipe and section change. If he is still
    looking away when the camera would come back, extend the previous section's animation over those frames
    (hold its last scene or let it run longer) rather than showing him.
- **Enhancements:** overlay text, paper cards and wipes, gentle push-in zooms, subtle SFX. "Dont overdo it but
  try to maintain the meaning and coolness." Every visual must say what the sentence says.
- **Facts:** every number, API name and claim on screen is checked against official docs. When sources conflict,
  leave it off the screen. No meaningless numbers (e.g. percentages on a gauge that measures latency).
- **Layout:** nothing overlaps or runs off the edge. Swaps happen one after another, not as crossfades of two
  headings. Moving parts run under labels. Check stills of every scene before rendering.
- **His own cut:** when he sends back his DaVinci version, compare it with ours. Compute word-gap statistics with
  whisper on both, and list the lines he removed or added. Write the lesson into `references/lessons.md` and
  apply it by default from the next project on.

## Hard gates (run them; don't assume)
```bash
python3 tools/cut_audit.py work/pN_words.json work/pN_keep.json        # phase 2, before rendering the base cut
python tools/gaze_scan.py base/pN.mp4 work/pN_gaze.json --sheet work/pN_gaze.jpg            # phase 4
python tools/gaze_scan.py base/pN.mp4 work/pN_gaze.json --covered work/pN_covered.json      # phase 5, must exit 0
python tools/gaze_scan.py edited/pN.mp4 work/pN_edited_gaze.json --sheet work/pN_edited_gaze.jpg  # phase 6, on the edited file
```
(`N` is the episode number.) `pN_covered.json` holds the `[t0, t1]` spans of every full-screen scene in the plan. Give every plan a
`list --json` mode that writes it. `gaze_scan.py` builds the Swift face-pose helper (Apple Vision) on first use.
Open the gaze sheet and look at it: the detector can miss a glance with the eyes only, or flag a deliberate head
tilt. Add or remove spans by hand in `coverage.json`, with a note.

## Project layout
```
<project>/
  raw/          camera clips + mic track (or symlinks)
  work/         offsets.json, words.json, episodes.json, pN_keep.json, coverage.json, gaze reports
  base/         graded, cut episodes (no overlays)
  pN/           plan.py, stills/, assets/ (screenshots, photos + credits)
  edited/       episodes with overlays
  release/      intro + spoken intro + episode + outro
  youtube/      title/description/tags .txt, thumbnails
  animations/   standalone line animations
```
Final files for the creator go to `~/Desktop/<Series> final/` in the same sub-folders.

## Lessons
Read `references/lessons.md` before every project and add to it after every piece of feedback.
