"""Streamlit interface for the StockAdvisor Bayes + SAW demo.

Run from this directory with: streamlit run app.py
"""

from pathlib import Path

import streamlit as st

import config
import data_io
import pipeline

st.set_page_config(
    page_title="StockAdvisor | Demo",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)


DATA_DIR = Path(__file__).parent / "data"


@st.cache_data
def load_sample_data():
    return (
        data_io.load_products(DATA_DIR / "sample_products.csv"),
        data_io.load_sales(DATA_DIR / "sample_sales.csv"),
    )


products_df, sales_df = load_sample_data()
sample_ids = products_df["product_id"].astype(str).tolist()
sample_names = {
    "P1": "Instant noodles",
    "P2": "Cooking oil 1 L",
    "P3": "Granulated sugar 1 kg",
}


def load_selected_sample():
    """Copy the selected CSV product into the editable input controls."""
    selected_id = st.session_state["sample_selector"]
    if selected_id not in sample_ids:
        return

    sample = data_io.build_product_input(products_df, sales_df, selected_id)
    st.session_state["product_name"] = sample_names.get(
        selected_id,
        sample["product_name"],
    )
    st.session_state["weekly_sales_text"] = ", ".join(
        str(value) for value in sample["weekly_sales"]
    )
    st.session_state["current_stock"] = sample["current_stock"]
    st.session_state["unit_price"] = sample["unit_price"]
    st.session_state["budget"] = sample["budget"]
    st.session_state["pack_size"] = sample["pack_size"]


def apply_demo(latest_sales=55, budget=150000):
    """Load the worked example, optionally applying a demo scenario."""
    sample = data_io.build_product_input(products_df, sales_df, "P1")
    sample["product_name"] = sample_names["P1"]
    sample["weekly_sales"][-1] = latest_sales
    sample["budget"] = budget
    st.session_state["sample_selector"] = "P1"
    st.session_state["product_name"] = sample["product_name"]
    st.session_state["weekly_sales_text"] = ", ".join(
        str(value) for value in sample["weekly_sales"]
    )
    st.session_state["current_stock"] = sample["current_stock"]
    st.session_state["unit_price"] = sample["unit_price"]
    st.session_state["budget"] = sample["budget"]
    st.session_state["pack_size"] = sample["pack_size"]
    st.session_state["run_demo"] = True


def run_main_demo():
    apply_demo()


def run_low_evidence_demo():
    apply_demo(latest_sales=28)


def run_limited_budget_demo():
    apply_demo(budget=60000)


def parse_sales(text):
    """Parse comma-separated sales while preserving invalid/blank entries."""
    values = []
    for token in text.split(","):
        value = token.strip()
        try:
            values.append(int(value))
        except ValueError:
            values.append(value)
    return values


def format_currency(value):
    return f"Rp{float(value):,.0f}"


st.title("📦 StockAdvisor")
st.caption(
    "A weekly restocking assistant for small shops · "
    "Bayes estimates demand likelihood, and SAW chooses how much to buy."
)
st.info(
    "Sample product data is synthetic. Recommendations help explain inventory "
    "trade-offs; they are not guaranteed sales forecasts."
)

default_sample = data_io.build_product_input(products_df, sales_df, "P1")
default_sample["product_name"] = sample_names["P1"]
initial_values = {
    "sample_selector": "P1",
    "product_name": default_sample["product_name"],
    "weekly_sales_text": ", ".join(
        str(value) for value in default_sample["weekly_sales"]
    ),
    "current_stock": default_sample["current_stock"],
    "unit_price": default_sample["unit_price"],
    "budget": default_sample["budget"],
    "pack_size": default_sample["pack_size"],
}
for key, value in initial_values.items():
    st.session_state.setdefault(key, value)

with st.sidebar:
    st.header("Shop inputs")
    sample_options = sample_ids + ["manual"]
    st.selectbox(
        "Choose a sample product or enter your own",
        options=sample_options,
        format_func=lambda value: (
            f"{value} · {sample_names[value]}"
            if value in sample_names else "Manual input"
        ),
        key="sample_selector",
        on_change=load_selected_sample,
    )

    st.caption("Quick demos — load the example and calculate in one click.")
    demo_columns = st.columns(2)
    demo_columns[0].button(
        "Main demo",
        use_container_width=True,
        on_click=run_main_demo,
    )
    demo_columns[1].button(
        "Low evidence",
        use_container_width=True,
        on_click=run_low_evidence_demo,
    )
    st.button(
        "Rp60,000 budget demo",
        use_container_width=True,
        on_click=run_limited_budget_demo,
    )

    with st.container():
        product_name = st.text_input("Product name", key="product_name")
        sales_text = st.text_input(
            "Weekly sales, oldest → newest",
            key="weekly_sales_text",
            help="Enter at least 5 whole numbers, separated by commas.",
        )

        current_stock = st.number_input(
            "Current stock (units)",
            step=1,
            key="current_stock",
        )
        unit_price = st.number_input(
            "Purchase price per unit (Rp)",
            min_value=0.0,
            step=500.0,
            format="%.0f",
            key="unit_price",
        )
        budget = st.number_input(
            "Budget for this product (Rp)",
            min_value=0.0,
            step=10000.0,
            format="%.0f",
            key="budget",
        )
        pack_size = st.number_input(
            "Order increment (units)",
            min_value=1,
            step=1,
            key="pack_size",
        )

        with st.expander("Advanced settings · all values are assumptions"):
            prior = st.slider(
                "Prior probability of high demand",
                min_value=0.05,
                max_value=0.95,
                value=config.DEFAULT_PRIOR_HIGH,
                step=0.05,
            )
            weight_shortage = st.slider(
                "Shortage weight",
                min_value=0.0,
                max_value=1.0,
                value=config.DEFAULT_WEIGHTS[config.CRIT_SHORTAGE],
                step=0.05,
            )
            weight_excess = st.slider(
                "Excess inventory weight",
                min_value=0.0,
                max_value=1.0,
                value=config.DEFAULT_WEIGHTS[config.CRIT_EXCESS],
                step=0.05,
            )
            weight_cost = st.slider(
                "Cost weight",
                min_value=0.0,
                max_value=1.0,
                value=config.DEFAULT_WEIGHTS[config.CRIT_COST],
                step=0.05,
            )

        submitted = st.button(
            "Calculate recommendation",
            type="primary",
            use_container_width=True,
        )

should_recommend = submitted or st.session_state.pop("run_demo", False)
if not should_recommend:
    st.subheader("How to try the demo")
    st.markdown(
        "1. Choose a sample product in the sidebar, or enter your own values.\n"
        "2. Click **Calculate recommendation** to see the decision process.\n"
        "3. Try **Low evidence**: the latest sales change from 55 to 28 units. "
        "Compare the demand probability and recommendation."
    )
    st.stop()

weight_total = weight_shortage + weight_excess + weight_cost
if weight_total == 0:
    st.error("Set at least one weight to a value greater than 0.")
    st.stop()

weights = {
    config.CRIT_SHORTAGE: weight_shortage / weight_total,
    config.CRIT_EXCESS: weight_excess / weight_total,
    config.CRIT_COST: weight_cost / weight_total,
}
product_input = {
    "product_name": product_name,
    "weekly_sales": parse_sales(sales_text),
    "current_stock": int(current_stock),
    "unit_price": float(unit_price),
    "budget": float(budget),
    "pack_size": int(pack_size),
}
params = dict(
    config.DEFAULT_PARAMS,
    prior_high=prior,
    weights=weights,
)

try:
    result = pipeline.recommend(product_input, params)
except ValueError as error:
    messages = (
        error.args[0]
        if error.args and isinstance(error.args[0], list)
        else [str(error)]
    )
    for message in messages:
        st.error(message)
    st.stop()

evidence = result["evidence"]
bayes = result["bayes"]
demand = result["demand"]
table = result["table"]
recommended_row = result["recommended_row"]

st.divider()
st.header(f"Recommendation · {result['product_name']}")
st.success(
    f"**Buy {result['recommended_q']} units** "
    f"(in increments of {product_input['pack_size']})"
)

summary_columns = st.columns(4)
summary_columns[0].metric(
    "Last week's evidence",
    evidence["class"].title(),
    (
        "Ratio unavailable"
        if evidence["ratio"] is None
        else f"Ratio {evidence['ratio']:.2f}×"
    ),
)
summary_columns[1].metric(
    "Probability of high demand",
    f"{bayes['posterior']:.0%}",
)
summary_columns[2].metric(
    "Stock after purchase",
    f"{recommended_row[config.COL_POSITION]:g} units",
)
summary_columns[3].metric(
    "Purchase cost",
    format_currency(recommended_row[config.COL_COST]),
    f"of {format_currency(product_input['budget'])}",
)

for warning in result["warnings"]:
    st.warning(warning)

st.subheader("Quick explanation")
for sentence in result["explanation"]:
    st.write(f"- {sentence}")

steps_tab, ranking_tab, input_tab = st.tabs(
    ["Decision process", "Alternatives & SAW", "Input data"]
)

with steps_tab:
    st.subheader("Steps 1–2 · Evidence and Bayes")
    if evidence["ratio"] is None:
        st.write(
            f"The baseline sales median is {evidence['baseline_median']:g}. "
            "Because the baseline is zero, the evidence is classified as "
            "normal and the prior is used."
        )
    else:
        st.write(
            f"Baseline median: **{evidence['baseline_median']:g} units**; "
            f"latest week: **{evidence['latest']} units** "
            f"(ratio **{evidence['ratio']:.3f}**) → "
            f"**{evidence['class']}** evidence."
        )

    st.latex(
        rf"P(H\mid E)=\frac{{P(E\mid H)P(H)}}{{P(E)}}"
        rf"=\frac{{{bayes['lik_high']:g}\times{bayes['prior']:.2f}}}"
        rf"{{{bayes['p_evidence']:.4f}}}"
        rf"={bayes['posterior']:.4f}"
    )
    st.caption(
        "P(H) is the prior. Likelihoods and weights are team assumptions, "
        "not measured values."
    )

    st.subheader("Step 3 · Demand scenarios")
    demand_columns = st.columns(3)
    demand_columns[0].metric("Low demand", f"{demand['d_low']} units")
    demand_columns[1].metric("High demand", f"{demand['d_high']} units")
    demand_columns[2].metric(
        "Low / high scenario probability",
        f"{demand['p_low']:.0%} / {demand['p_high']:.0%}",
    )

    st.subheader("Steps 4–5 · Inventory outcomes and score")
    st.markdown(
        "For each order quantity, the system calculates cost, expected "
        "shortage, and excess inventory. SAW gives higher scores to "
        "alternatives that balance these factors; options over budget are "
        "not ranked."
    )
    st.write(
        f"For the recommended order of **{result['recommended_q']} units**, "
        f"expected shortage is {recommended_row[config.COL_SHORTAGE]:.1f} "
        f"units, excess is {recommended_row[config.COL_EXCESS]:.1f} units, "
        f"and the SAW score is {recommended_row[config.COL_SCORE]:.4f}."
    )

with ranking_tab:
    st.subheader("Ranking of all alternatives")
    st.caption(
        "Options that exceed the budget are still shown, but are not scored "
        "or ranked."
    )
    display_names = {
        config.COL_Q: "Order quantity (units)",
        config.COL_POSITION: "Stock after purchase",
        config.COL_COST: "Cost (Rp)",
        config.COL_SHORTAGE: "Expected shortage",
        config.COL_EXCESS: "Expected excess",
        config.COL_FEASIBLE: "Within budget",
        config.COL_R_SHORTAGE: "Shortage rating",
        config.COL_R_EXCESS: "Excess rating",
        config.COL_R_COST: "Cost rating",
        config.COL_SCORE: "SAW score",
        config.COL_RANK: "Rank",
    }
    st.dataframe(
        table.rename(columns=display_names),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Cost (Rp)": st.column_config.NumberColumn(format="Rp %.0f"),
            "Expected shortage": st.column_config.NumberColumn(format="%.2f"),
            "Expected excess": st.column_config.NumberColumn(format="%.2f"),
            "Shortage rating": st.column_config.NumberColumn(format="%.3f"),
            "Excess rating": st.column_config.NumberColumn(format="%.3f"),
            "Cost rating": st.column_config.NumberColumn(format="%.3f"),
            "SAW score": st.column_config.NumberColumn(format="%.4f"),
        },
    )

    chart_data = table.loc[
        table[config.COL_SCORE].notna(),
        [config.COL_Q, config.COL_SCORE],
    ].set_index(config.COL_Q)[config.COL_SCORE]
    st.subheader("SAW score comparison")
    st.bar_chart(
        chart_data,
        x_label="Order quantity (units)",
        y_label="SAW score",
    )

    csv_data = table.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download ranking table (CSV)",
        data=csv_data,
        file_name="stockadvisor_ranking.csv",
        mime="text/csv",
    )

with input_tab:
    st.subheader("Inputs used for this calculation")
    st.write(f"**Product:** {result['product_name']}")
    st.write(f"**Weekly sales, oldest to newest:** {product_input['weekly_sales']}")
    st.write(f"**Current stock:** {product_input['current_stock']} units")
    st.write(f"**Purchase price:** {format_currency(product_input['unit_price'])} per unit")
    st.write(f"**Budget:** {format_currency(product_input['budget'])}")
    st.write(f"**Order increment:** {product_input['pack_size']} units")

with st.expander("Assumptions and limitations"):
    st.markdown(
        "- Sample data is synthetic; use actual shop sales records for a more "
        "relevant demonstration.\n"
        "- The prior, Bayes likelihoods, evidence thresholds, and SAW weights "
        "are illustrative team assumptions.\n"
        "- Next week's demand is simplified into two scenarios (low and high); "
        "seasonality and holidays are not predicted automatically.\n"
        "- Mathematically correct calculations do not guarantee accurate "
        "forecasts for a real shop."
    )
