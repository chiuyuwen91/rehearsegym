"""python apply_cup_labels.py -> copies Naomi's hand labels for the 24 cup clips into labels.csv.
Run `python audit_labels.py sheet` first. Labels below come from watching the clips."""
import csv

# (executed, goal_met, note)
L = {}
for s in range(8):
    L[f"a0_s{s}"] = ("y", "y", "")
    L[f"a1_s{s}"] = ("y", "y", "")
L["a0_s6"] = ("y", "n", "wrong_direction")   # ended on the left
L["a0_s7"] = ("y", "n", "vanish")            # hand and cup disappear at the end
L["a1_s1"] = ("y", "n", "wrong_direction")   # moved forward, not right
L.update({
    "a2_s0": ("y", "n", ""), "a2_s1": ("y", "n", "no_move_right"),
    "a2_s2": ("y", "n", ""), "a2_s3": ("n", "n", "slow_push"),
    "a2_s4": ("y", "n", ""), "a2_s5": ("n", "n", "slow_push"),
    "a2_s6": ("n", "y", "hook_drag"), "a2_s7": ("y", "n", ""),
})

with open("labels.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
fields = list(rows[0].keys())
if "note" not in fields:
    fields.append("note")
hits = 0
for r in rows:
    key = r["path"].split("/")[-2]
    if r["task"] == "cup_right" and key in L:
        r["executed"], r["goal_met"], r["note"] = L[key]
        hits += 1
    r.setdefault("note", "")
with open("labels.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
print("filled", hits, "of 24 cup clips")
