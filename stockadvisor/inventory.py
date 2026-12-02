"""Inventory consequences of each candidate order quantity.

Owner: Member 3. Tests: tests/test_inventory.py

For each candidate q (multiples of the pack size):

    position P   = current_stock + q
    cost C(q)    = q * unit_price                                   [Rp]
    ES(q) = p_low * max(0, D_L - P) + p_high * max(0, D_H - P)      [units]
    EX(q) = p_low * max(0, P - D_L) + p_high * max(0, P - D_H)      [units]
    feasible     = C(q) <= budget

Reference note: Spam_detection_RFT cells 7-15 and 34 write one small
function per step and store each result as a NEW DataFrame column
(`data["body_len"] = data["body_text"].apply(...)`). Do the same here:
one helper per quantity, one column per helper, so every number in the
app can be traced to one function.
"""

import math

import pandas as pd

import config


def generate_candidates(current_stock, d_high, step=config.DEFAULT_PACK_SIZE):
    """Return candidate order quantities [0, step, 2*step, ..., q_max].

    q_max = max(step, ceil((d_high - current_stock) / step) * step)

    Ordering more than q_max is never useful: it adds cost and excess without
    reducing shortage. At least {0, step} is always returned.

    Raises:
        ValueError: current_stock < 0 or step < 1.

    Example: generate_candidates(10, 49, 5) -> [0, 5, 10, ..., 40]
    """
    if current_stock < 0 or step < 1:
        raise ValueError("current_stock must be >= 0 and step >= 1")
    q_max = max(step, math.ceil((d_high - current_stock) / step) * step)
    return list(range(0, q_max + 1, step))


def expected_shortage(position, d_low, d_high, p_low, p_high):
    """ES = p_low * max(0, d_low - position) + p_high * max(0, d_high - position)."""
    return p_low * max(0, d_low - position) + p_high * max(0, d_high - position)


def expected_excess(position, d_low, d_high, p_low, p_high):
    """EX = p_low * max(0, position - d_low) + p_high * max(0, position - d_high)."""
    return p_low * max(0, position - d_low) + p_high * max(0, position - d_high)


def evaluate_candidates(candidates, current_stock, unit_price, budget, levels, probs):
    """Build the alternatives table.

    Args:
        candidates: list[int] from generate_candidates().
        current_stock: int >= 0.
        unit_price: float > 0.
        budget: float >= 0.
        levels: dict from demand_model.demand_levels() ("d_low", "d_high").
        probs: dict from demand_model.scenario_probs() ("low", "high").

    Returns:
        pandas.DataFrame, one row per candidate (INCLUDING infeasible ones),
        columns exactly: config.COL_Q, COL_POSITION, COL_COST, COL_SHORTAGE,
        COL_EXCESS, COL_FEASIBLE.

    Raises:
        ValueError: current_stock < 0, unit_price <= 0, budget < 0.
    """
    if current_stock < 0 or unit_price <= 0 or budget < 0:
        raise ValueError("stock and budget must be >= 0, unit_price must be > 0")

    d_low, d_high = levels["d_low"], levels["d_high"]
    p_low, p_high = probs["low"], probs["high"]

    df = pd.DataFrame({config.COL_Q: candidates})
    df[config.COL_POSITION] = current_stock + df[config.COL_Q]
    df[config.COL_COST] = df[config.COL_Q] * unit_price
    df[config.COL_SHORTAGE] = df[config.COL_POSITION].apply(
        lambda pos: expected_shortage(pos, d_low, d_high, p_low, p_high))
    df[config.COL_EXCESS] = df[config.COL_POSITION].apply(
        lambda pos: expected_excess(pos, d_low, d_high, p_low, p_high))
    df[config.COL_FEASIBLE] = df[config.COL_COST] <= budget
    return df
