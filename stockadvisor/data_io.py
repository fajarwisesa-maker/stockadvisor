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

# Keys of the product_input dict passed to pipeline.recommend()
INPUT_KEYS = ["product_name", "weekly_sales", "current_stock",
              "unit_price", "budget", "pack_size"]


def load_products(path):
    """Read data/sample_products.csv; raise ValueError if columns differ from
    PRODUCT_COLUMNS."""
    raise NotImplementedError("Member 1: implement load_products")


def load_sales(path):
    """Read data/sample_sales.csv; raise ValueError if columns differ from
    SALES_COLUMNS. Return rows sorted by (product_id, week)."""
    raise NotImplementedError("Member 1: implement load_sales")


def build_product_input(products_df, sales_df, product_id):
    """Combine one product row and its sales into the product_input dict
    (keys = INPUT_KEYS; weekly_sales ordered oldest -> newest)."""
    raise NotImplementedError("Member 1: implement build_product_input")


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
    raise NotImplementedError("Member 1: implement validate_inputs")


_ = (pd, config)  # remove once used
