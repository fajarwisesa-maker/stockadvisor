# StockAdvisor — Project Execution Blueprint

## Context
A 6-student team has 3 weeks to deliver an explainable AI Agent (25% of course grade) that tells a small Indonesian shop owner **which products to restock and how many units to buy**, using **Bayes' theorem + SAW** as the decision core (no LLM decisions, no deep learning, no GPU). The team uploaded `Practice.zip` (7 learning notebooks) and wants to know which coding patterns to reuse. This plan is the full blueprint; on approval it gets saved into the project folder together with a code skeleton and contract tests (see "Execution after approval" at the end).

**Status labels used below:** ✅ CONFIRMED (verified by me) · 🔶 ASSUMPTION (illustrative, must be labeled in report/app) · 📋 PLANNED (not built yet). Nothing is implemented yet.

---

## 1. Executive overview
- **What we build:** Streamlit app → user enters weekly sales, stock, unit price, budget → **Bayes** estimates P(high demand next week) from last week's sales → **two-point demand scenario** turns that into expected shortage/excess for each candidate order size → **SAW** ranks feasible order sizes → app shows the winner and every intermediate number.
- **Key design decisions (decided, not options):**
  1. **One evidence observation per decision** (last week's sales, classified Low/Normal/High). No "daily sales are independent" assumption.
  2. **Demand levels come from the shop's own history** (lower-half mean and upper-half mean around the median) → prior P(H)=0.5 is justified by construction; owner may override it for known events (payday, Ramadan) 🔶.
  3. **SAW normalization uses fixed reference scales**, not textbook `min/x` (divides by zero when cost or shortage = 0) and not min-max (✅ verified: with min-max our example picks q=25 whatever the evidence says, so Bayes would have no effect).
  4. **Budget is a hard constraint, not a criterion** → prevents double counting with purchase cost.
- **Proof that Bayes and SAW are connected (✅ computed):** same history, same stock and budget; only last week changes → last week 55 units ⇒ P(H)=0.80 ⇒ order **35**; last week 28 units ⇒ P(H)=0.17 ⇒ order **25**.

---

## 2. Reference notebook analysis (✅ inspected: all code + markdown cells of all 7 notebooks; saved cell outputs not reviewed)

### 2.1 Per-notebook workflow and lessons

**1. Brain_Tumor_Classification (24 cells)** — 4-class MRI classification using VGG16 (Keras) and a Gradio demo.
Flow: git clone dataset [1] → imports [3] → constants `IMG_SIZE`, `CATEGORIES` [5] → `create_training_data()` / `create_testing_data()` read+resize images, pickle arrays [6–7] → strip VGG16 last 3 layers, add Dense(4) [14] → compile/fit 50 epochs [15–17] → evaluate + `classification_report` [18–20] → single-image predict [21] → `gr.Interface(fn=predict_brain_tumor, inputs, outputs)` [23].
Reusable: **constants block at the top** [5]; **UI calls one pure function** that returns a formatted result [23] → exactly how `app.py` should call `recommend()`.
Do not reuse: VGG16/TensorFlow/OpenCV/pickle. Anti-patterns to learn from: [6] and [7] are the same function copy-pasted (should be one function with a `folder` parameter); imports repeated [3]/[10]; `pip install keras` [4] runs *after* importing keras.

**2. Classification_CIFAR_Dataset (30 cells)** — CNN on CIFAR-10 (greyscale).
Flow: imports [1] → load [2] → plot samples [4,6] → grey + scale /255 [5,7] → one-hot [9–11] → reshape [12] → CNN [14] → fit with EarlyStopping [16–17] → save/load .h5 [18–19] → accuracy/loss curves [20–21] → predict → inverse one-hot → confusion matrix [22–25] → heatmap [26] → predicted-vs-actual grid [29].
Reusable: **compute first, plot after** (`cm` computed in [25], drawn in [26]) → our modules compute, `app.py` draws. **Fixed label list** [3] → fixed evidence categories `["low","normal","high"]`.
Do not reuse: CNN, Keras. Lessons: the 3×7 plotting loop is copy-pasted three times [4,6,29] (write a helper); the test set is used as `validation_data` and for EarlyStopping [17] = test leakage — a reminder to keep test inputs separate from tuning.

**3. Context_Based_QA_Chatbot_ (20 cells)** — extractive QA with HuggingFace `pipeline("question-answering")`, a console chat loop, and simple memory.
Flow: install/import transformers [1–2] → model + long context [3] → wrapper `ask_question(question, context)` prints and returns [5] → repeated calls [6–9] → `while True: input()` loop with "exit" [11–13] → `conversation_history: List[Dict]` [15] → `resolve_pronouns()` rule [16] → loop that stores `{question, resolved_question, answer}` [18].
Reusable: **thin wrapper function with clear inputs → returns dict** [5] → `recommend(product_input, params)`; **history as list of dicts** [15,18] → optional `st.session_state["history"]` of past recommendations; **type hints** [15–16].
Do not reuse: transformers model (would put an LLM-ish component near the decision; not needed). Bug worth showing the team: `resolve_pronouns` uses `str.replace("it", …)`, which also replaces "it" inside words like "with"/"limit" — the kind of bug unit tests catch.

**4. DL_RNN (23 cells)** — SMS spam with SimpleRNN and LSTM (titled "SPAM DETECTION").
Flow: imports [1] → `read_csv(sep="\t", names=[...], header=None)` [2] → loop mapping `ham→0, spam→1` [3] → class bar chart [4] → constants + **sanity check** `print(len(texts) == training+validation)` [5] → tokenize, pad, seeded shuffle, split [6–7] → RNN fit [8] → history curves [9] → predict, threshold 0.5 [10–11] → confusion matrix + report [12–14] → same for LSTM [16–22].
Reusable: **map a number to a category with a threshold rule** [11] (`np.where(pred>0.5,1,0)`) → `classify_evidence()` (ratio → low/normal/high); **sanity checks** [5] → turn into `assert` in tests; **fixed random seed** [7] → reproducibility habit.
Do not reuse: RNN/LSTM, tokenizer. Lessons: hard-coded `5572` [5] (use `len(data)`); `confusion_matrix(y_pred, y_test)` [13,20] has arguments reversed (sklearn expects `y_true` first); loss plot is labeled "training acc" [9,17].

**5. Iris_NN_SVM_NV_RFT_KNN (39 cells)** — five classifiers on Iris: MLP, SVM (linear/poly), GaussianNB, Random Forest, KNN.
Flow: markdown heading per step (Load / Split / Define / Compile / Train / Evaluate) [3–16] → ROC-AUC [17] → SVM fit/predict/confusion/report [21–24] → **GaussianNB fit/predict/report** [26–27] → RF [30–33] → KNN [35–36] → markdown "explanation????" [37].
Reusable: **one markdown heading per pipeline step** → our Colab demo notebook and module order; **same evaluate block for every model** → same test template for every module.
GaussianNB lesson (important): `GaussianNB().fit(X,y).predict(X_test)` hides the prior, the likelihoods and the posterior inside sklearn — a lecturer can't see Bayes' theorem. StockAdvisor must compute `P(H|E) = P(E|H)P(H) / [P(E|H)P(H) + P(E|L)P(L)]` explicitly. We learn the *concept* (prior × likelihood → posterior, pick class), not the classifier.
Bugs to show the team: [4] `np.shape(x)` → NameError (variable is `X`); [32] `rf_clf.predict()` has no argument → TypeError, so [33] reports a stale `y_pred` from Naive Bayes; [24] variable named `linear` holds the poly model's AUC (names swapped); [37] the explanation was never written — our project must not end like that.

**6. NLP_Classification (17 cells)** — spam vs ham with TF-IDF + Logistic Regression, RandomizedSearchCV, jcopml plots.
Flow: numbered plan (Load → Preprocess → Features → Train → Evaluate) [1] → imports [4] → `read_csv` → `X`, `y` [6–7] → split [9] → `Pipeline([('prep', TfidfVectorizer()), ('algo', LogisticRegression())])` + hyper-parameter search [12] → report/confusion plots [14–15].
Reusable: **written step plan before code** [1] → our README/pseudocode first; **Pipeline = chain of named steps** [12] → `pipeline.py` chains `validate → classify_evidence → posterior → demand_levels → evaluate → saw_rank → explain`.
Do not reuse: TF-IDF, LogisticRegression, hyper-parameter search, jcopml. Lesson: [1] is a markdown-style plan placed in a **code** cell → SyntaxError if run.

**7. Spam_detection_RFT (51 cells)** — SMS spam, text cleaning, Bag-of-Words/TF-IDF, engineered features, Random Forest.
Flow: mount Drive [1] → load TSV [3] → **one small function per cleaning step, applied with `.apply()` into a new column** (`remove_punc` [7], `tokenize` [9], `remove_stopwords` [11], `stemming` [13], `lemmatizer` [15]) → save cleaned CSV [17] → combined `clean_text()` [20] → CountVectorizer / n-grams / TF-IDF [22–30] → engineered columns `body_len`, `punct%` [34] → histograms by class [35–36] → split [38] → fit vectorizer on train only, transform test [40] → RF + precision/recall/F1 + heatmap [46] → report [49–50].
Reusable: **small single-purpose functions + new DataFrame column per derived quantity** [7–15, 34] → `inventory.py` builds a table with columns `position, cost, exp_shortage, exp_excess, feasible`; **save intermediate results to CSV** [17] → export the ranking table; **fit on train, transform test** [40] → in Bayes, baseline is computed from *past* weeks only, never including the evidence week.
Do not reuse: NLTK, vectorizers, RF, yellowbrick. Lessons: [19] and [32] call `read_csv(..., sep='\t')` without `header=None`, so the first SMS becomes the header and is lost; [49] creates random `true`/`pred` arrays that are never used (dead code).

### 2.2 Reference-analysis table

| Reference notebook | Main approach | Useful coding pattern | Potential StockAdvisor application | Reuse decision |
|---|---|---|---|---|
| Brain_Tumor_Classification | VGG16 transfer learning + Gradio | Constants block [5]; UI wraps one predict function [23] | `config.py` constants; `app.py` → `recommend()` | Reuse pattern only; drop all DL |
| Classification_CIFAR_Dataset | CNN, confusion-matrix heatmap | Compute-then-plot separation [25→26]; fixed label list [3] | Modules return data, `app.py` charts; fixed evidence labels | Reuse pattern only |
| Context_Based_QA_Chatbot_ | HF QA pipeline, chat loop, memory | Wrapper returning dict [5]; history list of dicts [15,18]; type hints | `recommend()` contract; optional session history | Reuse pattern; no transformer model |
| DL_RNN | SimpleRNN / LSTM text classifier | Threshold → category [11]; sanity checks [5]; seed [7] | `classify_evidence()`; `assert` tests | Reuse pattern only |
| Iris_NN_SVM_NV_RFT_KNN | MLP, SVM, GaussianNB, RF, KNN | Heading per step; uniform evaluate block; NB concept | Notebook/module order; test template; explicit Bayes | Learn concept; **do not** use GaussianNB |
| NLP_Classification | TF-IDF + LogReg Pipeline | Written step plan [1]; named-step Pipeline [12] | `pipeline.py` step chain; pseudocode-first | Reuse pattern only |
| Spam_detection_RFT | Text cleaning + RF | One function per step + `.apply()` into columns [7–15,34]; save CSV [17]; train-only fit [40] | `inventory.py` DataFrame columns; CSV export; baseline excludes evidence week | **Strongest reuse** (pattern) |

### 2.3 Reference-to-Implementation Mapping

| Reference pattern | Where it appears in the source | What we learn | StockAdvisor module | Planned adaptation |
|---|---|---|---|---|
| One small function per step, applied into a new column | Spam_detection_RFT cells 7, 9, 11, 13, 15, 34 | Each transformation is named, testable, and adds one visible column | `inventory.py` | `evaluate_candidates()` builds `position`, `cost`, `exp_shortage`, `exp_excess`, `feasible` columns, each from one helper (`expected_shortage()`, `expected_excess()`) |
| Threshold rule → category | DL_RNN cell 11 | Turning a number into a label with explicit cut-offs | `bayesian_model.py` | `classify_evidence()`: ratio = latest / baseline median; `<0.8` low, `>1.2` high, else normal 🔶 |
| Explicit prior × likelihood (concept) vs hidden `GaussianNB` | Iris cells 26–27 | sklearn hides the Bayes terms | `bayesian_model.py` | `posterior_high()` returns prior, both likelihoods, evidence probability and posterior so the UI can show each |
| Wrapper function → returns dict | Context_Based_QA_Chatbot_ cell 5 | One entry point, structured output | `pipeline.py` | `recommend(product_input, params) -> dict` is the only function `app.py` calls |
| UI calls a pure function | Brain_Tumor cell 23 (`gr.Interface(fn=...)`) | Interface knows nothing about the model | `app.py` | Streamlit widgets → `recommend()` → display; no math in `app.py` |
| Compute first, plot after | CIFAR cells 25→26 | Plot code never changes results | `app.py` | `st.dataframe` / `st.bar_chart` on the DataFrame returned by `saw_rank()` |
| Named-step pipeline | NLP_Classification cell 12 | A decision = a chain of named steps | `pipeline.py` | Fixed order: validate → evidence → posterior → levels → candidates → evaluate → SAW → explain |
| Sanity check / fixed seed | DL_RNN cells 5, 7 | Check invariants, make runs reproducible | `tests/` | `assert abs(sum(weights)-1) < 1e-9`; probabilities sum to 1; fixed sample data |
| Uniform evaluate block per model | Iris cells 15, 23, 27, 36 | Same check template everywhere | `tests/` | Same test shape per module: input → expected number (hand-calculated) → `pytest.approx` |
| Save intermediate CSV | Spam_detection_RFT cell 17 | Results can be inspected outside code | `app.py` / `data/` | "Download ranking CSV" button; sample data in `data/*.csv` |
| Fit on train only | Spam_detection_RFT cell 40 | Don't let evaluated data leak into parameters | `demand_model.py`, `bayesian_model.py` | Baseline median and demand levels use past weeks only, never the evidence week |
| History as list of dicts | Chatbot cells 15, 18 | Lightweight memory | `app.py` (optional) | `st.session_state["history"]` of previous recommendations |

For each adaptation the code comments will mark: `# Pattern from <notebook> cell N` / `# New StockAdvisor logic`. No notebook code is copied wholesale; the only directly reused things are plain-Python idioms (`.apply`, functions returning dicts, threshold rules).

---

## 3. Requirements and product specification

**Problem statement.** Warung owners restock from memory. They run out of fast sellers (losing customers) or over-buy slow ones (cash tied up, expiry), and have a fixed amount of cash per shopping trip. StockAdvisor recommends, per product, how many units to buy this week within the budget and explains why.

**Persona.** Bu Sari 🔶 (illustrative), 45, runs a warung in Bekasi, restocks weekly at a grosir, writes weekly sales in a notebook, budget ~Rp150.000 per product category per trip, uses a phone, low tolerance for jargon.

**User stories.**
1. As an owner, I enter last weeks' sales, current stock, price and budget for a product and get a recommended order quantity.
2. As an owner, I see *why* (demand was unusually high last week → likely high this week → buying 35 avoids most stock-outs without much leftover).
3. As an owner, if my budget is too small, I am told the best affordable quantity and how much shortage risk remains.
4. As a lecturer/grader, I can see the prior, likelihoods, posterior, normalized SAW values, weights and scores and verify them by hand.
5. As a tester, I can load fixed sample products and get identical results every run.

**Functional requirements (FR).** FR1 select sample product or enter a new one · FR2 enter ≥5 weekly sales values · FR3 current stock (integer ≥0) · FR4 unit price (>0) · FR5 budget (≥0) · FR6 compute evidence class + posterior · FR7 generate candidate quantities (multiples of pack size) · FR8 compute cost, expected shortage, expected excess · FR9 mark infeasible (over budget) · FR10 SAW rank feasible · FR11 show recommendation · FR12 plain-language explanation + limitations · FR13 validation messages · FR14 adjustable weights and prior (advanced panel) · FR15 CSV export of ranking.

**Non-functional (NFR).** Runs on CPU, Python 3.10+, `pip install -r requirements.txt` with only `pandas`, `streamlit`, `pytest`; recommendation in <1 s; deterministic; every number displayed is traceable to a formula in the README; UI text in simple English (Bahasa labels optional).

**Inputs.**
| Field | Type | Rule | On violation |
|---|---|---|---|
| `product_name` | str | non-empty | error "Product name required" |
| `weekly_sales` | list[int] | length ≥5 (≥4 baseline weeks + latest), each ≥0 integer | error; non-numeric → "Sales must be whole numbers ≥ 0" |
| `current_stock` | int | ≥0 | negative → error "Stock cannot be negative" |
| `unit_price` | float | >0 | 0/negative → error |
| `budget` | float | ≥0 | negative → error; 0 → allowed, result q=0 with warning |
| `pack_size` (step) | int | ≥1, default 5 🔶 | error |
| `prior_high` | float | 0<p<1, default 0.5 | error |
| `weights` | dict | each ≥0, sum=1 (UI auto-normalizes sliders) | error in engine if not ~1 |

Special behavior: all-zero baseline (median 0) → evidence ratio undefined → treat as "normal" with a warning "no sales history; recommendation uses prior only"; if `d_high == 0` → recommend 0 with warning. Missing data = blank cells → reject (we do not impute).

**Output (dict from `recommend`).** `evidence` (baseline_median, latest, ratio, class), `bayes` (prior, lik_H, lik_L, p_evidence, posterior), `demand` (d_low, d_high, p_low, p_high), `table` (DataFrame of all candidates incl. infeasible, normalized values, score, rank), `recommended_q`, `explanation` (list of sentences), `warnings` (list), `assumptions` (list).

**Assumptions.** Business: weekly restock; order arrives before the week starts (lead time 0) 🔶; unmet demand is lost (not backordered) 🔶; one product decided at a time (budget per product) 🔶. Technical: demand next week is one of two levels; latest week is the only evidence; parameters in `config.py` are illustrative until justified.

**Excluded from MVP.** DL forecasting, model training, auto-purchasing/payments, POS/supplier APIs, cloud infra, mobile app, real-time sync, LLM decisions, multi-product budget allocation (stretch only).

**Acceptance criteria (measurable).**
- **AC1 (math correctness):** For the worked example (§4.5) `recommend()` returns posterior 0.8000 ±1e-4, recommended q=35, score 0.7798 ±1e-4 — checked by `tests/test_end_to_end.py`.
- **AC2 (Bayes affects decision):** Changing only the latest week from 55 to 28 changes the recommendation from 35 to 25 — checked by test and shown live.
- **AC3 (robustness):** All 14 rows of the test matrix (§9) pass; no input from the matrix crashes the Streamlit app (shows an error message instead) — checked by `pytest` + a live run of 3 invalid inputs.

---

## 4. AI logic and mathematical design

### 4.1 Demand states (definition)
- History `w_1 … w_n` (weekly units sold), n ≥ 5. **Evidence week** = `w_n` (most recent). **Baseline** = `w_1 … w_{n-1}`.
- `m` = median(baseline).
- State **H** ("high-demand week"): next week's demand looks like the upper half of past weeks. State **L**: like the lower half.
- Demand levels (from baseline only, round half up): `D_L = round(mean(b ≤ m))`, `D_H = round(mean(b > m))`. Edge: if all baseline values are equal, `D_L = D_H = m`.

### 4.2 Bayesian update
- **Prior** `P(H) = 0.5`: because H/L are defined by a median split, a random past week is equally likely in either half (justified by construction). Owner may override (e.g. 0.6 in payday week) 🔶.
- **Evidence** `E ∈ {low, normal, high}`: `r = w_n / m`; `low` if r < 0.8, `high` if r > 1.2, else `normal` 🔶 thresholds.
- **Likelihood table** 🔶 (illustrative, encodes "a high week tends to follow a high week"; each row sums to 1):

| | E=low | E=normal | E=high |
|---|---|---|---|
| P(E \| H) | 0.10 | 0.30 | 0.60 |
| P(E \| L) | 0.50 | 0.35 | 0.15 |

- **Posterior:** `P(H|E) = P(E|H)·P(H) / [P(E|H)·P(H) + P(E|L)·(1−P(H))]`.
- **Why no independence problem:** exactly one evidence observation is used per decision, so we never multiply daily likelihoods.
- **Stretch (Member 2, Week 2 only if MVP done):** `estimate_likelihoods(history)` — count pairs (class of week t, state of week t+1) with Laplace (+1) smoothing; use it only if ≥12 weeks; otherwise fall back to the table. This makes the parameters data-derived for the shop.
- **Limitations:** likelihoods are not empirically validated; two states are coarse; seasonality only via manual prior; a correct Bayes calculation ≠ accurate forecast.

### 4.3 Inventory evaluation
- Stock `S0`, pack size `k`, candidates `q ∈ {0, k, 2k, …, q_max}`, with `q_max = max(k, ceil((D_H − S0)/k)·k)` (ordering more than needed to cover D_H is dominated: more cost and excess, no less shortage).
- Position `P = S0 + q`; scenario probabilities `p_H = P(H|E)`, `p_L = 1 − p_H`.
- Expected shortage `ES(q) = p_L·max(0, D_L − P) + p_H·max(0, D_H − P)` [units]
- Expected excess `EX(q) = p_L·max(0, P − D_L) + p_H·max(0, P − D_H)` [units]
- Purchase cost `C(q) = q · price` [Rp]
- Feasible iff `C(q) ≤ budget`. q=0 is always feasible when budget ≥ 0.

### 4.4 SAW
| Criterion | Unit | Type | Rating (normalization) | Weight 🔶 | Justification |
|---|---|---|---|---|---|
| Expected shortage ES | units | cost | `r_S = 1 − ES/U` | 0.5 | Stock-outs send customers to the next warung — biggest pain |
| Expected excess EX | units | cost | `r_E = 1 − EX/U` | 0.3 | Leftover stock ties cash, risks expiry |
| Purchase cost C | Rp | cost | `r_C = 1 − C/C_ref` | 0.2 | Cash outlay matters, but the budget is already enforced as a constraint |

- `U = S0 + q_max` (≥ D_H, so 0 ≤ ES, EX ≤ U ⇒ ratings in [0,1]); **same U for shortage and excess** so one unit short and one unit extra are on the same scale and the weights alone express their relative importance.
- `C_ref = price · q_max`. If `C_ref = 0` (cannot happen since price>0, q_max ≥ k) — guard anyway with r_C = 1.
- **Why not textbook SAW normalization:** `min/x` breaks when the best value is 0 (cost of q=0, shortage of large q); min-max rescales to the observed range, which exaggerates tiny differences — ✅ verified: with min-max the example picks q=25 for both P(H)=0.8 and P(H)=0.17, i.e., Bayes stops mattering. Fixed references also mean removing infeasible alternatives never changes the scores of the others (no rank reversal).
- **No double counting:** budget is a constraint, not a criterion; shortage is counted only in units (no "lost revenue in Rp" criterion that would overlap with cost); excess penalizes only units *beyond* demand, cost penalizes every unit bought — they diverge exactly where it matters (cost rises steadily, excess is 0 until position exceeds D_L).
- `Score(q) = 0.5·r_S + 0.3·r_E + 0.2·r_C`, weights must sum to 1 (tolerance 1e-9).
- **Rank** feasible alternatives by score, descending. **Tie-break** (|Δscore| < 1e-9): smaller q wins (less cash committed; owner can top up mid-week). Infeasible rows are shown greyed with score "—".

### 4.5 Worked example (✅ all numbers verified by script)
Product "Mi instan (bungkus)" 🔶: baseline `[30, 48, 35, 52, 33, 50, 36, 47]`, latest week **55**, S0 = 10, price Rp3.000 🔶, budget Rp150.000, k = 5.
1. m = median = (36+47)/2 = **41.5**; lower half {30,33,35,36} mean 33.5 → **D_L = 34**; upper half {47,48,50,52} mean 49.25 → **D_H = 49**.
2. r = 55/41.5 = 1.325 > 1.2 ⇒ **E = high**.
3. P(H|E) = 0.6·0.5 / (0.6·0.5 + 0.15·0.5) = 0.30/0.375 = **0.80**.
4. q_max = ceil((49−10)/5)·5 = 40; U = 50; C_ref = Rp120.000.

| q | P | ES | EX | C (Rp) | r_S | r_E | r_C | Score |
|---|---|---|---|---|---|---|---|---|
| 0 | 10 | 36.0 | 0.0 | 0 | 0.280 | 1.000 | 1.000 | 0.6400 |
| 5 | 15 | 31.0 | 0.0 | 15.000 | 0.380 | 1.000 | 0.875 | 0.6650 |
| 10 | 20 | 26.0 | 0.0 | 30.000 | 0.480 | 1.000 | 0.750 | 0.6900 |
| 15 | 25 | 21.0 | 0.0 | 45.000 | 0.580 | 1.000 | 0.625 | 0.7150 |
| 20 | 30 | 16.0 | 0.0 | 60.000 | 0.680 | 1.000 | 0.500 | 0.7400 |
| 25 | 35 | 11.2 | 0.2 | 75.000 | 0.776 | 0.996 | 0.375 | 0.7618 |
| 30 | 40 | 7.2 | 1.2 | 90.000 | 0.856 | 0.976 | 0.250 | 0.7708 |
| **35** | **45** | **3.2** | **2.2** | **105.000** | **0.936** | **0.956** | **0.125** | **0.7798** |
| 40 | 50 | 0.0 | 4.0 | 120.000 | 1.000 | 0.920 | 0.000 | 0.7760 |

Check row q=35: ES = 0.2·max(0,34−45) + 0.8·(49−45) = 3.2; EX = 0.2·(45−34) + 0.8·0 = 2.2; score = 0.5·0.936 + 0.3·0.956 + 0.2·0.125 = 0.468 + 0.2868 + 0.025 = 0.7798. **Recommend 35.**

Sensitivity (✅ verified):
| Latest week | E | P(H|E) | Budget | Recommended q | Score |
|---|---|---|---|---|---|
| 55 | high | 0.8000 | 150.000 | 35 | 0.7798 |
| 41 | normal | 0.4615 | 150.000 | 25 | 0.8072 |
| 28 | low | 0.1667 | 150.000 | 25 | 0.8467 |
| 55 | high | 0.8000 | 60.000 | 20 (budget-bound) | 0.7400 |
| any | — | — | 0 | 0 (warning) | — |

### 4.6 Pseudocode
```
recommend(inp, params):
    errors = validate(inp);  if errors: raise ValueError(errors)
    base, latest = inp.weekly_sales[:-1], inp.weekly_sales[-1]
    ev   = classify_evidence(base, latest, params.low_ratio, params.high_ratio)
    bay  = posterior_high(params.prior_high, ev["class"], params.likelihoods)
    lv   = demand_levels(base)                      # d_low, d_high, median
    qs   = generate_candidates(inp.current_stock, lv["d_high"], inp.pack_size)
    tbl  = evaluate_candidates(qs, inp.current_stock, inp.unit_price, inp.budget,
                               lv, {"low": 1-bay["posterior"], "high": bay["posterior"]})
    refs = {"units": inp.current_stock + max(qs), "cost": inp.unit_price * max(qs)}
    ranked = saw_rank(tbl, params.weights, refs)
    best   = select_best(ranked)                    # tie -> smaller q
    return {..., "recommended_q": best, "explanation": explain(...)}
```

---

## 5. Architecture and module contracts
```
stockadvisor/
  config.py            # all 🔶 defaults: thresholds, likelihoods, prior, weights, pack size
  data_io.py           # load sample CSV, validate inputs
  bayesian_model.py    # classify_evidence, posterior_high, (stretch) estimate_likelihoods
  demand_model.py      # demand_levels, scenario_probs
  inventory.py         # generate_candidates, expected_shortage, expected_excess, evaluate_candidates
  saw_engine.py        # normalize, saw_rank, select_best
  explanations.py      # explain -> list[str]
  pipeline.py          # recommend() — the ONLY function app.py calls
  app.py               # Streamlit UI (no math)
  data/sample_products.csv, data/sample_sales.csv
  tests/ test_bayes.py test_demand.py test_inventory.py test_saw.py test_explanations.py test_end_to_end.py test_validation.py
  notebooks/StockAdvisor_walkthrough.ipynb   # Colab: one heading per step (Iris style)
  README.md  requirements.txt
```
| Module | Owner | Key signatures | Errors |
|---|---|---|---|
| `data_io.py` | M1 | `load_sample(path) -> pd.DataFrame`; `validate_inputs(inp: dict) -> list[str]` | returns messages, never raises |
| `bayesian_model.py` | M2 | `classify_evidence(baseline: list[int], latest: int, low_ratio=0.8, high_ratio=1.2) -> dict`; `posterior_high(prior: float, evidence: str, likelihoods: dict) -> dict` | `ValueError` on prior ∉ (0,1), unknown evidence, likelihood rows not summing to 1 |
| `demand_model.py` | M3 | `demand_levels(baseline: list[int]) -> dict`; `scenario_probs(p_high: float) -> dict` | `ValueError` on empty baseline |
| `inventory.py` | M3 | `generate_candidates(stock: int, d_high: int, step: int) -> list[int]`; `evaluate_candidates(qs, stock, price, budget, levels, probs) -> pd.DataFrame` (cols `q, position, cost, exp_shortage, exp_excess, feasible`) | `ValueError` on negative stock/price≤0 |
| `saw_engine.py` | M4 | `saw_rank(df, weights: dict, refs: dict) -> pd.DataFrame` (+ `r_shortage, r_excess, r_cost, score, rank`); `select_best(df) -> int` | `ValueError` if weights don't sum to 1, missing columns, or no feasible row |
| `explanations.py` | M6 | `explain(result: dict) -> list[str]` | never raises; falls back to generic text |
| `pipeline.py` | M5 (with M6) | `recommend(product_input: dict, params: dict \| None = None) -> dict` | raises `ValueError(list_of_messages)` after validation |
| `app.py` | M5 | — | catches `ValueError`, shows `st.error` per message |

Dictionary keys are frozen in `config.py` constants (e.g., `COL_SHORTAGE = "exp_shortage"`) so modules can't drift.

---

## 6. Team allocation (6 members)
Each member also: reviews one other module's PR, writes their module's README section and report subsection, and presents their part (~20 s) in the demo.

| # | Role | Tasks & deliverables | Study (patterns) | Depends on / collaborates | Tests owned | Done when (deadline) | Backup for |
|---|---|---|---|---|---|---|---|
| M1 | Requirements & Data | Requirements doc; `data/sample_*.csv` (3 products: high-demand mi instan, sufficient-stock minyak goreng, budget-limited gula 🔶); `data_io.py`; `config.py` with assumption labels; assumptions table in README | Spam_detection_RFT [3,17] (read/save CSV, `header=None` lesson); DL_RNN [2] | All (schema), M6 (validation tests) | `test_validation.py` (negative stock, zero price, malformed sales, empty history) | Schema + sample data merged Day 3; validation Day 5 | M5 (UI forms) |
| M2 | Bayesian Model | `bayesian_model.py`; hand-calc sheet for posterior of all 3 evidence classes; parameter-justification paragraph; stretch: `estimate_likelihoods` | Iris NB [26–27] (concept vs black box); DL_RNN [11] threshold rule | M3 (shares baseline/median definition) | `test_bayes.py` (0.80 / 0.4615 / 0.1667; prior edge cases; row-sum check) | Day 5 | M3 |
| M3 | Inventory Simulation | `demand_model.py`, `inventory.py`; Excel cross-check of the §4.5 table | Spam_detection_RFT [7–15, 34] (`.apply`, derived columns) | M2 (posterior), M4 (column names) | `test_demand.py`, `test_inventory.py` (ES/EX for q=0,25,35,40; candidate generation; S0≥D_H) | Day 5 | M4 |
| M4 | SAW Engine | `saw_engine.py`; normalization justification incl. min-max counter-example; weight sensitivity table | CIFAR [25–26] compute-vs-plot; NLP_Classification [12] pipeline idea | M3 (table), M6 (tie tests) | `test_saw.py` (ratings in [0,1], weights sum, tie → smaller q, infeasible excluded, weight change changes rank) | Day 5 | M2 |
| M5 | Streamlit Interface & integration owner | `app.py`; `pipeline.py` with M6; sample-product selector; advanced panel (prior, weights sliders auto-normalized); charts; CSV download; fallback "Demo mode" button loading fixed inputs | Brain_Tumor [23] (UI → one function); Chatbot [5, 15–18] (wrapper, history) | All modules via `recommend()` | Manual UI checklist; `test_end_to_end.py` with M6 | UI skeleton with stub `recommend()` Day 7; full Day 12 | M6 |
| M6 | Testing, Explainability, Integration QA | `explanations.py`; test matrix; `test_end_to_end.py`; integration checkpoints; demo script + backup video; limitations section | DL_RNN [5] sanity checks; Iris uniform evaluate blocks; Chatbot [16] bug as test example | All | `test_explanations.py`, `test_end_to_end.py`, AC1–AC3 | Matrix Day 4; E2E Day 10; demo-ready Day 18 | M1 |

Integration is shared: M5 owns `pipeline.py` wiring, M6 owns checks, every module owner fixes their own integration bugs.

---

## 7. Three-week roadmap (Day 1 = Mon 23 Nov 2026 if you start tomorrow — shift dates to your real deadline)

**Week 1 — Foundation & algorithms**
| Day | Checkpoint | Owner (fallback) |
|---|---|---|
| 1 | Kick-off; everyone reads §2 + their notebook cells; repo + `requirements.txt`; freeze §4 math | M6 (M1) |
| 2 | Interface contracts merged as stubs (`config.py` keys, signatures); sample data v1 | M1 (M5) |
| 3 | Hand-calc sheet of §4.5 in Excel by M2+M3+M4 independently — must match | M4 (M2) |
| 4 | Test matrix written (tests may fail) | M6 (M1) |
| 5 | **Milestone:** Bayes, inventory, SAW pass their unit tests independently | each owner |
| 6–7 | First end-to-end call `recommend()` in Colab notebook on sample product 1 (integrate early) | M5 (M6) |

**Week 2 — Integration & app**
| Day | Checkpoint | Owner |
|---|---|---|
| 8 | `pipeline.py` complete; AC1 test passes | M5/M6 |
| 9 | Streamlit inputs + results table + recommendation | M5 |
| 10 | Explanations + intermediate values panel; AC2 test passes | M6/M5 |
| 11 | Validation messages in UI; all 3 sample products run | M1/M5 |
| 12 | **Milestone:** full app run-through by someone who didn't build it | M6 |
| 13–14 | Buffer / stretch (likelihood estimation, Bahasa labels) only if Day 12 passed | M2 |

**Week 3 — Validation & delivery**
| Day | Checkpoint | Owner |
|---|---|---|
| 15 | All test-matrix rows pass; manual verification of 2 more products | M6 |
| 16 | **Feature freeze** (bug fixes only after this) | M6 |
| 17 | Report draft (each member writes own section); slides v1 | M1 coordinates |
| 18 | Demo rehearsal ×2; record backup video; fixed-input demo mode tested | M5/M6 |
| 19 | Report + slides final; README setup tested on a fresh Colab/laptop | M1/M4 |
| 20 | Final rehearsal; Q&A prep (each member explains another's module) | all |
| 21 | Submit | M6 (M1) |

---

## 8. Data plan
- `sample_products.csv`: `product_id, name, unit, unit_price, current_stock, pack_size, budget` — prices/budgets 🔶 illustrative, **not** market data.
- `sample_sales.csv`: `product_id, week, units_sold` (9 weeks per product; week 9 = evidence week). Synthetic; never claimed to represent real market behavior.
- Products: **P1 Mi instan** (worked example: high evidence, low stock) · **P2 Minyak goreng 1 L** (stock already ≥ D_H → expect q=0) · **P3 Gula 1 kg** (budget smaller than cost of covering D_L → budget-bound). M1 designs P2/P3 values; M3 hand-calculates expected outputs before tests are written.
- Observed vs assumed: sales/stock/price/budget = *inputs* (synthetic for demo); thresholds, likelihoods, prior, weights, pack size, lead time = 🔶 assumptions in `config.py`, each with a comment and shown in the app's "Assumptions" expander.

---

## 9. Testing & validation
| # | Case | Input | Expected | Check |
|---|---|---|---|---|
| T1 | Low stock + high evidence | §4.5 | q=35, P(H)=0.80 | AC1 |
| T2 | Low stock + low evidence | latest 28 | q=25, P(H)=0.1667 | AC2 |
| T3 | Sufficient stock | S0 ≥ D_H | q=0 | ES=0 for q=0 |
| T4 | Limited budget | budget 60.000 | q=20, warning "budget-bound" | q·price ≤ budget |
| T5 | Zero budget | budget 0 | q=0 + warning | no crash |
| T6 | Zero sales | all weeks 0 | q=0, warning "no history" | no division by zero |
| T7 | Empty/malformed history | `[]`, `[5,"a"]`, 3 weeks | ValueError with message | message text |
| T8 | Invalid price | 0, −1 | ValueError | — |
| T9 | Negative stock | −3 | ValueError | — |
| T10 | Infeasible quantities | budget 20.000 | rows q≥10 `feasible=False`, excluded from rank | other scores unchanged vs unconstrained run |
| T11 | Equal SAW scores | hand-built 2-row table with identical ratings | smaller q chosen | `select_best` |
| T12 | Weight change | w=(0.2,0.3,0.5) on §4.5 | q=0, score 0.856 ✅ (cost-heavy weights stop all buying — a good slide on why weights must be justified) | rank differs from T1 |
| T13 | Evidence change | latest 55 → 41 → 28 | posterior 0.80 → 0.46 → 0.17 | monotone posterior |
| T14 | Probability → inventory | p_H 0.8 vs 0.17 | ES/EX columns differ, q differs | AC2 |
Plus invariants: likelihood rows sum to 1; posterior ∈ (0,1); ratings ∈ [0,1]; weights sum to 1; scores of feasible rows unchanged when infeasible rows are removed.
**Mathematical correctness ≠ predictive accuracy:** tests prove the formulas are implemented as specified. Whether P(H)=0.8 is *realistic* is not tested and must be stated as a limitation. Optional (stretch): a naive backtest on synthetic history (how often H was correctly flagged) — reported as illustrative only. Confusion matrices from the notebooks are not the right tool for our deterministic calculations.

---

## 10. Explainability & demo
App sections (top → bottom): Inputs · **Step 1 Evidence** (median, latest, ratio, class) · **Step 2 Bayes** (prior, P(E|H), P(E|L), posterior, formula with numbers substituted) · **Step 3 Demand scenario** (D_L, D_H, probabilities) · **Step 4 Alternatives table** (q, cost, ES, EX, feasible) · **Step 5 SAW** (weights, ratings, scores, rank, bar chart) · **Recommendation** card · **Why** (3–4 sentences from `explain()`, e.g. "Last week (55) was 33% above your usual 41.5, so high demand is likely (80%). Ordering 35 brings stock to 45: expected shortage 3.2 units, expected leftover 2.2 units, cost Rp105.000 of your Rp150.000.") · **Limitations & assumptions** expander.

Two-minute demo: (0:00) Bu Sari's problem — ran out of mi instan last week · (0:20) enter P1 data · (0:40) Step 1–2: evidence high → 80% · (1:00) Step 3–5 table and SAW → 35 · (1:25) change last week to 28 → recommendation 25 (Bayes matters) · (1:45) set budget 60.000 → 20 with warning · (2:00) close. **Fallback:** "Demo mode" button with fixed inputs + recorded video + Colab notebook printing the same tables.

---

## 11. Project management
- **Repo:** one GitHub repo (or shared Google Drive folder if Git is too new); branch per member `m2-bayes`; PR needs 1 reviewer + green `pytest`.
- **Naming:** snake_case files/functions, one module per owner, tests `test_<module>.py`.
- **Environment:** Python 3.10+, `requirements.txt` = `pandas`, `streamlit`, `pytest` (pinned versions). Colab for experiments; Streamlit run locally (`streamlit run stockadvisor/app.py`).
- **Exchange process:** contracts in `config.py` + signatures frozen Day 2; any change = PR tagged `contract-change` approved by M5 and M6.
- **Tracking:** GitHub Issues or a shared sheet (task, owner, status, blocker). Daily 10-line WhatsApp stand-up: done / next / blocked. Blocker unanswered 24 h → backup member takes it.
- **Feature freeze:** Day 16. **Final integration checklist:** all tests green · README setup from scratch works · demo mode works offline · assumptions visible in app · each member can explain posterior + SAW for the worked example.

---

## 12. Risks
| Risk | L | I | Prevention | Fallback |
|---|---|---|---|---|
| Bayesian assumptions challenged | M | H | Label 🔶, justify prior by median split, show formula | Stretch: estimate likelihoods from history |
| Not enough data to justify probabilities | H | M | Say so explicitly in report | Present as configurable expert parameters |
| Weak Bayes→demand link | L | H | Two-point scenario + AC2 test | — (already designed) |
| Wrong SAW normalization | M | H | Fixed references + min-max counter-example | Unit tests on ratings |
| Double counting | L | M | Budget = constraint; units vs Rp separated | Drop cost criterion (weights 0.6/0.4) |
| Infeasible recommendation | L | H | Feasibility filter before ranking; q=0 always feasible | Test T10 |
| Interface mismatch | M | H | Stubs Day 2, frozen keys | M5/M6 integration day |
| Late integration | M | H | First E2E Day 6–7 | Colab notebook as demo |
| Poor data quality | M | M | Validation rules §3 | Sample data |
| Streamlit bugs | M | M | No math in app; demo mode | Colab + video |
| Uneven workload | M | M | Backup column, daily stand-up | Re-assign at Day 7 review |
| Scope creep | H | M | Stretch only after Day 12 milestone | Feature freeze Day 16 |
| Not enough test time | M | H | Tests written Day 4 (before code done) | Prioritize T1, T2, T4, T5, T7 |

---

## 13. Final deliverables checklist
Working app (AC1–AC3 pass) · Bayes implemented per §4.2 with hand-check · inventory per §4.3 · SAW per §4.4 · `recommend()` end-to-end · explanations + limitations in UI · sample data + assumptions table · reference analysis (§2) + mapping table · unit + integration tests green (`pytest` output screenshot in report) · README (setup, formulas, assumptions) · report · slides · live demo + demo mode + video.

**First five actions:**
1. Every member reads §2 and opens their notebook cells to see the pattern (Day 1).
2. M2+M3+M4 independently reproduce the §4.5 table in Excel; mismatches = misunderstanding, fix now.
3. Merge stubs + `config.py` contracts so everyone codes against the same keys (Day 2).
4. M6 writes T1, T2, T4, T5, T7 as failing tests before implementation (Day 4).
5. M5 builds the Streamlit shell against a stub `recommend()` so the UI isn't waiting on the math.

---

## Execution after approval (what I will do in this session)
1. Save this blueprint as `D:\Downloads\AI Agent Project\docs\StockAdvisor_Blueprint.md`.
2. Scaffold `D:\Downloads\AI Agent Project\stockadvisor\` per §5: `config.py` (all 🔶 defaults with comments), module files with **signatures + docstrings + `raise NotImplementedError`** (members implement their own module), `data/sample_products.csv` + `sample_sales.csv` (P1 exact worked example; P2/P3 drafts), `requirements.txt`, `README.md` skeleton.
3. Write contract tests in `tests/` encoding §4.5 and the T1–T14 matrix (they will fail until members implement — that is intended).
4. Verify: `python -m pytest` runs and collects all tests (failures = NotImplementedError expected); separately confirm the §4.5 numbers with a throwaway script in the scratchpad (already done once in planning).
I will not write the full implementations unless you ask — the team members should own them for grading and Q&A.
