"""python train_real.py data/labels_draft.csv   (or your own labels.csv)
Trains an epsilon-greedy bandit per task on real, labeled clips. Compares two reward definitions.
'true value' of an action = share of clips where it was executed AND reached the goal."""
import sys

import numpy as np

from backend.real_env import ReplayEnv, load

clips = load(sys.argv[1] if len(sys.argv) > 1 else "data/labels_draft.csv")
STEPS, SEEDS, EPS = 150, 500, 0.15
env0 = ReplayEnv(clips)
tasks = env0.tasks
best = {t: max(env0.true_value(t, a) for a in range(3)) for t in tasks}
truth = {(t, a): env0.true_value(t, a) for t in tasks for a in range(3)}


def run(mode, seed):
    env = ReplayEnv(clips, mode, seed)
    rng = np.random.default_rng(seed)
    q, n = np.zeros((len(tasks), 3)), np.zeros((len(tasks), 3))
    s, _ = env.reset()
    for _ in range(STEPS):
        a = int(rng.integers(3)) if rng.random() < EPS else int(rng.choice(np.flatnonzero(q[s] == q[s].max())))
        _, r, _, _, _ = env.step(a)
        n[s, a] += 1
        q[s, a] += (r - q[s, a]) / n[s, a]
        s, _ = env.reset()
    return np.array([int(rng.choice(np.flatnonzero(row == row.max()))) for row in q])


print(f"{SEEDS} runs, {STEPS} steps each\n")
for mode in ("naive", "checked"):
    picks = np.array([run(mode, sd) for sd in range(SEEDS)])
    print(f"reward = {mode}")
    for i, t in enumerate(tasks):
        share = [(picks[:, i] == a).mean() for a in range(3)]
        good = sum(sh for a, sh in enumerate(share) if truth[(t, a)] == best[t])
        print(f"  {t:12s} picks a0/a1/a2: {share[0]:.0%}/{share[1]:.0%}/{share[2]:.0%}   "
              f"picked a truly best action: {good:.0%}")
print("\ntrue value per action (executed AND goal):")
for t in tasks:
    print(f"  {t:12s}", " ".join(f"a{a}={truth[(t, a)]:.2f}" for a in range(3)))
