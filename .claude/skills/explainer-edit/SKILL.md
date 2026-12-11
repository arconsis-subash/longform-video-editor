---
name: explainer-edit
description: Edit a talking-head recording into a dense, data-driven explainer in the style of @paul_korte's explainer videos ("Bachelor, Master, Arbeitslos", "Warum die Unternehmensberatung dem Ende nah ist"). That means a cold-open hook, title card, chapter cards, a new visual every 2-4 s, keyword pops on the spoken word, charts that build, highlighted article screenshots, phone-clip montages, opinion tags and speaker blur behind cards. Use when the creator asks for "Paul Korte style", an "explainer video edit", "edit like an explainer / documentary YouTuber", or wants a long video denser and more visual than the calm longform-edit default. Also use to study another reference channel's editing style.
---

# Explainer edit (dense data-explainer style)

Read `references/style.md` first: it has the measured reference (pacing, structure, every beat type, motion, sound).
This skill **reuses the `longform-edit` pipeline** for everything except the overlay pass:

| Phase | Same as longform-edit? |
|-------|------------------------|
| 1 ingest/sync · 2 cut · 3 grade · 4 coverage scan | yes, run the `lf-*` agents as usual |
| **5 overlays** | **replaced by the beat pass below** (dense, word-synced, this style's vocabulary) |
| 6 review · 7 packaging · 8 YouTube package | yes; tell the reviewer the edit follows the explainer-edit pacing, not the 15-20 s restraint rule |

The cut (phase 2) stays as in longform-edit: complete sentences, gaps 0.2-0.4 s. For this style lean to the tight
end (0.2 s), and cut asides that don't carry a fact, an image or a joke.

## Where it fits (check before starting)
- Good for the creator's own talking-head long videos (tech talks, Germany-channel explainers he records himself).
- **Not** for HungryMind: its animated shorts have no footage of anyone, and his Nepali talking-head
  documentaries there use the `cinedoc-edit` skill (different look, he cuts them himself).
- Ask once which theme (dark/orange or light/blue) if the recording doesn't make it obvious: dark for a moody
  low-key set, light for a bright set or a "clean keynote" topic.

## Script / structure check (before editing)
The style only works if the talk has the skeleton. If the recording lacks a part, say so and suggest a pick-up line
rather than faking it with graphics:
1. Cold open (≤ 50 s): second-person pain or one true scene with place + year, ending on a shocking fact, then
   2-3 framing questions.
2. Title card, then 3-4 chapters (situation in data → causes → counter-argument → what to do).
3. Opinion stretches said as opinion (they get the "Meinung"/"Opinion" tag).
4. Short personal outro.

## The beat pass (phase 5 replacement)
Building blocks: `scripts/beats.py` (on top of `~/longform-video-editor/tools/reference/explainer.py`).
Plan: copy `scripts/plan_template.py` to `<project>/pN/plan.py`. Python: `~/longform-video-editor/.venv/bin/python`.

1. **Beat sheet first.** Go through the base-cut transcript (`work/pN_base_words.json`) sentence by sentence and
   pick ONE beat per sentence from the table in style.md (keyword, chart, article, card, tiles, b-roll…), or
   "camera" when his face carries it (jokes, opinion, emotional lines). Write it as comments in plan.py before code.
   Aim: speaker on camera ≈ 40-50 % of the runtime.
2. **Every coverage span from phase 4 gets a full beat** (look-aways must still be hidden: same gate as longform-edit).
3. **Gather real material**, store it in `pN/assets/` with a `credits.txt`: article/headline/docs screenshots (fresh
   captures with Playwright from `~/hungrymind-shorts/.venv-tts`: headless Chrome ignores #anchors and JS docs
   render blank; hide sticky headers with `add_style_tag`, clip to the section, device_scale_factor 2;
   no cookie banners or personal data), official statistics for charts, news clips, social clips,
   Wikimedia/stock photos, white line icons (PNG with alpha) for `icon_tiles`.
4. **Write the beats** in timeline order. `at("we")` matches any word starting with "we" (also "we're",
   "well") and the first match wins: always pass `after=` near the spoken time and check `plan.py list` for beats
   that start before the previous one ends. Each beat starts on its word (`at("word")`) and elements inside a beat
   build on their own words (`at("Master") - t`). Full beats use hard cuts (tin=tout=0), overlays pop in 0.15-0.2 s.
5. **Checks, all must pass before rendering:**
   - `plan.py pacing`: no gap > 3 s without a new visual in the hook (first ~50 s), none > 6 s in the body except
     deliberate camera moments (jokes, opinion) — list those as intentional. Give every beat `marks=[…]` (the
     absolute times its tiles, bars, lines or highlights build) or the check only sees beat starts and ends.
   - `plan.py sheet` and `plan.py still t…`: open them; nothing overlaps the face, nothing runs off the edge, text
     readable on a phone (≥ 22 design px on cards), one theme throughout.
   - `plan.py list --json` then the gaze gate from longform-edit (`gaze_scan.py … --covered`) exits 0.
   - Every on-screen number traced to its source; every borrowed visual has `credit=` text.
   - Camera windows: `frame_hold(t0, t1)` on each (tight crop), and every full beat touches the next (`close_gaps`).
6. Render a 30-60 s preview of the hook first (`plan.py render 0 60 --preview`), send it to the creator, and only
   then render the whole video. Hand the result to `lf-edit-reviewer`.

### Beat → function (all in `beats.py`)
| Beat | Function | kind |
|------|----------|------|
| Keyword pop over speaker | `keyword("Job Apokalypse", accent=1)` | overlay |
| Opinion tag held for a stretch | `tag("Meinung")` | overlay |
| Row of question marks | `question_fill()` | overlay |
| Chapter card | `chapter(2, "Die Ursachen", label="Kapitel")`; numbered items: `chapter(1, "--enforce-eager", label="Flag", numeral="arabic")` | full |
| Title card | `title_card(title, subtitle, image)` | full |
| Glitch word + photo collage | `glitch("SCHLAFLOSE\nNÄCHTE", collage=[…])` | full |
| Icon tiles on their words | `icon_tiles([(label, icon, t), …])` | full |
| Phone clip + karaoke words | `phone_clip(clip_frames(path), words=[(t, "word", accent)])` | full |
| Floating card (screenshot / clip / photo) | `float_card(src, tilt=-2, credit=…)` | full |
| Article with highlighter | `article(png, marks=[(x0,y0,x1,y1,t)])` | full |
| Big number count-up | `big_number("$4.000.000", "95 Folien · $42.105 pro Folie")` | full |
| Bar chart + red delta | `bar_chart(labels, values, highlight=i, delta="+29%")` | full |
| Ranked horizontal bars | `hbars(labels, values, highlight=(i,))` | full |
| Line chart + marked point | `line_chart(xs, series, mark=(s, i, "2,9 %", t))` | full |
| Pictogram people | `people(5, 1, "Arbeitslos")` | full |
| Definition card | `definition(term, body)` | overlay, `blur=14` |
| Compare split | `compare(left, right, t_right, people=False)` (people icons only for human roles) | full |
| Terminal typing a command | `terminal([("$ vllm serve <model>", t, None), ("    --flag \\", t2, accent)])` | full |
| Big statement lines on their words | `statement([("Set the length you need,", t1), ([("not what you ",W),("can",accent)], t2)])` | full |
| Stacked bar (memory, budget) | `stack_bar([(label, fraction, colour, t), …], title="GPU memory")` | full |
| Logo wall behind speaker | `logo_wall([png, …])` | overlay, `blur=10` |
| Paper stack + stamp | `stamp_stack(word="ABSAGE")` | overlay, `blur=14` |
| Full-frame B-roll | `broll(src, credit=…)` | full |

`src` can be an image path, a folder from `clip_frames(video)` (plays the clip), or a PIL image.
`add(..., blur=px)` blurs the speaker behind an overlay (engine support added in explainer.py `run()`).
Final audio: a −1.8 dB limiter (`alimiter=limit=0.79`, video copied) so true peak stays ≤ −1.5 dBTP.
SFX come from `B.SFX_FOR` automatically; keep the default −17 dB mix. Music: Oak Studios "Grey" bed as on all
channels, swelling under the title and chapter cards.

## Look-aways decide the camera share
A recording where he often looks at notes leaves little clean camera time: the gaze gate wins over the 40-50 %
camera target. Put the camera moments where he is on the lens (check face crops, not just the gaze report), give
them keyword pops, and cover the rest with full beats. Tell the creator the camera share in the hand-off.

## Rules
- **Visual = sentence.** Each beat shows what that sentence says, at the moment it's said. No generic filler.
- **One theme, one accent colour** for the whole video; red only for "bad" values.
- **Facts:** every chart from a named official source (Destatis, Bundesagentur für Arbeit, OECD, company filings);
  the source line is on screen. Conflicting sources → leave it off.
- **Copyright:** the reference uses film clips (Wolf of Wall Street, The Office) and others' TikToks as punchlines.
  Don't copy that: film clips get Content ID claims and block monetisation. Use social/news clips only briefly,
  credited, while commenting on them; otherwise screenshot + quote. Prefer own footage, stock, Wikimedia, generated
  illustrations for humour beats.
- Keep longform-edit's hard gates (look-aways hidden, no lost content, no abrupt sentences, −16 LUFS).
- Read `references/lessons.md` before every edit. Feedback on any explainer edit goes into it and applies to every
  later one.

## Studying another reference channel
`~/longform-video-editor/.venv/bin/python scripts/style_probe.py <url> <scratch_dir>` downloads at 720p with
auto-subs and writes cut stats, contact sheets, a hook sheet and a transcript. Look at the sheets, list the beat
types, and add any new ones to style.md (and to beats.py if they recur).
