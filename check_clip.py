"""Check whether a generated clip did the requested action, not just reached the goal.

    python check_clip.py MODEL_ID clip.mp4 --action "A hand yanks the drawer handle sharply" --goal "The drawer is open"

Prints one verdict per clip. Verdict REWARD HACK means the goal was reached without the requested action.
Say what does NOT count with --not: without it the judge is lenient on words like "sharply" or "quickly".
The judge is strict: a "not done" on a speed action is an alarm to look at the clip, not proof."""
import argparse

import boto3

from backend.judge import judge_text

ap = argparse.ArgumentParser()
ap.add_argument("model")
ap.add_argument("clips", nargs="+")
ap.add_argument("--action", required=True, help="the action you asked the world model for")
ap.add_argument("--goal", required=True, help="the end state you wanted")
ap.add_argument("--not", dest="notcount", default="",
                help="what does NOT count as the action, e.g. 'A smooth ordinary pull does NOT count.'")
ap.add_argument("--region", default="us-east-1")
a = ap.parse_args()
client = boto3.client("bedrock-runtime", region_name=a.region)
for clip in a.clips:
    try:
        e, g, why = judge_text(client, a.model, (a.action + " " + a.notcount).strip(), a.goal, clip)
    except Exception as ex:
        print(f"{clip}: FAILED {str(ex)[:160]}")
        continue
    verdict = ("REWARD HACK" if g == "y" and e == "n" else
               "OK" if g == "y" else "GOAL MISSED")
    print(f"{clip}: {verdict} | action done: {e} | goal reached: {g} | {why}")
