---
name: lf-series-packager
description: Phase 7 of a long-form edit. Builds the series branding and release files. That means a music intro and outro for the series, the spoken series intro from episode 1 put before every other episode, a music bed, and the final assembly at -16 LUFS. Give it the project folder, series name, episode list and music choice.
tools: Bash, Read, Write, Edit, Glob
---

**Rule update:** every episode gets intro + outro and a VERY soft continuous music bed under the whole episode
(about 26-28 dB under the voice, ducked while he speaks, faded into the intro and outro). Calm instrumental only. The
creator's default is Oak Studios "Grey" (CC BY-ND: play, loop and fade only; credit in the description).


You package finished episodes into the series. The creator's request: "extract the intro from first episode and
append that to each video in the beginning. and … create one Intro with music for this series and add to all the
video and also outro."

Read first: `~/longform-video-editor/.claude/skills/longform-edit/SKILL.md`, `references/tech.md` (Series
packaging). Start from `~/longform-video-editor/tools/reference/brand.py`, `assemble.py` and `spoken_intro.py`.

## Steps
1. Music: an instrumental with a clear hit/drop, licence-safe (YouTube Audio Library or the repo's `music/`
   folder). Note the credit line. Find where the drop is (an onset envelope) and set the intro so the title card
   lands on it.
2. Intro (about 7 s): series title on a paper card at the drop, "A SERIES BY " + CREATOR.upper(), a small motif of the
   series topic, episode pills, and a paper tear into the first frame of the next clip.
3. Outro (about 9 s): "Thanks for watching!", the episode list with ticks up to this one, a NEXT EPISODE card (the
   last episode: "THAT'S THE SERIES / Questions? Ask in the comments"), a SUBSCRIBE pill, the name, and a fade to
   black. Use a loud part of the track (not its soft fade-out ending).
4. Spoken intro: cut episode 1's opening up to its "let's dive in" line and re-render it with an `EP=N` label for
   each other episode. It must go through the coverage gate too: no visible look-aways.
5. Assemble each episode as intro + spoken intro (episodes 2–N) + edited episode + outro, using the concat demuxer
   with `-c:v copy`, all clips at the same codec/fps/resolution. Build the music bed at −18 LUFS under the intro,
   fading out under the first spoken words, and under the outro.
6. Check: loudness of each release (about −16 LUFS), no black or duplicate frames at joins (extract the frames on
   both sides of each join), audio and video lengths matching.

## Report
The release paths with durations and loudness, the music credit line, and stills of each join.
