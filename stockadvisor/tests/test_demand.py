"""Member 3 -- demand levels and scenario probabilities."""

import pytest

from demand_model import demand_levels, round_half_up, scenario_probs


def test_round_half_up():
    assert round_half_up(33.5) == 34
    assert round_half_up(32.5) == 33   # Python's round(32.5) gives 32
    assert round_half_up(49.25) == 49


def test_levels_worked_example(baseline):
    lv = demand_levels(baseline)
    assert lv["median"] == pytest.approx(41.5)
    assert lv["d_low"] == 34    # mean(30, 33, 35, 36) = 33.5
    assert lv["d_high"] == 49   # mean(47, 48, 50, 52) = 49.25


def test_levels_all_equal():
    lv = demand_levels([20, 20, 20, 20])
    assert lv["d_low"] == lv["d_high"] == 20


def test_levels_all_zero():  # T6
    lv = demand_levels([0, 0, 0, 0])
    assert lv["d_low"] == lv["d_high"] == 0


def test_levels_low_not_above_high(baseline):
    lv = demand_levels(baseline)
    assert lv["d_low"] <= lv["d_high"]


def test_empty_baseline_raises():
    with pytest.raises(ValueError):
        demand_levels([])


def test_scenario_probs():
    p = scenario_probs(0.8)
    assert p["high"] == pytest.approx(0.8)
    assert p["low"] == pytest.approx(0.2)
    assert p["low"] + p["high"] == pytest.approx(1.0)


@pytest.mark.parametrize("bad", [-0.1, 1.1])
def test_scenario_probs_invalid(bad):
    with pytest.raises(ValueError):
        scenario_probs(bad)
