"""End-to-end decision pipeline. app.py calls ONLY recommend().

Owner: Member 5 (with Member 6). Tests: tests/test_end_to_end.py

Reference notes
---------------
* Context_Based_QA_Chatbot_ cell 5 wraps the model in ask_question(question,
  context) that returns a dict. recommend() is our wrapper.
* NLP_Classification cell 12 chains named steps in an sklearn Pipeline.
  Our steps are fixed and named the same way:

    validate -> classify_evidence -> posterior_high -> demand_levels
             -> generate_candidates -> evaluate_candidates -> saw_rank
             -> select_best -> explain

Pseudocode (blueprint section 4.6):

    errors = data_io.validate_inputs(inp)
    if errors: raise ValueError(errors)
    baseline, latest = inp["weekly_sales"][:-1], inp["weekly_sales"][-1]
    ev     = bayesian_model.classify_evidence(baseline, latest, p["low_ratio"], p["high_ratio"])
    bayes  = bayesian_model.posterior_high(p["prior_high"], ev["class"], p["likelihoods"])
    levels = demand_model.demand_levels(baseline)
    probs  = demand_model.scenario_probs(bayes["posterior"])
    qs     = inventory.generate_candidates(inp["current_stock"], levels["d_high"], pack)
    table  = inventory.evaluate_candidates(qs, stock, price, budget, levels, probs)
    refs   = {config.REF_UNITS: stock + max(qs), config.REF_COST: price * max(qs)}
    ranked = saw_engine.saw_rank(table, p["weights"], refs)
    best   = saw_engine.select_best(ranked)
"""

import bayesian_model
import config
import data_io
import demand_model
import explanations
import inventory
import saw_engine


def recommend(product_input, params=None):
    """Run the full Bayes -> inventory -> SAW pipeline for one product.

    Args:
        product_input: dict with keys data_io.INPUT_KEYS.
        params: dict like config.DEFAULT_PARAMS; None -> use defaults.
                Missing keys are filled from config.DEFAULT_PARAMS.

    Returns dict with keys:
        "product_name": str
        "evidence":  output of classify_evidence
        "bayes":     output of posterior_high
        "demand":    {"median", "d_low", "d_high", "p_low", "p_high"}
        "table":     ranked DataFrame (all candidates, infeasible included)
        "recommended_q": int
        "recommended_row": dict, the table row of recommended_q
        "explanation": list[str] from explanations.explain()
        "warnings":  list[str]
        "assumptions": config.ASSUMPTIONS

    Warnings that MUST be produced (tests check for the quoted words):
        * evidence warning from classify_evidence (contains "no sales history")
        * budget == 0                  -> message containing "budget"
        * the best quantity ignoring the budget is larger than recommended_q
                                       -> message containing "budget"
                                          (e.g. "Your budget limits the order:
                                           without it we would suggest 35.")

    Raises:
        ValueError: if validation fails; args[0] is the list of messages.
    """
    # Pattern from Context_Based_QA_Chatbot_ cell 5 (wrapper returning dict)
    # and NLP_Classification cell 12 (explicit named steps in fixed order).
    p = dict(config.DEFAULT_PARAMS, **(params or {}))

    # 1) Validate inputs (M1)
    errors = data_io.validate_inputs(product_input)
    if errors:
        raise ValueError(errors)

    product_name = str(product_input["product_name"])
    sales = list(product_input["weekly_sales"])
    baseline, latest = sales[:-1], sales[-1]
    stock = int(product_input["current_stock"])
    price = float(product_input["unit_price"])
    budget = float(product_input["budget"])
    pack_size = int(product_input.get("pack_size", config.DEFAULT_PACK_SIZE))

    # 2) Evidence classification & Bayesian update (M2)
    ev = bayesian_model.classify_evidence(
        baseline, latest, p["low_ratio"], p["high_ratio"]
    )
    bayes = bayesian_model.posterior_high(
        p["prior_high"], ev["class"], p["likelihoods"]
    )

    # 3) Two-point demand scenario (M3)
    levels = demand_model.demand_levels(baseline)
    probs = demand_model.scenario_probs(bayes["posterior"])
    demand = {
        "median": levels["median"],
        "d_low": levels["d_low"],
        "d_high": levels["d_high"],
        "p_low": probs[config.STATE_LOW],
        "p_high": probs[config.STATE_HIGH],
    }

    # 4) Candidate quantities & inventory evaluation (M3)
    candidates = inventory.generate_candidates(stock, levels["d_high"], pack_size)
    table = inventory.evaluate_candidates(
        candidates, stock, price, budget, levels, probs
    )

    # 5) SAW ranking & selection (M4)
    q_max = max(candidates)
    refs = {
        config.REF_UNITS: stock + q_max,
        config.REF_COST: price * q_max,
    }
    ranked = saw_engine.saw_rank(table, p["weights"], refs)
    recommended_q = int(saw_engine.select_best(ranked))
    recommended_row = (
        ranked.loc[ranked[config.COL_Q] == recommended_q].iloc[0].to_dict()
    )

    # 6) Check unconstrained optimum (all rows feasible) to detect budget limit
    unconstrained = table.copy()
    unconstrained[config.COL_FEASIBLE] = True
    unconstrained_ranked = saw_engine.saw_rank(unconstrained, p["weights"], refs)
    unconstrained_q = int(saw_engine.select_best(unconstrained_ranked))

    warnings = []
    if ev.get("warning"):
        warnings.append(ev["warning"])
        
    if demand["d_high"] == 0:
        warnings.append("Demand history is zero; the recommendation is 0.")

    if budget == 0:
        if unconstrained_q > 0:
            warnings.append(
                f"Budget is Rp0, so no units can be ordered "
                f"(without the budget limit we would suggest {unconstrained_q} units)."
            )
        else:
            warnings.append("Budget is Rp0, so no units can be ordered.")
    elif unconstrained_q > recommended_q:
        warnings.append(
            f"Your budget limits the order: without it we would suggest {unconstrained_q} units."
        )

    # Precomputed display terms so app.py never performs math formulas itself
    prior_high = float(bayes["prior"])
    prior_low = 1.0 - prior_high
    bayes_formula = {
        "prior_high": prior_high,
        "prior_low": prior_low,
        "lik_high": float(bayes["lik_high"]),
        "lik_low": float(bayes["lik_low"]),
        "num_high": float(bayes["lik_high"]) * prior_high,
        "num_low": float(bayes["lik_low"]) * prior_low,
        "p_evidence": float(bayes["p_evidence"]),
        "posterior": float(bayes["posterior"]),
    }

    result = {
        "product_name": product_name,
        "budget": budget,
        "evidence": ev,
        "bayes": bayes,
        "demand": demand,
        "table": ranked,
        "recommended_q": recommended_q,
        "recommended_row": recommended_row,
        "explanation": [],
        "warnings": warnings,
        "assumptions": list(config.ASSUMPTIONS),
        "input": {
            "product_name": product_name,
            "weekly_sales": sales,
            "current_stock": stock,
            "unit_price": price,
            "budget": budget,
            "pack_size": pack_size,
        },
        "params": {
            "prior_high": float(p["prior_high"]),
            "low_ratio": float(p["low_ratio"]),
            "high_ratio": float(p["high_ratio"]),
            "likelihoods": p["likelihoods"],
            "weights": dict(p["weights"]),
        },
        "refs": refs,
        "bayes_formula": bayes_formula,
        "unconstrained_q": unconstrained_q,
    }

    # 7) Plain-language explanation (M6)
    try:
        result["explanation"] = explanations.explain(result)
    except NotImplementedError:
        result["explanation"] = [
            "Plain-language explanation is pending Member 6's implementation in explanations.py."
        ]

    return result
