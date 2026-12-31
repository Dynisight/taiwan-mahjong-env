# Modified 2026 by TW16 Mahjong Env contributors (see MODIFICATIONS.md).
from pathlib import Path

import pytest
from tw16_sdk.agents import GreedyAgent, RandomAgent
from tw16_sdk.cli import pack, validate
from tw16_sdk.evaluate import evaluate
from tw16_sdk.runner import play_hand

EXAMPLES = Path(__file__).resolve().parents[2] / "sdk" / "examples"


def test_runner_and_evaluate():
    out = play_hand([GreedyAgent(), RandomAgent(1), RandomAgent(2), RandomAgent(3)], seed=4)
    assert out.result["kind"] in ("HU", "DRAW") and out.actions
    res = evaluate(GreedyAgent(), "random", games=8)
    assert res["games"] == 8 and 0 <= res["win_rate"] <= 1


def test_pack_and_validate_example(tmp_path: Path):
    z = pack(f"{EXAMPLES / 'greedy_agent.py'}:MyGreedyAgent", None, "Greedy", "demo", None,
             tmp_path / "s.zip")
    report = validate(z, games=4)
    assert report["passed"], report
    assert report["decisions"] > 10 and report["max_decision_s"] < 5


def test_validation_rejects_illegal_agent(tmp_path: Path):
    src = tmp_path / "bad.py"
    src.write_text(
        "from tw16_sdk import Action, ActionType, BaseAgent\n"
        "class Bad(BaseAgent):\n"
        "    def decide(self, obs, legal):\n"
        "        return Action(ActionType.PON)\n")
    report = validate(pack(f"{src}:Bad", None, "Bad", "", None, tmp_path / "b.zip"), games=2)
    assert not report["passed"] and "illegal" in report["errors"][0]


def test_pack_rejects_disallowed_requirements(tmp_path: Path):
    req = tmp_path / "requirements.txt"
    req.write_text("requests==2.0\n")
    with pytest.raises(SystemExit):
        pack(f"{EXAMPLES / 'random_agent.py'}:MyRandomAgent", None, "x", "", req,
             tmp_path / "x.zip")


def test_load_agent_from_file_path_and_module():
    from pathlib import Path

    from tw16_sdk.evaluate import load_agent

    examples = Path(__file__).resolve().parents[2] / "sdk" / "examples"
    by_path = load_agent(f"{examples / 'greedy_agent.py'}:MyGreedyAgent")
    assert type(by_path).__name__ == "MyGreedyAgent"
    assert type(load_agent("tw16_sdk.agents:GreedyAgent")).__name__ == "GreedyAgent"


def test_opponents_by_name_match_the_docs():
    import subprocess
    import sys

    from tw16_sdk.agents import OPPONENT_NAMES, make_opponent

    assert set(OPPONENT_NAMES) == {"rule", "greedy", "random"}
    assert isinstance(make_opponent("rule"), GreedyAgent)
    assert isinstance(make_opponent("random", 3), RandomAgent)
    with pytest.raises(ValueError):
        make_opponent("ppo")
    res = evaluate(GreedyAgent(), "rule", games=4)
    assert res["games"] == 4
    # the commands as SPEC 06.3 writes them
    out = subprocess.run([sys.executable, "-m", "tw16_sdk.evaluate", "--agent",
                          f"{EXAMPLES / 'greedy_agent.py'}:MyGreedyAgent", "--opponent", "rule",
                          "--games", "4"], capture_output=True, text=True, timeout=120)
    assert out.returncode == 0 and "vs rule" in out.stdout, out.stderr
