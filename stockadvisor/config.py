"""Shared constants and default parameters for StockAdvisor.

Owner: Member 1 (Requirements & Data). Changes to the KEYS below are
"contract changes" and need approval from Member 5 and Member 6.

Every value marked ASSUMPTION is illustrative. It is NOT a measured
real-world fact and must be labelled as an assumption in the app and report.

Pattern from Brain_Tumor_Classification cell 5: keep constants in one block
at the top instead of scattering magic numbers through the code.
"""

# ---------------------------------------------------------------------------
# Evidence categories (fixed label list, like CIFAR cell 3 `labels = [...]`)
# ---------------------------------------------------------------------------
EVIDENCE_LOW = "low"
EVIDENCE_NORMAL = "normal"
EVIDENCE_HIGH = "high"
EVIDENCE_CLASSES = [EVIDENCE_LOW, EVIDENCE_NORMAL, EVIDENCE_HIGH]

# Demand states
STATE_HIGH = "high"   # H: next week looks like the upper half of past weeks
STATE_LOW = "low"     # L: next week looks like the lower half of past weeks

# ---------------------------------------------------------------------------
# Bayesian parameters
# ---------------------------------------------------------------------------
# Prior P(H) = 0.5. Justification: H/L are defined by a median split of past
# weeks, so a random past week is equally likely to be in either half.
# The owner may override it for known events (payday, Ramadan) -> ASSUMPTION.
DEFAULT_PRIOR_HIGH = 0.5

# Evidence thresholds on ratio = latest week / median(baseline weeks).
LOW_RATIO = 0.8    # ASSUMPTION: below 80% of usual -> "low"
HIGH_RATIO = 1.2   # ASSUMPTION: above 120% of usual -> "high"

# Likelihood table P(evidence | state). Each row must sum to 1.
# ASSUMPTION: encodes "a high week tends to be followed by a high week".
DEFAULT_LIKELIHOODS = {
    STATE_HIGH: {EVIDENCE_LOW: 0.10, EVIDENCE_NORMAL: 0.30, EVIDENCE_HIGH: 0.60},
    STATE_LOW:  {EVIDENCE_LOW: 0.50, EVIDENCE_NORMAL: 0.35, EVIDENCE_HIGH: 0.15},
}

# ---------------------------------------------------------------------------
# Inventory parameters
# ---------------------------------------------------------------------------
DEFAULT_PACK_SIZE = 5     # ASSUMPTION: units are bought in multiples of 5
MIN_WEEKS = 5             # at least 4 baseline weeks + 1 evidence week

# ---------------------------------------------------------------------------
# SAW parameters (all three criteria are COST criteria: lower is better)
# ---------------------------------------------------------------------------
CRIT_SHORTAGE = "shortage"
CRIT_EXCESS = "excess"
CRIT_COST = "cost"

# ASSUMPTION: weights chosen by the team, must sum to 1.
#   shortage 0.5 -> running out sends customers to the next warung
#   excess   0.3 -> leftover stock ties up cash and may expire
#   cost     0.2 -> cash matters, but the budget is already a hard constraint
DEFAULT_WEIGHTS = {CRIT_SHORTAGE: 0.5, CRIT_EXCESS: 0.3, CRIT_COST: 0.2}

WEIGHT_TOLERANCE = 1e-9   # weights must sum to 1 within this tolerance
TIE_TOLERANCE = 1e-9      # scores closer than this are a tie -> smaller q wins

# Reference-scale keys passed to saw_engine.saw_rank(refs=...)
REF_UNITS = "units"   # U = current_stock + q_max (same scale for shortage & excess)
REF_COST = "cost"     # C_ref = unit_price * q_max

# ---------------------------------------------------------------------------
# DataFrame column names (frozen so modules cannot drift apart)
# ---------------------------------------------------------------------------
COL_Q = "q"
COL_POSITION = "position"
COL_COST = "cost"
COL_SHORTAGE = "exp_shortage"
COL_EXCESS = "exp_excess"
COL_FEASIBLE = "feasible"
COL_R_SHORTAGE = "r_shortage"
COL_R_EXCESS = "r_excess"
COL_R_COST = "r_cost"
COL_SCORE = "score"
COL_RANK = "rank"

# ---------------------------------------------------------------------------
# Default parameter bundle used by pipeline.recommend(params=None)
# ---------------------------------------------------------------------------
DEFAULT_PARAMS = {
    "prior_high": DEFAULT_PRIOR_HIGH,
    "low_ratio": LOW_RATIO,
    "high_ratio": HIGH_RATIO,
    "likelihoods": DEFAULT_LIKELIHOODS,
    "weights": DEFAULT_WEIGHTS,
}

# Shown in the app's "Assumptions" expander and in the report.
ASSUMPTIONS = [
    "Restocking happens once per week; the order arrives before the week starts (lead time 0).",
    "Demand that cannot be served is lost, not back-ordered.",
    "Next week's demand is one of two levels (low or high), taken from this shop's own history.",
    "Only the most recent week is used as Bayesian evidence.",
    "Evidence thresholds (0.8 / 1.2), the likelihood table, prior and SAW weights are illustrative team assumptions.",
    "Each product is decided separately with its own budget.",
    "A mathematically correct calculation does not prove the probabilities are accurate in real life.",
]
