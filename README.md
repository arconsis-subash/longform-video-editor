# Long-form video editor

A [Claude Code](https://claude.com/claude-code) skill plus nine phase agents that turn raw talking-head recordings
(an iPhone camera clip plus a separate lav mic) into finished, professional explainer videos for YouTube.

![Overlay animations from an edited episode](docs/example.gif)

*Overlays from episode 1 of a 5-part "Model Deployment" tech series edited with this workflow. Each one appears on
the words that name it and covers a moment where the speaker isn't looking into the camera.*

## What it produces

From a long raw recording with retakes, pauses and glances away from the lens, the pipeline makes a series of
finished episodes:

- **Cut:** retakes removed (the best *complete* take is kept), silences tightened to natural 0.2–0.4 s gaps, and no
  half sentences. A cut audit flags any meaningful sentence that was dropped.
- **Synced mic audio**, cleaned and normalised to about −16 LUFS.
- **Grade and framing:** a commercial look, cropped in to hide room clutter, with a softened backdrop and alternating
  framing that hides jump cuts.
- **Full-screen coverage** for every look-away, jump cut and odd action. Look-aways are measured with Apple Vision
  face pose, not judged by eye. The coverage is:
  - real-data animations, like the ones above
  - real screenshots of the docs or repo being discussed
  - credited photos
  - paper-style cards, text pop-ups, subtle generated SFX and gentle push-in zooms
- **Series packaging:** a music intro and outro, the spoken series intro reused on every episode, and a music bed.
- **YouTube package:** a title with alternatives, a description with chapters, tags and a thumbnail.
- **One-off animations** for any single spoken line, ready to drop into a DaVinci timeline.

## How it works

| # | Phase | Agent | Gate before the next phase |
|---|-------|-------|----------------------------|
| 1 | Ingest, mic sync, transcribe, split into episodes | `lf-ingest-sync` | sync within 1 frame |
| 2 | Cut retakes and silence, set the pacing | `lf-cut-editor` | `tools/cut_audit.py` clean |
| 3 | Grade and framing options | `lf-grade-frame` | a person picks an option |
| 4 | Find look-aways, jump cuts and odd actions | `lf-coverage-scout` | complete coverage list |
| 5 | Overlays, animations, SFX, zooms | `lf-overlay-designer` | `tools/gaze_scan.py --covered` reports 0 uncovered |
| 6 | Independent QA | `lf-edit-reviewer` | PASS |
| 7 | Series intro/outro and music | `lf-series-packager` | loudness, no black frames at joins |
| 8 | Title, description, chapters, tags, thumbnail | `lf-youtube-packager` | chapters timed on the final export |
| — | Animation for one spoken line | `lf-animation-maker` | facts checked against official docs |

The main Claude Code session runs the agents in order and checks each gate itself. Episode 1 is a pilot: it gets
approved before the other episodes are edited. Every piece of feedback goes into
`.claude/skills/longform-edit/references/lessons.md` and applies to every later project.

## Repository layout

```
.claude/skills/longform-edit/   the workflow: SKILL.md, prompts, tech recipes, lessons
.claude/agents/                 one agent per phase (lf-*.md)
tools/gaze_scan.py              look-away detector (Apple Vision, tools/gaze/facepose.swift)
tools/cut_audit.py              finds lost content and abrupt sentence edges in a cut list
tools/segment/personmask.swift  person segmentation for thumbnails
tools/reference/                the working scripts from the Model Deployment series
```

Media and project folders (`projects/`) are gitignored.

## Requirements

- macOS (the Swift helpers use Apple Vision; they are compiled on first use)
- ffmpeg
- Python 3 with a venv:

  ```bash
  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
  ```

  The requirements include mlx-whisper, which needs Apple silicon.
- The Inter font in `~/Library/Fonts`

## Use

Open this folder in Claude Code. Hand over the raw camera clips and the mic track, and ask it to edit them, for
example "edit this recording into a 5-part series". The `longform-edit` skill loads and runs the phases.
