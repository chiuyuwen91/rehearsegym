"""Compare naive vs gated reward under the SAME clip budget."""
from .agent import BanditAgent
from .env import RehearseEnv
from .tasks import TASKS
from .world_model import MockWorldModel


def run(mode, seed, clip_budget=240, store=None):
    env = RehearseEnv(TASKS, MockWorldModel(), mode=mode)
    agent = BanditAgent(len(TASKS), int(env.action_space.n), seed=seed)
    s, _ = env.reset(seed=seed)
    used = 0
    while used + env.k <= clip_budget:
        a = agent.act(s)
        _, r, _, _, info = env.step(a)
        used += info["clips"]
        if not info["abstained"]:   # never learn from an untrusted reward
            agent.learn(s, a, r)
        if store:
            store.log(mode, seed, info, r)
        s, _ = env.reset()
    hits = [t.actions[int(agent.q[i].argmax())].mock_success_rate
            == max(x.mock_success_rate for x in t.actions) for i, t in enumerate(TASKS)]
    return sum(hits) / len(hits)
