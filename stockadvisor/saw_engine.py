!pwd
!ls

import os

for root, dirs, files in os.walk('/content'):
    print(root, files)

import zipfile
import os

zip_path = '/content/stockadvisor-main.zip'

with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall('/content/')

print("bisa ya")

%%writefile /content/stockadvisor-main/stockadvisor/saw_engine.py
import math
import pandas as pd
import config


def _validate_saw_inputs(df, weights, refs):
    if not isinstance(df, pd.DataFrame):
        raise ValueError("df must be a pandas DataFrame.")

    if refs is None or not isinstance(refs, dict):
        raise ValueError("refs must be provided.")

    for ref_key in (config.REF_UNITS, config.REF_COST):
        if ref_key not in refs:
            raise ValueError(f"Missing reference key: {ref_key}")
        val = refs[ref_key]
        if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
            raise ValueError(f"Invalid reference value for {ref_key}")

    units_ref = float(refs[config.REF_UNITS])
    cost_ref = float(refs[config.REF_COST])
    if units_ref <= 0:
        raise ValueError(f"{config.REF_UNITS} must be positive.")
    if cost_ref < 0:
        raise ValueError(f"{config.REF_COST} must be non-negative.")

    if not isinstance(weights, dict):
        raise ValueError("weights must be provided.")

    weight_keys = (
        config.CRIT_SHORTAGE,
        config.CRIT_EXCESS,
        config.CRIT_COST,
    )
    for key in weight_keys:
        if key not in weights:
            raise ValueError(f"Missing weight key: {key}")
        w = weights[key]
        if isinstance(w, bool) or not isinstance(w, (int, float)) or not math.isfinite(w):
            raise ValueError(f"Invalid weight value for {key}")
        if w < 0:
            raise ValueError(f"Weight {key} cannot be negative.")

    if abs(sum(float(weights[k]) for k in weight_keys) - 1.0) > 1e-9:
        raise ValueError("Weights must sum to 1.0.")

    required_cols = (
        config.COL_Q,
        config.COL_COST,
        config.COL_SHORTAGE,
        config.COL_EXCESS,
        config.COL_FEASIBLE,
    )
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    feasible_mask = df[config.COL_FEASIBLE].fillna(False).astype(bool)
    if not feasible_mask.any():
        raise ValueError("At least one feasible row is required.")

    return units_ref, cost_ref, feasible_mask


def saw_rank(df, weights=config.DEFAULT_WEIGHTS, refs=None):
    units_ref, cost_ref, feasible_mask = _validate_saw_inputs(df, weights, refs)

    out = df.copy()
    out[config.COL_FEASIBLE] = feasible_mask

    w_s = float(weights[config.CRIT_SHORTAGE])
    w_x = float(weights[config.CRIT_EXCESS])
    w_c = float(weights[config.CRIT_COST])

    out[config.COL_R_SHORTAGE] = 1.0 - (out[config.COL_SHORTAGE].astype(float) / units_ref)
    out[config.COL_R_EXCESS] = 1.0 - (out[config.COL_EXCESS].astype(float) / units_ref)

    if cost_ref == 0.0:
        out[config.COL_R_COST] = 1.0
    else:
        out[config.COL_R_COST] = 1.0 - (out[config.COL_COST].astype(float) / cost_ref)

    score = (
        w_s * out[config.COL_R_SHORTAGE]
        + w_x * out[config.COL_R_EXCESS]
        + w_c * out[config.COL_R_COST]
    )
    out[config.COL_SCORE] = score.where(feasible_mask, other=float("nan"))

    out[config.COL_RANK] = float("nan")
    tol = getattr(config, "TIE_TOLERANCE", 1e-9)
    decimals = max(0, int(round(-math.log10(tol)))) if tol > 0 else 9

    feasible_df = out[feasible_mask].copy()
    feasible_df["_tie_key"] = feasible_df[config.COL_SCORE].round(decimals)
    ordered_idx = feasible_df.sort_values(
        by=["_tie_key", config.COL_Q],
        ascending=[False, True],
        kind="mergesort",
    ).index

    for rank_val, idx in enumerate(ordered_idx, start=1):
        out.loc[idx, config.COL_RANK] = rank_val

    return out


def select_best(ranked_df):
    if not isinstance(ranked_df, pd.DataFrame):
        raise ValueError("ranked_df must be a pandas DataFrame.")
    for col in (config.COL_RANK, config.COL_Q):
        if col not in ranked_df.columns:
            raise ValueError(f"Missing required column: {col}")

    top_rows = ranked_df[ranked_df[config.COL_RANK] == 1]
    if top_rows.empty:
        raise ValueError("No row with rank 1 found.")

    if config.COL_SCORE in top_rows.columns:
        tol = getattr(config, "TIE_TOLERANCE", 1e-9)
        max_score = top_rows[config.COL_SCORE].max()
        tied_rows = top_rows[(max_score - top_rows[config.COL_SCORE]).abs() <= tol]
        if not tied_rows.empty:
            return int(tied_rows.sort_values(by=config.COL_Q, ascending=True).iloc[0][config.COL_Q])

    return int(top_rows.sort_values(by=config.COL_Q, ascending=True).iloc[0][config.COL_Q])


import os
os.makedirs('tests', exist_ok=True)

with open('tests/test_saw.py', 'w') as f:
    f.write('''import sys
sys.path.append('/content/stockadvisor-main/stockadvisor')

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

EXTRA_ROWS = [  # q, position, cost, ES, EX (100 rows)
    (0, 10, 0, 40.0, 0.0), (1, 11, 3000, 39.0, 0.0), (2, 12, 6000, 38.0, 0.0), (3, 13, 9000, 37.0, 0.0),
    (4, 14, 12000, 36.0, 0.0), (5, 15, 15000, 35.0, 0.0), (6, 16, 18000, 34.0, 0.0), (7, 17, 21000, 33.0, 0.0),
    (8, 18, 24000, 32.0, 0.0), (9, 19, 27000, 31.0, 0.0), (10, 20, 30000, 30.0, 0.0), (11, 21, 33000, 29.0, 0.0),
    (12, 22, 36000, 28.0, 0.0), (13, 23, 39000, 27.0, 0.0), (14, 24, 42000, 26.0, 0.0), (15, 25, 45000, 25.0, 0.0),
    (16, 26, 48000, 24.0, 0.0), (17, 27, 51000, 23.0, 0.0), (18, 28, 54000, 22.0, 0.0), (19, 29, 57000, 21.0, 0.0),
    (20, 30, 60000, 20.0, 0.0), (21, 31, 63000, 19.0, 0.0), (22, 32, 66000, 18.0, 0.0), (23, 33, 69000, 17.0, 0.0),
    (24, 34, 72000, 16.0, 0.0), (25, 35, 75000, 15.0, 0.0), (26, 36, 78000, 14.1, 0.1), (27, 37, 81000, 13.2, 0.2),
    (28, 38, 84000, 12.3, 0.3), (29, 39, 87000, 11.4, 0.4), (30, 40, 90000, 10.5, 0.5), (31, 41, 93000, 9.7, 0.7),
    (32, 42, 96000, 8.9, 0.9), (33, 43, 99000, 8.1, 1.1), (34, 44, 102000, 7.3, 1.3), (35, 45, 105000, 6.5, 1.5),
    (36, 46, 108000, 5.8, 1.8), (37, 47, 111000, 5.1, 2.1), (38, 48, 114000, 4.4, 2.4), (39, 49, 117000, 3.7, 2.7),
    (40, 50, 120000, 3.0, 3.0), (41, 51, 123000, 2.4, 3.4), (42, 52, 126000, 1.8, 3.8), (43, 53, 129000, 1.2, 4.2),
    (44, 54, 132000, 0.6, 4.6), (45, 55, 135000, 0.0, 5.0), (46, 56, 138000, 0.0, 5.6), (47, 57, 141000, 0.0, 6.2),
    (48, 58, 144000, 0.0, 6.8), (49, 59, 147000, 0.0, 7.4), (50, 60, 150000, 0.0, 8.0), (51, 61, 153000, 0.0, 8.7),
    (52, 62, 156000, 0.0, 9.4), (53, 63, 159000, 0.0, 10.1), (54, 64, 162000, 0.0, 10.8), (55, 65, 165000, 0.0, 11.5),
    (56, 66, 168000, 0.0, 12.3), (57, 67, 171000, 0.0, 13.1), (58, 68, 174000, 0.0, 13.9), (59, 69, 177000, 0.0, 14.7),
    (60, 70, 180000, 0.0, 15.5), (61, 71, 183000, 0.0, 16.4), (62, 72, 186000, 0.0, 17.3), (63, 73, 189000, 0.0, 18.2),
    (64, 74, 192000, 0.0, 19.1), (65, 75, 195000, 0.0, 20.0), (66, 76, 198000, 0.0, 21.0), (67, 77, 201000, 0.0, 22.0),
    (68, 78, 204000, 0.0, 23.0), (69, 79, 207000, 0.0, 24.0), (70, 80, 210000, 0.0, 25.0), (71, 81, 213000, 0.0, 26.1),
    (72, 82, 216000, 0.0, 27.2), (73, 83, 219000, 0.0, 28.3), (74, 84, 222000, 0.0, 29.4), (75, 85, 225000, 0.0, 30.5),
    (76, 86, 228000, 0.0, 31.7), (77, 87, 231000, 0.0, 32.9), (78, 88, 234000, 0.0, 34.1), (79, 89, 237000, 0.0, 35.3),
    (80, 90, 240000, 0.0, 36.5), (81, 91, 243000, 0.0, 37.8), (82, 92, 246000, 0.0, 39.1), (83, 93, 249000, 0.0, 40.4),
    (84, 94, 252000, 0.0, 41.7), (85, 95, 255000, 0.0, 43.0), (86, 96, 258000, 0.0, 44.4), (87, 97, 261000, 0.0, 45.8),
    (88, 98, 264000, 0.0, 47.2), (89, 99, 267000, 0.0, 48.6), (90, 100, 270000, 0.0, 50.0), (91, 101, 273000, 0.0, 51.5),
    (92, 102, 276000, 0.0, 53.0), (93, 103, 279000, 0.0, 54.5), (94, 104, 282000, 0.0, 56.0), (95, 105, 285000, 0.0, 57.5),
    (96, 106, 288000, 0.0, 59.1), (97, 107, 291000, 0.0, 60.7), (98, 108, 294000, 0.0, 62.3), (99, 109, 297000, 0.0, 64.0),
]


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


def test_hundred_extra_rows_ranking():
    assert len(EXTRA_ROWS) == 100
    extra_df = pd.DataFrame(
        EXTRA_ROWS,
        columns=[C.COL_Q, C.COL_POSITION, C.COL_COST, C.COL_SHORTAGE, C.COL_EXCESS],
    )
    df = pd.concat([table(budget=500000), extra_df], ignore_index=True)
    df[C.COL_FEASIBLE] = df[C.COL_COST] <= 500000

    ranked = saw_rank(df, C.DEFAULT_WEIGHTS, REFS)
    assert len(ranked) == len(df)
    assert ranked[C.COL_RANK].notna().sum() == len(df)
    assert sorted(ranked[C.COL_RANK].astype(int).tolist()) == list(range(1, len(df) + 1))
    assert isinstance(select_best(ranked), int)
''')
print("File tests/test_saw.py successfully written.")


!pytest -v tests/test_saw.py


import sys
sys.path.append('/content/stockadvisor-main/stockadvisor')

import pandas as pd
import config
from saw_engine import saw_rank, select_best

REFS = {config.REF_UNITS: 50, config.REF_COST: 120000}

ROWS = [  # q, position, cost, ES, EX
    (0, 10, 0, 36.0, 0.0), (5, 15, 15000, 31.0, 0.0), (10, 20, 30000, 26.0, 0.0),
    (15, 25, 45000, 21.0, 0.0), (20, 30, 60000, 16.0, 0.0), (25, 35, 75000, 11.2, 0.2),
    (30, 40, 90000, 7.2, 1.2), (35, 45, 105000, 3.2, 2.2), (40, 50, 120000, 0.0, 4.0),
]

EXTRA_ROWS = [  # q, position, cost, ES, EX (100 rows)
    (0, 10, 0, 40.0, 0.0), (1, 11, 3000, 39.0, 0.0), (2, 12, 6000, 38.0, 0.0), (3, 13, 9000, 37.0, 0.0),
    (4, 14, 12000, 36.0, 0.0), (5, 15, 15000, 35.0, 0.0), (6, 16, 18000, 34.0, 0.0), (7, 17, 21000, 33.0, 0.0),
    (8, 18, 24000, 32.0, 0.0), (9, 19, 27000, 31.0, 0.0), (10, 20, 30000, 30.0, 0.0), (11, 21, 33000, 29.0, 0.0),
    (12, 22, 36000, 28.0, 0.0), (13, 23, 39000, 27.0, 0.0), (14, 24, 42000, 26.0, 0.0), (15, 25, 45000, 25.0, 0.0),
    (16, 26, 48000, 24.0, 0.0), (17, 27, 51000, 23.0, 0.0), (18, 28, 54000, 22.0, 0.0), (19, 29, 57000, 21.0, 0.0),
    (20, 30, 60000, 20.0, 0.0), (21, 31, 63000, 19.0, 0.0), (22, 32, 66000, 18.0, 0.0), (23, 33, 69000, 17.0, 0.0),
    (24, 34, 72000, 16.0, 0.0), (25, 35, 75000, 15.0, 0.0), (26, 36, 78000, 14.1, 0.1), (27, 37, 81000, 13.2, 0.2),
    (28, 38, 84000, 12.3, 0.3), (29, 39, 87000, 11.4, 0.4), (30, 40, 90000, 10.5, 0.5), (31, 41, 93000, 9.7, 0.7),
    (32, 42, 96000, 8.9, 0.9), (33, 43, 99000, 8.1, 1.1), (34, 44, 102000, 7.3, 1.3), (35, 45, 105000, 6.5, 1.5),
    (36, 46, 108000, 5.8, 1.8), (37, 47, 111000, 5.1, 2.1), (38, 48, 114000, 4.4, 2.4), (39, 49, 117000, 3.7, 2.7),
    (40, 50, 120000, 3.0, 3.0), (41, 51, 123000, 2.4, 3.4), (42, 52, 126000, 1.8, 3.8), (43, 53, 129000, 1.2, 4.2),
    (44, 54, 132000, 0.6, 4.6), (45, 55, 135000, 0.0, 5.0), (46, 56, 138000, 0.0, 5.6), (47, 57, 141000, 0.0, 6.2),
    (48, 58, 144000, 0.0, 6.8), (49, 59, 147000, 0.0, 7.4), (50, 60, 150000, 0.0, 8.0), (51, 61, 153000, 0.0, 8.7),
    (52, 62, 156000, 0.0, 9.4), (53, 63, 159000, 0.0, 10.1), (54, 64, 162000, 0.0, 10.8), (55, 65, 165000, 0.0, 11.5),
    (56, 66, 168000, 0.0, 12.3), (57, 67, 171000, 0.0, 13.1), (58, 68, 174000, 0.0, 13.9), (59, 69, 177000, 0.0, 14.7),
    (60, 70, 180000, 0.0, 15.5), (61, 71, 183000, 0.0, 16.4), (62, 72, 186000, 0.0, 17.3), (63, 73, 189000, 0.0, 18.2),
    (64, 74, 192000, 0.0, 19.1), (65, 75, 195000, 0.0, 20.0), (66, 76, 198000, 0.0, 21.0), (67, 77, 201000, 0.0, 22.0),
    (68, 78, 204000, 0.0, 23.0), (69, 79, 207000, 0.0, 24.0), (70, 80, 210000, 0.0, 25.0), (71, 81, 213000, 0.0, 26.1),
    (72, 82, 216000, 0.0, 27.2), (73, 83, 219000, 0.0, 28.3), (74, 84, 222000, 0.0, 29.4), (75, 85, 225000, 0.0, 30.5),
    (76, 86, 228000, 0.0, 31.7), (77, 87, 231000, 0.0, 32.9), (78, 88, 234000, 0.0, 34.1), (79, 89, 237000, 0.0, 35.3),
    (80, 90, 240000, 0.0, 36.5), (81, 91, 243000, 0.0, 37.8), (82, 92, 246000, 0.0, 39.1), (83, 93, 249000, 0.0, 40.4),
    (84, 94, 252000, 0.0, 41.7), (85, 95, 255000, 0.0, 43.0), (86, 96, 258000, 0.0, 44.4), (87, 97, 261000, 0.0, 45.8),
    (88, 98, 264000, 0.0, 47.2), (89, 99, 267000, 0.0, 48.6), (90, 100, 270000, 0.0, 50.0), (91, 101, 273000, 0.0, 51.5),
    (92, 102, 276000, 0.0, 53.0), (93, 103, 279000, 0.0, 54.5), (94, 104, 282000, 0.0, 56.0), (95, 105, 285000, 0.0, 57.5),
    (96, 106, 288000, 0.0, 59.1), (97, 107, 291000, 0.0, 60.7), (98, 108, 294000, 0.0, 62.3), (99, 109, 297000, 0.0, 64.0),
]

cols = [config.COL_Q, config.COL_POSITION, config.COL_COST, config.COL_SHORTAGE, config.COL_EXCESS]
df = pd.concat([pd.DataFrame(ROWS, columns=cols), pd.DataFrame(EXTRA_ROWS, columns=cols)], ignore_index=True)
df[config.COL_FEASIBLE] = df[config.COL_COST] <= 500000

ranked = saw_rank(df, config.DEFAULT_WEIGHTS, REFS)

print("Best q:", select_best(ranked))
print("Total rows:", len(ranked), "| Feasible:", ranked[config.COL_FEASIBLE].sum())
print("Top 5 ranking:")
display(
    ranked.sort_values(config.COL_RANK).head(5)[
        [config.COL_Q, config.COL_COST, config.COL_SHORTAGE, config.COL_EXCESS, config.COL_SCORE, config.COL_RANK]
    ]
)


