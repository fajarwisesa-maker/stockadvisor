"""Simple Additive Weighting (SAW): rank feasible order quantities.

Owner: Member 4. Tests: tests/test_saw.py

All three criteria are COST criteria (lower is better). Ratings use FIXED
reference scales so they are always in [0, 1]:

    r_shortage = 1 - ES / U          U     = refs["units"] = current_stock + q_max
    r_excess   = 1 - EX / U          (same U -> 1 unit short and 1 unit extra
                                      are on the same scale; weights decide)
    r_cost     = 1 - C  / C_ref      C_ref = refs["cost"]  = unit_price * q_max
                                     (if C_ref == 0, r_cost = 1)

    score = w_shortage * r_shortage + w_excess * r_excess + w_cost * r_cost

Why not the textbook formulas?
* cost-type `min / x` divides by zero when the best value is 0
  (cost of q = 0, shortage of a large q).
* min-max `(max - x) / (max - min)` stretches tiny differences: in the worked
  example it picks q = 25 whether P(H) is 0.80 or 0.17, so Bayes would stop
  mattering. Fixed references also mean that removing infeasible rows never
  changes the other rows' scores (no rank reversal).

Budget is a hard constraint (column "feasible"), NOT a criterion, so it is
not counted twice.

Reference note: CIFAR cells 25 -> 26 compute the confusion matrix first and
plot it afterwards. This module only computes; app.py draws.
"""

import config


def saw_rank(df, weights=config.DEFAULT_WEIGHTS, refs=None):
    """Add rating, score and rank columns to the alternatives table.

    Args:
        df: DataFrame from inventory.evaluate_candidates().
        weights: {config.CRIT_SHORTAGE: w1, config.CRIT_EXCESS: w2,
                  config.CRIT_COST: w3}; each >= 0, sum == 1 (tol 1e-9).
        refs: {config.REF_UNITS: U, config.REF_COST: C_ref}.

    Returns:
        A COPY of df with extra columns COL_R_SHORTAGE, COL_R_EXCESS,
        COL_R_COST, COL_SCORE, COL_RANK.
        Infeasible rows: ratings may be filled, but COL_SCORE and COL_RANK are
        NaN (shown as "-" in the app). Feasible rows: rank 1 = best.
        Ties (|score difference| < config.TIE_TOLERANCE) are ranked by
        smaller q first.

    Raises:
        ValueError: weights do not sum to 1, a weight is negative, a required
                    column is missing, refs missing, or no row is feasible.
    """
    raise NotImplementedError("Member 4: implement saw_rank")


def select_best(ranked_df):
    """Return the q (int) with rank 1.

    Tie-break: among rows whose score is within config.TIE_TOLERANCE of the
    best score, return the SMALLEST q (less cash committed, owner can top up).
    """
    raise NotImplementedError("Member 4: implement select_best")
