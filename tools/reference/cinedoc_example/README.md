# Cinedoc example (land-price video, HungryMind, 2026-12)

The real code that produced "कमाइ कम, तर जग्गाको भाउ आकाशमा — किन?" (12:14, 4K) and its reels, copied from
`projects/land-price-nepal/` (that folder is not in git). Workflow and rules: `.claude/skills/cinedoc-edit/SKILL.md`.

The folders mirror a project. To start a new video, copy `p1/` and `youtube/` into `projects/<name>/` and change
the constants; paths inside the files are relative to that place. Don't run the scripts here.

| file | what it is |
|------|------------|
| `p1/cine_full.py` | engine: `check`, `still`, `sheet`, `render` (1080p with `CINE_K=1`, 4K with `CINE_K=2`), voice + SFX mix to -16 LUFS, parallel chunk render |
| `p1/cine/common.py` | `SRC`, `KEEP` (his cut as base frames), `REMOVED`, `EDGES` (reading stretches), map and backdrop helpers, red number box, clippings |
| `p1/cine/sec1.py` … `sec5.py` | one file per script section: `COVERS`, `CAMS` (tags beside him), `SFX`, `LEAKS`, `SHEET`; title card in sec1, outro in sec5 |
| `p1/demo_cinedoc.py` | the 47 s demo he approved; sec1 reuses its beats |
| `p1/reel_tax.py` | a vertical reel: two camera pieces joined at a pause, graphics stretch, end card |
| `youtube/package.md` | title options, description with chapters, tags |
| `youtube/thumbnail.py` | the approved long-video thumbnail (two faces, red slab) and its helpers |
| `youtube/upload.py` | upload the long video as private, set the thumbnail |
| `youtube/upload_cinedoc.py` | "replace": new upload with the old video's metadata, re-timed chapters, captions |
| `youtube/captions_en.py` | hand-written English captions to `.srt` (split and wrap rules, checks) |
| `youtube/shorts/thumb_short.py` | vertical thumbnails for the reels |
| `youtube/shorts/upload_short.py` | upload a reel as a Short, public or scheduled with `publishAt`, with thumbnail |
| `youtube/shorts/relink_full.py` | point the Shorts' "full video" links at a replacement upload |
| `youtube/facebook/post_full_video.txt` | post text for the Facebook page |

## Change before use
- `SCRATCH` in `cine_full.py` and `reel_tax.py` points at one old session's temp folder: set your own.
- `KEEP`, `REMOVED`, `EDGES`, `SRC` in `common.py`; every time in the section files; video ids and file names in
  the uploaders (`FULL`, `OLD`, `VIDEO`, `THUMB`); `publishAt` dates.
- This video's sound list is the dense one he later called too much (429 sounds). Keep sounds for section
  changes, key numbers and clippings only.

## Not in git (bring or make again)
- `p1/assets/`: headline screenshots (capture at 2x) and photos, with a `credits.txt`.
- `youtube/assets/`: his green-screen photos with masks (`me2.png`, `me2_mask.png`) and the second face.
- Map data: `~/hungrymind-shorts/assets/ne_50m_countries.geojson` (Natural Earth).
- Fonts are macOS system fonts (Futura, Superclarendon, Kohinoor, Devanagari MT).
- Uploaders need the sign-in and helpers in `~/hungrymind-shorts` and run with its `.venv-tts` python.
