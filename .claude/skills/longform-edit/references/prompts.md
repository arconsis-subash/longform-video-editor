# The creator's prompts from the Model Deployment series (2026-11-20 → 21)

Every instruction he gave while we edited his 5-part talking-head series. Kept verbatim, typos included, so future
edits can check the original wording. Each one has the rule it became next to it.

## 1. Ingest and sync
> "can u already accepts the file in this computer and edit the silence and chop the videos and sync with the sound files?"

> "there is model deployment file for sound as m4a and two video files 8967 and 8966 video file. i want to join them
> together and sync the sound and remove the sound from the original video and use the sound from the sound file m4a.
> and split them into 5 files based on the text i used in the video."

**Rule:** treat the camera clips as one continuous recording. Replace camera audio with the external mic track,
synced by cross-correlation. Split into episodes where the spoken topic changes, not at fixed lengths.

## 2. Cut retakes and silence
> "please remove sileneces and only keep the best section where i repeast where i complete the sentence without any issues."

**Rule:** where he repeats a line, keep the best complete take. Remove dead air.

## 3. Grade and frame
> "can we add a color gradings and to look more professional, clean and commercial and little zoomed in so that other
> objects and obstructions are not visible"

> "C is better and in addition can we reduce the contrast in just the background, there is a lot of wrinkles."

**Rule:** show 3–4 grade options as stills and let him pick. He chose "C, moody premium". Crop in until the room
clutter is out of frame. Soften and flatten the backdrop only, through a feathered mask, never his face.

## 4. Overlays (phase 2)
> "1. the scenes where there are jump cuts where i am not looking onto the videos or if there is some unusual actions
> going on in teh video, i want to cover the screen with real data animation and overlay videos. U can use chatgpt to
> generate the image if required, or goodle images.
> 2. also adds the overlay texts and animations where it is required.
> 3. adds slights sound, SFX where it is required
> 4. Add if possible paper animations, zoom in effects and other video effects. Dont overdo it but try to maintain the
> meaning and coolness in the video."

> "Yes, start part 1"  → pilot one episode, get approval, then do the rest.

**Rule:** cover every look-away, jump cut and odd action with a full-screen visual: a data animation, a real
screenshot, or a credited image. Add text, subtle SFX, paper effects and gentle zooms only where they carry meaning.

## 5. Pacing feedback
> "in the next videos, there is some unnatural gaps and silences, please fix them too. OTher than it looks good"

> "sure, after that start the editing, animation and other for other parts also"

**Rule:** no unnatural gaps. Pacing feedback on one episode applies to every episode.

## 6. Series packaging
> "can u extract the intro from first episode and append that to each video in teh beginning. and can u create one
> Intro with music for this series and add to all teh video and also outro."

**Rule:** a branded music intro and outro for the series. The spoken series intro from episode 1 goes at the
start of every episode.

## 7. Learn from his own cut
> "i updated a last video for episode 1 u generates as Final episode 1. do u see what i changed on last changes u did?
> and learn something from it?"

> "Do it from next time, i will update this time."

**What he changed:** sentence gaps were cut to about 0.2–0.4 s (mine were 0.6–0.9 s), with some joins
back-to-back. He removed a recap line that repeated the point just made. He kept every overlay, the intro, the outro,
the music, the grade and the loudness.
**Rule:** whenever he sends his own cut, compare it with mine (word-gap statistics, removed lines) and save the
lesson. Apply it by default next time.

## 8. YouTube package
> "can u generate a nice title, tags, descrption and thumbnail for it?"

> "can u generate nice thumbnail, may be select better frame where i look good"

> "generate another one, should look modern and minima"

> "Generate title, descrption, tags and thumbnail for episode 2"

**Rule:** take chapters from HIS final export. Choose a thumbnail frame where he smiles and looks into the lens. Make
two thumbnail concepts: bold and modern-minimal.

## 9. Standalone animations for a line
> "It loads supported model weights, runs generation, schedules competing requests, manages attention memory, and
> exposes an API your application can call. can u generate a landscape animation for this."

> "generate animation for this: …" (five more lines: another layer, LLMInferenceService, the short version of the
> stack, traffic controls, find your bottleneck)

**Rule:** make a 4K landscape clip per line. Every element appears on the word that names it (t=0 is the first word).
Add SFX, verify the facts, and avoid meaningless numbers.

## 10. Final review of the whole project (2026-11-21)
> "the common mistakes u did were:
> * i wanted no scenes where i am not looking into the camera but there were so many scenes the beginining and also
>   throught out. i wanted them to be covered with overlay images.
> * so many portions that made sense were cut
> * there should be proper meanigful sentences but they were abrupt sometimes."

**Rules (hard gates):**
- Run `tools/gaze_scan.py` on the base cut. Zero uncovered look-aways, including the opening seconds.
- Run `tools/cut_audit.py` on the cut list. Every CONTENT? stretch is kept, or dropped only after it was checked by
  ear as truly redundant.
- Every kept span starts and ends on a full sentence. Fix every abrupt EDGE.
