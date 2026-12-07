import math
import numbers

import pandas as pd
import config


def _validate_saw_inputs(df, weights, refs):
    """Validate all inputs required by the SAW calculation."""

    if not isinstance(df, pd.DataFrame):
        raise ValueError("df must be a pandas DataFrame.")

    if df.empty:
        raise ValueError("df cannot be empty.")

    if not isinstance(refs, dict):
        raise ValueError("refs must be provided as a dictionary.")

    required_refs = (config.REF_UNITS, config.REF_COST)

    for key in required_refs:
        if key not in refs:
            raise ValueError(f"Missing reference key: {key}")

        value = refs[key]

        if (
            isinstance(value, bool)
            or not isinstance(value, numbers.Real)
            or not math.isfinite(float(value))
        ):
            raise ValueError(f"Invalid reference value: {key}")

    units_ref = float(refs[config.REF_UNITS])
    cost_ref = float(refs[config.REF_COST])

    if units_ref <= 0:
        raise ValueError("units reference must be positive.")

    if cost_ref < 0:
        raise ValueError("cost reference cannot be negative.")

    if not isinstance(weights, dict):
        raise ValueError("weights must be provided as a dictionary.")

    weight_keys = (
        config.CRIT_SHORTAGE,
        config.CRIT_EXCESS,
        config.CRIT_COST,
    )

    for key in weight_keys:
        if key not in weights:
            raise ValueError(f"Missing weight key: {key}")

        value = weights[key]

        if (
            isinstance(value, bool)
            or not isinstance(value, numbers.Real)
            or not math.isfinite(float(value))
        ):
            raise ValueError(f"Invalid weight: {key}")

        if value < 0:
            raise ValueError(f"Weight {key} cannot be negative.")

    weight_sum = sum(float(weights[key]) for key in weight_keys)

    if not math.isclose(weight_sum, 1.0, abs_tol=config.WEIGHT_TOLERANCE):
        raise ValueError("Weights must sum to 1.0.")

    required_cols = (
        config.COL_Q,
        config.COL_COST,
        config.COL_SHORTAGE,
        config.COL_EXCESS,
        config.COL_FEASIBLE,
    )

    missing = [col for col in required_cols if col not in df.columns]

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    # Validate numeric criteria.
    numeric_cols = (
        config.COL_Q,
        config.COL_COST,
        config.COL_SHORTAGE,
        config.COL_EXCESS,
    )

    for col in numeric_cols:
        values = pd.to_numeric(df[col], errors="coerce")

        if values.isna().any():
            raise ValueError(f"Column {col} contains invalid numeric values.")

        if not values.map(lambda x: math.isfinite(float(x))).all():
            raise ValueError(f"Column {col} contains non-finite values.")

        if (values < 0).any():
            raise ValueError(f"Column {col} cannot contain negative values.")

    # Feasibility must contain actual boolean values.
    feasible_values = []

    for value in df[config.COL_FEASIBLE]:
        if pd.isna(value):
            feasible_values.append(False)
        elif isinstance(value, bool) or type(value).__name__ in ("bool_", "bool"):
            feasible_values.append(bool(value))
        else:
            raise ValueError("Feasibility column must contain boolean values.")

    feasible_mask = pd.Series(feasible_values, index=df.index)

    if not feasible_mask.any():
        raise ValueError("At least one feasible row is required.")

    return units_ref, cost_ref, feasible_mask


def _assign_ranks(out, tolerance):
    """Rank alternatives using score tolerance and smaller q as tie-break."""

    feasible = out[out[config.COL_FEASIBLE]].copy()

    feasible = feasible.sort_values(
        by=config.COL_SCORE,
        ascending=False,
        kind="mergesort",
    )

    ordered_indices = []
    current_group = []
    group_max_score = None

    for idx, row in feasible.iterrows():
        score = float(row[config.COL_SCORE])

        if group_max_score is None:
            group_max_score = score
            current_group = [idx]

        elif abs(group_max_score - score) <= tolerance:
            current_group.append(idx)

        else:
            current_group.sort(
                key=lambda i: (out.at[i, config.COL_Q], i)
            )
            ordered_indices.extend(current_group)

            group_max_score = score
            current_group = [idx]

    if current_group:
        current_group.sort(
            key=lambda i: (out.at[i, config.COL_Q], i)
        )
        ordered_indices.extend(current_group)

    for rank, idx in enumerate(ordered_indices, start=1):
        out.at[idx, config.COL_RANK] = rank

    return out


def saw_rank(df, weights=None, refs=None, tie_tolerance=None):
    """
    Calculate SAW preference scores and rank feasible alternatives.

    All criteria are cost criteria:
    lower shortage, excess, and cost produce higher ratings.
    """

    if weights is None:
        weights = config.DEFAULT_WEIGHTS

    if tie_tolerance is None:
        tie_tolerance = config.TIE_TOLERANCE

    units_ref, cost_ref, feasible_mask = _validate_saw_inputs(
        df, weights, refs
    )

    out = df.copy().reset_index(drop=True)
    feasible_mask = feasible_mask.reset_index(drop=True)

    out[config.COL_FEASIBLE] = feasible_mask

    w_s = float(weights[config.CRIT_SHORTAGE])
    w_x = float(weights[config.CRIT_EXCESS])
    w_c = float(weights[config.CRIT_COST])

    # Reference-scale normalization.
    out[config.COL_R_SHORTAGE] = (
        1.0 - out[config.COL_SHORTAGE].astype(float) / units_ref
    )

    out[config.COL_R_EXCESS] = (
        1.0 - out[config.COL_EXCESS].astype(float) / units_ref
    )

    if cost_ref == 0:
        out[config.COL_R_COST] = 1.0
    else:
        out[config.COL_R_COST] = (
            1.0 - out[config.COL_COST].astype(float) / cost_ref
        )

    # Weighted SAW score.
    out[config.COL_SCORE] = (
        w_s * out[config.COL_R_SHORTAGE]
        + w_x * out[config.COL_R_EXCESS]
        + w_c * out[config.COL_R_COST]
    )

    # Infeasible alternatives are excluded from ranking.
    out.loc[~feasible_mask, config.COL_SCORE] = float("nan")

    out[config.COL_RANK] = float("nan")

    out = _assign_ranks(out, tie_tolerance)

    return out


def select_best(ranked_df):
    """Return the recommended order quantity (q)."""

    if not isinstance(ranked_df, pd.DataFrame):
        raise ValueError("ranked_df must be a pandas DataFrame.")

    required_cols = (config.COL_RANK, config.COL_Q)

    for col in required_cols:
        if col not in ranked_df.columns:
            raise ValueError(f"Missing required column: {col}")

    best_rows = ranked_df[
        ranked_df[config.COL_RANK] == 1
    ]

    if best_rows.empty:
        raise ValueError("No ranked alternative found.")

    best_q = best_rows.sort_values(
        by=config.COL_Q,
        ascending=True,
    ).iloc[0][config.COL_Q]

    if float(best_q).is_integer():
        return int(best_q)

    return best_q
