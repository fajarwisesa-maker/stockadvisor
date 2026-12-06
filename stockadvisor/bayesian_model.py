"""Bayesian reasoning: P(high demand next week | last week's sales).

Owner: Member 2. Tests: tests/test_bayes.py

Idea in plain words
-------------------
1. Look at the usual weekly sales (median of the baseline weeks).
2. Compare last week with "usual" -> classify it as low / normal / high.
3. Start from a prior belief P(H) and update it with Bayes' theorem:

       P(H | E) = P(E | H) * P(H) / [ P(E | H) * P(H) + P(E | L) * (1 - P(H)) ]

Only ONE evidence observation (the latest week) is used, so we never need to
assume that daily sales are independent.

Reference notes
---------------
* DL_RNN cell 11 turns a number into a class with a threshold rule
  (`np.where(pred > 0.5, 1, 0)`). classify_evidence() uses the same idea
  with two thresholds.
* Iris cells 26-27 use sklearn GaussianNB, which HIDES the prior,
  likelihoods and posterior. We compute every term explicitly instead so the
  lecturer can verify it by hand. Do NOT import GaussianNB here.
"""

from statistics import median

import config


def classify_evidence(baseline, latest, low_ratio=config.LOW_RATIO,
                      high_ratio=config.HIGH_RATIO):
    """Classify the latest week's sales against the baseline median.

    Args:
        baseline: list[int] of past weekly sales (NOT including the latest week).
        latest: int, units sold in the most recent week (the evidence week).
        low_ratio: ratio below which evidence is "low".
        high_ratio: ratio above which evidence is "high".

    Returns:
        dict with keys:
            "baseline_median": float
            "latest": int
            "ratio": float or None (None when the median is 0)
            "class": one of config.EVIDENCE_CLASSES
            "warning": str or None

    Rules:
        ratio = latest / median(baseline)
        ratio < low_ratio  -> "low"
        ratio > high_ratio -> "high"
        otherwise          -> "normal"
        If median(baseline) == 0 the ratio is undefined: return class "normal",
        ratio None and a warning "no sales history; recommendation uses prior only".

    Example (worked example in docs/StockAdvisor_Blueprint.md section 4.5):
        classify_evidence([30, 48, 35, 52, 33, 50, 36, 47], 55)
        -> median 41.5, ratio 1.325..., class "high"
    """
    m = float(median(baseline))
    if m == 0:
        return {"baseline_median": m, "latest": latest, "ratio": None,
                "class": config.EVIDENCE_NORMAL,
                "warning": "no sales history; recommendation uses prior only"}
    ratio = latest / m
    if ratio < low_ratio:
        kelas = config.EVIDENCE_LOW
    elif ratio > high_ratio:
        kelas = config.EVIDENCE_HIGH
    else:
        kelas = config.EVIDENCE_NORMAL
    return {"baseline_median": m, "latest": latest, "ratio": ratio,
            "class": kelas, "warning": None}

def posterior_high(prior, evidence, likelihoods=config.DEFAULT_LIKELIHOODS):
    """Apply Bayes' theorem for the two states H (high) and L (low).

    Args:
        prior: float, P(H) before seeing evidence. Must satisfy 0 < prior < 1.
        evidence: str, one of config.EVIDENCE_CLASSES.
        likelihoods: dict like config.DEFAULT_LIKELIHOODS
                     {state: {evidence_class: probability}}; each row sums to 1.

    Returns:
        dict with keys:
            "prior": P(H)
            "lik_high": P(E | H)
            "lik_low": P(E | L)
            "p_evidence": P(E) = P(E|H)P(H) + P(E|L)(1 - P(H))
            "posterior": P(H | E)

    Raises:
        ValueError: prior outside (0, 1), unknown evidence class, or a
                    likelihood row that does not sum to 1 (tolerance 1e-9).

    Example: posterior_high(0.5, "high") -> posterior 0.30 / 0.375 = 0.8
    """
    if not (0 < prior < 1):
        raise ValueError("prior must be between 0 and 1 (not 0 or 1)")
    if evidence not in config.EVIDENCE_CLASSES:
        raise ValueError(f"unknown evidence class: {evidence!r}")
    for row in likelihoods.values():
        if abs(sum(row.values()) - 1) > 1e-9:
            raise ValueError("each likelihood row must sum to 1")

    lik_high = likelihoods[config.STATE_HIGH][evidence]
    lik_low = likelihoods[config.STATE_LOW][evidence]
    p_evidence = lik_high * prior + lik_low * (1 - prior)
    posterior = lik_high * prior / p_evidence
    return {"prior": prior, "lik_high": lik_high, "lik_low": lik_low,
            "p_evidence": p_evidence, "posterior": posterior}

# ---------------------------------------------------------------------------
# STRETCH GOAL (only after the Day 12 milestone passes)
# ---------------------------------------------------------------------------
def estimate_likelihoods(weekly_sales, low_ratio=config.LOW_RATIO,
                         high_ratio=config.HIGH_RATIO):
    """Estimate P(E | state) from the shop's own history with Laplace smoothing.

    Count pairs (evidence class of week t, state of week t+1), add 1 to every
    cell, divide by the row total. Use only when there are >= 12 weeks;
    otherwise return config.DEFAULT_LIKELIHOODS.
    """
    raise NotImplementedError("Stretch goal (Member 2)")