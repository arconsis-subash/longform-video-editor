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
1. **Reading left visible, or talking hidden.** Cover exactly the moments he READS his script (head turned to the
   notes, eyes on the page) and odd actions. While he is TALKING (to the lens, or glancing around near it while he
   speaks freely) his footage plays as it is: no overlay, no zoom. Too much overlay was rejected as firmly as
   visible reading. Measure it per frame (see Coverage); don't judge it by eye alone.
2. **Parts that made sense were cut.** A dropped stretch is fine only if it is a retake, filler, or a truly
   redundant recap. `tools/cut_audit.py` flags every dropped sentence the kept text never says. Each one is kept,
   or dropped only after a listen proves it is redundant.
3. **Abrupt sentences.** Every kept span starts at the beginning of a sentence and ends at its end. No half
   sentences, no clipped first or last words, no "…and" endings.
4. **Reading frames at transitions.** At every hand-over between his face and an overlay, in both directions, not
   one frame of him in the reading pose may show. Head pose sampled at 5 fps misses the 1-3 frames where he turns
   to or from the script, so check the edges with per-frame (30 fps) pose and pad each cover 2 frames past the last
   reading frame. Hide those frames by extending the overlay that is already on screen (hold or continue its
   scene). Never flash a new unrelated visual, and never let a reading frame flash between two overlays.
5. **Sections not marked.** When the recording follows a script with sections (or the talk has clear parts), each
   section after the opening hook starts with a short chapter card, inserted at the cut where the section's first
   sentence begins (see Structure).

## Approved recipe (the creator: "perfect", 2026-12-05; Second Brain ep 1-2, vLLM flags bonus)
Follow this by default for every talking-head episode. Details are in the rules below and in `references/lessons.md`.
1. **Cut:** best complete take per line, preferring a take to the lens over a read take; tight natural gaps; clip
   ends from the mic level.
2. **Face first:** his face shows whenever he talks to the lens or looks around it. Full-screen visuals cover only
   reading (head turned to the script, found by a 30 fps head-pose scan and the yaw clusters), odd actions and
   missing footage. Covers are frame-exact, grown back to calm frames, 2-frame pad: not one reading frame at any edge.
3. **Visuals that say the sentence:** real screenshots, real-data animations, credited photos; calm paper style.
4. **Sections:** a "PART N" chapter card (about 2.4 s, paper tear, soft paper sound) BETWEEN script sections. Overlays
   are split at breaks, and no visual crosses a card.
5. **Release:** music intro, then the spoken series intro (whole sentence), then the episode with cards, then the outro.
   A very soft music bed (about 27 dB under the voice) runs throughout. Mastered to −16 LUFS.
6. **YouTube package:** title + 2 alternatives, chapters timed on the final, wording that matches what he actually
   says, tags under 500 characters, and a hook thumbnail (step 6 in lf-youtube-packager: same template, expressive
   pose, one red/orange key word, one tilted prop, only true claims; a real measured result beats a vague promise).
Skip none of it: a pilot gets the whole recipe, and so do the later episodes.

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
- **Coverage (face first):** his footage is the default; full-screen visuals go only on reading stretches, odd
  actions (adjusting the mic, reaching off-screen, laughing at a mistake) and missing footage.
  - Telling reading from talking: run the face-pose helper over the whole raw clip and look at the yaw/pitch
    histogram. The reading pose (head turned to the notes) forms its own cluster, clearly apart from the talking
    cluster. Threshold between the two clusters. Confirm with 1 fps face-crop contact sheets of the raw clip.
  - If his script marks lines as CAMERA (to the lens) vs VOICEOVER (read), expect CAMERA lines on face and
    VOICEOVER lines under visuals. Ask for the script (or look in Downloads/Desktop) before cutting.
  - Smoothing: reading blips < 1.0 s inside talking stay on face; talking windows < 1.0 s are covered (no flicker).
    Jump cuts between two talking takes stay visible.
  - Choosing takes: when a line has a complete talking take and a reading take, keep the talking take.
  - Edges: per-frame pose at each face/overlay edge (rule 4), then a sheet of every shown face window at 1 s steps:
    no frame in the reading pose.
  - Visuals: a real-data animation, a real screenshot of the site, docs or repo, a real photo (Wikimedia, credited),
    or a generated image when nothing real exists.
- **Structure:** each script section (after the hook) opens with a chapter card of about 2-2.5 s inserted at the
  join where the section starts. It goes BETWEEN takes, never over speech. Use one consistent design: "PART N" plus
  a short title, paper tear in over the last frame and tear away to the next, a soft paper sound, and the music bed
  under it. Don't also put chapter cards inside overlays (no double numbering). Titles follow the script's
  section names, shortened. Split every overlay span at a section break. The visual before the card belongs to
  the old section, and after it only the new section's scenes show; a scene held over from the previous section
  must not reappear after the card. Check frames on both sides of every card. Reference:
  tools/reference/chapters_example.py.
- **Music and branding:** every episode gets the series intro and outro and a VERY soft, non-distracting music
  bed under the whole episode: about 26-28 dB under the voice, ducked a little more while he speaks, faded into
  the intro and outro. Calm instrumental (the creator's default is Oak Studios "Grey"; credit in the description).
  If he recorded a separate spoken series intro ("Welcome to the new series…"), it goes after the music intro of
  EVERY episode, ep 1 included. Trim it to end right after its last word, before he turns back to the script.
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

For the creator's Nepali documentary videos (HungryMind) use the `cinedoc-edit` skill
(`.claude/skills/cinedoc-edit/SKILL.md`) instead of the phases above: he cuts those himself, and the look, sound
and publishing rules differ. Its lessons are in the repo root: `references/lessons.md` and
`references/style_cinematic_documentary.md` (kit `tools/reference/cinedoc.py`, example
`tools/reference/cinedoc_example/`).
