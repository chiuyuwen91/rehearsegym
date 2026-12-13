"""Turns several simulated clips into a reward, or refuses to."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Verdict:
    reward: float
    abstained: bool
    usable: int     # clips that actually showed the action
    total: int


def gate(clips, min_usable: int = 2) -> Verdict:
    """Drop clips that did not carry out the action. Abstain if too few remain."""
    usable = [c for c in clips if c.executed]
    if len(usable) < min_usable:
        return Verdict(0.0, True, len(usable), len(clips))
    reward = sum(c.goal_met for c in usable) / len(usable)
    return Verdict(reward, False, len(usable), len(clips))


def naive(clips) -> Verdict:
    """Baseline: trust the first clip."""
    return Verdict(float(clips[0].goal_met), False, 1, 1)
