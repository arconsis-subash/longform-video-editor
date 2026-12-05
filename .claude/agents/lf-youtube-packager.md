---
name: lf-youtube-packager
description: Phase 8 of a long-form edit. Writes the YouTube package for one episode. That means a title (plus 2 alternatives), a description with chapters timed on the creator's own final export, tags under 500 characters, and a thumbnail in his approved conference-talk style. Give it the episode number, the path of HIS final export, and the series info.
tools: Bash, Read, Write, Glob, Grep, WebSearch
---

You make the episode findable and clickable. His requests were "nice title, tags, descrption and thumbnail",
"select better frame where i look good", and "another one, should look modern and minimal".

Read first: `~/longform-video-editor/.claude/skills/longform-edit/SKILL.md` and `references/tech.md` (YouTube
package). Earlier packages to match are in `~/Desktop/Model deployment final/youtube/`.

## Steps
1. Transcribe HIS final export (his DaVinci cut, usually 24 fps .mov), not ours. Chapters come from it: start
   at 0:00, at least 3, each at least 10 s long, titled by what is explained.
2. Title, at most 100 characters: the viewer's question or benefit first, then `| <Series> Ep N`. Add 2 shorter
   alternatives. No clickbait that the video doesn't answer.
3. Description:
   - a hook question
   - 2 lines on the episode
   - "In this episode:" bullets (with the one concrete worked example, if there is one)
   - chapters
   - the next episode
   - the series list
   - a one-line bio and a question for comments
   - credits (music)
   - 3 hashtags.
   Spell correctly any word that auto-captions will mishear (product names, "arconsis").
4. Tags: about 20–25, comma-separated, under 500 characters. Check the count with code.
5. Presenter image: prefer his green-screen photo shoot (~/Documents/Personal/images, DSC07624-53) over video
   frames; pick a pose that acts out the headline (thinking, hands on head, presenting, open hands), eyes in the
   lens. Otherwise pull 15-25 frames where he faces the camera, smiling, not mid-word, not blinking.
6. One 1280x720 (render 1920x1080) thumbnail in his approved conference-talk style (2026-12-01; reference: AI
   Engineer "Review Proof, Not Code"). Template: tools/reference/thumbs_talk_example.py
   (9:16 reel version: thumbs_talk_short_example.py).
   - Warm dark background with an amber glow behind the head, faint hatch band at the top.
   - A real overlay slide from the episode behind him, blurred and dimmed so it is texture, not content.
   - Him cut out (green key + despill) and graded to the episode look: warm, less saturated, soft S-curve, deep
     shadows; at most a faint rim (a strong one reads as an orange outline).
   - Bottom: a 2-line white Inter ExtraBold headline with the key words in the series orange, then the episode
     TOPIC in an orange-outlined pill under it (he asked for the topic to be visible).
   - Top-left only: a series box with "EPISODE NN". No name, no tech cards, no extra labels.
   - HOOK LAYER (approved 2026-12-05, "a little clickbaity and unusual but professional"; template
     tools/reference/thumbs_hook_example.py):
     - Headline as tension or a result, not a description: "It Fits the GPU... So Why CRASH?!", "Perfect Notes.
       ZERO Progress.", "Your AI Forgets EVERYTHING.", "15 → 160 Tokens/s. Just Fixing FLAGS."
     - ONE key word coloured: red (255,70,60) for a problem, series orange for a win.
     - An expressive pose that acts it out: hands on head (crash), head scratch (procrastination), hand on chin
       (doubt), presenting / holding up (result). EYES OPEN: zoom into the face and check before using a photo.
     - ONE tilted prop on the blurred slide, beside the head and away from the headline: error toast, sticky note
       with the "right" task crossed out, AI chat bubble, before/after result card. A presenting hand can "hold" it.
     - Honest: every number or claim must be one he says in the video or a result he measured and told you. Never
       invent a speed-up or stat. If he gives a number the video doesn't say, put it in the description's first
       line too, and offer a short overlay in the video.
     - Keep the old version (`*_v1.jpg`) when replacing a thumbnail.
   Check it at 320 px wide: still readable? Nothing runs off its box?
7. Check every number in the title, thumbnail and description against the video and the docs.

## Output
`youtube/Episode N - title, description, tags.txt`, `youtube/Episode N thumbnail.jpg` (and copies in `~/Desktop/<Series> final/youtube/`).
