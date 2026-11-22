"""Demand scenario: turn history + P(H|E) into a two-point demand distribution.

Owner: Member 3. Tests: tests/test_demand.py

Why this module exists: a probability of "high demand" alone does not tell us
how many units customers will want. We define two concrete demand levels from
the shop's own baseline weeks:

    m   = median(baseline)
    D_L = round_half_up( mean of baseline weeks <= m )
    D_H = round_half_up( mean of baseline weeks >  m )

and then say: next week demand is D_H with probability P(H|E), otherwise D_L.

Reference note: Spam_detection_RFT cell 40 fits the vectorizer on TRAIN data
only. Same rule here: levels use the baseline weeks only, never the evidence
week, so the evidence does not leak into the definition of "normal".
"""

import math
from statistics import median


def round_half_up(x):
    """Round 33.5 -> 34 and 49.25 -> 49 (Python's round() would give 34 and 49
    here, but round(32.5) == 32, which surprises people). Use this everywhere."""
    return math.floor(x + 0.5)


def demand_levels(baseline):
    """Compute the low and high demand levels from baseline weeks.

    Args:
        baseline: list[int] of past weekly sales (evidence week excluded).

    Returns:
        dict with keys "median" (float), "d_low" (int), "d_high" (int).
        If every baseline value is equal (no week is above the median),
        d_low = d_high = round_half_up(median).

    Raises:
        ValueError: empty baseline.

    Example: demand_levels([30, 48, 35, 52, 33, 50, 36, 47])
        -> {"median": 41.5, "d_low": 34, "d_high": 49}
    """
    raise NotImplementedError("Member 3: implement demand_levels")


def scenario_probs(p_high):
    """Return {"low": 1 - p_high, "high": p_high}.

    Raises:
        ValueError: p_high outside [0, 1].
    """
    raise NotImplementedError("Member 3: implement scenario_probs")


_ = median  # remove once used
