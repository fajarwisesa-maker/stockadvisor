"""Data and validation view.

Called by app.py:  data_view.render()  or  data_view.render(product_input)
Standalone test:   cd stockadvisor && streamlit run ui/data_view.py
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd
import streamlit as st

import config
import data_io

DATA_DIR = os.path.join(ROOT, "data")
PRODUCTS_FILE = "real_products.csv"
SALES_FILE = "real_sales.csv"
VALID = "✓ Valid"


def _check_all(products, sales):
    rows = []
    for pid in products["product_id"]:
        inp = data_io.build_product_input(products, sales, pid)
        issues = data_io.validate_inputs(inp)
        rows.append(
            {
                "ID": pid,
                "Product": inp["product_name"],
                "Weeks": len(inp["weekly_sales"]),
                "Status": VALID if not issues else "✗ Error",
                "Issues": "; ".join(issues),
            }
        )
    return pd.DataFrame(rows)


def _parse_sales(text):
    out = []
    for token in text.split(","):
        token = token.strip()
        if token == "":
            continue
        try:
            out.append(int(token))
        except ValueError:
            try:
                out.append(float(token))
            except ValueError:
                out.append(token)
    return out


def _cases():
    base = {
        "product_name": "Instant noodles",
        "weekly_sales": [30, 48, 35, 52, 33, 50, 36, 47, 55],
        "current_stock": 10,
        "unit_price": 3000.0,
        "budget": 150000.0,
        "pack_size": 5,
    }
    return {
        "Valid input": base,
        "Negative stock": {**base, "current_stock": -3},
        "Price is 0": {**base, "unit_price": 0},
        "Negative budget": {**base, "budget": -1},
        "Budget is 0 (allowed)": {**base, "budget": 0},
        "Empty name": {**base, "product_name": "  "},
        "Fewer than 5 weeks": {**base, "weekly_sales": [1, 2, 3]},
        "Sales contain a letter": {**base, "weekly_sales": [5, "a", 3, 4, 5]},
        "Sales contain a decimal": {**base, "weekly_sales": [1, 2, 3, 4, 2.5]},
        "Sales contain True": {**base, "weekly_sales": [1, 2, 3, 4, True]},
        "Pack size is 0": {**base, "pack_size": 0},
        "Missing keys": {"product_name": "x"},
    }


def render(product_input=None):
    st.subheader("Data and validation")

    try:
        products = data_io.load_products(os.path.join(DATA_DIR, PRODUCTS_FILE))
        sales = data_io.load_sales(os.path.join(DATA_DIR, SALES_FILE))
    except (ValueError, FileNotFoundError) as err:
        st.error(f"Could not load data: {err}")
        return

    if products.empty:
        st.warning("The products file has no rows.")
        return

    status = _check_all(products, sales)
    total = len(status)
    valid = int((status["Status"] == VALID).sum())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Products", total)
    m2.metric("Sales records", len(sales))
    m3.metric(
        "Min. weeks",
        int(status["Weeks"].min()),
        help=f"Required: {config.MIN_WEEKS}",
    )
    m4.metric("Valid", f"{valid}/{total}")
    st.caption("Synthetic shop data, 9 weeks of sales per product.")

    tab_a, tab_b, tab_c, tab_d = st.tabs(
        ["Overview", "Data", "Try it", "Invalid cases"]
    )

    with tab_a:
        left, right = st.columns([3, 2])
        with left:
            pid = st.selectbox("Product", list(products["product_id"]), key="dv_pid")
            part = sales[sales["product_id"] == pid]
            st.line_chart(part.set_index("week")["units_sold"], height=240)
            st.caption("Units sold per week. The last point is the most recent week.")
        with right:
            latest = (
                sales.groupby("product_id")
                .tail(1)
                .set_index("product_id")["units_sold"]
                .reindex(products["product_id"])
            )
            st.markdown("**Latest week, all products**")
            st.bar_chart(latest, height=240)
        st.dataframe(status, hide_index=True, width="stretch")

    with tab_b:
        left, right = st.columns(2)
        with left:
            st.markdown("**Products**")
            st.dataframe(products, hide_index=True, width="stretch")
        with right:
            st.markdown("**Weekly sales (rows = week)**")
            st.dataframe(
                sales.pivot(index="week", columns="product_id", values="units_sold"),
                width="stretch",
            )

    with tab_c:
        if product_input is not None:
            current = data_io.validate_inputs(product_input)
            if current:
                for message in current:
                    st.error(f"Current input: {message}")
            else:
                st.success("Current input is valid")
            st.divider()

        c1, c2 = st.columns([2, 3])
        name = c1.text_input("Product name", "Instant noodles", key="dv_name")
        sales_text = c2.text_input(
            "Weekly sales (comma separated)",
            "30,48,35,52,33,50,36,47,55",
            key="dv_sales",
        )
        d1, d2, d3, d4 = st.columns(4)
        stock = d1.number_input("Stock", value=10, step=1, key="dv_stock")
        price = d2.number_input("Unit price", value=3000.0, key="dv_price")
        budget = d3.number_input("Budget", value=150000.0, key="dv_budget")
        pack = d4.number_input("Pack size", value=5, step=1, key="dv_pack")

        issues = data_io.validate_inputs(
            {
                "product_name": name,
                "weekly_sales": _parse_sales(sales_text),
                "current_stock": int(stock),
                "unit_price": float(price),
                "budget": float(budget),
                "pack_size": int(pack),
            }
        )
        if issues:
            for message in issues:
                st.error(message)
        else:
            st.success("Input is valid")

    with tab_d:
        rows = []
        for title, data in _cases().items():
            issues = data_io.validate_inputs(data)
            rows.append(
                {
                    "Case": title,
                    "Result": "✓ valid" if not issues else "✗ " + "; ".join(issues),
                }
            )
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.caption("Invalid input never crashes the app. It returns a list of messages.")


if __name__ == "__main__":
    st.set_page_config(page_title="Data and validation", layout="wide")
    render()