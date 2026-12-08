# StockAdvisor: Presentation, Demo & Q&A Guide

**Format:** 10 min presentation + live demo, then 7–8 min Q&A.
**File:** `StockAdvisor_Presentation.pptx`. Speaker notes with a full script are attached to each slide (View → Notes / Presenter View).

## 1. Run sheet (10:00)

| Time | Slide | Presenter | Content |
|---|---|---|---|
| 0:00 | 1 Title | M1 | Who we are and what the agent does |
| 0:20 | 2 Problem | M1 | Bu Sari, stock-out vs over-stock, our question |
| 1:00 | 3 Solution | M1 | Perceive → Reason → Decide → Explain, 4 design decisions |
| 1:40 | **4 Pipeline flowchart** | M2 | The 10 steps of `recommend()` (the required flowchart) |
| 2:40 | 5 Bayes | M2 | 55 / 41.5 = 1.33 → high → P(H\|E) = 0.80 |
| 3:30 | 6 Inventory | M3 | D_L 34 / D_H 49, ES, EX, cost per q |
| 4:10 | 7 SAW | M4 | Ratings, weights, chart → q = 35, score 0.7798 |
| 5:00 | 8 Sensitivity | M4 | 55→28 changes 35→25; budget 60k → 20 |
| 5:30 | 9 Architecture & tests | M5 | Modules, config.py, 88 tests passing |
| 6:00 | 10 **Live demo** | M5 drives, M6 narrates | See section 2 |
| 9:40 | 11 Limitations | M6 | Honest assessment (skip if over time) |
| 10:00 | 12 Q&A | all | Leave slide 12 up; backup slides 13–16 (Backup A–D) |

> Replace the placeholders on slide 1 (team names, course, lecturer) before presenting. If your team splits the roles differently, change the presenter names in the notes.

## 2. Demo checklist

**Before the session (10 min early):**
```
cd stockadvisor
python -m pytest            # expect: 88 passed
streamlit run app.py
```
- Keep the browser tab open and zoom in (Ctrl +, ~125–150%) so the room can read it.
- Have the pptx and the browser on the same screen, and switch with Alt+Tab.
- Backup: record a 3–4 min screen video of the demo below and keep it on the desktop.

**Demo script (4:00):**
1. **0:00** Sidebar → **Demo mode (P1 Mi instan)**. Summary: buy **35**, P(high) **80%**, cost Rp105.000 of Rp150.000. Read the explanation aloud.
2. **0:40** *Langkah 1 & 2*: median 41.5, ratio 1.33 → high, Bayes formula with numbers.
3. **1:20** *Steps 3–4* (D_L/D_H, alternatives table) → *Langkah 5* SAW chart → **Download SAW Results (CSV)**.
4. **2:00** Weekly sales: change the last value **55 → 28** → **Recommend** → P(high) **17%**, buy **25**.
5. **2:40** Put 55 back, Budget **60000** → **Recommend** → buy **20** + budget warning.
6. **3:15** Select **P3 Gula pasir** → **Load sample product** → buy **10** (budget-bound, would be 25). Optional: stock **−3** → error message, no crash.
7. **3:45** Open **Asumsi dan keterbatasan**, then go back to the slides.

## 3. Likely Q&A (answer ≤ 30 s each)

| # | Question | Short answer | Who |
|---|---|---|---|
| 1 | Where do the likelihoods (0.6 / 0.3 / 0.1 …) come from? | They are expert assumptions that say "a busy week tends to follow a busy week". They are labelled as assumptions in `config.py` and in the app. Each row sums to 1. With ≥12 weeks of history they can be estimated by counting transitions with Laplace smoothing (future work). | M2 |
| 2 | Why is the prior 0.5? | High/low weeks are defined by splitting the shop's own history at the median, so half of past weeks are "high" by construction. The owner can change it for known events such as payday or Ramadan (Advanced panel). | M2 |
| 3 | Why not Naive Bayes / ML / deep learning / an LLM? | We have about 9 data points per product, which is too few to train a model. A shop owner and a grader also need to verify every number. GaussianNB hides the prior and likelihoods, while we compute Bayes explicitly. The decision is fully deterministic and runs on any CPU. | M2 / M6 |
| 4 | Isn't using only last week too little evidence? | It is a deliberate choice: one observation means no independence assumption is needed (no multiplying daily likelihoods). The rest of the history is still used for the median, D_L and D_H. | M2 |
| 5 | Why two demand levels only? | It is the simplest scenario that turns a probability into expected shortage and excess you can check by hand. More levels or a full distribution is future work. | M3 |
| 6 | Why these SAW weights 0.5 / 0.3 / 0.2? | Stock-outs lose customers (worst), leftovers tie up cash, and cost is already limited by the budget constraint. They can be changed with sliders. Backup B shows that cost-heavy weights (0.2/0.3/0.5) make the agent buy 0, so weights must be justified. | M4 |
| 7 | Why not standard min-max or min/x normalization? | min/x divides by zero when cost or shortage is 0. We tested min-max: it picks q = 25 for both P = 0.80 and P = 0.17, so Bayes would have no effect. Fixed reference scales (U, C_ref) keep ratings in [0,1] and avoid rank reversal. | M4 |
| 8 | Isn't cost counted twice (budget + criterion)? | No. The budget is a hard constraint (feasible or not), and cost is a soft preference among the affordable options. Shortage is in units, not rupiah, so it does not overlap with cost. | M4 |
| 9 | What if two quantities have the same score? | The smaller q wins: less cash committed, and the owner can top up mid-week. This is tested in `test_saw.py`. | M4 |
| 10 | How do you know it is correct? | 88 automated tests encode the hand-calculated worked example (0.80, q = 35, 0.7798) plus a 14-case matrix (zero budget, zero sales, invalid inputs, ties, weight changes). Three members reproduced the table independently in Excel. | M6 |
| 11 | How accurate is the forecast? | We have not measured it and we say so. The tests prove the formulas are implemented correctly, not that 80% is realistic. A back-test on real warung data is the next step. | M6 |
| 12 | What happens with bad input or no sales history? | Validation returns clear messages (negative stock, price 0, non-numeric sales, fewer than 5 weeks). All-zero history → "no sales history" warning and recommendation 0, with no division by zero. | M1 |
| 13 | Why is it an "AI agent"? | It perceives the shop's state, reasons under uncertainty (Bayes), makes a decision against goals and constraints (SAW + budget), and explains its action. It is a rational decision-making agent, just a transparent one. | M1 / M5 |
| 14 | How does it scale to many products / a whole shop? | Each product runs in under 1 s. Sharing one budget across products (multi-product allocation) is planned future work. | M5 |
| 15 | How did you use the practice notebooks? | We reused coding patterns, not models: UI calls one function (Brain Tumor), threshold → category (DL_RNN), named-step pipeline (NLP), one function per column (Spam RFT). See Backup C. | any |
| 16 | Why did q stay 25 for both normal (41) and low (28)? | In both cases the expected high-demand risk is low enough that covering D_L = 34 is the best trade-off. The probability changes the scores (0.8072 vs 0.8467) but not the winner. Only strong evidence pushes the order up to 35. | M4 |

**Numbers everyone should know:** median 41.5 · ratio 1.33 · P(H|E) = 0.30/0.375 = 0.80 · D_L 34 / D_H 49 · q = 35 → stock 45, ES 3.2, EX 2.2, cost Rp105.000 · score 0.7798 · 88 tests.
