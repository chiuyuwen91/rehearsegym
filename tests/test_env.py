from gymnasium.utils.env_checker import check_env

from backend.env import RehearseEnv
from backend.tasks import TASKS
from backend.verifier import gate
from backend.world_model import Clip, MockWorldModel


def test_gymnasium_contract():
    for mode in ("naive", "gated"):
        check_env(RehearseEnv(TASKS, MockWorldModel(), mode=mode), skip_render_check=True)


def test_abstains_when_action_not_shown():
    v = gate([Clip(False, True), Clip(False, True), Clip(True, True)])
    assert v.abstained and v.reward == 0.0


def test_ignores_unexecuted_successes():
    v = gate([Clip(False, True), Clip(True, False), Clip(True, False)])
    assert not v.abstained and v.reward == 0.0
