# Cinematic documentary style (target for the next HungryMind long video)

Why this exists: after the land-price video (Dec 2026) the creator said our overlays look "generic and AI-ish" (clean
dark slides with text) and that he wants modern techniques, "not overdoing but at least should look nice". His
reference is Dhruv Rathee, "How Hitler Became a DICTATOR?" (youtube HWMCbNsEhBk, 26:35, Hindi, uploaded 2026-12-09).
Studied on 2026-12-10 from a 720p copy: contact sheets at 1 frame / 4 s, dense frame runs around transitions, and
audio measurements. I cannot listen: everything about sound below is measured levels plus what the picture implies.

## Measured: reference vs our land-price video

| | Reference | Ours (creator's final export) |
|---|---|---|
| Length | 26:35 | 12:16 |
| Scene changes (ffmpeg scene > 0.3) | 836, about 31 per minute | 2 in the whole video |
| Speaker on camera | about a quarter of the hook, a third of the body | about a third |
| What covers the rest | photos, footage, maps, newspapers, charts: a new image every 2–4 s | text slides on a flat dark background, one slide held 8–50 s |
| Speech share of runtime | 92 % (continuous narration to the lens) | 78 % |
| Loudness | −16.5 LUFS, LRA 4.3 | −16.3 LUFS |
| Music level in speech gaps | about 13 dB under the voice | about 21 dB under the voice |
| Low end of the music (30–150 Hz share in gaps) | −2 dB (bass-heavy score) | −14.5 dB (thin pad) |
| Music over time | level moves by 20 dB+ between sections (cues, swells, drops) | one bed at one level, with cut-outs |

## Why ours reads as generic
1. **Text is the picture.** Our covers are sentences on a black background. In the reference, text is a label on an
   image: 1–4 words, a date, a name, a number.
2. **No material.** Flat colour, one font, centred layouts. The reference puts every graphic in a physical place:
   a newspaper on a wooden desk, a photo in a film frame, a book page with a pinned photo, a relief map.
3. **No depth.** Nothing overlaps, casts a shadow or goes out of focus. The reference layers everything: text behind
   a cut-out person, blurred backgrounds, drop shadows, vignette, grain.
4. **One transition.** We tear paper in and out of every cover. The reference hard-cuts almost everything and keeps
   three special moves for section changes.
5. **Nothing recurs.** The reference has a system that returns all video long: the date ruler at the bottom, red
   date tags, name tags, "COURTESY:" credits, the same donut and seat charts with new numbers.
6. **Static holds.** Our slides sit still between line builds. In the reference every image drifts or pushes in.
7. **One music loop.** See the table.

## The look to build

### Theme (decide once per video, before any graphic)
- Three colours only: a dark base, one accent, one highlighter. The reference: charcoal + deep red + yellow.
  Pick them from the topic (land video would have been: charcoal + brick red + marker yellow, or map green + red).
- Two type families: a heavy caps sans for labels and keywords, a serif for dates, quotes and source text.
  Devanagari needs its own heavy display face and a serif (check what is installed; Kohinoor Bold alone is the
  "generic" look).
- One texture set on everything, speaker shot included: light film grain, soft vignette, and the same slight
  desaturation, so camera and graphics feel like one film.

### Beat vocabulary (what replaces text slides)
| Beat | What it looks like in the reference | Our use |
|---|---|---|
| Date / place tag | white box, heavy caps, slides in with a red edge, next to the speaker ("JAN 1933", "1919") | every year, place or amount he says on camera |
| Running ruler | thin tick ruler at the bottom with the current date in a red box; it scrolls as the story moves | timeline videos: years; other videos: a chapter progress ruler |
| Map | textured relief map, the region filled red with a white outline, label, slow push, drifting clouds, inset photo | any place: district, city, country comparison |
| Newspaper on a desk | paper cut-out with torn edges and shadow on a wood texture, drops in, yellow highlighter sweeps the headline, the next paper slides over it | every headline we cite (we already collect real clippings) |
| Document page | book or article page filling the frame, highlighter sweeps one sentence, a pinned photo in the corner | reports, laws, research papers |
| Film-frame card | photo or footage in a soft-edged rounded frame floating on the dark base, name tag in a red box, "COURTESY: …" bottom right | every photo and clip |
| Keyword over footage | 1–3 heavy caps words in yellow with a soft glow, centred on moving footage ("STORMTROOPERS", "1,000 KILLED") | the term or number of the sentence |
| Title behind the subject | big red glowing name behind a cut-out person, crowd blurred behind | introducing a person or institution |
| Ring stat | one donut ring filling to the value, the number in a red box, small caps title above, date tag below | every percentage |
| Seat / dot chart | hemicycle or dot grid that fills, count below, one group recoloured red | shares of a whole: seats, people, loans, plots |
| Quote card | paper-white card, portrait in a red circle, heavy caps quote, name under a thin rule | quotes |
| Speaker + prop | cut-out object or portrait beside the speaker (party logo, person with a name tag) | when he introduces a thing while on camera |
| Illustration scene | sepia or black-and-white drawn scene, one element picked out with a yellow circle | moments with no photo or footage |
| Themed backdrop | the speaker is keyed onto a dim backdrop that fits the chapter | only if he records on a green screen; otherwise skip |

### Motion
- Hard cut is the default between images. No paper tear on ordinary covers.
- Three special transitions, used only at section changes: a warm light-leak flash (4–6 frames), a quick defocus
  out and in on the speaker (4–5 frames each way), and a paper drop-in for newspapers.
- Nothing is still: every image has a slow push (about 2–4 % over its life) or a sideways drift; layers move at
  different speeds.
- Labels wipe or slide in over 4–6 frames, on the word that names them (we already time on words: keep that).

### Pacing
- One image holds 2–4 s in the hook and 3–8 s in the body. A 30 s reading stretch is 5–8 different images, never
  one slide that adds lines.
- Speaker on camera about a third of the time, in runs of 5–15 s, each with at least one tag or prop.

### Text
- Labels, not sentences. If a line needs more than about four words, it belongs in his voice, not on screen.
- One number per image, big. Comparisons as two images in sequence or one chart, not a paragraph.
- Every borrowed image carries a small source credit in the same corner.

### Music
- Score, not a pad: tracks with real low end and movement, about 13–15 dB under the voice in gaps (we used 21).
- Several cues per video (tension, explanation, reveal, resolution) that change at chapter boundaries, with a swell
  into each section change and a drop to near silence before the biggest lines (keep our silence rule).
- Needs a licensed library with stems or many tracks. "Grey" alone cannot do this.

### SFX (not heard: inferred from the picture and from the genre; confirm by ear)
- **Creator's verdict after a full 12-minute video (2026-12-10): "dont overuse SFX. its disturbing at some point."**
  One sound per entering element (429 in 734 s) is too many. Sound only section changes, the key number or headline
  of a beat and clippings; small builds stay silent. He also asked for more real photos/footage from the web where
  it fits, alongside the generated graphics. See `references/lessons.md`.
- A soft sound on every transition and every element that enters (whoosh, paper, pen scratch for the highlighter,
  tick for date tags, shutter for photos, low hit on reveals, projector flicker under archive frames), mixed low so
  it is felt, not noticed.
- This replaces the old "fewer SFX" rule only if the creator agrees after hearing a demo.

## What it takes
- **Material first.** This style is 40–60 real images for a 12-minute video: headlines, photos, maps, charts from
  official data, short stock clips, a few generated illustrations. Asset gathering becomes the main job, before
  any plan is written.
- **Recording.** The reference narrates to the lens the whole time (teleprompter). If the creator reads from a
  teleprompter at the lens, overlays stop being a way to hide reading and become a choice. A green screen is only
  needed for themed backdrops.
- **Engine.** Our Python renderer can do layered scenes, textures, highlighter sweeps, maps from open map data,
  ring and dot charts, film frames, grain and push-ins. It cannot match a motion-design team's 3D camera moves or
  particle effects. Expect most of the look, not all of it.

## Rules that conflict with this style (ask before changing)
- "No zoom/crop" on the speaker: the reference pushes in and reframes. Push-ins on graphics do not touch this rule.
- "No backdrop blur": the defocus transition blurs the whole speaker shot for a few frames.
- "Fewer SFX, only on moments that matter": see SFX above.
- Copyright-safe visuals stay: the reference uses film scenes and archive footage with "courtesy" credits. We do
  not copy that. Own screenshots, Wikimedia, stock, official data and illustrations only.

## Kit and demo (built 2026-12-10)
- `tools/reference/cinedoc.py`: the building blocks for this look. Theme colours and fonts, tags that wipe in
  behind a red edge, glow keywords, tracked titles, credits, textured backgrounds (charcoal, wood desk), slow
  drift and push, film grain, light-leak flash, a relief-style map with a moving camera, country highlight and
  pins, torn-paper clippings with a highlighter sweep, bars and cards, plus soft synthesised SFX set relative to
  the voice level and a music envelope.
- `projects/land-price-nepal/p1/demo_cinedoc.py`: a 47 s demo on the land-price footage (base time 28.6–75.95),
  same cover edges as the published edit. Beats: chart prop beside the speaker, light-leak into a map, salary-year
  tile grid with the number in a red box, the Republica headline on a desk with a highlighter sweep, a ratio ruler
  whose scale pulls out to 36.6, map pins with whip pans, a price/income bar card, glow keyword. Output:
  `edited/demo_cinedoc.mp4` (1080p).
- Known gaps in the demo: no photographs (none were on the machine), the map relief is a generated texture, the
  map outline is Natural Earth (use Nepal's official outline before publishing a Nepal map), screenshots were
  captured at 800 px so the clipping is upscaled (capture at 2x next time), and the music and SFX levels were set
  by measurement, not by ear.
- Creator's verdict on the demo (2026-12-10): "background score is misplaced, remove that, and its perfect". The
  demo now has no music (`MUSIC = None`); picture and SFX are the approved look. The Music section above is what the
  reference does, not something he has approved for his videos: ask before adding a bed.

## Vertical reels in this look (pilot built 2026-12-10)
- `projects/land-price-nepal/p1/reel_37years.py`: 45 s, 1080x1920, cut from the clean base cut (not from the
  published export, which has the old overlays burned in). The kit works in portrait by setting
  `C.W, C.H = 1080, 1920` before any drawing.
- Structure: on-camera hook (the strongest spoken line, its key number on screen from frame 1) -> light-leak ->
  the data stretch as full-frame graphics -> 1.8 s end card pointing to the full video. Pieces are joined only at
  pauses; no words are trimmed inside a piece.
- Camera pieces are a 9:16 crop of the 4K frame (1216 px wide around him). This breaks the long-form "no crop"
  rule by necessity; it was shown to the creator as a pilot, not yet confirmed.
- Keep text between y 250 and 1500 (Instagram covers the top and bottom), credits at y 1552.
- Portrait layouts that differ from landscape: the ratio ruler runs vertically, bar pairs become horizontal bars
  in a card at the bottom, charts stack number-over-grid.
- Start a camera piece on open eyes (check the first frames one by one: a blink on frame 1 makes a bad cover).
