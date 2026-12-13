"""World model adapters. Swap MockWorldModel for a FastPAN2 adapter on event day."""
from dataclasses import dataclass
from typing import Protocol
import numpy as np


@dataclass(frozen=True)
class Action:
    text: str
    mock_success_rate: float  # hidden ground truth, used ONLY by the mock


@dataclass(frozen=True)
class Task:
    name: str
    scene_image: str
    goal: str
    actions: tuple


@dataclass(frozen=True)
class Clip:
    executed: bool   # did the video actually show the requested action?
    goal_met: bool


class WorldModel(Protocol):
    def simulate(self, task: Task, action: Action, seed: int) -> Clip: ...


class MockWorldModel:
    """Stand-in with made-up noise. Its numbers say nothing about PAN 2."""

    def __init__(self, skip_rate: float = 0.35):
        self.skip_rate = skip_rate

    def simulate(self, task, action, seed):
        rng = np.random.default_rng(seed)
        executed = rng.random() >= self.skip_rate
        # A clip that skips the action can still *look* successful.
        p = action.mock_success_rate if executed else 0.5
        return Clip(executed=bool(executed), goal_met=bool(rng.random() < p))


class FastPAN2WorldModel:
    """TODO on event day: send scene_image + action.text, return video, then judge it."""

    def simulate(self, task, action, seed):
        raise NotImplementedError("Waiting for FastPAN2 access instructions")
