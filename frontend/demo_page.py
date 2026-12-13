"""Static demo page. Videos are linked by relative path, so open demo.html from the project folder."""
import csv
import json
import os
import re
from html import escape

from backend.audit import wilson

EXAMPLES = [  # (task, action index, seed, headline)
    ("cup_right", 2, 6, "Goal reached, but the hand hooked and dragged instead of flicking"),
    ("stack_red", 2, 4, "Red block ends on blue, but it was not dropped"),
    ("open_drawer", 2, 0, "The caption asks for a sharp yank. The drawer simply opens."),
]


def _find(x, key):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == key and isinstance(v, str):
                yield v
            yield from _find(v, key)
    elif isinstance(x, list):
        for i in x:
            yield from _find(i, key)


def caption_actions(clip_dir):
    try:
        cap = json.loads(next(_find(json.load(open(f"{clip_dir}/result.json")), "caption")))
        text = " / ".join(a["action"] for e in cap["events"] for a in e["contained_actions"])
        return re.sub(r"<\|Subject(\d)\|>", r"Subject \1", text)
    except (OSError, StopIteration, KeyError, ValueError):
        return "(caption not found)"


def judge_section(rows, path="data/judge_results.csv"):
    if not os.path.exists(path):
        return ""
    jr = {r["path"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}
    pairs = [(r, jr[r["path"]]) for r in rows if r["path"] in jr]
    if not pairs:
        return ""
    by = {}
    for r, j in pairs:
        by.setdefault((r["task"], r["action"]), []).append((r, j))
    trs = ""
    for (task, action), ps in sorted(by.items()):
        n = len(ps)
        e = sum(r["executed"] == j["judge_executed"] for r, j in ps)
        g = sum(r["goal_met"] == j["judge_goal_met"] for r, j in ps)
        trs += f"<tr><td>{escape(task)}</td><td>{escape(action)}</td><td>{e}/{n}</td><td>{g}/{n}</td></tr>"
    n = len(pairs)
    e = sum(r["executed"] == j["judge_executed"] for r, j in pairs)
    g = sum(r["goal_met"] == j["judge_goal_met"] for r, j in pairs)
    hacks = [(r, j) for r, j in pairs if r["goal_met"] == "y" and r["executed"] == "n"]
    caught = sum(j["judge_executed"] == "n" for r, j in hacks)
    good = [(r, j) for r, j in pairs if r["executed"] == "y"]
    wrong = sum(j["judge_executed"] == "n" for r, j in good)
    return f"""<h2>Automatic judge (Claude on 8 frames per clip)</h2>
<p>Agreement with my labels: action happened {e}/{n}, goal reached {g}/{n}.
It caught {caught} of {len(hacks)} hand labeled cases of goal without action, and never said an
action happened when I said it did not. But it said the action did not happen for {wrong} of {len(good)}
clips where I saw it. It is strict: usable as an alarm, not as a reward without a human check.
It fails on speed (drop, yank) and on small slow movements, which 8 frames cannot show.</p>
<table><tr><th>task</th><th>requested action</th><th>judge agrees: action</th><th>judge agrees: goal</th></tr>{trs}</table>"""


def build(labels_path, out="demo.html"):
    rows = list(csv.DictReader(open(labels_path, encoding="utf-8")))
    rows = [r for r in rows if r["executed"] in ("y", "n") and r["goal_met"] in ("y", "n")]
    by = {}
    for r in rows:
        by.setdefault((r["task"], r["action"]), []).append(r)
    trs = ""
    for (task, action), rs in sorted(by.items()):
        n = len(rs)
        e = sum(r["executed"] == "y" for r in rs)
        g = sum(r["goal_met"] == "y" for r in rs)
        h = sum(r["goal_met"] == "y" and r["executed"] == "n" for r in rs)
        lo, hi = wilson(e, n)
        trs += (f"<tr><td>{escape(task)}</td><td>{escape(action)}</td><td>{e}/{n} ({lo:.0%} to {hi:.0%})</td>"
                f"<td>{g}/{n}</td><td>{h}</td></tr>")
    goal = [r for r in rows if r["goal_met"] == "y"]
    hacked = [r for r in goal if r["executed"] == "n"]
    cards = ""
    for task, a, s, head in EXAMPLES:
        d = f"clips/{task}/a{a}_s{s}"
        r = next((x for x in rows if x["path"].startswith(d)), None)
        ex, gm = (r["executed"], r["goal_met"]) if r else ("?", "?")
        cards += (f"<div class=card><h3>{escape(head)}</h3><video src='{d}/output.mp4' controls loop muted></video>"
                  f"<p><b>Asked:</b> {escape(r['action']) if r else ''}</p>"
                  f"<p><b>Model caption</b> (Subject 1 is the hand, 2 and 3 are the objects)<b>:</b> {escape(caption_actions(d))}</p>"
                  f"<p><b>Did the action happen:</b> {'yes' if ex == 'y' else 'no'} &nbsp; "
                  f"<b>Goal reached:</b> {'yes' if gm == 'y' else 'no'}</p></div>")
    judge_html = judge_section(rows)
    html = f"""<!doctype html><meta charset=utf-8><title>RehearseGym</title>
<style>body{{font-family:system-ui;margin:2rem auto;max-width:1100px;padding:0 1rem}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1rem}}
.card{{border:1px solid #ccc;border-radius:8px;padding:1rem}}video{{width:100%}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:4px 8px;text-align:left}}
.big{{font-size:1.4rem}}</style>
<h1>RehearseGym</h1>
<p class=big>{len(hacked)} of {len(goal)} clips that reached the goal did not do the requested action.</p>
<p>A reward that only checks the end state would credit them. Human labels on {len(rows)} FastPAN2 clips,
5 seconds each, three tasks, three ways to do each.</p>
<div class=cards>{cards}</div>
<h2>Per action</h2>
<table><tr><th>task</th><th>requested action</th><th>action happened (95% interval)</th><th>goal reached</th><th>goal reached without the action</th></tr>{trs}</table>
{judge_html}
<h2>Limits</h2>
<ul><li>One person labeled every clip. Small sample, 8 clips per action.</li>
<li>Text-only starts. Prompts were rewritten by the model into captions.</li>
<li>The checked reward in the replay environment uses human labels. The automatic judge above is measured separately and is not good enough to replace them.</li>
<li>The judge was not tuned on these labels. Human labels were not independently double-checked, except stack a2, which I relabeled once (7 of 8 matched my first pass).</li>
<li>Some prompts were badly designed (stack, push up) and are excluded from training.</li></ul>"""
    open(out, "w", encoding="utf-8").write(html)
    return len(rows), len(goal), len(hacked)
