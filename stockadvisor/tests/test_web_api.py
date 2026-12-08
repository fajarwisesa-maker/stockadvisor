"""Tes API web cadangan: angka harus sama dengan pipeline.recommend()."""

import pytest
from fastapi.testclient import TestClient

from web.server import app

client = TestClient(app)

P1 = {
    "product_name": "Mi instan",
    "weekly_sales": [30, 48, 35, 52, 33, 50, 36, 47, 55],
    "current_stock": 10,
    "unit_price": 3000,
    "budget": 150000,
    "pack_size": 5,
}


def post(inp, params=None):
    body = {"product_input": inp}
    if params is not None:
        body["params"] = params
    return client.post("/api/recommend", json=body)


def test_index_and_products():
    assert client.get("/").status_code == 200
    data = client.get("/api/products").json()
    assert [p["id"] for p in data["products"]] == ["P1", "P2", "P3"]
    assert data["products"][0]["unit"] == "bungkus"


def test_worked_example():
    r = post(P1).json()
    assert r["recommended_q"] == 35
    assert r["bayes"]["posterior"] == pytest.approx(0.8)
    assert r["recommended_row"]["score"] == pytest.approx(0.7798, abs=1e-4)
    assert len(r["table"]) == 9 and r["warnings"] == []


def test_low_evidence_changes_order():
    inp = {**P1, "weekly_sales": P1["weekly_sales"][:-1] + [28]}
    assert post(inp).json()["recommended_q"] == 25


def test_budget_bound_warning():
    r = post({**P1, "budget": 60000}).json()
    assert r["recommended_q"] == 20
    assert r["warnings"][0]["code"] == "budget"
    assert "35" in r["warnings"][0]["text"]
    infeasible = [row for row in r["table"] if not row["feasible"]]
    assert infeasible and all(row["score"] is None for row in infeasible)


def test_zero_budget():
    r = post({**P1, "budget": 0}).json()
    assert r["recommended_q"] == 0
    assert r["warnings"][0]["code"] == "budget_zero"


@pytest.mark.parametrize("bad, field", [
    ({"weekly_sales": [30, "abc", 35, 52, 33]}, "weekly_sales"),
    ({"weekly_sales": [30, 48, 35]}, "weekly_sales"),
    ({"unit_price": 0}, "unit_price"),
    ({"current_stock": -3}, "current_stock"),
    ({"product_name": " "}, "product_name"),
])
def test_invalid_input_returns_422(bad, field):
    r = post({**P1, **bad})
    assert r.status_code == 422
    assert field in [e["field"] for e in r.json()["errors"]]


def test_weights_are_normalized():
    r = post(P1, {"weights": {"shortage": 2, "excess": 3, "cost": 5}}).json()
    assert sum(r["params_used"]["weights"].values()) == pytest.approx(1)
    assert r["recommended_q"] == 0  # bobot berat ke biaya (T12 di blueprint)


def test_bad_params_rejected():
    assert post(P1, {"prior_high": 1.5}).status_code == 422
    assert post(P1, {"weights": {"shortage": 0, "excess": 0, "cost": 0}}).status_code == 422
