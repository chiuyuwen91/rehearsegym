import os

from backend.train import run
from database.store import Store
from frontend.report import render

if os.path.exists("rollouts.db"):
    os.remove("rollouts.db")
store = Store()
for budget in (60, 120, 240, 960):
    res = {m: sum(run(m, s, budget, store if budget == 240 else None) for s in range(200)) / 200
           for m in ("naive", "gated")}
    print(f"clip budget {budget:4d}: naive {res['naive']:.1%}  gated {res['gated']:.1%}")
    if budget == 240:
        scores = res
render(scores, store.summary())
store.close()
