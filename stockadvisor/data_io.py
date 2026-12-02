"""Load sample data and validate user input.

Owner: Member 1. Tests: tests/test_validation.py

Reference notes
---------------
* DL_RNN cell 2 reads a TSV with `header=None` and explicit column names.
  Spam_detection_RFT cells 19 and 32 forget `header=None`, so the first SMS
  silently becomes the header and is lost. Our CSVs HAVE a header row, so use
  the default `pd.read_csv(path)` and check the column names explicitly.
* Validation returns a list of human-readable messages instead of crashing,
  so app.py can show each one with st.error().
"""

import pandas as pd

import config

PRODUCT_COLUMNS = ["product_id", "name", "unit", "unit_price",
                   "current_stock", "pack_size", "budget"]
SALES_COLUMNS = ["product_id", "week", "units_sold"]

INPUT_KEYS = ["product_name", "weekly_sales", "current_stock",
              "unit_price", "budget", "pack_size"]


def load_products(path):
    """Read data/sample_products.csv; raise ValueError if columns differ from
    PRODUCT_COLUMNS."""
    df = pd.read_csv(path)
    if list(df.columns) != PRODUCT_COLUMNS:
        raise ValueError("Kolom file produk tidak sesuai")
    return df


def load_sales(path):
    """Read data/sample_sales.csv; raise ValueError if columns differ from
    SALES_COLUMNS. Return rows sorted by (product_id, week)."""
    df = pd.read_csv(path)
    if list(df.columns) != SALES_COLUMNS:
        raise ValueError("Kolom file penjualan tidak sesuai")
    return df.sort_values(["product_id", "week"]).reset_index(drop=True)


def build_product_input(products_df, sales_df, product_id):
    """Combine one product row and its sales into the product_input dict
    (keys = INPUT_KEYS; weekly_sales ordered oldest -> newest)."""
    product = products_df[products_df["product_id"] == product_id]
    if product.empty:
        raise ValueError("Product ID not found")

    sales = sales_df[sales_df["product_id"] == product_id].sort_values("week")
    row = product.iloc[0]

    return {
        "product_name": str(row["name"]),
        "weekly_sales": [int(x) for x in sales["units_sold"].tolist()],
        "current_stock": int(row["current_stock"]),
        "unit_price": float(row["unit_price"]),
        "budget": float(row["budget"]),
        "pack_size": int(row["pack_size"]),
    }


def is_whole_number(x):
    return isinstance(x, int) and not isinstance(x, bool)


def is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def check_sales(sales):
    errors = []
    if not isinstance(sales, list) or len(sales) < config.MIN_WEEKS:
        errors.append(f"Enter at least {config.MIN_WEEKS} weeks of sales")
    if isinstance(sales, list):
        for x in sales:
            if not is_whole_number(x) or x < 0:
                errors.append("Sales must be whole numbers >= 0")
                break
    return errors


def validate_inputs(inp):
    """Check a product_input dict. NEVER raises; returns a list of messages
    (empty list = valid).

    Rules (blueprint section 3):
        product_name  non-empty string            -> "Product name required"
        weekly_sales  list of >= config.MIN_WEEKS whole numbers >= 0
                      (bool and float like 2.5 are NOT allowed)
                      -> "Enter at least 5 weeks of sales" /
                         "Sales must be whole numbers >= 0"
        current_stock whole number >= 0          -> "Stock cannot be negative"
        unit_price    number > 0                 -> "Unit price must be greater than 0"
        budget        number >= 0                -> "Budget cannot be negative"
        pack_size     whole number >= 1 (optional, default config.DEFAULT_PACK_SIZE)
        Missing key   -> "<key> is required"
    """
    if not isinstance(inp, dict):
        return ["Input must be a dictionary"]

    errors = []

    for key in INPUT_KEYS:
        if key != "pack_size" and key not in inp:
            errors.append(f"{key} is required")
    if errors:
        return errors

    name = inp["product_name"]
    if not isinstance(name, str) or name.strip() == "":
        errors.append("Product name required")

    errors += check_sales(inp["weekly_sales"])

    stock = inp["current_stock"]
    if not is_whole_number(stock) or stock < 0:
        errors.append("Stock cannot be negative")

    price = inp["unit_price"]
    if not is_number(price) or price <= 0:
        errors.append("Unit price must be greater than 0")

    budget = inp["budget"]
    if not is_number(budget) or budget < 0:
        errors.append("Budget cannot be negative")

    if "pack_size" in inp:
        pack = inp["pack_size"]
        if not is_whole_number(pack) or pack < 1:
            errors.append("Pack size must be at least 1")

    return errors


_ = (pd, config)