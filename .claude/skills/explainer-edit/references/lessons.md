# Lessons (apply to every explainer edit)

## 2026-12-04: first full edit, rec-0412 ep 1 "vLLM serve flags" (4:04)
- **Flash frames between beats.** Ending a full beat at `at(next) - 0.05` leaves 1-3 frames of raw camera between
  two graphics, usually with him looking away. `close_gaps()` (plan template) now makes every full beat touch the
  next one; it runs before every mode, so `list --json` and the gaze gate see the real spans. Never end a full beat
  just before the next with a hand-picked offset.
- **Camera windows need a face check, not just the gaze report.** The reviewer found six windows where he still
  looked away at the edges (0.1-1.1 s). Start a full beat a little before the word when the scan shows a glance,
  and hold the previous graphic through a short look-away instead of cutting to camera.
- **Tight framing on camera moments by default** (`frame_hold(t0, t1)`: 2.0x, centre 0.48, cuts in, 3 % drift).
  He found the wide set "too much zoomed out" (longform lessons, same day).
- **Keyword pops on camera:** long phrases sit centred low (y = 960, size 70), never beside him: his position in the
  frame changes between takes and a left-side phrase ran over his arm.
- **No blank openings.** A full beat must show its first element within ~0.15 s; a tile that waits for its word
  leaves an empty grid on screen for a second. Put the first element at the start and let the rest build on words.
- **Docs screenshots:** crop on line boundaries (no half lines at the card edges), highlight exactly the phrase he
  says (check stills: bands drift by half a word easily), quote docs verbatim (keep words like "can").
- **Counts on screen must match what is shown.** He said "five flags" (grouped), the terminal listed seven: write
  "these flags" on screen.
- **Check the reviewer too.** It claimed he never says "1 request" (he does, at 131.4 s) and that 0.9 is the
  default (the docs say 1.0 or 0.92). Verify each finding against the words file and the docs before changing.
- **Brand casing:** `icon_tiles(..., upper=False)` when a label is a product name (vLLM).
- **True peak:** the engine mix lands near -1.4 dBTP; run a -1.8 dB limiter on the final audio (video copied).
- Look-away heavy recording: on-camera share ended at ~8 % of the runtime. The gaze gate wins over the 40-50 % target;
  say so in the hand-off.
