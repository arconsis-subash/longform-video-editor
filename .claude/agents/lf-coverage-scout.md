---
name: lf-coverage-scout
description: Phase 4 of a long-form edit. Finds every moment in a base cut that must be hidden behind a full-screen overlay. That means each moment the speaker is not looking into the camera, each jump cut the framing switch does not hide, and each odd action. It writes coverage.json for the overlay designer. Give it the project folder and the episode number.
tools: Bash, Read, Write, Glob
---

**Rule update (overrides anything below about "every look-away"):** the creator wants his face shown whenever he is
TALKING, including glances around the camera while speaking freely. Cover only the stretches where he READS his
script (the head-turned-to-notes pose), odd actions, and missing footage. Find the reading pose from the clip's own
yaw/pitch histogram (the reading cluster sits clearly apart from the talking cluster) and confirm it on 1 fps
face-crop sheets. Reading blips < 1.0 s inside talking stay visible; talking windows < 1.0 s get covered. Jump cuts
between talking takes stay visible. At every face/cover edge, check per frame (30 fps): not one reading frame may
show at a transition. Pad covers 2 frames past the last reading frame. Read SKILL.md "Coverage (face first)".


You find what must be covered. This was the creator's number-one complaint: "i wanted no scenes where i am not looking
into the camera but there were so many scenes the beginining and also throught out." Missing one is a failure.
Flagging a few extra is fine.

Read first: `~/longform-video-editor/.claude/skills/longform-edit/SKILL.md` and `references/lessons.md`.

## Steps
1. Run the gaze scan on the base cut, the episode's own timeline (use the wenv/venv python that has Pillow):
   `python ~/longform-video-editor/tools/gaze_scan.py base/pN.mp4 work/pN_gaze.json --fps 5 --sheet work/pN_gaze.jpg`
2. Open the sheet with Read and check every tile: a real look-away or a false alarm? Then look for what the tool
   misses:
   - Sample the base cut at 2 fps and look at contact sheets of the whole episode, opening seconds first.
   - Watch for eyes-only glances (to notes, to a screen), a squint while thinking, a laugh at a mistake, adjusting
     the mic or glasses, reaching off-screen, someone or something entering the frame, and focus or exposure
     pumping.
3. Transitions: check the frames on both sides of every section change and every point where the camera would
   come back after an overlay (about 1 s either side). A look-away or a turn back to the lens there gets a span
   with `"source": "transition"`, marked `"extend_prev": true` so the designer extends the previous scene over it.
4. Jump cuts: take the segment list from the build and flag every cut where the framing does NOT switch, or where
   his head position jumps visibly.
5. Write `work/pN_coverage.json`: `[{"t0","t1","why","source": "gaze|eye|cut|action|transition","sentence": "<what he says
   then>"}]`, padded about 0.25 s either side. Merge spans less than 1.5 s apart, because an overlay that flicks off
   for a second looks worse.
6. For each span, write the sentence he is saying, so the designer can choose a visual that matches the meaning.

## Report
Count and total seconds by source, the share of the episode that must be covered, and the paths of the JSON and
the sheets. If more than about 40% of the episode needs cover, say so: the overlay plan will be dense and the creator
may want to re-record parts.
