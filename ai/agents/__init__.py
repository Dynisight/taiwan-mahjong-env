# Modified 2026 by TW16 Mahjong Env contributors (see MODIFICATIONS.md).
"""Agents and the difficulty-level factory (SPEC 04.4)."""

from __future__ import annotations

from ai.agents.base import Agent
from ai.agents.random_agent import RandomAgent
from ai.agents.rule_agent import RuleAgent, RuleParams

LEVEL_TEMPERATURE = {2: 3.0, 3: 1.5}
# Lv5 weights for the rule agent.
LEVEL5_PARAMS = RuleParams(w_shanten=8.9362, w_live=0.0853, honor_discard=0.1603,
                           ting_bonus=0.5166, value_pon=0.2447, flush_far=5.3785,
                           flush_near=14.1263, fold_ready=4.2321, fold_one=7.1861,
                           fold_far=37.6972, late_wall=30, fold_late_near=1.4033,
                           fold_late_far=4.2173, threat_turn=18, threat_scale=0.5941)
LEVEL_NAMES = {1: "初學", 2: "入門", 3: "普通", 4: "進階", 5: "高手"}


def create_agent(level: int, seed: int | None = None) -> Agent:
    """Lv1 random; Lv2-5 rule-based, sharper as the level rises."""
    if level <= 1:
        return RandomAgent(seed)
    if level == 4:
        return RuleAgent(0.3, seed)
    if level == 5:
        return RuleAgent(0.0, seed, params=LEVEL5_PARAMS)
    return RuleAgent(LEVEL_TEMPERATURE.get(level, 1.5), seed)


__all__ = ["Agent", "LEVEL5_PARAMS", "LEVEL_NAMES", "RandomAgent", "RuleAgent", "create_agent"]
