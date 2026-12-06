# Lessons (add to this after every piece of feedback, newest at the top)



## 2026-12-04: rec-0412 (Second Brain + vLLM bonus)
- Framing/grade he finally approved (12-05): the "C Moody premium" contact-sheet still at the 1.7x crop (just enough to
  hide window, stands, lamp, chair arms), vignette on that frame. He rejected the tighter 2.04x crop after seeing it
  rendered. His "too zoomed out" comment most likely meant an uncropped render with room objects in it. Show the exact
  approved still's framing in the render; when framing feedback is unclear, show stills of 2 framings before rendering.
- He read off-screen for ~91% of Second Brain ep 1. Offered: interview framing, voice-over style, or re-record. He chose
  **voice-over style**: full-screen visuals carry the episode; his face appears only on clean on-lens windows >= 2.5 s.
  Run the coverage scan before promising a talking-head edit, and ask this question early when coverage > 40%.
- Pilot feedback (12-05) on the voice-over Second Brain ep 1: "use the portions that i am looking into the screen as it
  is. U are also cutting it." Voice-over style still means: show EVERY on-lens moment uncovered (even short ones);
  overlays go only on look-aways. Don't hide on-lens windows just to avoid short face flashes.
- "Only me and the background should be visible, not other objects": curtain seams/folds/bands count as objects.
  Aim for a clean, seamless backdrop (person matte + clean plate) when cropping can't remove them.
- "Use the moody premium as u shown": the render must match the approved still. Apply the vignette AFTER the final
  crop, or a tight crop throws the mood away. Compare a rendered frame with the approved still before rendering it all.
- "Some repeated lines are still there": after cutting, re-transcribe the finished cut and fuzzy-match every sentence
  against all others; whisper's full pass hides near-identical retakes.
- gaze_scan's head-pose test passes "reading" frames where the head faces the lens but the EYES are down or to the
  side (11 of 19 face windows on SB ep 1). Before showing any face window, check it by eye crops at 0.2 s steps.
- build.py cache bug: segment cache key ignored which grade was used, so a re-grade reused old segments. Key the cache
  by a hash of the filter chain. Run project scripts with ~/longform-video-editor/.venv/bin/python (system python3 has no numpy).

## 2026-11-30 to 12-01: Model Deployment thumbnails
- He wanted the conference-talk look (presenter cut-out over a slide, big 2-line headline), not bold/minimal.
- "so many stuff in the screen": the name, tech cards and a sharp slide were too much. Keep: series box, him,
  headline, topic pill. Blur and dim the slide.
- "color correction... doesnt match the mood": grade the photo warm and moody like the episodes.
- "no mention of topic": always add the episode topic under the headline.
- He swapped the flex pose (ep 5) for a smiling open-hands one: avoid gimmicky poses.

## 2026-11-24 shorts, 4th round (Ep2 reel) — "make it like a story, answer first as the hook"
- v3 (one continuous passage per short) was still disliked. What he asked for instead: pick the BEST sentences of one
  episode and put them in story order, answer/highlight first as the hook, no unnecessary pauses, no abrupt cuts.
- Build: whole sentences only, each from its clean take (check every piece with a fresh windowed whisper pass).
  Start = 0.12 s of mic quiet before the first word + 0.04 s; end = voice fully decayed + 0.12 s; if the next word
  follows within the tail, cut at the quietest 5 ms before it. Result: 0.27-0.38 s between sentences, both sides of
  every join at the same room-tone level. Low "Grey" bed (−24 dB, −6 more under speech) glues the joins.
- Story order that worked: hook answer ("loading the weights was only the first test…") → how it works (one token at
  a time → recompute waste → KV cache stores/reuses) → the cost (grows, 1000+1000=2000) → callback line that answers
  the hook ("this explains why a model can start fine and still hit OOM later").
- Follow-up feedback: "hard to understand at the beginning what we are talking about; hook must be really strong".
  Fix: open on a spoken QUESTION that names the problem (his outro line "even though your model fits in the GPU, why
  do you still get out of memory?"), big outlined question title held for the whole line, a visual that shows it
  (model fits ✓ → cache floods → OUT OF MEMORY stamp), then the answer; pin a small topic label on top after the hook.
  A hook line can start inside a stop closure ("an[d] | even") when there is no silence: whisper the cut to confirm.
- Approved ("yes, redo others") -> all 5 episodes done the same way. Tools: projects/md-shorts/work/reel_cut.py
  (REELS[n]: pieces by word index, start_at / end_at read off the mic, drops for hidden retakes) and
  reel_common.py + reelN.py (scenes timed with at(ws, word); hook title held over the spoken hook; topic label pinned).
- Whisper word times drift by up to ~1 s in long passes and hide retakes in stretched words: read every loud edge off the
  mic level, and take caption words from the FINISHED cut, one whisper pass per piece. Re-transcribing the output is
  also how the last hidden retake ("then drafting resumes" twice, Ep5) was found.
- Keep reels ~45-60 s: drop a whole sentence rather than trimming inside one; when a sentence runs into the next with no
  pause ("another copy of model with its…"), end on the previous sentence instead.

## 2026-11-22: shorts/reels cut from the finished episodes
- First try: a 9:16 crop and zoom of the landscape cut, with the landscape overlays shrunk onto a blurred background.
  He rejected it: "simply zoomed the original video", not clean.
- What he wants: show him only where he talks confidently into the camera, as his FULL uncropped frame on a clean
  card. Everything else is a full-screen animation drawn natively for 9:16 (never a cropped landscape overlay).
- Tooling: `projects/md-shorts/work/vshorts.py`.
  - On-camera spans come from gaze_scan.
  - Audio comes from the clean mic track, aligned per piece (`align.py`; his DaVinci cuts hide joins inside
    pieces, so align with sliding windows). His finals carry the old overlay SFX.
  - Lock every piece to an exact frame count: his 24 fps exports drift against 30 fps output otherwise.
    `synccheck2.py` must report 0 ms.
- Second round: "so many abrupt voice cuts after the sentences". I had cut every pause longer than 0.28 s and ended
  each piece 0.13 s after whisper's word end (whisper ends words early), which clipped the voice's natural fade.
  Fix (shorts.py `pieces`):
  - split only at pauses longer than 0.6 s
  - end each piece where the voice has really faded (below −48 dB for 0.12 s)
  - start 0.15 s before the onset
  - where a dropped word runs straight into a kept one, cut in the real silence (below −50 dB), not at whisper's time
  - fades of 25 ms in and 35 ms out
  - `joincheck.py` reports the level at every join.
  Fast pacing for him means no dead air, not chopped sentence endings.
- Third round (still "cuts are so abrupt … shorts should make sense, don't jump from one to another"): stitching
  sentences from different places of a finished cut will always feel chopped.
  Final approach (`raw_passages.py` + `v3.py`):
  - ONE continuous passage per short, cut from the RAW camera files + mic, with the approved grade.
  - The only edits: pauses longer than 0.9 s shrink to a 0.5 s breath (cut in mic silence), plus hidden retakes.
  - Hidden retakes: re-transcribe each passage in 5 s windows with `condition_on_previous_text=False`. A full-pass
    transcript folds repeats into one stretched word (passage 4 hid 3 retakes this way).
  - Choose passages from the long edit's contiguous keep runs (adjacent keep spans = no retake in between).

## 2026-11-21: final review of the Model Deployment series (he re-cut all 5 episodes himself)
- **Look-aways left uncovered**, at the beginning and throughout. Cause: coverage was planned by reading the
  transcript and skimming contact sheets. Glances and head turns between cuts were missed.
  Fix: `tools/gaze_scan.py` on every base cut, and the overlay plan must bring UNCOVERED to 0. The opening
  seconds (the spoken intro) count too.
- **Meaningful portions were cut.** Cause: retake detection on whisper words. When a stretch held one retake plus a
  new sentence, the whole stretch was dropped. Example from episode 2: "Supporting a longer context doesn't mean that
  every time we can serve the same context length" was dropped and never said again.
  Fix: `tools/cut_audit.py` judges every dropped sentence on its own. CONTENT? lines are kept by default.
- **Abrupt sentences.** Cause: span edges were set on word indices whose ends fall mid-sentence (whisper had no
  punctuation there), and energy snapping trimmed soft endings.
  Fix: the EDGE checks in cut_audit, and a listen to every joint where a sentence ends.

## 2026-11-21: his re-cut of episode 1 (Final Episode 1.mov)
- Sentence gaps: his median was 0.26 s, ours 0.6–0.9 s. 28 gaps removed, 15 s in total. Some joins back-to-back.
- He removed a redundant wrap-up line right before "That's all for this video".
- He kept unchanged: every overlay, the intro/outro, the music, the grade and the loudness (all approved).

## 2026-11-20: first episodes
- "there is some unnatural gaps and silences": silences left inside kept spans. `shrink_pauses` now splits every
  quiet run longer than 0.6 s.
- Caption panels at 70% let the shirt print show through. Use about 90%.
- Whisper stretches a word over a hidden retake. Re-transcribe any word longer than 0.8 s.

## Animation reviews (stills before render caught these)
- Titles overflowing their tiles; labels touching numbers; two headings crossfading into each other; ✗/✓ drawn
  on top of each other; moving dots crossing labels; a magnifier out of sync with the highlighted card.
- Percentages on gauges that measure latency or queues mean nothing. Use low/high.
- A fact with conflicting sources (the API version of LLMInferenceService) stays off the screen.

### 2026-12-05: rec-0412 pilot v2 rejected: "too much overlay"
- v2 showed his face for 22 s out of 103 s of on-lens time that was IN the cut. Strict head-pose and eye gates plus
  "cover every jump cut" hid most of it. He said: keep the portions where I look into the screen as they are, and
  overlay ONLY where I don't.
- Default from now on: FACE FIRST. The rule is READING vs TALKING, not strict eye contact. His words: "if I am
  reading the script then they need overlay; if I am not reading and looking around the camera while saying it,
  it's fine." His reading pose is the head turned to the script (yaw 24-40 deg; talking is -16..8 deg, and the
  clip-wide yaw histogram is clearly bimodal). Covers = frames with yaw >= 18 or no face. Reading blips < 1.0 s
  inside talking stay visible; talking windows < 1.0 s get covered. Jump cuts between talking takes stay visible
  (no zoom, no cover). Check a 1 s face sheet of every shown window: no frame may be in the reading pose.
- When choosing between takes of the same line, prefer the complete on-lens take over a reading take.
- His recording script (CAMERA / VOICEOVER / VISUAL labels) tells which lines were meant for the lens. Ask for it,
  or look in ~/Downloads, before cutting. Second Brain: ~/Downloads/Second_Brain_Video_Scripts.docx (copy in
  projects/rec-0412/work/).

### 2026-12-05: one reading frame flashing at hand-overs
- The cause: cover edges were rounded to 3 decimals (53.067 > frame 1592 = 53.0667 s). So the first frame of
  every cover, which was the first reading frame after a cut, played uncovered. Covers must be built in FRAME
  indices and converted with a margin (start = a/30 - 0.001). Then pad 2 frames.
- 5 fps pose sampling misses 1-3 frame turns to the script. Run the pose helper at 30 fps on the cut you overlay,
  grow each cover back to the last run of 6 calm talking frames (yaw below the half-turn level, e.g. 15 deg), because
  the half-turn frames on the way to the script read as reading too, and fold reading glances within 1.5 s of an edge into the
  cover. Verify with a script that lists every shown frame next to a cover edge whose yaw is in the reading range;
  it must print nothing.

### 2026-12-05: spoken intro clipped mid-word
- I trimmed the spoken intro at whisper's word end. Whisper ends words early, so "video" was cut off and the creator
  saw a jump cut mid-sentence. Always find a clip's end from the MIC LEVEL: speech end is where the level stays below
  the voice threshold. Then check the release's audio at the join, where the speech must decay before the cut.

### 2026-12-05: approved, "perfect": keep this recipe
- Second Brain ep 1-2 and the vLLM flags bonus were approved as the model for future videos. The recipe is now at the
  top of SKILL.md ("Approved recipe").
- Thumbnails: he wanted "a little clickbaity and unusual but keeps professionalism". The same conference-talk template
  plus a hook layer (tension/result headline, one red/orange word, expressive pose, one tilted prop) was approved.
- He asked for an "18 → 1800 tok/s" claim the video didn't support. I refused to invent it and asked; he then gave his
  real measured 15 → 160 tok/s, which went on the thumbnail and into the description's first line. Ask for the real
  number, never make one up.
- First speed version used a pose with eyes closed. He caught it. Zoom on the eyes of every photo before using it.
