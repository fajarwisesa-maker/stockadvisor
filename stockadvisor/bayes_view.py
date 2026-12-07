"""Tampilan Streamlit khusus bagian M2 (Bayes).

Owner: Member 2.

Cara menjalankan sendiri (dari folder stockadvisor yang dalam):
    python -m streamlit run bayes_view.py

File ini HANYA memakai bayesian_model.py dan config.py, jadi bisa jalan
tanpa menunggu pipeline.py (M5) selesai. Nanti M5 bisa memasangnya ke app.py
dengan memanggil render_bayes_view(...).
"""

import pandas as pd
import streamlit as st

import bayesian_model
import config

DEMO_SALES = "30, 48, 35, 52, 33, 50, 36, 47, 55"


def parse_sales(text):
    """Ubah '30, 48, 35' menjadi [30.0, 48.0, 35.0]. Salah ketik -> ValueError."""
    angka = []
    for item in text.split(","):
        item = item.strip()
        if item:
            angka.append(float(item))
    return angka


def render_bayes_view(weekly_sales, prior=config.DEFAULT_PRIOR_HIGH,
                      likelihoods=config.DEFAULT_LIKELIHOODS):
    """Tampilkan hasil Bayes. Angka TERAKHIR di weekly_sales = minggu lalu."""
    baseline = weekly_sales[:-1]
    latest = weekly_sales[-1]

    # 1) Hitung dulu (semua rumus ada di bayesian_model.py), baru tampilkan.
    ev = bayesian_model.classify_evidence(baseline, latest)
    bayes = bayesian_model.posterior_high(prior, ev["class"], likelihoods)
    posterior = bayes["posterior"]

    if ev["warning"]:
        st.warning(ev["warning"])

    # 2) Kartu ringkasan (4 angka utama)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Usual sales (median)", f"{ev['baseline_median']:.1f}")
    c2.metric("Last week", f"{latest:.0f}",
              delta=f"{latest - ev['baseline_median']:+.1f} vs usual")
    if ev["ratio"] is None:
        c3.metric("Evidence", ev["class"].upper())
    else:
        c3.metric("Evidence", ev["class"].upper(), delta=f"ratio {ev['ratio']:.3f}",
                  delta_color="off")
    c4.metric("P(next week busy)", f"{posterior:.1%}",
              delta=f"{(posterior - prior) * 100:+.1f} pts vs prior")

    st.progress(min(max(posterior, 0.0), 1.0),
                text=f"Chance that next week is busy: {posterior:.1%}")

    # 3) Grafik penjualan + garis median, dan grafik prior vs posterior
    left, right = st.columns(2)
    with left:
        st.subheader("Weekly sales vs usual")
        minggu = [f"W{i}" for i in range(1, len(weekly_sales) + 1)]
        df_sales = pd.DataFrame(
            {"Sales": weekly_sales,
             "Usual (median)": [ev["baseline_median"]] * len(weekly_sales)},
            index=minggu)
        st.line_chart(df_sales)
    with right:
        st.subheader("Belief before vs after evidence")
        df_belief = pd.DataFrame(
            {"P(busy)": [prior, posterior]},
                        index=["1. Prior (before)", "2. Posterior (after)"])
        st.bar_chart(df_belief)

    # 4) Likelihood bukti yang teramati + sensitivitas terhadap prior
    left, right = st.columns(2)
    with left:
        st.subheader(f"How likely is '{ev['class']}' evidence?")
        df_lik = pd.DataFrame(
            {"P(evidence | state)": [bayes["lik_high"], bayes["lik_low"]]},
            index=["If busy week (H)", "If quiet week (L)"])
        st.bar_chart(df_lik)
    with right:
        st.subheader("What if the prior were different?")
        prior_pct = list(range(5, 100, 5))  # 5% ... 95%
        kurva = {}
        for kelas in config.EVIDENCE_CLASSES:
            kurva[f"evidence = {kelas}"] = [
                bayesian_model.posterior_high(p / 100, kelas, likelihoods)["posterior"]
                for p in prior_pct]
        df_sens = pd.DataFrame(kurva, index=prior_pct)
        df_sens.index.name = "prior P(busy) in %"
        st.line_chart(df_sens)

    # 5) Langkah hitung supaya bisa dijelaskan ke dosen
    with st.expander("Show the Bayes calculation step by step"):
        atas = bayes["lik_high"] * prior
        bawah_lain = bayes["lik_low"] * (1 - prior)
        st.write(f"- P(E|H) × P(H) = {bayes['lik_high']:.2f} × {prior:.2f} = **{atas:.4f}**")
        st.write(f"- P(E|L) × (1 − P(H)) = {bayes['lik_low']:.2f} × {1 - prior:.2f} = **{bawah_lain:.4f}**")
        st.write(f"- P(E) = {atas:.4f} + {bawah_lain:.4f} = **{bayes['p_evidence']:.4f}**")
        st.write(f"- P(H|E) = {atas:.4f} ÷ {bayes['p_evidence']:.4f} = **{posterior:.4f}**")

    with st.expander("Likelihood table (team assumption)"):
        st.dataframe(pd.DataFrame(likelihoods).T)

    with st.expander("Assumptions and limitations"):
        st.write(f"• Prior {prior:.2f}, thresholds {config.LOW_RATIO}/{config.HIGH_RATIO} "
                 "and the likelihood table are team assumptions, not measured facts.")
        st.write("• Only the last week is used as evidence, to avoid assuming "
                 "that daily sales are independent.")
        st.write("• Sample data is synthetic; the result is not a real-world forecast.")


if __name__ == "__main__":
    st.set_page_config(page_title="StockAdvisor · Bayes", page_icon="📊", layout="wide")
    st.title("📊 StockAdvisor · Bayes (M2)")
    st.caption("From last week's sales to the chance that next week is busy.")

    sales_text = st.text_input("Weekly sales, oldest → newest (comma separated)",
                               DEMO_SALES)
    prior_input = st.slider("Prior P(busy week)", 0.05, 0.95,
                            config.DEFAULT_PRIOR_HIGH, 0.05)

    try:
        sales = parse_sales(sales_text)
    except ValueError:
        st.error("Sales must be numbers separated by commas, e.g. 30, 48, 35")
        st.stop()

    if len(sales) < config.MIN_WEEKS:
        st.error(f"Enter at least {config.MIN_WEEKS} weeks "
                 "(4 baseline weeks + 1 last week).")
        st.stop()
    if any(x < 0 for x in sales):
        st.error("Sales cannot be negative.")
        st.stop()

    render_bayes_view(sales, prior_input)