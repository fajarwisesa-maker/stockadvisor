
"""
StockAdvisor Streamlit interface. Run: streamlit run app.py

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

This is a SKELETON: it runs, shows the inputs, and tells you which module
is not implemented yet. Fill in the TODO sections in Week 2.
"""

import streamlit as st

import config
import pipeline

st.set_page_config(page_title="StockAdvisor", page_icon="📦")
st.title("📦 StockAdvisor")
st.caption(
    "Restock advice for small shops — Bayesian reasoning + SAW. "
    "Course project; sample data is synthetic."
)

# --------------------------------------------------------------------------
# Inputs   TODO(M5): add "Load sample product" selector using data_io
# --------------------------------------------------------------------------

DEMO = {
    "product_name": "Mi instan (bungkus)",
    "weekly_sales": "30, 48, 35, 52, 33, 50, 36, 47, 55",
    "current_stock": 10,
    "unit_price": 3000.0,
    "budget": 150000.0,
    "pack_size": 5,
}

with st.form("inputs"):
    name = st.text_input("Product", DEMO["product_name"])

    sales_text = st.text_input(
        "Weekly sales, oldest → newest (comma separated)",
        DEMO["weekly_sales"]
    )

    c1, c2 = st.columns(2)

    stock = c1.number_input(
        "Current stock (units)",
        value=DEMO["current_stock"],
        step=1
    )

    pack = c2.number_input(
        "Pack size",
        value=DEMO["pack_size"],
        min_value=1,
        step=1
    )

    price = c1.number_input(
        "Purchase price per unit (Rp)",
        value=DEMO["unit_price"],
        step=500.0
    )

    budget = c2.number_input(
        "Budget for this product (Rp)",
        value=DEMO["budget"],
        step=10000.0
    )

    with st.expander("Advanced: prior and SAW weights (assumptions)"):

        prior = st.slider(
            "Prior P(high demand)",
            0.05,
            0.95,
            config.DEFAULT_PRIOR_HIGH,
            0.05
        )

        ws = st.slider(
            "Weight: shortage",
            0.0,
            1.0,
            config.DEFAULT_WEIGHTS[config.CRIT_SHORTAGE],
            0.05
        )

        we = st.slider(
            "Weight: excess",
            0.0,
            1.0,
            config.DEFAULT_WEIGHTS[config.CRIT_EXCESS],
            0.05
        )

        wc = st.slider(
            "Weight: cost",
            0.0,
            1.0,
            config.DEFAULT_WEIGHTS[config.CRIT_COST],
            0.05
        )

    submitted = st.form_submit_button("Recommend")


if not submitted:
    st.stop()


# --------------------------------------------------------------------------
# Input processing
# --------------------------------------------------------------------------

def parse_sales(text):
    """Convert comma-separated sales into a list of values."""

    out = []

    for item in text.split(","):
        item = item.strip()

        if item == "":
            continue

        out.append(
            int(item) if item.lstrip("-").isdigit() else item
        )

    return out


total = ws + we + wc

if total == 0:
    st.error("At least one weight must be greater than 0.")
    st.stop()


# Normalize SAW weights
weights = {
    config.CRIT_SHORTAGE: ws / total,
    config.CRIT_EXCESS: we / total,
    config.CRIT_COST: wc / total,
}


# Prepare product input
product_input = {
    "product_name": name,
    "weekly_sales": parse_sales(sales_text),
    "current_stock": int(stock),
    "unit_price": float(price),
    "budget": float(budget),
    "pack_size": int(pack),
}

params = dict(
    config.DEFAULT_PARAMS,
    prior_high=prior,
    weights=weights
)


# --------------------------------------------------------------------------
# Recommendation pipeline
# --------------------------------------------------------------------------

try:
    result = pipeline.recommend(product_input, params)

except ValueError as err:

    messages = (
        err.args[0]
        if err.args and isinstance(err.args[0], list)
        else [str(err)]
    )

    for msg in messages:
        st.error(msg)

    st.stop()

except NotImplementedError as err:

    st.warning(f"Not implemented yet: {err}")
    st.stop()


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------

st.divider()
st.header("Recommendation Results")

st.success(
    f"Recommended order: **{result['recommended_q']} units**"
)


# Warnings
for w in result["warnings"]:
    st.warning(w)


# Explanation
st.subheader("Recommendation Explanation")

for sentence in result["explanation"]:
    st.write(sentence)


# --------------------------------------------------------------------------
# Step 1–2: Evidence and Bayes
# --------------------------------------------------------------------------

st.divider()
st.subheader("Step 1–2 · Evidence and Bayes")

st.json({
    "evidence": result["evidence"],
    "bayes": result["bayes"]
})


# --------------------------------------------------------------------------
# Step 3: Demand scenario
# --------------------------------------------------------------------------

st.divider()
st.subheader("Step 3 · Demand Scenario")

st.json(result["demand"])


# --------------------------------------------------------------------------
# Step 4–5: Alternatives and SAW ranking
# --------------------------------------------------------------------------

st.divider()
st.subheader("Step 4–5 · Alternatives and SAW Ranking")

table = result["table"]

st.dataframe(
    table,
    use_container_width=True
)


# --------------------------------------------------------------------------
# SAW Score Visualization
# --------------------------------------------------------------------------

st.divider()
st.subheader("SAW Score Visualization")

if (
    config.COL_Q in table.columns
    and config.COL_SCORE in table.columns
):

    chart_data = table[
        [config.COL_Q, config.COL_SCORE]
    ].copy()

    st.bar_chart(
        chart_data,
        x=config.COL_Q,
        y=config.COL_SCORE,
        x_label="Order Quantity (units)",
        y_label="SAW Score"
    )

else:

    st.warning(
        "SAW visualization is unavailable because "
        "the required columns are missing."
    )


# --------------------------------------------------------------------------
# Export Results
# --------------------------------------------------------------------------

st.divider()
st.subheader("Export Results")

csv_data = table.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download SAW Results (CSV)",
    data=csv_data,
    file_name="stockadvisor_results.csv",
    mime="text/csv"
)


# --------------------------------------------------------------------------
# Assumptions and limitations
# --------------------------------------------------------------------------

st.divider()

with st.expander("Assumptions and limitations"):

    for assumption in result["assumptions"]:
        st.write("• " + assumption)
