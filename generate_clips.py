"""python generate_clips.py  -> clips/<task>/a<action>_s<seed>/output.mp4 + result.json
Skips finished clips, so you can stop and rerun. result.json holds `prompt` and the model's `caption`."""
import os

from backend.fastpan2 import download, generate
from backend.prompts import ACTIONS, prompt

CLIPS_PER_ACTION = 8
SECONDS = 5

for task in ACTIONS:
    for a in range(len(ACTIONS[task])):
        for seed in range(CLIPS_PER_ACTION):
            out = f"clips/{task}/a{a}_s{seed}"
            if os.path.exists(f"{out}/output.mp4"):
                continue
            download(generate(prompt(task, a), SECONDS, seed), out)
            print("done", out, flush=True)
