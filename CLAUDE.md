# Long-form video editor

Workspace for editing the creator's long-form talking-head recordings (tech talks, multi-part series) into finished
YouTube videos.

- **Skill:** `.claude/skills/longform-edit/SKILL.md` is the workflow, rules and hard gates. Read it before every
  project, together with `references/lessons.md`.
- **HungryMind / Nepali documentary videos:** also read `references/lessons.md` and
  `references/style_cinematic_documentary.md` (both in the repo root). The approved default look is the cinematic
  documentary style built with `tools/reference/cinedoc.py`: no music bed, sound effects only on moments that
  matter, real photos and footage mixed in where they fit. Feedback on these videos goes into the root
  `references/lessons.md`.
- **Agents** (`.claude/agents/`), one per phase:
  1. `lf-ingest-sync`
  2. `lf-cut-editor`
  3. `lf-grade-frame`
  4. `lf-coverage-scout`
  5. `lf-overlay-designer`
  6. `lf-edit-reviewer`
  7. `lf-series-packager`
  8. `lf-youtube-packager`
  - any time: `lf-animation-maker`, for a single spoken line.
- **Tools:**
  - `tools/gaze_scan.py`: look-away detector (Apple Vision via `tools/gaze/facepose.swift`).
  - `tools/cut_audit.py`: checks a cut list for lost content and abrupt sentences.
  - `tools/reference/`: the working scripts from the Model Deployment series.
- **Projects:** each recording gets `projects/<name>/` (raw/, work/, base/, pN/, edited/, release/, youtube/,
  animations/). Media is gitignored. Finals go to `~/Desktop/<Series> final/`.

The main session orchestrates: run the agents in order, and check each gate yourself before moving on. Pilot
episode 1 and wait for the creator's approval before doing the rest. After any feedback, add it to `references/lessons.md`.

Python: the system python3 runs `cut_audit.py`. Everything else needs a venv with numpy, scipy, pillow and
mlx-whisper (`python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`).
