"""Member 1 -- input validation and sample data loading. Rows T7, T8, T9."""

import os

import pytest

from data_io import (build_product_input, load_products, load_sales,
                     validate_inputs)

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def test_valid_input_has_no_errors(example_input):
    assert validate_inputs(example_input) == []


@pytest.mark.parametrize("field, value", [
    ("weekly_sales", []),                    # T7 empty
    ("weekly_sales", [5, "a", 3, 4, 5]),     # T7 malformed
    ("weekly_sales", [5, 6, 7]),             # T7 too short
    ("weekly_sales", [5, 6, -1, 4, 5]),      # negative sales
    ("weekly_sales", [5, 6, 2.5, 4, 5]),     # not a whole number
    ("unit_price", 0),                       # T8
    ("unit_price", -1),                      # T8
    ("current_stock", -3),                   # T9
    ("budget", -1),
    ("product_name", ""),
    ("pack_size", 0),
])
def test_invalid_values_reported(example_input, field, value):
    example_input[field] = value
    errors = validate_inputs(example_input)
    assert isinstance(errors, list) and len(errors) >= 1
    assert all(isinstance(e, str) for e in errors)


def test_missing_key_reported(example_input):
    del example_input["budget"]
    assert any("budget" in e for e in validate_inputs(example_input))


def test_zero_budget_is_valid(example_input):  # T5: allowed, pipeline warns
    example_input["budget"] = 0
    assert validate_inputs(example_input) == []


def test_never_raises():
    assert validate_inputs({}) != []


def test_sample_data_loads_and_builds_p1(example_input):
    products = load_products(os.path.join(DATA, "sample_products.csv"))
    sales = load_sales(os.path.join(DATA, "sample_sales.csv"))
    assert set(products["product_id"]) == {"P1", "P2", "P3"}
    inp = build_product_input(products, sales, "P1")
    assert inp["weekly_sales"] == example_input["weekly_sales"]
    assert inp["current_stock"] == 10
    assert validate_inputs(inp) == []
