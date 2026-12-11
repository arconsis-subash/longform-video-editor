# The reference style, measured

Source: @paul_korte (German creator). Studied on 2026-12-04 from his two explainer videos, which are also his two
biggest uploads (his travel vlogs get 0.4k–3k views; these get 16k–46k):

| Video | Length | Views | Scene cuts | Median shot | Mean shot |
|-------|--------|-------|-----------|-------------|-----------|
| "Bachelor, Master, Arbeitslos – Warum Akademiker 2026 keinen Job finden" (8pTze9BiPsI) | 6:26 | 46k | 79 | 2.1 s | 4.6 s |
| "Warum die Unternehmensberatung dem Ende nah ist" (zFym9HaUX-k) | 10:34 | 16k | 135 | 3.0 s | 4.3 s |

(Cuts from `ffmpeg select='gt(scene,0.3)'`. Word-pops over the speaker don't count as cuts, so the real visual change
rate is higher: something new appears about every 2 s in the hook and every 3–4 s in the body.)

## 1. Structure (same skeleton in both)
1. **Cold open, 0:00–0:50.** No greeting. Either
   - *second-person pain* ("You studied for years, Bachelor, Master, internships, sleepless nights… and now hundreds
     of applications, rejections, silence."), or
   - *one concrete true scene with a place and year* ("New York, 2022. The city has a problem: rubbish.") that ends on
     an absurd fact (an 80-page McKinsey report whose answer is "put the rubbish in bins", $4 million = $42,000 per
     slide).
   Then 3 rapid questions that frame the video ("Are we really in a crisis? What are the causes? Don't we have a
   skills shortage?") and a montage of real voices (news interviews, TikTok clips) that prove it isn't just him.
2. **Title card** (~0:45–0:52): the video title in big metallic italic over a symbolic photo (German flag,
   Reichstag), with a one-line subtitle in serif. A music swell sits under it.
3. **Chapters** with a full-screen card each: "Kapitel I: Die Lage", "Kapitel II: Die Ursachen", "Kapitel III: Halb
   so wild?", "Kapitel IV: Keine Karriereberatung". Chapter titles are short, often a question or a twist.
   Order: the situation in data → the causes → the counter-argument ("is it really that bad?") → what to do.
4. **Opinion is labelled.** When he gives his own view, a small "Meinung" (opinion) tag sits bottom-left for the
   whole stretch. Facts and opinion are visibly separated.
5. **Outro**: a personal, slightly ironic line ("we as a generation are a bit cooked… see you at the job centre"),
   a catch-phrase sign-off, no long call to action. Sources/inspiration are credited in the description and said
   once out loud ("links in the bio").

## 2. Look
- **Speaker shot:** low-key, dark room, warm practical lights behind, mic in frame, medium-close. Two framings
  (medium and tighter) alternate to hide jump cuts. On camera ≈ 40–50 % of the runtime.
- **One theme per video**, used for every graphic:
  - *Dark* (job video): near-black background with a faint grid, warm red/orange glow at the edges, white text,
    **orange** accent, **red** for "bad" values.
  - *Light* (consulting video): light grey with a faint grid, white floating cards with soft shadows, **blue**
    accent, clean "Apple keynote" diagrams.
- **Type:** heavy *italic* sans for keywords and labels (white, soft dark glow), metallic/silver italic for title
  and chapter cards, a serif (Times-like) for quotes and subtitles, a typewriter/glitch serif for dramatic words.
- **Every borrowed visual has a tiny source line** bottom-right (news clip, chart, article, TikTok handle).

## 3. The visual vocabulary (what appears, and when)
Each item below is one "beat". The editor picks the beat that says what the sentence says.

| Beat | What it looks like | Used for |
|------|--------------------|----------|
| Keyword pop | One or two words in heavy italic over the speaker, popping on the spoken word ("studiert", "JOBAPO", "36%") | the key word of a sentence while staying on camera |
| Icon tiles | 2–4 glass tiles with white line icons, labels above, popping in one by one on their words (BACHELOR / MASTER / PRAKTIKA) | lists of 2–4 things |
| Glitch word | Serif caps with RGB split and jitter, collage of small photos around it ("SCHLAFLOSE NÄCHTE") | emotional or dramatic phrases |
| Paper stack | Papers flying in with a red "ABSAGE" (rejection) stamp, speaker blurred behind | piles, rejections, documents |
| Phone clip + karaoke word | A vertical TikTok/Reel card on the left, the spoken words appearing one or two at a time on the right, current word in orange | real people's voices in the hook |
| News clip card | A rounded card with a TV interview, lower-third name kept | expert or official voice |
| Floating card | Screenshot/clip on a rounded card with a drop shadow, sometimes a slight 3D tilt, on the theme background | almost every source |
| Article highlight | Real headline/article screenshot, a yellow highlighter sweeps across the key line, slow push-in | "the study says…", "according to…" |
| Bar chart | White chart card, bars grow, the key bar in red, a big red delta (+29 %) pops after | year-over-year numbers |
| Line chart | Lines draw left→right, end labels, one point marked with a red glow | trends over time |
| Ranked bars | Horizontal bars sorted, the worst one red | "who is hit hardest" |
| Big number | A white card with one huge number counting up and a small breakdown under it ($4.000.000 · 95 slides · $42,105 per slide) | the absurd or shocking figure |
| Pictograms | Row of 5 people, one red, label under ("Arbeitslos"); pyramids of people ("Up or Out") | ratios, hierarchies |
| Definition card | A glass panel with the term in bold and a short definition, the speaker blurred behind | jargon ("Akademisierungswelle") |
| Compare split | Two columns, left appears, then right ("intern" vs "with consultants") | trade-offs |
| Logo wall | Brand logos blurred and big behind the speaker | "companies like Mercedes, Bosch, Siemens…" |
| Question fill | A row of "?????" across the frame | open questions |
| Cinematic B-roll | Full-frame stock or archive footage (hands typing, carpentry, archive photos), 1–3 s | concrete images for abstract lines |
| Pop-culture reaction | 1–2 s of a well-known film moment as a punchline | humour; see the copyright rule in SKILL.md |
| Opinion tag | "Meinung" bottom-left, held for the whole opinion stretch | labelling opinion |
| Chapter card | "Kapitel II: Die Ursachen", metallic italic on a warm dark texture, 2–3 s | each section |

## 4. Motion and sound
- Entrances are fast (0.15–0.3 s): pop with a small overshoot, slide up 30–40 px with fade, or hard cut. No long
  paper wipes; a hard cut to a full-screen graphic is normal.
- Graphics are never static: a slow push-in (1.00 → 1.04) or drift while they are on screen.
- Elements build **on the word that names them** (each tile, bar, line or highlighter on its word).
- The speaker is often **blurred behind** a graphic instead of being cut away (keeps continuity, reads as depth).
- SFX on most entrances (soft whoosh, pop, paper, stamp, typewriter clicks for glitch text), quiet under the voice.
- Music: a low bed throughout, swells on the title card and chapter cards, drops out for punchlines.

## 5. Writing rhythm (what makes the visuals possible)
- Short sentences, each carrying one fact or one image. Numbers are always given with a comparison ("2.9 %… in
  2019 it was 2.1 %… a rise of almost 40 % in five years… last time this high: 2005").
- Every claim has a visible source on screen at that moment.
- Casual asides and self-irony ("RIP to everyone who studied that. So RIP to me too.") break the data runs.
- Counter-argument chapter: he argues against his own thesis before concluding, which builds trust.
