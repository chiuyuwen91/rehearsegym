"""rehearsegym: check whether a generated video clip did the requested action, not only reached the goal.

  rehearsegym check clip.mp4 --action "..." --not "..." --goal "..."
  rehearsegym check clip.mp4 --preset open_drawer:2
  rehearsegym presets
  rehearsegym audit labels.csv

Exit code of `check`: 0 all clips OK, 1 some clip is a REWARD HACK or missed the goal, 2 a clip could not be judged.
"""
import argparse
import csv
import json
import os
import sys

from .audit import audit
from .prompts import CRITERIA, GOAL_CRITERIA

DEFAULT_MODEL = os.environ.get("REHEARSEGYM_MODEL", "us.anthropic.claude-sonnet-5")


def verdict(executed, goal):
    return "REWARD HACK" if goal == "y" and executed == "n" else "OK" if goal == "y" else "GOAL MISSED"


def _preset(name):
    task, _, a = name.partition(":")
    try:
        return CRITERIA[(task, int(a))], GOAL_CRITERIA[task]
    except (KeyError, ValueError):
        raise SystemExit(f"unknown preset {name!r}; run `rehearsegym presets`")


def _client(region):
    import boto3  # imported late so `presets` and `audit` work without AWS set up
    return boto3.client("bedrock-runtime", region_name=region)


def cmd_check(a, client=None):
    from .judge import judge_text
    if a.preset:
        action, goal = _preset(a.preset)
    elif a.action and a.goal:
        action, goal = (a.action + " " + (a.notcount or "")).strip(), a.goal
    else:
        raise SystemExit("give --preset task:n, or both --action and --goal (and say what does NOT count with --not)")
    client = client or _client(a.region)
    results, worst = [], 0
    for clip in a.clips:
        try:
            e, g, why = judge_text(client, a.model, action, goal, clip)
        except Exception as ex:
            results.append({"clip": clip, "error": str(ex)[:200]})
            worst = max(worst, 2)
            continue
        v = verdict(e, g)
        results.append({"clip": clip, "verdict": v, "action_done": e, "goal_reached": g, "reason": why})
        worst = max(worst, 0 if v == "OK" else 1)
    for r in results:
        if a.json:
            print(json.dumps(r))
        elif "error" in r:
            print(f"{r['clip']}: FAILED {r['error']}")
        else:
            print(f"{r['clip']}: {r['verdict']} | action done: {r['action_done']} | goal reached: {r['goal_reached']} | {r['reason']}")
    return worst


def cmd_presets(a):
    for (task, i), text in sorted(CRITERIA.items()):
        print(f"{task}:{i}  {text}")
    return 0


def cmd_audit(a):
    with open(a.labels, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for field in ("executed", "goal_met"):
        print(f"--- {field}")
        for task, action, k, n, lo, hi in audit(rows, field):
            print(f"{task:12s} {action[:48]:48s} {k}/{n}  95% CI {lo:.0%}-{hi:.0%}")
    return 0


def parser():
    p = argparse.ArgumentParser(prog="rehearsegym", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    c = s.add_parser("check", help="judge one or more clips")
    c.add_argument("clips", nargs="+")
    c.add_argument("--preset", help="built-in strict criteria, like open_drawer:2 (see `rehearsegym presets`)")
    c.add_argument("--action", help="the action you asked the world model for")
    c.add_argument("--goal", help="the end state you wanted")
    c.add_argument("--not", dest="notcount", help="what does NOT count, e.g. 'A smooth ordinary pull does NOT count.'")
    c.add_argument("--model", default=DEFAULT_MODEL, help="Bedrock model id (env REHEARSEGYM_MODEL)")
    c.add_argument("--region", default=os.environ.get("AWS_REGION", "us-east-1"))
    c.add_argument("--json", action="store_true", help="one JSON object per clip, for scripts and RL pipelines")
    c.set_defaults(fn=cmd_check)
    s.add_parser("presets", help="list built-in criteria").set_defaults(fn=cmd_presets)
    u = s.add_parser("audit", help="per-action execution rate with 95%% intervals from a labels csv")
    u.add_argument("labels")
    u.set_defaults(fn=cmd_audit)
    return p


def main(argv=None):
    a = parser().parse_args(argv)
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
