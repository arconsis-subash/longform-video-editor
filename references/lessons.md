# Lessons learned

Add to this file after every piece of feedback.

## Style preferences (from land-price-nepal project brief)
- **Hybrid documentary:** cinematic cold open (30-60s), then normal talking-to-camera + overlays
- **Copyright-safe visuals:** old newspaper headlines (Kantipur, Kathmandu Post) as screenshots, free drone/street B-roll from stock sites. No TV news clips or other YouTubers' content.
- **Varied rhythm:** fast in hook, slower in explanations, silence/pause before key numbers or claims
- **Fewer SFX:** only on moments that matter. Music drops out before big reveals.
- **Keep human bits:** reaction shots, laughs, hand gestures stay
- **Not too clean:** add human mess and reactions
- **Silence matters:** drop music right before a key number or claim
- **No zoom/crop:** keep the original full-frame framing. The creator does not want any cropping or zoom — not even a subtle push-in for emphasis. Use the frame as shot.
- **Mask compositing order:** FFmpeg maskedmerge takes [base][overlay][mask]. With white=backdrop mask, the order must be [sharp_speaker][blurred_backdrop][mask] — NOT reversed. Double-check this on every build script.
- **Pacing — not too abrupt:** don't cut so tight that it feels rushed. Keep natural pauses between sentences. TAIL >= 0.5s, PAUSE_KEEP >= 1.0s. The video should breathe, especially for a documentary style.
- **Off-script speech is NOT filler.** The creator says things that aren't in the script — personal remarks, asides, greetings, commentary. These are intentional and must be kept. Only cut actual retakes (same sentence restarted), stumbles mid-word, and genuine dead silence/hallucination zones. If in doubt, keep it. The script is a guide, not a checklist — anything the creator says on camera is content.
- **No backdrop blur.** Don't soften/blur the background at all. Grade C color treatment only, applied to the full raw frame. No mask compositing.
- **Overlays ONLY on script-reading moments.** Full-screen overlays go only where the creator is actually reading the script (eyes down on the screen), never where he talks to the camera. Elsewhere small elements are optional, not required. The overlay must show what he is saying at that moment.
- **This creator reads with a STILL head; he moves when he talks to camera.** `gaze_scan.py` treats his reading pose as the baseline and flags his camera-talk head turns as "away", so its spans are inverted for him. Do not place overlays from its `away` spans. Find reading from head motion instead (std of yaw+pitch over about 3 s from the gaze CSV: low = reading), then confirm with face crops just before, inside and just after every cover.
- **Time every overlay element from a word-level transcript of the cut itself.** Transcribe the final cut (mlx-whisper large-v3, `language="ne"`, word timestamps, windows of 15 s or less so segments do not collapse). The text is rough but numbers and English loanwords are reliable anchors. Each number, label and list item appears on the word that names it. Script `[CAMERA]`/`[OVERLAY]` markers do not say where he reads: he reads camera lines too and ad-libs.
- **Review before showing.** Render a still at the end of every beat and check layout, Devanagari glyphs (Inter has none: use the Nepali font for any text with Devanagari) and that headline clippings are not cropped mid-word, before the full render.
- **A cover must hide the reading face completely, to the frame.** The creator saw his reading face for 1–2 frames before and after most covers. Time cover edges from the eyes, not from the words: the tear-in (0.25 s) must be finished about 0.2 s before the eyes drop, and the tear-out starts only once the eyes are steadily back on the camera. After a reading run he often glances down again or keeps his eyes lowered for 0.5–1.5 s while turning back, so check face crops for 2–3 s past every end, frame by frame, in the finished file. The Vision `eye_open` value alone is not enough: a frown while talking to camera also reads low, so the crops decide.
- **Join covers instead of flashing the face.** If the face would show for under about 3 s between two covers, or the gap holds another glance at the script, make it one cover and add a beat for what he says in between. Every stretch a cover is extended over needs content for the words spoken there (no leftover slide, no empty screen for more than about a second).
- **Intro and outro cards.** After the cold open, when he says "आउनुस्, आजको video सुरु गरौं", insert a short title card (about 4.5 s, channel name + video title, music arrival lands on the title). End with an outro card (thanks, a comment question, subscribe, sources, music credit).
- **Music for this documentary:** one calm bed (Oak Studios "Grey", CC BY-ND: credit in the description), about 21 dB under the voice in pauses and ducked further under speech, a little louder in the cold open, full level on the intro and outro cards. Take the bed fully out about 0.7 s before each key number or claim and bring it back over 1.5 s after it.
- **The clean dark text-slide look reads as generic and AI-made (creator, 2026-12-10, after the land-price video).** He wants modern techniques, "not overdoing but at least should look nice", and named Dhruv Rathee's documentary editing as the model. For the next video follow `references/style_cinematic_documentary.md`: images with labels instead of sentences on black, real material (newspapers on a desk, film-frame photos, maps, ring and dot charts), depth and texture, hard cuts with a few special transitions, constant slow motion, a recurring tag/ruler system, and a score with several cues. That file also lists which older rules here it conflicts with (no zoom, no blur, fewer SFX): ask him before relaxing any of them.
- **Cinematic look approved, without the music (creator, 2026-12-10).** After watching the 47 s demo (`p1/demo_cinedoc.py`, kit `tools/reference/cinedoc.py`) he said "background score is misplaced, remove that, and its perfect". So the picture side is the approved direction: tags, map with pins and whip pans, tile grid, clipping on a desk with highlighter, ruler, bar card, glow keyword, light-leak at the section change, grain, and the soft SFX on each element (about 30 in 47 s, set relative to the voice). The demo's music (a library track picked by measurement, 16 dB under the voice, with drop-outs) was removed. My reading: do not add a music bed on my own in this style; if he wants music, let him pick the track and say where it sits. He did not say whether it was the track, the level or the timing that was wrong.
- **This is now the default edit style (creator, 2026-12-10, on the no-music demo): "perfect, thats how i want the video to be edited."** Start every new video of his from `references/style_cinematic_documentary.md` and `tools/reference/cinedoc.py`, with no music bed, instead of the old dark text-slide overlays.
- **Thumbnails:** he approved the two-face layout with a bold Devanagari question on a red slab and his own green-screen photo "a little close up"; he rejected solo text-and-stat variants and did not want extra variants.
- **Abrupt cuts:** the build script's shrink_pauses can create too many sub-segment splits. If the pacing feels choppy, disable tighten or increase PAUSE_MAX. Audio fades at segment joins need to be long enough (>=80ms) to avoid clicks. Use video fade in/out (~100ms) at every segment boundary to create soft dip transitions instead of hard jump cuts.
- **Nepali retake detection:** Whisper's Nepali transcription is garbled — text comparison fails. Never merge gaps between keep spans without verifying they aren't retakes. Check: (1) do the gap words repeat text from just before the gap, (2) does the content after the gap repeat the gap content (creator restarted). When in doubt, keep the gap dropped — a dip-to-black at the cut is better than audible repeated content.

## Reels from a long video (2026-12-10, land-price video)
- The vertical pilot (`p1/reel_37years.py`: on-camera hook with the number on screen from frame 1 -> light-leak ->
  data stretch as full-frame cinedoc graphics -> end card pointing to the full video, no music) got "perfekt" and
  was published as he asked. The 9:16 crop of his camera shot is accepted for reels.
- Where it goes: asked "upload as a reel in hungrymind and make it live", then chose **YouTube only** (public Short
  on HungryMind) when offered YouTube / Instagram / both. Nepal topics stay off Instagram @hun.grymind, as his
  pipeline already does. He also said "may be facebook page also": there is no Facebook sign-in on this machine,
  so that needs him (or his browser session).
- "Make it live" was an explicit instruction for that one reel. Later reels still get shown to him first.
- Short uploader: `projects/land-price-nepal/youtube/shorts/upload_short.py <key>` (title in English + #shorts,
  Nepali/English description, link to the full video, channel footer).

## Rework requests use HIS final export as the cut (2026-12-10)
- "can u also rework on the whole video on the final version i made": he cuts further after delivery (here ten
  cuts, 34 s, incl. an 18 s stretch and two half-sentences in the opening). Never rebuild from the old base cut
  alone: align his export against the delivered file (audio cross-correlation, offsets are whole frames), turn the
  removed spans into a keep-list of base frames, and render from the clean base with that list
  (`p1/cine/common.py` KEEP / REMOVED, engine `p1/cine_full.py`).
- His cuts can remove words an overlay was built on (the "फेरि बढ्दै" segment of the opening chart; the first two
  steps of the loop diagram). Re-check every overlay against the removed spans.

## Reels: thumbnails and scheduling; replacing a video; captions (2026-12-10)
- After seeing the tax and rent reels: "reels are really intresting, u can upload them with custom thumbnail.
  schedule them for tomorrow and after that day". So further reels of an approved batch go up one per day, each with
  a designed vertical thumbnail (`youtube/shorts/thumb_short.py`: his green-screen cut-out, yellow key phrase, red
  slab, text inside the centre 4:5), private + `publishAt` (19:00 Nepal time, a peak hour from his channel config).
- The full cinedoc rework got "that video looks really nice. can u replace the current video with this video? in
  youtube". YouTube cannot swap a video's file: "replace" = upload the new version with the old one's title, tags,
  thumbnail and description (chapters re-timed on the new file, music credit dropped when there is no music), keep
  the old one private rather than deleting it, and point the Shorts' "full video" links at the new id. Tell him the
  link changes. Uploader: `youtube/upload_cinedoc.py`.
- Captions: he asked "can u also upload the CC", then "CC can be in english". Write English captions by hand from the
  script plus the transcript (Whisper's Nepali text is too garbled to publish and its 30 s segments lose timing:
  re-transcribe unclear stretches in windows under 28 s for word times). `youtube/captions_en.py` -> `.srt`,
  uploaded with `captions().insert` (same sign-in).

## After the full cinedoc video: fewer SFX, more real footage (2026-12-10)
His words on the finished 12-minute rework ("perfekt. Thats a great work. just simple hints", for future videos):
- **"dont overuse SFX. its disturbing at some point."** That video had 429 sounds in 734 s, one every 1.7 s: a sound
  on every element that entered. The 47 s demo sounded fine to him; over 12 minutes the same density tires. From now
  on: sound only on section changes, the key number or headline of a beat, and clippings; small builds (tiles, bars
  filling, list items, tags) stay silent. Aim for well under half that density and never a run of sounds closer than
  ~2 s apart. This brings back the older "fewer SFX, only on moments that matter" rule.
- **"use more visuals/footages from google too, if it makes sense."** Mix real photos and footage of the thing being
  talked about (places, buildings, news pictures, archive images) into the covers, not only generated charts, maps
  and cards. Only where the picture shows what the sentence says; credit the source on screen and prefer
  free-to-use material (Wikimedia, official sites, press photos used briefly with credit). Downloading still needs
  his OK per batch.

## Facebook page (2026-12-10)
- He asked to put the full video on Facebook too and agreed to do it through his Chrome. His Chrome is signed in and
  can manage the Hungry Mind page (facebook.com/hungreeMind, "Switch Now" to act as the page). There is no Facebook
  API sign-in on this machine, and the built-in browser cannot attach files at all.
- The Chrome extension's file attach is limited to 10 MB per call, so a long video cannot be attached by me: he has
  to drop the file in himself. Have the 1080p H.264 copy and the post text ready
  (`~/Desktop/<Series> final/…-1080p.mp4`, `youtube/facebook/post_full_video.txt`). Reels fit only if re-encoded
  under 10 MB. Check this limit before offering to upload through Chrome.

## Knowledge lives in skill and agent files, not in chats (2026-12-11)
- He asked: "do u have skill file for video editing or the agents for this? because soon we need to move the
  account and all teh chats will be gone so it makes sense to have th skills for agents we created".
- What was missing that day: the whole Nepali documentary, reel and upload workflow existed only in a chat and in
  `projects/` (not in git); `explainer-edit` lived only in `~/.claude/skills`; the `~/.claude` links to this repo
  were broken after the repo moved to `~/Documents/Personal/`.
- Now: skill `cinedoc-edit`, agents `lf-cinedoc-designer`, `lf-reel-maker`, `lf-publisher`, the working code in
  `tools/reference/cinedoc_example/`, `explainer-edit` inside this repo, and `~/longform-video-editor` is a link to
  the repo so the old paths work.
- From now on: when a session builds or learns something a later one needs, write it into the skill, the agent or
  this file in the same turn, and copy reusable scripts out of `projects/`. Do not leave it for the end.
