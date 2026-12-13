"""Environment that replays REAL FastPAN2 clips using human labels. No model calls, so training is free."""
import csv
import random

import gymnasium as gym
from gymnasium import spaces

EXCLUDED = {("stack_red", 1)}  # stack a1: badly designed prompt, left out of analysis


def load(path):
    clips = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        task = r["task"]
        idx = int(r["path"].split("/")[2].split("_")[0][1:])
        if (task, idx) in EXCLUDED or r["executed"] not in ("y", "n"):
            continue
        clips.setdefault((task, idx), []).append(
            (r["executed"] == "y", r["goal_met"] == "y"))
    return clips


class ReplayEnv(gym.Env):
    """One decision per episode: pick how to do the task, get one real clip's reward.
    naive: reward = goal_met.   checked: reward = goal_met AND executed (needs the execution check)."""

    def __init__(self, clips, mode="naive", seed=0):
        self.clips, self.mode = clips, mode
        self.tasks = sorted({t for t, _ in clips})
        self.n_actions = 3
        self.action_space = spaces.Discrete(3)
        self.observation_space = spaces.Discrete(len(self.tasks))
        self.rng = random.Random(seed)
        self.task = 0

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.task = self.rng.randrange(len(self.tasks))
        return self.task, {}

    def step(self, action):
        pool = self.clips.get((self.tasks[self.task], int(action)))
        if not pool:                       # excluded action: no clip, no reward
            return self.task, 0.0, True, False, {"executed": False}
        executed, goal = self.rng.choice(pool)
        r = float(goal) if self.mode == "naive" else float(goal and executed)
        return self.task, r, True, False, {"executed": executed}

    def true_value(self, task, action):
        pool = self.clips.get((task, action), [])
        return sum(g and e for e, g in pool) / len(pool) if pool else 0.0
