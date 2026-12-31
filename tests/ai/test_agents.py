# Modified 2026 by TW16 Mahjong Env contributors (see MODIFICATIONS.md).
from collections import Counter

from ai.agents import RandomAgent, RuleAgent, create_agent
from engine.game import Phase, acting_players, apply_action, get_legal_actions, new_game


def play(agents, seed):
    s = new_game(seed=seed)
    while s.phase is not Phase.ENDED:
        p = acting_players(s)[0]
        legal = get_legal_actions(s, p)
        a = agents[p].act(s, p, legal)
        assert a in legal
        s, _ = apply_action(s, p, a)
    return s


def test_rule_agent_beats_random():
    wins: Counter[str] = Counter()
    for seed in range(200):
        agents = [RuleAgent(0.0, seed), RandomAgent(seed), RuleAgent(1.5, seed), RandomAgent(seed)]
        s = play(agents, seed)
        if s.result["kind"] == "HU":
            wins["rule" if s.result["winner"] in (0, 2) else "random"] += 1
    assert wins["rule"] > 5 * max(1, wins["random"])


def test_levels():
    assert isinstance(create_agent(1), RandomAgent)
    assert isinstance(create_agent(3), RuleAgent) and create_agent(3).temperature == 1.5


def test_batch_workers_are_spawned_not_forked(monkeypatch):
    """Batches may run from a web-server thread; forked workers of a threaded process
    can hang on an inherited lock (it did on Linux), so the pool must spawn."""
    import ai.simulate as sim

    seen = {}
    real = sim.ProcessPoolExecutor

    def recording(workers, mp_context=None):
        seen["method"] = mp_context.get_start_method() if mp_context else None
        return real(workers, mp_context=mp_context)

    monkeypatch.setattr(sim, "ProcessPoolExecutor", recording)
    sim.run_batch(["rule", "random", "random", "random"], 4, 0, workers=2)
    assert seen["method"] == "spawn"
