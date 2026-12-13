"""python generate_long.py stack_red 0 10   -> task, action index, seconds
Writes to clips/<task>__<seconds>s/ so the 5 s clips and labels stay untouched."""
import os
import sys

from backend.fastpan2 import download, generate
from backend.prompts import ACTIONS, prompt

task, a, seconds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for seed in range(8):
    out = f"clips/{task}__{seconds}s/a{a}_s{seed}"
    if os.path.exists(f"{out}/output.mp4"):
        continue
    download(generate(prompt(task, a), seconds, seed), out)
    print("done", out, flush=True)
