"""python audit_labels.py sheet   -> labels.csv from the clips you generated (never overwrites)
   python audit_labels.py report  -> execution rate per action, with 95% intervals
Fill two columns per clip, after watching it:
  executed  y/n   did the hand do the action that was asked?
  goal_met  y/n   does the end state match the goal?"""
import csv
import glob
import os
import sys

from backend.audit import audit
from backend.prompts import ACTIONS

if sys.argv[1:] == ["sheet"]:
    if os.path.exists("labels.csv"):
        sys.exit("labels.csv already exists, not overwriting your labels")
    rows = []
    for path in sorted(glob.glob("clips/*/a*_s*/output.mp4")):
        _, task, name, _ = path.split("/")
        a, s = name[1:].split("_s")
        rows.append([path, task, ACTIONS[task.split("__")[0]][int(a)], s, "", ""])
    with open("labels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["path", "task", "action", "seed", "executed", "goal_met"])
        w.writerows(rows)
    print(len(rows), "clips in labels.csv")
elif sys.argv[1:] == ["report"]:
    with open("labels.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for field in ("executed", "goal_met"):
        print(f"--- {field}")
        for task, action, k, n, lo, hi in audit(rows, field):
            print(f"{task:12s} {action[:48]:48s} {k}/{n}  95% CI {lo:.0%}-{hi:.0%}")
else:
    sys.exit(__doc__)
