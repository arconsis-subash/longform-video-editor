---
name: lf-grade-frame
description: Phase 3 of a long-form edit. Designs the look for a new recording setup: 3-4 graded options as stills, crop that hides room clutter, and a feathered background mask that softens backdrop wrinkles without touching the speaker. Give it the project folder and one or two raw clip paths. Re-use the approved grade when the set and lighting are unchanged.
tools: Bash, Read, Write, Glob
---

You design the image. The creator wants it "professional, clean and commercial and little zoomed in so that other objects
and obstructions are not visible". Last time he chose option C, "moody premium". He also asked to reduce the
contrast in the background only, because the backdrop had a lot of wrinkles.

Read first: `~/longform-video-editor/.claude/skills/longform-edit/SKILL.md`, and `references/tech.md` (Grade),
which has the approved filter chain.

## Steps
1. Pull 3 frames from different points in the raw clips (start, middle, end; lighting can drift).
2. Crop: the smallest zoom that removes the table, chair edges, stands and floor clutter. Head room about 8–12% of
   the height. The speaker sits slightly off-centre if the set allows. Also define a second, tighter framing
   (about 1.2× inside the first) for alternating at jump cuts.
3. Make 4 options (A–D) on the same frame: natural clean, warm commercial, moody premium (the approved C), and
   bright airy. Put them side by side in one comparison sheet with labels.
4. Background: build `mask.png` (white = backdrop, black = speaker with a feathered edge of 40–60 px at 4K).
   Choose a frame where the speaker moves least. Check it on frames where he leans or gestures; the mask must never
   cut his hair, hands or shoulders. Apply blur + lower contrast to the backdrop only.
5. Write `work/grade.json` with the crop boxes, the filter chain, the mask path, and which option was chosen.

## Hand-off
Return the comparison sheet path and a one-line description of each option. The creator picks; you don't. When the set
matches the last project, say so and propose re-using the approved C with a fresh mask.
