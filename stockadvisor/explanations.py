"""Plain-language explanation of a recommendation."""

import config


def explain(result):
    """Turn a recommendation result into short, verifiable sentences.

    The function is deliberately tolerant of incomplete result dictionaries so
    the UI can still show a useful fallback instead of crashing.
    """
    try:
        evidence = result["evidence"]
        bayes = result["bayes"]
        row = result["recommended_row"]
        quantity = result["recommended_q"]

        median_sales = float(evidence["baseline_median"])
        latest = evidence["latest"]
        ratio = evidence.get("ratio")
        posterior = float(bayes["posterior"])
        position = row[config.COL_POSITION]
        shortage = float(row[config.COL_SHORTAGE])
        excess = float(row[config.COL_EXCESS])
        cost = float(row[config.COL_COST])
        budget = float(result.get("budget", 0))

        if ratio is None:
            comparison = (
                f"Last week's sales ({latest}) are being compared with a "
                "baseline that has no recorded sales."
            )
        else:
            change_percent = (float(ratio) - 1) * 100
            comparison = (
                f"Last week, {latest} units were sold, "
                f"{abs(change_percent):.0f}% "
                f"{'above' if change_percent >= 0 else 'below'} the usual "
                f"sales level ({median_sales:g}); the evidence is "
                f"{evidence['class']}."
            )

        sentences = [
            comparison,
            f"The probability of high demand next week is {posterior:.0%}.",
            (
                f"Recommendation: buy {quantity} units, bringing stock to "
                f"{position:g}; expected shortage is {shortage:.1f} units "
                f"and expected excess is {excess:.1f} units."
            ),
            (
                f"The purchase costs Rp{cost:,.0f} from a budget of "
                f"Rp{budget:,.0f}."
            ),
        ]

        if any("budget" in str(warning).lower()
               for warning in result.get("warnings", [])):
            sentences.append(
                "The budget limits the order quantity available."
            )

        return sentences[:5]
    except (KeyError, TypeError, ValueError, OverflowError):
        return ["An explanation is not available for this result."]
