# Reference scripts (Model Deployment series, 2026-11)

This is the real code that produced that series. Paths, episode names and source offsets are hard-coded at the top of
each file. Copy a script into the new project's work folder, then change those constants. Don't run the scripts here.

| file | what it is |
|------|------------|
| build.py | cut list → graded, cut base episode (sync offsets, snapping, pause shrink, framing switch, loudness) |
| check.py | per-segment lip-sync check of a base cut against the camera audio |
| explainer.py | overlay engine: Scene, paper cards/wipes, pills, stamps, SFX generator, zooms, Remap, run() |
| plan_example.py | full overlay plan of episode 2 (word-synced scenes, chain(), stills/list/render modes) |
| animation_example.py, animation_example2.py | standalone line animations (frame(t), EVENTS, still/render) |
| brand.py | series music intro + outro renderer |
| spoken_intro.py | re-renders episode 1's spoken intro with an episode label |
| assemble.py | intro + spoken intro + episode + outro + music bed → release file |
| thumbs_example.py, thumb_frame_example.py | bold + minimal YouTube thumbnails on a chosen face frame |
| cinedoc.py | graphics and sound kit of the cinematic documentary look (HungryMind Nepali videos) |
| cinedoc_example/ | the whole land-price video in that look: engine, sections, a reel, thumbnails, uploaders, captions (own README) |

Scripts import `explainer` from their parent folder (`sys.path.insert(0, parent.parent)`). Keep that layout, or fix
the import. Fonts: Inter (Black/Bold/Medium) in `~/Library/Fonts`.
