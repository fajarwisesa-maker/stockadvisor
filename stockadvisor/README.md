# StockAdvisor

Restock advice for small Indonesian shops (warung). StockAdvisor combines **Bayesian reasoning** (how likely is high demand next week?) with **Simple Additive Weighting (SAW)** (which order quantity is the best trade-off?) and explains every number it shows.

Full design, maths, team plan and timeline: [`../docs/StockAdvisor_Blueprint.md`](../docs/StockAdvisor_Blueprint.md).

> **Status: skeleton.** The module files have the agreed function signatures and docstrings and raise `NotImplementedError`. Each member implements their own module until the tests pass.

## Setup
```
pip install -r requirements.txt
python -m pytest          # run from this folder
streamlit run app.py      # run from this folder
```
In Google Colab: upload the folder, `%cd stockadvisor`, then `!python -m pytest`.

## Files and owners
| File | Owner | What it does |
|---|---|---|
| `config.py` | M1 | Shared keys, column names and every **assumption** value |
| `data_io.py` | M1 | Load sample CSVs, validate inputs |
| `bayesian_model.py` | M2 | Evidence class + Bayes posterior P(high demand) |
| `demand_model.py` | M3 | Low/high demand levels from the shop's history |
| `inventory.py` | M3 | Candidate quantities, cost, expected shortage/excess |
| `saw_engine.py` | M4 | SAW ratings, scores, ranking, tie-break |
| `explanations.py` | M6 | Plain-language explanation |
| `pipeline.py` | M5 + M6 | `recommend()`: the only function the app calls |
| `app.py` | M5 | Streamlit UI (no maths in here) |
| `tests/` | everyone (M6 coordinates) | Contract tests from the worked example + test matrix |

## How a recommendation is made
1. **Evidence:** compare last week's sales with the median of the earlier weeks → `low` (<0.8×), `normal`, `high` (>1.2×).
2. **Bayes:** `P(H|E) = P(E|H)·P(H) / [P(E|H)·P(H) + P(E|L)·(1−P(H))]`, prior 0.5.
3. **Demand scenario:** D_L = mean of the lower-half weeks, D_H = mean of the upper-half weeks; demand is D_H with probability P(H|E).
4. **Inventory:** for each order quantity q, compute cost, expected shortage and expected excess. Quantities above the budget are marked infeasible.
5. **SAW:** `score = 0.5·(1−ES/U) + 0.3·(1−EX/U) + 0.2·(1−C/C_ref)`. The highest score wins, and a tie goes to the smaller q.

## Expected results on the sample data (checked against a reference implementation)
| Product | Evidence | P(high) | D_L / D_H | Recommended | Note |
|---|---|---|---|---|---|
| P1 Mi instan | high | 0.80 | 34 / 49 | **35** | Worked example (blueprint §4.5) |
| P2 Minyak goreng 1 L | normal | 0.46 | 12 / 15 | **0** | Stock (25) already covers high demand |
| P3 Gula pasir 1 kg | high | 0.80 | 22 / 27 | **10** | Budget-bound: without the budget limit it would be 25 |

## Assumptions (also shown in the app)
All values in `config.py` marked ASSUMPTION are illustrative team choices, **not** measured facts: evidence thresholds, likelihood table, prior, SAW weights, pack size, zero lead time, lost sales. The sample data is synthetic. Because the maths is correct, the calculations can be trusted, but that does not prove the probabilities are accurate for a real shop.
