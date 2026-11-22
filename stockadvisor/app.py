"""StockAdvisor Streamlit interface. Run:  streamlit run app.py

Owner: Member 5.

Rule: NO calculations in this file. It collects inputs, calls
pipeline.recommend(), and displays what comes back.

Reference notes
---------------
* Brain_Tumor_Classification cell 23: gr.Interface(fn=predict_brain_tumor, ...)
  -- the UI only calls one function. Same here with recommend().
* CIFAR cells 25 -> 26: compute first, plot after. Charts below only read the
  DataFrame returned by recommend().
* Context_Based_QA_Chatbot_ cells 15/18: history as a list of dicts ->
  st.session_state["history"] (optional).

This is a SKELETON: it runs, shows the inputs, and tells you which module is
not implemented yet. Fill in the TODO sections in Week 2.
"""

import streamlit as st

import config
import pipeline

st.set_page_config(page_title="StockAdvisor", page_icon="📦")
st.title("📦 StockAdvisor")
st.caption("Restock advice for small shops — Bayesian reasoning + SAW. "
           "Course project; sample data is synthetic.")

# --------------------------------------------------------------------------
# Inputs   TODO(M5): add "Load sample product" selector using data_io
# --------------------------------------------------------------------------
DEMO = {  # worked example, blueprint section 4.5 (fallback "demo mode")
    "product_name": "Mi instan (bungkus)",
    "weekly_sales": "30, 48, 35, 52, 33, 50, 36, 47, 55",
    "current_stock": 10, "unit_price": 3000.0, "budget": 150000.0, "pack_size": 5,
}

with st.form("inputs"):
    name = st.text_input("Product", DEMO["product_name"])
    sales_text = st.text_input("Weekly sales, oldest → newest (comma separated)",
                               DEMO["weekly_sales"])
    c1, c2 = st.columns(2)
    stock = c1.number_input("Current stock (units)", value=DEMO["current_stock"], step=1)
    pack = c2.number_input("Pack size", value=DEMO["pack_size"], min_value=1, step=1)
    price = c1.number_input("Purchase price per unit (Rp)", value=DEMO["unit_price"], step=500.0)
    budget = c2.number_input("Budget for this product (Rp)", value=DEMO["budget"], step=10000.0)

    with st.expander("Advanced: prior and SAW weights (assumptions)"):
        prior = st.slider("Prior P(high demand)", 0.05, 0.95, config.DEFAULT_PRIOR_HIGH, 0.05)
        ws = st.slider("Weight: shortage", 0.0, 1.0, config.DEFAULT_WEIGHTS[config.CRIT_SHORTAGE], 0.05)
        we = st.slider("Weight: excess", 0.0, 1.0, config.DEFAULT_WEIGHTS[config.CRIT_EXCESS], 0.05)
        wc = st.slider("Weight: cost", 0.0, 1.0, config.DEFAULT_WEIGHTS[config.CRIT_COST], 0.05)
    submitted = st.form_submit_button("Recommend")

if not submitted:
    st.stop()


def parse_sales(text):
    """Turn '30, 48, 35' into [30, 48, 35]; leave bad items as strings so
    data_io.validate_inputs() can report them."""
    out = []
    for item in text.split(","):
        item = item.strip()
        if item == "":
            continue
        out.append(int(item) if item.lstrip("-").isdigit() else item)
    return out


total = ws + we + wc
if total == 0:
    st.error("At least one weight must be greater than 0.")
    st.stop()
# Sliders rarely sum to exactly 1, so the UI normalizes them (blueprint section 3).
weights = {config.CRIT_SHORTAGE: ws / total, config.CRIT_EXCESS: we / total,
           config.CRIT_COST: wc / total}

product_input = {"product_name": name, "weekly_sales": parse_sales(sales_text),
                 "current_stock": int(stock), "unit_price": float(price),
                 "budget": float(budget), "pack_size": int(pack)}
params = dict(config.DEFAULT_PARAMS, prior_high=prior, weights=weights)

try:
    result = pipeline.recommend(product_input, params)
except ValueError as err:
    messages = err.args[0] if err.args and isinstance(err.args[0], list) else [str(err)]
    for msg in messages:
        st.error(msg)
    st.stop()
except NotImplementedError as err:
    st.warning(f"Not implemented yet: {err}")
    st.stop()

# --------------------------------------------------------------------------
# Results   TODO(M5/M6): Step 1-5 sections, chart, CSV download (blueprint §10)
# --------------------------------------------------------------------------
st.success(f"Recommended order: **{result['recommended_q']} units**")
for w in result["warnings"]:
    st.warning(w)
for sentence in result["explanation"]:
    st.write(sentence)

st.subheader("Step 1–2 · Evidence and Bayes")
st.json({"evidence": result["evidence"], "bayes": result["bayes"]})
st.subheader("Step 3 · Demand scenario")
st.json(result["demand"])
st.subheader("Step 4–5 · Alternatives and SAW ranking")
st.dataframe(result["table"])
with st.expander("Assumptions and limitations"):
    for a in result["assumptions"]:
        st.write("• " + a)
