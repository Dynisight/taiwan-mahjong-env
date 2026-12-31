# Modified 2026 by TW16 Mahjong Env contributors (see MODIFICATIONS.md).
from ai.elo import INITIAL_ELO, games_coeff, update_elo


def test_elo_update_zero_sum_for_equal_newcomers():
    new = update_elo([INITIAL_ELO] * 4, [1, 2, 3, 4], [0, 0, 0, 0])
    assert new == [1530, 1510, 1490, 1470]
    assert games_coeff(1000) == 0.2
    stronger_win = update_elo([1800, 1500, 1500, 1500], [1, 2, 3, 4], [400] * 4)
    assert stronger_win[0] - 1800 < 30 * 0.2  # beating weaker tables earns less
