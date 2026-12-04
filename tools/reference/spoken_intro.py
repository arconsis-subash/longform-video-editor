"""Render episode 1's spoken series intro (0 - 18.4 s) with the episode number set by EP."""
import os, sys
from pathlib import Path
sys.argv = ["plan.py", "list"]
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "p1"))
import plan
ep = os.environ["EP"]
plan.run(plan.SRC, str(Path(__file__).resolve().parent / f"spoken_intro_ep{ep}.mp4"), plan.scenes, plan.zooms,
         sorted(plan.events), 0.0, 18.4)
