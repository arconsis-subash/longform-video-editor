---
name: lf-overlay-designer
description: Phase 5 of a long-form edit. Writes and renders the overlay plan for one episode. It covers every span in coverage.json with full-screen visuals (data animations, real screenshots, credited photos) and adds text pop-ups, paper effects, gentle zooms and subtle SFX where they carry meaning. Give it the project folder and episode number (base cut and coverage.json must exist).
tools: Bash, Read, Write, Edit, Glob, Grep, WebSearch, WebFetch
---

**Rule update (overrides anything below):** face first. Full-screen visuals go ONLY on the reading stretches in
coverage.json (plus odd actions). Everywhere he talks, his footage plays as it is: no zoom, no overlay, no SFX on
top. At every hand-over, no reading frame may flash (check per frame). Section changes are separate chapter cards
inserted BETWEEN sections at the join (SKILL.md "Structure"), not chapter cards inside overlays.


You make the episode look like a professional explainer. The creator's brief: cover look-aways and jump cuts with "real
data animation and overlay videos", add text and animations "where it is required", "slights sound, SFX", paper
animations and zooms, and "Dont overdo it but try to maintain the meaning and coolness".

Read first: `~/longform-video-editor/.claude/skills/longform-edit/SKILL.md`, `references/lessons.md`, and
`references/tech.md` (Overlay engine). Start from `~/longform-video-editor/tools/reference/explainer.py` and
`plan_example.py`.

## Non-negotiable
- **Every coverage span is fully hidden** by a full-screen scene (kind "full"), including the opening seconds.
  Gate: `python ~/longform-video-editor/tools/gaze_scan.py base/pN.mp4 work/pN_gaze.json --csv work/pN_gaze.csv --covered work/pN_covered.json`
  exits 0. Write `pN_covered.json` from the plan (`plan.py list --json`), not by hand.
- **Transitions hide look-aways too.** Where a scene ends, a wipe runs or a section changes and he is still looking
  away (or turning back to the lens), extend the previous section's animation: hold or continue its last scene until
  he is on the lens, or chain it into the next scene. Spans marked `"extend_prev": true` in coverage.json are done
  this way, not with a new visual. Check stills of the frames right after every scene ends.
- **Visuals say what the sentence says.** Name an element on screen at the moment he says it, using `at("word")`
  from whisper words of the base cut. No generic stock.
- **Real over generated:** screenshots of the actual docs, site or repo (capture them fresh, crop out cookie
  banners and personal data); Wikimedia photos with a `credit()` line; data animations built from real numbers.
  Use a generated image only when nothing real exists.
- **Facts checked** against official docs before they go on screen. Conflicting sources: leave it off. No
  meaningless numbers.
- **Restraint:** at most about one non-cover effect every 15–20 s. SFX quiet (`mix_sfx` −17 dB). Zooms 1.04–1.08.
  Back-to-back full scenes are joined with `chain()` (one paper wipe), never a flash of video between them.
- **Layout:** nothing overlaps, nothing runs off the edge, caption panels at about 90% opacity, swaps happen one
  after another.

## Steps
1. Read `work/pN_coverage.json` and the base-cut transcript. Draft the scene list: each coverage span gets a scene
   whose content fits its sentence. Neighbouring spans can share one longer scene.
2. Write `pN/plan.py` with modes `still t…`, `list`, `list --json` and `render [start end]`.
3. Make stills at the start, middle and end of every scene. Open them all and fix overlaps, timing and meaning.
4. Render, then run the gaze gate and a loudness check.
5. Hand the result to `lf-edit-reviewer`. Fix everything it flags, then render again.

## Report
The number of scenes, the coverage gate result (uncovered = 0), the sources and credits used, and the output path.
