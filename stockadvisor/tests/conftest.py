"""Shared test fixtures. Lets tests `import config`, `import pipeline`, etc.

The numbers below are the worked example in docs/StockAdvisor_Blueprint.md
section 4.5. They were checked by hand and by script; if a test using them
fails, the implementation is wrong, not the number.
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASELINE = [30, 48, 35, 52, 33, 50, 36, 47]


@pytest.fixture
def baseline():
    return list(BASELINE)


@pytest.fixture
def example_input():
    """Worked example: Mi instan, last week 55, stock 10, Rp3.000, budget Rp150.000."""
    return {
        "product_name": "Mi instan (bungkus)",
        "weekly_sales": BASELINE + [55],
        "current_stock": 10,
        "unit_price": 3000.0,
        "budget": 150000.0,
        "pack_size": 5,
    }
