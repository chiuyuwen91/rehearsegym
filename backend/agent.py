"""Small bandit agent (one decision per episode). Not deep RL."""
import numpy as np


class BanditAgent:
    def __init__(self, n_tasks, n_actions, epsilon=0.15, seed=0):
        self.q = np.zeros((n_tasks, n_actions))
        self.n = np.zeros((n_tasks, n_actions))
        self.epsilon = epsilon
        self.rng = np.random.default_rng(seed)

    def act(self, s):
        if self.rng.random() < self.epsilon:
            return int(self.rng.integers(self.q.shape[1]))
        return int(self.q[s].argmax())

    def learn(self, s, a, r):
        self.n[s, a] += 1
        self.q[s, a] += (r - self.q[s, a]) / self.n[s, a]
