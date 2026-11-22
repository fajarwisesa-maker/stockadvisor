"""Member 3 -- candidates and inventory consequences. Rows T3, T10, T14."""

import pytest

import config
from inventory import (evaluate_candidates, expected_excess,
                       expected_shortage, generate_candidates)

LEVELS = {"median": 41.5, "d_low": 34, "d_high": 49}
PROBS_HIGH = {"low": 0.2, "high": 0.8}
PROBS_LOW = {"low": 5 / 6, "high": 1 / 6}


def test_candidates_worked_example():
    assert generate_candidates(10, 49, 5) == [0, 5, 10, 15, 20, 25, 30, 35, 40]


def test_candidates_sufficient_stock():  # T3
    assert generate_candidates(60, 49, 5) == [0, 5]


def test_candidates_invalid():
    with pytest.raises(ValueError):
        generate_candidates(-1, 49, 5)
    with pytest.raises(ValueError):
        generate_candidates(10, 49, 0)


@pytest.mark.parametrize("position, es, ex", [
    (10, 36.0, 0.0),
    (35, 11.2, 0.2),
    (45, 3.2, 2.2),
    (50, 0.0, 4.0),
])
def test_expected_shortage_and_excess(position, es, ex):
    assert expected_shortage(position, 34, 49, 0.2, 0.8) == pytest.approx(es)
    assert expected_excess(position, 34, 49, 0.2, 0.8) == pytest.approx(ex)


def test_table_columns_and_values():
    qs = generate_candidates(10, 49, 5)
    df = evaluate_candidates(qs, 10, 3000, 150000, LEVELS, PROBS_HIGH)
    assert list(df.columns) == [config.COL_Q, config.COL_POSITION, config.COL_COST,
                                config.COL_SHORTAGE, config.COL_EXCESS, config.COL_FEASIBLE]
    row = df[df[config.COL_Q] == 35].iloc[0]
    assert row[config.COL_POSITION] == 45
    assert row[config.COL_COST] == pytest.approx(105000)
    assert row[config.COL_SHORTAGE] == pytest.approx(3.2)
    assert row[config.COL_EXCESS] == pytest.approx(2.2)
    assert bool(row[config.COL_FEASIBLE]) is True


def test_infeasible_rows_kept_and_flagged():  # T10
    qs = generate_candidates(10, 49, 5)
    df = evaluate_candidates(qs, 10, 3000, 20000, LEVELS, PROBS_HIGH)
    assert len(df) == len(qs)  # infeasible rows are NOT dropped
    feasible = df[df[config.COL_FEASIBLE]][config.COL_Q].tolist()
    assert feasible == [0, 5]  # 10 * 3000 = 30000 > 20000


def test_probability_changes_inventory_evaluation():  # T14
    qs = generate_candidates(10, 49, 5)
    high = evaluate_candidates(qs, 10, 3000, 150000, LEVELS, PROBS_HIGH)
    low = evaluate_candidates(qs, 10, 3000, 150000, LEVELS, PROBS_LOW)
    assert high[config.COL_SHORTAGE].sum() > low[config.COL_SHORTAGE].sum()
    assert high[config.COL_EXCESS].sum() < low[config.COL_EXCESS].sum()


@pytest.mark.parametrize("stock, price, budget", [(-3, 3000, 1000), (10, 0, 1000),
                                                  (10, -1, 1000), (10, 3000, -1)])
def test_invalid_inputs_raise(stock, price, budget):  # T8, T9
    with pytest.raises(ValueError):
        evaluate_candidates([0, 5], stock, price, budget, LEVELS, PROBS_HIGH)
