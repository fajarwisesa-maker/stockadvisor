"""Member 4 -- SAW normalization, scoring, ranking. Rows T10, T11, T12."""

import math

import pandas as pd
import pytest

import config
from saw_engine import saw_rank, select_best

C = config
REFS = {C.REF_UNITS: 50, C.REF_COST: 120000}

# Worked example table (P(H) = 0.8), blueprint section 4.5
ROWS = [  # q, position, cost, ES, EX
    (0, 10, 0, 36.0, 0.0), (5, 15, 15000, 31.0, 0.0), (10, 20, 30000, 26.0, 0.0),
    (15, 25, 45000, 21.0, 0.0), (20, 30, 60000, 16.0, 0.0), (25, 35, 75000, 11.2, 0.2),
    (30, 40, 90000, 7.2, 1.2), (35, 45, 105000, 3.2, 2.2), (40, 50, 120000, 0.0, 4.0),
]
SCORES = {0: 0.64, 5: 0.665, 10: 0.69, 15: 0.715, 20: 0.74,
          25: 0.7618, 30: 0.7708, 35: 0.7798, 40: 0.776}


def table(budget=150000):
    df = pd.DataFrame(ROWS, columns=[C.COL_Q, C.COL_POSITION, C.COL_COST,
                                     C.COL_SHORTAGE, C.COL_EXCESS])
    df[C.COL_FEASIBLE] = df[C.COL_COST] <= budget
    return df


def score_of(ranked, q):
    return ranked[ranked[C.COL_Q] == q].iloc[0][C.COL_SCORE]


def test_scores_match_worked_example():
    ranked = saw_rank(table(), C.DEFAULT_WEIGHTS, REFS)
    for q, s in SCORES.items():
        assert score_of(ranked, q) == pytest.approx(s, abs=1e-4)
    assert select_best(ranked) == 35


def test_ratings_in_unit_interval():
    ranked = saw_rank(table(), C.DEFAULT_WEIGHTS, REFS)
    for col in (C.COL_R_SHORTAGE, C.COL_R_EXCESS, C.COL_R_COST):
        assert ranked[col].between(0, 1).all()


def test_rank_one_is_best():
    ranked = saw_rank(table(), C.DEFAULT_WEIGHTS, REFS)
    assert ranked[ranked[C.COL_RANK] == 1].iloc[0][C.COL_Q] == 35


def test_does_not_modify_input():
    df = table()
    saw_rank(df, C.DEFAULT_WEIGHTS, REFS)
    assert C.COL_SCORE not in df.columns


def test_infeasible_rows_excluded_and_no_rank_reversal():  # T10
    full = saw_rank(table(), C.DEFAULT_WEIGHTS, REFS)
    limited = saw_rank(table(budget=60000), C.DEFAULT_WEIGHTS, REFS)
    assert select_best(limited) == 20
    for q in (0, 5, 10, 15, 20):  # feasible rows keep the same score
        assert score_of(limited, q) == pytest.approx(score_of(full, q))
    for q in (25, 30, 35, 40):
        assert math.isnan(score_of(limited, q))
        assert math.isnan(limited[limited[C.COL_Q] == q].iloc[0][C.COL_RANK])


def test_tie_goes_to_smaller_q():  # T11
    df = pd.DataFrame({C.COL_Q: [10, 5], C.COL_POSITION: [20, 15], C.COL_COST: [0, 0],
                       C.COL_SHORTAGE: [1.0, 1.0], C.COL_EXCESS: [1.0, 1.0],
                       C.COL_FEASIBLE: [True, True]})
    ranked = saw_rank(df, C.DEFAULT_WEIGHTS, {C.REF_UNITS: 20, C.REF_COST: 0})
    assert select_best(ranked) == 5
    assert ranked[ranked[C.COL_Q] == 5].iloc[0][C.COL_RANK] == 1


def test_weight_change_changes_recommendation():  # T12
    w = {C.CRIT_SHORTAGE: 0.2, C.CRIT_EXCESS: 0.3, C.CRIT_COST: 0.5}
    ranked = saw_rank(table(), w, REFS)
    assert select_best(ranked) == 0
    assert score_of(ranked, 0) == pytest.approx(0.856, abs=1e-4)


def test_weights_must_sum_to_one():
    with pytest.raises(ValueError):
        saw_rank(table(), {C.CRIT_SHORTAGE: 0.5, C.CRIT_EXCESS: 0.3, C.CRIT_COST: 0.3}, REFS)


def test_negative_weight_rejected():
    with pytest.raises(ValueError):
        saw_rank(table(), {C.CRIT_SHORTAGE: 1.2, C.CRIT_EXCESS: -0.4, C.CRIT_COST: 0.2}, REFS)


def test_missing_column_rejected():
    with pytest.raises(ValueError):
        saw_rank(table().drop(columns=[C.COL_EXCESS]), C.DEFAULT_WEIGHTS, REFS)


def test_no_feasible_row_rejected():
    df = table()
    df[C.COL_FEASIBLE] = False
    with pytest.raises(ValueError):
        saw_rank(df, C.DEFAULT_WEIGHTS, REFS)
