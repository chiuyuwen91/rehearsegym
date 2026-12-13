"""Gymnasium environment: pick an action, rehearse it, get a checked reward."""
import gymnasium as gym
from gymnasium import spaces

from .verifier import gate, naive


class RehearseEnv(gym.Env):
    metadata = {"render_modes": []}

    def __init__(self, tasks, world_model, mode="gated", k=4):
        if mode not in ("gated", "naive"):
            raise ValueError("mode must be 'gated' or 'naive'")
        self.tasks, self.world_model, self.mode = tasks, world_model, mode
        self.k = k if mode == "gated" else 1
        self.action_space = spaces.Discrete(max(len(t.actions) for t in tasks))
        self.observation_space = spaces.Discrete(len(tasks))
        self._task_id = 0

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self._task_id = int(self.np_random.integers(len(self.tasks)))
        return self._task_id, {"goal": self.tasks[self._task_id].goal}

    def step(self, action):
        task = self.tasks[self._task_id]
        chosen = task.actions[int(action) % len(task.actions)]
        clips = [self.world_model.simulate(task, chosen, int(self.np_random.integers(2**31)))
                 for _ in range(self.k)]
        v = gate(clips) if self.mode == "gated" else naive(clips)
        info = {"task": task.name, "action": chosen.text, "abstained": v.abstained,
                "usable": v.usable, "clips": v.total}
        return self._task_id, v.reward, True, False, info
