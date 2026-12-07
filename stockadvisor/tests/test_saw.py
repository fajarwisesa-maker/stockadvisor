
import sys
from pathlib import Path
import math

import pandas as pd
import pytest

# Allow importing project modules from the parent directory.
PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

import config
from saw_engine import saw_rank, select_best


C = config

REFS = {
    C.REF_UNITS: 50,
    C.REF_COST: 120000,
}

ROWS = [
    (0, 10, 0, 36.0, 0.0),
    (5, 15, 15000, 31.0, 0.0),
    (10, 20, 30000, 26.0, 0.0),
    (15, 25, 45000, 21.0, 0.0),
    (20, 30, 60000, 16.0, 0.0),
    (25, 35, 75000, 11.2, 0.2),
    (30, 40, 90000, 7.2, 1.2),
    (35, 45, 105000, 3.2, 2.2),
    (40, 50, 120000, 0.0, 4.0),
]

SCORES = {
    0: 0.64,
    5: 0.665,
    10: 0.69,
    15: 0.715,
    20: 0.74,
    25: 0.7618,
    30: 0.7708,
    35: 0.7798,
    40: 0.776,
}


def make_table(budget=150000):
    df = pd.DataFrame(
        ROWS,
        columns=[
            C.COL_Q,
            C.COL_POSITION,
            C.COL_COST,
            C.COL_SHORTAGE,
            C.COL_EXCESS,
        ],
    )

    df[C.COL_FEASIBLE] = df[C.COL_COST] <= budget

    return df


def score_of(ranked, q):
    return ranked.loc[
        ranked[C.COL_Q] == q,
        C.COL_SCORE,
    ].iloc[0]


def test_scores_match_worked_example():
    ranked = saw_rank(make_table(), C.DEFAULT_WEIGHTS, REFS)

    for q, expected in SCORES.items():
        assert score_of(ranked, q) == pytest.approx(
            expected,
            abs=1e-4,
        )

    assert select_best(ranked) == 35


def test_ratings_in_unit_interval():
    ranked = saw_rank(make_table(), C.DEFAULT_WEIGHTS, REFS)

    for col in (
        C.COL_R_SHORTAGE,
        C.COL_R_EXCESS,
        C.COL_R_COST,
    ):
        assert ranked[col].between(0, 1).all()


def test_rank_one_is_best():
    ranked = saw_rank(make_table(), C.DEFAULT_WEIGHTS, REFS)

    best = ranked.loc[ranked[C.COL_RANK] == 1].iloc[0]

    assert best[C.COL_Q] == 35


def test_input_is_not_modified():
    df = make_table()
    original = df.copy(deep=True)

    saw_rank(df, C.DEFAULT_WEIGHTS, REFS)

    pd.testing.assert_frame_equal(df, original)


def test_infeasible_rows_are_excluded():
    ranked = saw_rank(
        make_table(budget=60000),
        C.DEFAULT_WEIGHTS,
        REFS,
    )

    assert select_best(ranked) == 20

    for q in (25, 30, 35, 40):
        row = ranked[ranked[C.COL_Q] == q].iloc[0]

        assert math.isnan(row[C.COL_SCORE])
        assert math.isnan(row[C.COL_RANK])


def test_tie_goes_to_smaller_q():
    df = pd.DataFrame({
        C.COL_Q: [10, 5],
        C.COL_POSITION: [20, 15],
        C.COL_COST: [0, 0],
        C.COL_SHORTAGE: [1.0, 1.0],
        C.COL_EXCESS: [1.0, 1.0],
        C.COL_FEASIBLE: [True, True],
    })

    ranked = saw_rank(
        df,
        C.DEFAULT_WEIGHTS,
        {
            C.REF_UNITS: 20,
            C.REF_COST: 0,
        },
    )

    assert select_best(ranked) == 5


def test_weight_change_changes_recommendation():
    weights = {
        C.CRIT_SHORTAGE: 0.2,
        C.CRIT_EXCESS: 0.3,
        C.CRIT_COST: 0.5,
    }

    ranked = saw_rank(make_table(), weights, REFS)

    assert select_best(ranked) == 0
    assert score_of(ranked, 0) == pytest.approx(0.856)


def test_weights_must_sum_to_one():
    weights = {
        C.CRIT_SHORTAGE: 0.5,
        C.CRIT_EXCESS: 0.3,
        C.CRIT_COST: 0.3,
    }

    with pytest.raises(ValueError):
        saw_rank(make_table(), weights, REFS)


def test_negative_weight_rejected():
    weights = {
        C.CRIT_SHORTAGE: 1.2,
        C.CRIT_EXCESS: -0.4,
        C.CRIT_COST: 0.2,
    }

    with pytest.raises(ValueError):
        saw_rank(make_table(), weights, REFS)


def test_missing_column_rejected():
    df = make_table().drop(columns=[C.COL_EXCESS])

    with pytest.raises(ValueError):
        saw_rank(df, C.DEFAULT_WEIGHTS, REFS)


def test_no_feasible_row_rejected():
    df = make_table()
    df[C.COL_FEASIBLE] = False

    with pytest.raises(ValueError):
        saw_rank(df, C.DEFAULT_WEIGHTS, REFS)


def test_invalid_feasible_string_rejected():
    df = make_table()
    df[C.COL_FEASIBLE] = "False"

    with pytest.raises(ValueError):
        saw_rank(df, C.DEFAULT_WEIGHTS, REFS)


def test_negative_cost_rejected():
    df = make_table()
    df.loc[0, C.COL_COST] = -100

    with pytest.raises(ValueError):
        saw_rank(df, C.DEFAULT_WEIGHTS, REFS)


def test_nan_value_rejected():
    df = make_table()
    df.loc[0, C.COL_SHORTAGE] = float("nan")

    with pytest.raises(ValueError):
        saw_rank(df, C.DEFAULT_WEIGHTS, REFS)


def test_large_dataset_ranking():
    rows = [
        (q, q + 10, q * 3000, max(40 - q, 0), q * 0.5)
        for q in range(100)
    ]

    df = pd.DataFrame(
        rows,
        columns=[
            C.COL_Q,
            C.COL_POSITION,
            C.COL_COST,
            C.COL_SHORTAGE,
            C.COL_EXCESS,
        ],
    )

    df[C.COL_FEASIBLE] = True

    refs = {
        C.REF_UNITS: 100,
        C.REF_COST: 297000,
    }

    ranked = saw_rank(df, C.DEFAULT_WEIGHTS, refs)

    assert len(ranked) == 100
    assert ranked[C.COL_RANK].notna().sum() == 100

    ranks = sorted(ranked[C.COL_RANK].astype(int).tolist())

    assert ranks == list(range(1, 101))
    assert isinstance(select_best(ranked), int)
