"""Member 6 -- explanation text."""

from explanations import explain
from pipeline import recommend


def test_explanation_mentions_key_numbers(example_input):
    text = " ".join(explain(recommend(example_input)))
    assert "55" in text          # last week
    assert "41.5" in text        # usual (median)
    assert "80%" in text         # posterior
    assert "35" in text          # recommended quantity


def test_budget_warning_is_explained(example_input):
    example_input["budget"] = 60000
    text = " ".join(explain(recommend(example_input))).lower()
    assert "budget" in text


def test_explain_never_raises_on_incomplete_result():
    out = explain({})
    assert isinstance(out, list) and out and all(isinstance(s, str) for s in out)
