"""Plain-language explanation of a recommendation.

Owner: Member 6. Tests: tests/test_explanations.py

Reference note: Iris notebook cell 37 ends with the markdown "explanation????"
-- the explanation was never written. Every StockAdvisor recommendation must
come with one.
"""


def explain(result):
    """Turn the dict returned by pipeline.recommend() into 3-5 short sentences.

    Must mention (with the real numbers):
        1. last week's sales vs the usual (median) and the evidence class;
        2. the posterior P(high demand) as a percentage;
        3. the recommended quantity, the resulting stock position, expected
           shortage, expected leftover (excess) and cost vs budget;
        4. if a budget warning exists, that the budget limited the choice.

    Example sentence:
        "Last week (55) was 33% above your usual 41.5, so high demand is
         likely (80%)."

    NEVER raises: if a key is missing, return a generic sentence instead.
    Returns: list[str]
    """
    raise NotImplementedError("Member 6: implement explain")
