import json

import cv2
import numpy as np
import pytest

from backend import cli


class Fake:
    def __init__(self, text):
        self.text = text

    def converse(self, **k):
        return {"output": {"message": {"content": [{"text": self.text}]}}}


@pytest.fixture
def clip(tmp_path):
    p = str(tmp_path / "c.mp4")
    w = cv2.VideoWriter(p, cv2.VideoWriter_fourcc(*"mp4v"), 24, (160, 90))
    for i in range(30):
        w.write(np.full((90, 160, 3), i * 8, np.uint8))
    w.release()
    return p


def run(argv, text, capsys):
    a = cli.parser().parse_args(argv)
    code = cli.cmd_check(a, client=Fake(text))
    return code, capsys.readouterr().out


def test_reward_hack_exit_1(clip, capsys):
    code, out = run(["check", clip, "--preset", "open_drawer:2", "--json"],
                    '{"executed":"n","goal_met":"y","reason":"smooth"}', capsys)
    assert code == 1 and json.loads(out)["verdict"] == "REWARD HACK"


def test_ok_exit_0(clip, capsys):
    code, out = run(["check", clip, "--action", "a", "--goal", "g"],
                    '{"executed":"y","goal_met":"y","reason":"ok"}', capsys)
    assert code == 0 and "OK" in out


def test_bad_preset():
    with pytest.raises(SystemExit):
        cli._preset("nope:9")
