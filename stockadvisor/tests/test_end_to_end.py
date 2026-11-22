"""Member 6 (+ Member 5) -- full pipeline. Acceptance criteria AC1, AC2 and
test-matrix rows T1-T7."""

import pytest

import config
from pipeline import recommend


def test_ac1_worked_example(example_input):  # T1
    r = recommend(example_input)
    assert r["evidence"]["class"] == config.EVIDENCE_HIGH
    assert r["bayes"]["posterior"] == pytest.approx(0.8, abs=1e-4)
    assert r["demand"]["d_low"] == 34 and r["demand"]["d_high"] == 49
    assert r["recommended_q"] == 35
    assert r["recommended_row"][config.COL_SCORE] == pytest.approx(0.7798, abs=1e-4)
    assert r["explanation"] and r["assumptions"]


def test_ac2_bayes_changes_the_decision(example_input):  # T2, T13
    high = recommend(example_input)
    example_input["weekly_sales"][-1] = 28
    low = recommend(example_input)
    assert low["bayes"]["posterior"] == pytest.approx(1 / 6, abs=1e-4)
    assert high["recommended_q"] == 35
    assert low["recommended_q"] == 25


def test_normal_evidence(example_input):
    example_input["weekly_sales"][-1] = 41
    r = recommend(example_input)
    assert r["bayes"]["posterior"] == pytest.approx(0.4615, abs=1e-4)
    assert r["recommended_q"] == 25


def test_sufficient_stock(example_input):  # T3
    example_input["current_stock"] = 60
    assert recommend(example_input)["recommended_q"] == 0


def test_limited_budget(example_input):  # T4
    example_input["budget"] = 60000
    r = recommend(example_input)
    assert r["recommended_q"] == 20
    assert r["recommended_q"] * example_input["unit_price"] <= example_input["budget"]
    assert any("budget" in w.lower() for w in r["warnings"])


def test_zero_budget(example_input):  # T5
    example_input["budget"] = 0
    r = recommend(example_input)
    assert r["recommended_q"] == 0
    assert any("budget" in w.lower() for w in r["warnings"])


def test_zero_sales(example_input):  # T6
    example_input["weekly_sales"] = [0] * 9
    r = recommend(example_input)
    assert r["recommended_q"] == 0
    assert any("no sales history" in w for w in r["warnings"])


@pytest.mark.parametrize("sales", [[], [5, "a", 3, 4, 5], [5, 6, 7]])
def test_bad_history_raises_with_messages(example_input, sales):  # T7
    example_input["weekly_sales"] = sales
    with pytest.raises(ValueError) as err:
        recommend(example_input)
    assert isinstance(err.value.args[0], list) and err.value.args[0]


def test_custom_params_are_used(example_input):  # T12 through the pipeline
    params = dict(config.DEFAULT_PARAMS,
                  weights={config.CRIT_SHORTAGE: 0.2, config.CRIT_EXCESS: 0.3,
                           config.CRIT_COST: 0.5})
    assert recommend(example_input, params)["recommended_q"] == 0


def test_deterministic(example_input):
    a, b = recommend(example_input), recommend(example_input)
    assert a["recommended_q"] == b["recommended_q"]
    assert a["table"].equals(b["table"])
