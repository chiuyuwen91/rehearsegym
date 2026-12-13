"""python judge_eval.py MODEL_ID labels.csv [limit]
Judges clips with the automatic judge and compares with your human labels.
Start with a small limit (default 5). Writes judged.csv."""
import csv
import sys

import boto3

from backend.judge import judge

model, labels = sys.argv[1], sys.argv[2]
limit = int(sys.argv[3]) if len(sys.argv) > 3 else 5
client = boto3.client("bedrock-runtime", region_name="us-east-1")
rows = [r for r in csv.DictReader(open(labels, encoding="utf-8"))
        if r["executed"] in ("y", "n") and r["task"].count("__") == 0
        and not (r["task"] == "stack_red" and "/a1_" in r["path"])]
# spread the limit across tasks and actions instead of taking the first rows
rows.sort(key=lambda r: int(r["seed"]))
rows = rows[:limit]
out, agree_e, agree_g = [], 0, 0
for r in rows:
    a = int(r["path"].split("/")[2].split("_")[0][1:])
    try:
        e, g, why = judge(client, model, r["task"], a, r["path"])
    except Exception as ex:
        print("FAILED", r["path"], str(ex)[:200])
        continue
    agree_e += e == r["executed"]
    agree_g += g == r["goal_met"]
    out.append({**r, "judge_executed": e, "judge_goal": g, "reason": why})
    print(r["path"], "human", r["executed"] + r["goal_met"], "judge", e + g, "|", why[:90])
n = len(out)
if n:
    print(f"\nagreement on executed: {agree_e}/{n}   on goal_met: {agree_g}/{n}")
    with open("judged.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
