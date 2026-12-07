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
    errors = data_io.validate_inputs(product_input)
    if errors:
        raise ValueError(errors)

    parameters = dict(config.DEFAULT_PARAMS)
    if params is not None:
        parameters.update(params)

    sales = product_input["weekly_sales"]
    baseline, latest = sales[:-1], sales[-1]
    evidence = bayesian_model.classify_evidence(
        baseline,
        latest,
        parameters["low_ratio"],
        parameters["high_ratio"],
    )
    bayes = bayesian_model.posterior_high(
        parameters["prior_high"],
        evidence["class"],
        parameters["likelihoods"],
    )
    demand = demand_model.demand_levels(baseline)
    probabilities = demand_model.scenario_probs(bayes["posterior"])

    pack_size = product_input.get("pack_size", config.DEFAULT_PACK_SIZE)
    candidates = inventory.generate_candidates(
        product_input["current_stock"],
        demand["d_high"],
        pack_size,
    )
    alternatives = inventory.evaluate_candidates(
        candidates,
        product_input["current_stock"],
        product_input["unit_price"],
        product_input["budget"],
        demand,
        probabilities,
    )

    maximum_order = max(candidates)
    references = {
        config.REF_UNITS: product_input["current_stock"] + maximum_order,
        config.REF_COST: product_input["unit_price"] * maximum_order,
    }
    ranked = saw_engine.saw_rank(
        alternatives,
        parameters["weights"],
        references,
    )
    recommended_q = saw_engine.select_best(ranked)
    recommended_row = ranked.loc[
        ranked[config.COL_Q] == recommended_q
    ].iloc[0].to_dict()

    warnings = []
    if evidence.get("warning"):
        warnings.append(evidence["warning"])
    if demand["d_high"] == 0:
        warnings.append("Demand history is zero; the recommendation is 0.")

    if product_input["budget"] == 0:
        warnings.append("The budget is zero; no purchase can be made.")
    else:
        without_budget = alternatives.copy()
        without_budget[config.COL_FEASIBLE] = True
        unrestricted = saw_engine.saw_rank(
            without_budget,
            parameters["weights"],
            references,
        )
        unrestricted_q = saw_engine.select_best(unrestricted)
        if unrestricted_q > recommended_q:
            warnings.append(
                f"Your budget limits the order; without the limit, "
                f"the recommendation would be {unrestricted_q} units."
            )

    result = {
        "product_name": product_input["product_name"],
        "budget": product_input["budget"],
        "evidence": evidence,
        "bayes": bayes,
        "demand": dict(demand, **{
            "p_low": probabilities["low"],
            "p_high": probabilities["high"],
        }),
        "table": ranked,
        "recommended_q": recommended_q,
        "recommended_row": recommended_row,
        "warnings": warnings,
        "assumptions": config.ASSUMPTIONS,
    }
    result["explanation"] = explanations.explain(result)
    return result
