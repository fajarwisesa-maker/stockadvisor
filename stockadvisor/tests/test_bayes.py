"""Member 2 -- Bayesian model. Test matrix rows T13 + invariants."""

import pytest

import config
from bayesian_model import classify_evidence, posterior_high


# --- classify_evidence ------------------------------------------------------
def test_high_evidence(baseline):
    ev = classify_evidence(baseline, 55)
    assert ev["baseline_median"] == pytest.approx(41.5)
    assert ev["ratio"] == pytest.approx(55 / 41.5)
    assert ev["class"] == config.EVIDENCE_HIGH


def test_normal_evidence(baseline):
    assert classify_evidence(baseline, 41)["class"] == config.EVIDENCE_NORMAL


def test_low_evidence(baseline):
    assert classify_evidence(baseline, 28)["class"] == config.EVIDENCE_LOW


def test_threshold_boundaries_are_normal():
    # ratio exactly 0.8 or 1.2 is "normal" (strict < and >)
    assert classify_evidence([10, 10, 10, 10], 8)["class"] == config.EVIDENCE_NORMAL
    assert classify_evidence([10, 10, 10, 10], 12)["class"] == config.EVIDENCE_NORMAL


def test_zero_median_gives_normal_with_warning():  # T6
    ev = classify_evidence([0, 0, 0, 0], 0)
    assert ev["class"] == config.EVIDENCE_NORMAL
    assert ev["ratio"] is None
    assert "no sales history" in ev["warning"]


def test_evidence_week_not_in_baseline(baseline):
    # The function only sees the baseline it is given: a huge latest week must
    # not change the median (pattern: fit on train only, Spam_detection_RFT cell 40).
    assert classify_evidence(baseline, 1000)["baseline_median"] == pytest.approx(41.5)


# --- posterior_high ---------------------------------------------------------
@pytest.mark.parametrize("evidence, expected", [
    (config.EVIDENCE_HIGH, 0.8),          # 0.30 / 0.375
    (config.EVIDENCE_NORMAL, 0.15 / 0.325),  # 0.4615
    (config.EVIDENCE_LOW, 0.05 / 0.30),      # 0.1667
])
def test_posterior_values(evidence, expected):
    out = posterior_high(0.5, evidence)
    assert out["posterior"] == pytest.approx(expected)


def test_posterior_returns_every_term():
    out = posterior_high(0.5, config.EVIDENCE_HIGH)
    assert out["prior"] == 0.5
    assert out["lik_high"] == pytest.approx(0.60)
    assert out["lik_low"] == pytest.approx(0.15)
    assert out["p_evidence"] == pytest.approx(0.375)


def test_posterior_is_monotone_in_evidence():  # T13
    p = [posterior_high(0.5, e)["posterior"] for e in
         (config.EVIDENCE_LOW, config.EVIDENCE_NORMAL, config.EVIDENCE_HIGH)]
    assert p[0] < p[1] < p[2]


def test_higher_prior_gives_higher_posterior():
    assert (posterior_high(0.6, config.EVIDENCE_NORMAL)["posterior"]
            > posterior_high(0.5, config.EVIDENCE_NORMAL)["posterior"])


@pytest.mark.parametrize("prior", [0, 1, -0.1, 1.5])
def test_invalid_prior_raises(prior):
    with pytest.raises(ValueError):
        posterior_high(prior, config.EVIDENCE_HIGH)


def test_unknown_evidence_raises():
    with pytest.raises(ValueError):
        posterior_high(0.5, "very high")


def test_likelihood_rows_must_sum_to_one():
    bad = {config.STATE_HIGH: {"low": 0.1, "normal": 0.3, "high": 0.5},
           config.STATE_LOW: {"low": 0.5, "normal": 0.35, "high": 0.15}}
    with pytest.raises(ValueError):
        posterior_high(0.5, config.EVIDENCE_HIGH, bad)


def test_default_likelihood_rows_sum_to_one():
    for row in config.DEFAULT_LIKELIHOODS.values():
        assert sum(row.values()) == pytest.approx(1.0)
