"""
StockAdvisor Streamlit interface. Run: streamlit run app.py

Owner: Member 5.

Rule: NO decision calculations in this file. It collects inputs, calls
pipeline.recommend(), and displays what comes back.

Visual system: matches stockadvisor/ui/inventory_view.py (Member 3) —
light-gray panels (#ECECEC), white bordered cards (#FFFFFF), centered card
titles, and green accents (#1E5631, #4CB963, #A8DDB5) — and embeds
inventory_view.render(result) directly for Steps 3–4.

Reference notes
---------------
* Brain_Tumor_Classification cell 23: gr.Interface(fn=predict_brain_tumor, ...)
  -- the UI only calls one function. Same here with pipeline.recommend().
* CIFAR cells 25 -> 26: compute first, plot after. Charts below only read the
  DataFrame and dicts returned by recommend().
* Context_Based_QA_Chatbot_ cells 15/18: history as a list of dicts ->
  st.session_state["history"].
"""

import html
import math
import os
import sys

# Ensure stockadvisor/ is on sys.path even when run from repository root
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import altair as alt
import pandas as pd
import streamlit as st

import config
import data_io
import pipeline
from ui import inventory_view

# Reuse Member 3's exact palette & chart sizing for visual consistency
HIJAU_TUA = inventory_view.HIJAU_TUA      # #1E5631
HIJAU = inventory_view.HIJAU              # #4CB963
HIJAU_MUDA = inventory_view.HIJAU_MUDA    # #A8DDB5
ABU_BAR = inventory_view.ABU_BAR          # #B5B5B5
MERAH = inventory_view.MERAH              # #D0342C
TEKS = inventory_view.TEKS                # #333333
TEKS_ABU = inventory_view.TEKS_ABU        # #6B7280
LATAR = inventory_view.LATAR              # #ECECEC
H_GRAFIK = inventory_view.H_GRAFIK        # 215
HIJAU_BG = "#EDF7F0"

DATA_DIR = os.path.join(BASE_DIR, "data")
PRODUCTS_CSV = os.path.join(DATA_DIR, "sample_products.csv")
SALES_CSV = os.path.join(DATA_DIR, "sample_sales.csv")

# Exact worked example P1 (blueprint section 4.5) for offline Demo Mode
DEMO = {
    "product_name": "Mi instan (bungkus)",
    "weekly_sales": "30, 48, 35, 52, 33, 50, 36, 47, 55",
    "current_stock": 10,
    "unit_price": 3000.0,
    "budget": 150000.0,
    "pack_size": 5,
}

_PAGE_CSS = """
<style>
/* Light canvas & sidebar matching ui/inventory_view.py (M3 expects app.py to own page bg) */
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"] {
    background: #FFFFFF;
    color: %(teks)s;
}
[data-testid="stSidebar"] {
    background: #F5F6F5;
    border-right: 1px solid #E3E3E3;
    color: %(teks)s;
}
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li {
    color: %(teks)s;
}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: %(abu)s !important;
}

/* Form inputs, alerts & expanders readable even when OS/browser prefers dark theme */
[data-testid="stSidebar"] [data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid #E3E3E3;
    border-radius: 6px;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-testid="stNumberInputContainer"],
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: %(teks)s !important;
    border-color: #D5D9D6 !important;
}
[data-testid="stSidebar"] [data-testid="stNumberInputContainer"] button {
    background-color: #F5F6F5 !important;
    color: %(teks)s !important;
}
[data-testid="stSidebar"] [data-testid="stNumberInputContainer"] svg,
[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] svg {
    color: %(teks)s !important;
    fill: %(teks)s !important;
}
[data-testid="stAlert"] {
    background-color: #FFF8E6 !important;
    border: 1px solid #F3D999 !important;
    color: #5C4304 !important;
}
[data-testid="stAlert"] p {
    color: #5C4304 !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
    background-color: #FDECEC !important;
    border: 1px solid #F5B7B1 !important;
    color: #7A1C17 !important;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) p {
    color: #7A1C17 !important;
}
[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E3E3E3;
    border-radius: 6px;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: %(teks)s !important;
}

/* Buttons aligned with green palette */
button[kind="primary"],
[data-testid="stFormSubmitButton"] button {
    background-color: %(hijau_tua)s !important;
    border-color: %(hijau_tua)s !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
}
button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button:hover {
    background-color: #164225 !important;
    border-color: #164225 !important;
}
button[kind="secondary"],
[data-testid="stDownloadButton"] button {
    background-color: #FFFFFF !important;
    border: 1px solid #C9D1CB !important;
    color: %(hijau_tua)s !important;
    font-weight: 600 !important;
}
button[kind="secondary"]:hover,
[data-testid="stDownloadButton"] button:hover {
    background-color: %(hijau_bg)s !important;
    border-color: %(hijau)s !important;
}

/* M5 panels & cards — mirror M3's .m3-panel / .m3-card tokens cleanly */
div[class*="st-key-m5_panel"] {
    background: %(latar)s;
    border-radius: 8px;
    padding: 14px;
    gap: 14px;
}
div[class*="st-key-m5_card"] {
    background: #FFFFFF;
    border-radius: 3px;
    padding: 0 18px 14px;
    gap: .4rem;
    box-shadow: 0 0 0 1px #E3E3E3;
}
div[class*="st-key-m5_card"] [data-testid="stCaptionContainer"],
div[class*="st-key-m5_card"] [data-testid="stCaptionContainer"] p {
    color: %(abu)s !important;
}
.m5-title {
    text-align: center;
    font-size: 16px;
    font-weight: 500;
    color: #444444;
    padding: 14px 0 6px;
}

/* Top status strip + green hero card (same geometry as M3) */
.m5-top { display: flex; gap: 14px; align-items: stretch; }
.m5-top-left { flex: 1; min-width: 0; }
.m5-progress { height: 9px; background: #D9D9D9; border-radius: 5px; overflow: hidden; }
.m5-progress > span { display: block; height: 100%%; background: %(hijau)s; }
.m5-steps { display: flex; padding: 14px 0 4px; }
.m5-step { flex: 1; text-align: center; border-right: 1px solid #CFCFCF; padding: 0 6px; }
.m5-step:last-child { border-right: none; }
.m5-step-name { font-size: 15px; color: #444444; margin-bottom: 8px; }
.m5-step-value { font-size: 15px; font-weight: 600; color: %(teks)s; margin-top: 6px; }
.m5-step-sub { font-size: 11px; color: %(abu)s; margin-top: 2px; }
.m5-hero {
    background: %(hijau_muda)s;
    width: 220px;
    flex: none;
    text-align: center;
    padding: 14px 10px;
    border-radius: 3px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.m5-hero-title { font-size: 15px; color: #2b4a33; }
.m5-hero-value { font-size: 40px; font-weight: 700; color: #1b3a24; line-height: 1.15; margin-top: 4px; }
.m5-hero-sub { font-size: 12px; color: #2b4a33; margin-top: 4px; }

/* Compact badge pills for evidence class & SAW weights */
.m5-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    justify-content: space-between;
    align-items: center;
    background: #FFFFFF;
    border-radius: 3px;
    padding: 10px 16px;
    box-shadow: 0 0 0 1px #E3E3E3;
    font-size: 13px;
    color: %(teks)s;
}
.m5-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #F5F6F5;
    border: 1px solid #E3E3E3;
    border-radius: 999px;
    padding: 4px 11px;
    font-size: 12.5px;
    color: %(teks)s;
}
.m5-chip b { color: %(hijau_tua)s; }

/* Explanation box & Bayes formula box */
.m5-explain-list {
    margin: 4px 0 4px 0;
    padding-left: 18px;
    font-size: 14px;
    line-height: 1.6;
    color: %(teks)s;
}
.m5-explain-list li { margin-bottom: 6px; }
.m5-formula-box {
    background: #F8FAF8;
    border: 1px solid #DCE8DF;
    border-left: 4px solid %(hijau_tua)s;
    border-radius: 4px;
    padding: 12px 14px;
    font-size: 13.5px;
    line-height: 1.7;
    color: %(teks)s;
}
.m5-formula-head {
    font-family: monospace;
    font-size: 12.5px;
    color: %(hijau_tua)s;
    background: %(hijau_bg)s;
    padding: 6px 8px;
    border-radius: 3px;
    margin-bottom: 8px;
    overflow-x: auto;
}
.m5-formula-final {
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px dashed #C7DCCB;
    font-weight: 600;
    color: %(hijau_tua)s;
}

/* Tables matching M3's .m3-tbl */
.m5-tbl { width: 100%%; border-collapse: collapse; font-size: 13px; color: %(teks)s; }
.m5-tbl th { background: #EFEFEF; font-weight: 600; padding: 6px 8px; text-align: center; border-bottom: 1px solid #DDD; }
.m5-tbl td { padding: 6px 8px; text-align: center; border-bottom: 1px solid #EEE; }
.m5-tbl tr.m5-best td { background: %(hijau_bg)s; font-weight: 600; color: %(hijau_tua)s; }
.m5-tbl tr.m5-off td { color: #9A9A9A; }
.m5-tbl tr.m5-off td.m5-bad { color: %(merah)s; font-weight: 600; }
.m5-tbl td.m5-hi-col, .m5-tbl th.m5-hi-col { background: %(hijau_bg)s; color: %(hijau_tua)s; font-weight: 600; }
.m5-mini {
    display: inline-block;
    width: 52px;
    height: 7px;
    background: #E4E4E4;
    border-radius: 4px;
    vertical-align: middle;
    margin-right: 6px;
    overflow: hidden;
}
.m5-mini > span { display: block; height: 100%%; border-radius: 4px; }

/* App header banner */
.m5-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 2px solid %(hijau_muda)s;
    padding-bottom: 10px;
    margin-bottom: 14px;
}
.m5-header-title { font-size: 28px; font-weight: 700; color: %(hijau_tua)s; line-height: 1.2; }
.m5-header-sub { font-size: 13px; color: %(abu)s; margin-top: 3px; }
.m5-header-tag {
    background: %(hijau_bg)s;
    color: %(hijau_tua)s;
    border: 1px solid %(hijau_muda)s;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
}
</style>
""" % {
    "latar": LATAR,
    "abu": TEKS_ABU,
    "hijau": HIJAU,
    "hijau_tua": HIJAU_TUA,
    "hijau_muda": HIJAU_MUDA,
    "hijau_bg": HIJAU_BG,
    "teks": TEKS,
    "merah": MERAH,
}


# --------------------------------------------------------------------------
# Presentation helpers (formatting only — zero decision math)
# --------------------------------------------------------------------------

def _rp(x):
    """Format Rupiah Indonesian style: 105000 -> Rp105.000."""
    return "Rp" + f"{x:,.0f}".replace(",", ".")


def _judul(teks):
    st.markdown(f'<div class="m5-title">{html.escape(teks)}</div>', unsafe_allow_html=True)


def _gaya(chart):
    """Dark axis & legend text so charts stay crisp inside white cards."""
    return (
        chart.configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=TEKS,
            titleColor=TEKS,
            domainColor="#999999",
            tickColor="#999999",
            labelFont="sans-serif",
            titleFont="sans-serif",
        )
        .configure_legend(labelColor=TEKS, titleColor=TEKS)
    )


def _ikon_lingkaran(teks, warna=HIJAU, isi=False):
    if isi:
        return (
            f'<svg width="46" height="46" viewBox="0 0 46 46">'
            f'<circle cx="23" cy="23" r="21" fill="{warna}"/>'
            f'<text x="23" y="28" text-anchor="middle" font-size="13" font-weight="700" '
            f'fill="#FFFFFF">{html.escape(str(teks))}</text></svg>'
        )
    return (
        f'<svg width="46" height="46" viewBox="0 0 46 46">'
        f'<circle cx="23" cy="23" r="20" fill="none" stroke="{warna}" stroke-width="3"/>'
        f'<text x="23" y="28" text-anchor="middle" font-size="13" font-weight="700" '
        f'fill="{TEKS}">{html.escape(str(teks))}</text></svg>'
    )


def _ikon_cincin(proporsi):
    proporsi = min(max(float(proporsi), 0.0), 1.0)
    keliling = 163.36  # 2 * pi * 26
    return (
        '<svg width="54" height="54" viewBox="0 0 60 60">'
        '<circle cx="30" cy="30" r="26" fill="none" stroke="#DDD" stroke-width="6"/>'
        f'<circle cx="30" cy="30" r="26" fill="none" stroke="{HIJAU}" stroke-width="6" '
        f'stroke-dasharray="{proporsi * keliling:.1f} {keliling:.1f}" transform="rotate(-90 30 30)"/>'
        f'<text x="30" y="35" text-anchor="middle" font-size="14" font-weight="700" '
        f'fill="{TEKS}">{round(proporsi * 100)}%</text></svg>'
    )


def _mini_bar(nilai, warna):
    lebar = min(max(float(nilai), 0.0), 1.0) * 100
    return (
        f'<span class="m5-mini"><span style="width:{lebar:.0f}%;background:{warna}">'
        f'</span></span>{nilai:.4f}'
    )


def parse_sales(text):
    """Convert comma-separated sales string into a list for data_io.validate_inputs."""
    out = []
    for item in text.split(","):
        item = item.strip()
        if item == "":
            continue
        out.append(int(item) if item.lstrip("-").isdigit() else item)
    return out


@st.cache_data
def _load_sample_data():
    """Load sample CSV files via M1's data_io helpers."""
    products = data_io.load_products(PRODUCTS_CSV)
    sales = data_io.load_sales(SALES_CSV)
    return products, sales


def _set_inputs_from_dict(inp, reset_advanced=False):
    """Populate session_state input widgets from a product_input-style dict."""
    st.session_state["inp_name"] = str(inp["product_name"])
    sales_val = inp["weekly_sales"]
    if isinstance(sales_val, list):
        st.session_state["inp_sales"] = ", ".join(str(x) for x in sales_val)
    else:
        st.session_state["inp_sales"] = str(sales_val)
    st.session_state["inp_stock"] = int(inp["current_stock"])
    st.session_state["inp_pack"] = int(inp.get("pack_size", config.DEFAULT_PACK_SIZE))
    st.session_state["inp_price"] = float(inp["unit_price"])
    st.session_state["inp_budget"] = float(inp["budget"])
    if reset_advanced:
        st.session_state["adv_prior"] = float(config.DEFAULT_PRIOR_HIGH)
        st.session_state["adv_ws"] = float(config.DEFAULT_WEIGHTS[config.CRIT_SHORTAGE])
        st.session_state["adv_we"] = float(config.DEFAULT_WEIGHTS[config.CRIT_EXCESS])
        st.session_state["adv_wc"] = float(config.DEFAULT_WEIGHTS[config.CRIT_COST])


def _init_session_state():
    """Initialize defaults once so Demo Mode and CSV downloads preserve state."""
    if "inp_name" not in st.session_state:
        _set_inputs_from_dict(DEMO, reset_advanced=True)
    if "history" not in st.session_state:
        st.session_state["history"] = []


def _on_demo_mode():
    _set_inputs_from_dict(DEMO, reset_advanced=True)


def _on_load_sample(products_df, sales_df):
    pid = st.session_state.get("selected_sample_id")
    if pid is None:
        return
    inp = data_io.build_product_input(products_df, sales_df, pid)
    _set_inputs_from_dict(inp, reset_advanced=False)


# --------------------------------------------------------------------------
# Section renderers (read ONLY from recommend()'s result dict)
# --------------------------------------------------------------------------

def _render_summary(result):
    """Top recommendation hero panel + warnings + M6 explanation."""
    row = result["recommended_row"]
    inp = result["input"]
    q = int(result["recommended_q"])
    pos = int(row[config.COL_POSITION])
    cost = float(row[config.COL_COST])
    shortage = float(row[config.COL_SHORTAGE])
    excess = float(row[config.COL_EXCESS])
    score = float(row[config.COL_SCORE])
    rank = int(row[config.COL_RANK])
    prod_name = html.escape(result["product_name"])

    st.subheader(f"Ringkasan Rekomendasi · {result['product_name']}")

    with st.container(key="m5_panel_summary"):
        steps = [
            ("Posisi stok", _ikon_lingkaran(pos, HIJAU_TUA), f"{pos} unit", f"stok {inp['current_stock']} + beli {q}"),
            ("Biaya beli", _ikon_lingkaran("Rp", HIJAU), _rp(cost), f"dari budget {_rp(inp['budget'])}"),
            ("Perkiraan kurang", _ikon_lingkaran(f"{shortage:.1f}", HIJAU_TUA), f"{shortage:.2f} unit", "rata-rata tidak terlayani"),
            ("Perkiraan sisa", _ikon_lingkaran(f"{excess:.1f}", HIJAU), f"{excess:.2f} unit", "rata-rata tersisa"),
        ]
        items_html = "".join(
            f'<div class="m5-step"><div class="m5-step-name">{nama}</div>{ikon}'
            f'<div class="m5-step-value">{nilai}</div><div class="m5-step-sub">{ket}</div></div>'
            for nama, ikon, nilai, ket in steps
        )
        score_pct = f"{min(max(score, 0.0), 1.0) * 100:.0f}%"
        hero_html = (
            '<div class="m5-top"><div class="m5-top-left">'
            f'<div class="m5-progress"><span style="width:{score_pct}"></span></div>'
            f'<div class="m5-steps">{items_html}</div></div>'
            '<div class="m5-hero">'
            f'<div class="m5-hero-title">Rekomendasi beli · {prod_name}</div>'
            f'<div class="m5-hero-value">{q} unit</div>'
            f'<div class="m5-hero-sub">Skor SAW {score:.4f} · Peringkat #{rank}</div>'
            '</div></div>'
        )
        st.markdown(hero_html, unsafe_allow_html=True)

        for w in result["warnings"]:
            st.warning(w)

        with st.container(key="m5_card_explain"):
            _judul("Kenapa rekomendasi ini dipilih? (Penjelasan)")
            bullets = "".join(
                f"<li>{html.escape(str(sentence))}</li>"
                for sentence in result["explanation"]
            )
            st.markdown(f'<ul class="m5-explain-list">{bullets}</ul>', unsafe_allow_html=True)


def _chart_weekly_sales(sales, median_val):
    """Weekly sales bar chart highlighting latest evidence week against baseline median."""
    n = len(sales)
    labels = [f"M{i}" for i in range(1, n + 1)]
    roles = ["baseline"] * (n - 1) + ["minggu terakhir"]
    df = pd.DataFrame({
        "minggu": labels,
        "penjualan": sales,
        "peran": roles,
        "median": [median_val] * n,
    })

    base = alt.Chart(df).encode(
        x=alt.X("minggu:O", sort=labels, title="minggu (lama → baru)", axis=alt.Axis(labelAngle=0))
    )
    bars = base.mark_bar(size=24).encode(
        y=alt.Y("penjualan:Q", title="penjualan (unit)", axis=alt.Axis(gridColor="#EEEEEE")),
        color=alt.Color(
            "peran:N",
            scale=alt.Scale(domain=["baseline", "minggu terakhir"], range=[HIJAU_MUDA, HIJAU_TUA]),
            legend=alt.Legend(orient="bottom", title=None),
        ),
        tooltip=[
            alt.Tooltip("minggu:O", title="Minggu"),
            alt.Tooltip("penjualan:Q", title="Penjualan (unit)"),
            alt.Tooltip("peran:N", title="Peran"),
        ],
    )
    texts = base.mark_text(dy=-8, fontSize=11, color=TEKS).encode(
        y="penjualan:Q",
        text=alt.Text("penjualan:Q", format=".0f"),
    )
    med_rule = alt.Chart(pd.DataFrame({"median": [median_val]})).mark_rule(
        color=TEKS, strokeDash=[5, 4], strokeWidth=2
    ).encode(y="median:Q")

    return (bars + texts + med_rule).properties(height=H_GRAFIK, background="transparent")


def _chart_belief(prior, posterior):
    """Prior vs Posterior P(high demand) bar chart."""
    order = ["Prior P(H)", "Posterior P(H|E)"]
    df = pd.DataFrame({"tahap": order, "peluang": [prior, posterior]})
    base = alt.Chart(df).encode(
        x=alt.X("tahap:O", sort=order, title=None, axis=alt.Axis(labelAngle=0))
    )
    bars = base.mark_bar(size=42).encode(
        y=alt.Y("peluang:Q", title="peluang ramai", scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format="%", gridColor="#EEEEEE")),
        color=alt.Color("tahap:N", scale=alt.Scale(domain=order, range=[ABU_BAR, HIJAU]), legend=None),
        tooltip=[alt.Tooltip("tahap:O", title="Tahap"), alt.Tooltip("peluang:Q", format=".1%", title="Peluang")],
    )
    texts = base.mark_text(dy=-8, fontSize=12, fontWeight="bold", color=TEKS).encode(
        y="peluang:Q",
        text=alt.Text("peluang:Q", format=".1%"),
    )
    return (bars + texts).properties(height=H_GRAFIK, background="transparent")


def _chart_likelihoods(lik_high, lik_low, ev_class):
    """P(E | H) vs P(E | L) for the observed evidence class."""
    order = ["Jika ramai: P(E|H)", "Jika sepi: P(E|L)"]
    df = pd.DataFrame({"kondisi": order, "likelihood": [lik_high, lik_low]})
    base = alt.Chart(df).encode(
        x=alt.X("kondisi:O", sort=order, title=f"bukti teramati: {ev_class}", axis=alt.Axis(labelAngle=0))
    )
    bars = base.mark_bar(size=42).encode(
        y=alt.Y("likelihood:Q", title="likelihood", scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format=".0%", gridColor="#EEEEEE")),
        color=alt.Color("kondisi:N", scale=alt.Scale(domain=order, range=[HIJAU_TUA, HIJAU_MUDA]), legend=None),
        tooltip=[alt.Tooltip("kondisi:O", title="Kondisi"), alt.Tooltip("likelihood:Q", format=".2f", title="Nilai")],
    )
    texts = base.mark_text(dy=-8, fontSize=12, fontWeight="bold", color=TEKS).encode(
        y="likelihood:Q",
        text=alt.Text("likelihood:Q", format=".2f"),
    )
    return (bars + texts).properties(height=H_GRAFIK, background="transparent")


def _likelihood_table_html(likelihoods, observed_class):
    """HTML likelihood table highlighting the observed evidence column."""
    headers = ['<tr><th>Keadaan</th>']
    for cls in config.EVIDENCE_CLASSES:
        hi = ' class="m5-hi-col"' if cls == observed_class else ""
        headers.append(f'<th{hi}>E = {html.escape(cls)}</th>')
    headers.append("</tr>")

    rows_html = []
    state_labels = [
        (config.STATE_HIGH, "Ramai (H)"),
        (config.STATE_LOW, "Sepi (L)"),
    ]
    for state_key, label in state_labels:
        cells = [f"<td><b>{label}</b></td>"]
        for cls in config.EVIDENCE_CLASSES:
            hi = ' class="m5-hi-col"' if cls == observed_class else ""
            val = float(likelihoods[state_key][cls])
            cells.append(f"<td{hi}>{val:.2f}</td>")
        rows_html.append(f'<tr>{"".join(cells)}</tr>')

    return f'<table class="m5-tbl">{"".join(headers)}{"".join(rows_html)}</table>'


def _render_step1_2_bayes(result):
    """Step 1 (Evidence) & Step 2 (Bayesian Update) matching M3's panel/card style."""
    ev = result["evidence"]
    bf = result["bayes_formula"]
    params = result["params"]
    sales = result["input"]["weekly_sales"]

    ev_class = str(ev["class"])
    ratio_text = "median = 0" if ev["ratio"] is None else f"rasio {ev['ratio']:.3f}×"
    ev_color = {
        config.EVIDENCE_HIGH: HIJAU_TUA,
        config.EVIDENCE_NORMAL: HIJAU,
        config.EVIDENCE_LOW: ABU_BAR,
    }.get(ev_class, HIJAU)

    st.subheader("Langkah 1 & 2 · Bukti penjualan dan pembaruan Bayes")

    with st.container(key="m5_panel_bayes"):
        # Top status bar (matches M3's _papan_status)
        langkah = [
            ("Penjualan biasa", _ikon_lingkaran(f"{ev['baseline_median']:g}", HIJAU),
             f"{ev['baseline_median']:g} unit", "median minggu sebelumnya"),
            ("Minggu terakhir", _ikon_lingkaran(ev["latest"], HIJAU_TUA),
             f"{ev['latest']} unit", "bukti terbaru (w_n)"),
            ("Kelas bukti (E)", _ikon_lingkaran(ev_class.upper(), ev_color, isi=True),
             ev_class.upper(), f"{ratio_text} (batas {params['low_ratio']}/{params['high_ratio']})"),
            ("Prior P(H)", _ikon_cincin(bf["prior_high"]),
             f"{bf['prior_high']:.0%}", "keyakinan awal (asumsi)"),
        ]
        items_html = "".join(
            f'<div class="m5-step"><div class="m5-step-name">{nama}</div>{ikon}'
            f'<div class="m5-step-value">{nilai}</div><div class="m5-step-sub">{ket}</div></div>'
            for nama, ikon, nilai, ket in langkah
        )
        post_pct = f"{bf['posterior'] * 100:.0f}%"
        top_html = (
            '<div class="m5-top"><div class="m5-top-left">'
            f'<div class="m5-progress"><span style="width:{post_pct}"></span></div>'
            f'<div class="m5-steps">{items_html}</div></div>'
            '<div class="m5-hero">'
            '<div class="m5-hero-title">Posterior P(H | E)</div>'
            f'<div class="m5-hero-value">{bf["posterior"]:.1%}</div>'
            f'<div class="m5-hero-sub">Prior {bf["prior_high"]:.0%} → Posterior {bf["posterior"]:.1%}</div>'
            '</div></div>'
        )
        st.markdown(top_html, unsafe_allow_html=True)

        # Charts row: Sales history vs median (left) & Belief + Likelihood (right)
        kiri, kanan = st.columns([1.2, 1])
        with kiri:
            with st.container(key="m5_card_sales"):
                _judul("Penjualan mingguan vs median (garis putus-putus)")
                st.altair_chart(
                    _gaya(_chart_weekly_sales(sales, ev["baseline_median"])),
                    width="stretch",
                    theme=None,
                )
                st.caption(
                    f"Median dihitung dari {len(sales) - 1} minggu baseline saja "
                    "(minggu terakhir dipakai sebagai bukti)."
                )
        with kanan:
            with st.container(key="m5_card_belief"):
                _judul("Perubahan keyakinan & likelihood bukti")
                c_bel, c_lik = st.columns(2)
                with c_bel:
                    st.altair_chart(
                        _gaya(_chart_belief(bf["prior_high"], bf["posterior"])),
                        width="stretch",
                        theme=None,
                    )
                with c_lik:
                    st.altair_chart(
                        _gaya(_chart_likelihoods(bf["lik_high"], bf["lik_low"], ev_class)),
                        width="stretch",
                        theme=None,
                    )
                st.caption("Kiri: pembaruan prior → posterior. Kanan: peluang munculnya bukti di tiap keadaan.")

        # Bayes formula card with substituted numbers + likelihood table
        with st.container(key="m5_card_formula"):
            _judul("Rumus Bayes dengan angka tersubstitusi")
            col_f, col_t = st.columns([1.45, 1])
            with col_f:
                formula_html = (
                    '<div class="m5-formula-box">'
                    '<div class="m5-formula-head">'
                    'P(H | E) = P(E | H) · P(H) / [ P(E | H) · P(H) + P(E | L) · (1 − P(H)) ]'
                    '</div>'
                    f'<div>• Pembilang (ramai): P(E|H) × P(H) = <b>{bf["lik_high"]:.2f}</b> × <b>{bf["prior_high"]:.2f}</b> = <b>{bf["num_high"]:.4f}</b></div>'
                    f'<div>• Bagian sepi: P(E|L) × (1 − P(H)) = <b>{bf["lik_low"]:.2f}</b> × <b>{bf["prior_low"]:.2f}</b> = <b>{bf["num_low"]:.4f}</b></div>'
                    f'<div>• Peluang bukti P(E) = {bf["num_high"]:.4f} + {bf["num_low"]:.4f} = <b>{bf["p_evidence"]:.4f}</b></div>'
                    f'<div class="m5-formula-final">'
                    f'P(H | E) = {bf["num_high"]:.4f} ÷ {bf["p_evidence"]:.4f} = {bf["posterior"]:.4f} ({bf["posterior"]:.1%})'
                    f'</div></div>'
                )
                st.markdown(formula_html, unsafe_allow_html=True)
            with col_t:
                st.markdown(
                    _likelihood_table_html(params["likelihoods"], ev_class),
                    unsafe_allow_html=True,
                )
                st.caption("Tabel likelihood P(E | keadaan) adalah asumsi tim (kolom aktif disorot hijau).")


def _chart_saw_scores(table, recommended_q):
    """SAW score bar chart per candidate q, highlighting the recommended winner."""
    feasible = table[table[config.COL_FEASIBLE]].copy()
    status = [
        "rekomendasi" if int(q) == int(recommended_q) else "layak"
        for q in feasible[config.COL_Q]
    ]
    data = pd.DataFrame({
        "q": feasible[config.COL_Q],
        "score": feasible[config.COL_SCORE],
        "status": status,
    })
    base = alt.Chart(data).encode(
        x=alt.X("q:O", title="jumlah beli q (unit)", axis=alt.Axis(labelAngle=0))
    )
    bars = base.mark_bar(size=26).encode(
        y=alt.Y("score:Q", title="skor SAW", scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(gridColor="#EEEEEE")),
        color=alt.Color(
            "status:N",
            scale=alt.Scale(domain=["rekomendasi", "layak"], range=[HIJAU_TUA, HIJAU]),
            legend=alt.Legend(orient="bottom", title=None),
        ),
        tooltip=[
            alt.Tooltip("q:O", title="q (unit)"),
            alt.Tooltip("score:Q", format=".4f", title="Skor SAW"),
            alt.Tooltip("status:N", title="Status"),
        ],
    )
    texts = base.mark_text(dy=-8, fontSize=11, color=TEKS).encode(
        y="score:Q",
        text=alt.Text("score:Q", format=".3f"),
    )
    return (bars + texts).properties(height=280, background="transparent")


def _saw_table_html(table, recommended_q):
    """Styled SAW ranking table matching M3's table styling."""
    rows_html = []
    for _, r in table.iterrows():
        q = int(r[config.COL_Q])
        layak = bool(r[config.COL_FEASIBLE])
        is_best = layak and q == int(recommended_q)

        if is_best:
            tr_cls = ' class="m5-best"'
        elif not layak:
            tr_cls = ' class="m5-off"'
        else:
            tr_cls = ""

        rank_val = r[config.COL_RANK]
        score_val = r[config.COL_SCORE]
        rank_txt = "—" if (not layak or pd.isna(rank_val)) else f"#{int(rank_val)}"
        if not layak or pd.isna(score_val) or math.isnan(float(score_val)):
            score_txt = "—"
        else:
            bar_color = HIJAU_TUA if is_best else HIJAU
            score_txt = _mini_bar(float(score_val), bar_color)

        cost_txt = _rp(r[config.COL_COST]) if layak else f"{_rp(r[config.COL_COST])} (melebihi budget)"
        cost_cls = "" if layak else ' class="m5-bad"'
        q_txt = f"{q} ★" if is_best else str(q)

        rows_html.append(
            f"<tr{tr_cls}>"
            f"<td>{rank_txt}</td>"
            f"<td>{q_txt}</td>"
            f"<td{cost_cls}>{cost_txt}</td>"
            f"<td>{float(r[config.COL_R_SHORTAGE]):.3f}</td>"
            f"<td>{float(r[config.COL_R_EXCESS]):.3f}</td>"
            f"<td>{float(r[config.COL_R_COST]):.3f}</td>"
            f"<td>{score_txt}</td>"
            f"</tr>"
        )

    header = (
        "<tr><th>Rank</th><th>q (beli)</th><th>Biaya</th>"
        "<th>r_kurang</th><th>r_lebih</th><th>r_biaya</th><th>Skor SAW</th></tr>"
    )
    return f'<table class="m5-tbl">{header}{"".join(rows_html)}</table>'


def _render_step5_saw(result):
    """Step 5: SAW weights, reference scales, score chart, ranking table & CSV export."""
    table = result["table"]
    weights = result["params"]["weights"]
    refs = result["refs"]
    recommended_q = result["recommended_q"]

    st.subheader("Langkah 5 · Pemeringkatan SAW dan ekspor hasil")

    with st.container(key="m5_panel_saw"):
        # Weights & fixed reference scales strip
        strip_html = (
            '<div class="m5-strip">'
            '<div><b>Bobot SAW (asumsi):</b> '
            f'<span class="m5-chip">Kekurangan <b>{weights[config.CRIT_SHORTAGE]:.0%}</b></span> '
            f'<span class="m5-chip">Kelebihan <b>{weights[config.CRIT_EXCESS]:.0%}</b></span> '
            f'<span class="m5-chip">Biaya <b>{weights[config.CRIT_COST]:.0%}</b></span></div>'
            '<div><b>Skala referensi tetap:</b> '
            f'<span class="m5-chip">U = <b>{int(refs[config.REF_UNITS])} unit</b></span> '
            f'<span class="m5-chip">C_ref = <b>{_rp(refs[config.REF_COST])}</b></span></div>'
            '</div>'
        )
        st.markdown(strip_html, unsafe_allow_html=True)

        kiri, kanan = st.columns([1, 1.35])
        with kiri:
            with st.container(key="m5_card_saw_chart"):
                _judul("Grafik skor SAW per pilihan beli")
                if config.COL_Q in table.columns and config.COL_SCORE in table.columns:
                    st.altair_chart(
                        _gaya(_chart_saw_scores(table, recommended_q)),
                        width="stretch",
                        theme=None,
                    )
                    st.caption(
                        "Skor tertinggi menang (seri → pilih q lebih kecil). "
                        "Pilihan di atas budget tidak diberi peringkat."
                    )
                else:
                    st.warning("SAW visualization is unavailable because required columns are missing.")

        with kanan:
            with st.container(key="m5_card_saw_table"):
                _judul("Tabel peringkat SAW lengkap")
                st.markdown(_saw_table_html(table, recommended_q), unsafe_allow_html=True)
                st.caption("Semua kriteria bertipe biaya (makin kecil makin baik → rating makin dekat 1).")

        # Export card
        with st.container(key="m5_card_export"):
            _judul("Ekspor & data tabel lengkap")
            c_btn, c_info = st.columns([1.2, 3])
            csv_data = table.to_csv(index=False).encode("utf-8")
            with c_btn:
                st.download_button(
                    label="Download SAW Results (CSV)",
                    data=csv_data,
                    file_name="ranking.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with c_info:
                st.caption(
                    f"Ekspor seluruh {len(table)} baris kandidat (termasuk rating r_shortage, "
                    "r_excess, r_cost, skor SAW, dan peringkat) ke file ranking.csv."
                )

            with st.expander("Lihat tabel data mentah (DataFrame)"):
                st.dataframe(table, width="stretch")


def _record_history(result):
    """Keep a compact session history of runs (Chatbot cells 15/18 pattern)."""
    entry = {
        "Produk": result["product_name"],
        "Minggu terakhir": result["input"]["weekly_sales"][-1],
        "Stok": result["input"]["current_stock"],
        "Budget": _rp(result["input"]["budget"]),
        "Bukti": result["evidence"]["class"],
        "P(ramai)": f"{result['bayes']['posterior']:.1%}",
        "Rekomendasi q": result["recommended_q"],
        "Skor SAW": f"{float(result['recommended_row'][config.COL_SCORE]):.4f}",
    }
    history = st.session_state["history"]
    if not history or history[0] != entry:
        history.insert(0, entry)
        del history[10:]


# --------------------------------------------------------------------------
# Main app
# --------------------------------------------------------------------------

def main():
    st.set_page_config(page_title="StockAdvisor", page_icon="📦", layout="wide")
    st.markdown(_PAGE_CSS, unsafe_allow_html=True)
    _init_session_state()

    # Sidebar: Demo mode, Sample product loader, and Input form
    with st.sidebar:
        st.markdown("### 📦 Input Produk")
        st.caption("Pilih contoh produk, aktifkan Demo mode, atau ubah angka di bawah.")

        st.button(
            "Demo mode (P1 Mi instan)",
            on_click=_on_demo_mode,
            width="stretch",
            help="Isi ulang contoh kerja P1 (beli 35 unit) dengan parameter default.",
        )

        # Sample product selector via M1's data_io
        try:
            products_df, sales_df = _load_sample_data()
            sample_ids = products_df["product_id"].tolist()
            sample_labels = {
                row["product_id"]: f"{row['product_id']} — {row['name']} ({row['unit']})"
                for _, row in products_df.iterrows()
            }
            st.selectbox(
                "Load sample product",
                options=sample_ids,
                format_func=lambda pid: sample_labels[pid],
                key="selected_sample_id",
            )
            st.button(
                "Load sample product",
                on_click=_on_load_sample,
                args=(products_df, sales_df),
                width="stretch",
            )
        except Exception as err:
            st.caption(f"Sample CSV tidak tersedia ({err}); gunakan Demo mode atau input manual.")

        st.divider()

        with st.form("inputs"):
            name = st.text_input("Product", key="inp_name")
            sales_text = st.text_input(
                "Weekly sales, oldest → newest (comma separated)",
                key="inp_sales",
            )

            c1, c2 = st.columns(2)
            stock = c1.number_input("Current stock (units)", step=1, key="inp_stock")
            pack = c2.number_input("Pack size", min_value=1, step=1, key="inp_pack")

            price = c1.number_input("Purchase price / unit (Rp)", step=500.0, key="inp_price")
            budget = c2.number_input("Budget (Rp)", step=10000.0, key="inp_budget")

            with st.expander("Advanced: prior & SAW weights (assumptions)"):
                prior = st.slider("Prior P(high demand)", 0.05, 0.95, step=0.05, key="adv_prior")
                ws = st.slider("Weight: shortage", 0.0, 1.0, step=0.05, key="adv_ws")
                we = st.slider("Weight: excess", 0.0, 1.0, step=0.05, key="adv_we")
                wc = st.slider("Weight: cost", 0.0, 1.0, step=0.05, key="adv_wc")

            st.form_submit_button("Recommend", type="primary", width="stretch")

    # Main page header
    st.markdown(
        '<div class="m5-header">'
        '<div>'
        '<div class="m5-header-title">📦 StockAdvisor</div>'
        '<div class="m5-header-sub">'
        'Rekomendasi jumlah restok warung — Bayesian reasoning + Simple Additive Weighting (SAW). '
        'Data contoh bersifat sintetis.'
        '</div></div>'
        '<div class="m5-header-tag">Bayes + SAW · Explainable AI</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Auto-normalize SAW weight sliders (input validation only)
    total_w = ws + we + wc
    if total_w == 0:
        st.error("At least one weight must be greater than 0.")
        st.stop()

    weights = {
        config.CRIT_SHORTAGE: ws / total_w,
        config.CRIT_EXCESS: we / total_w,
        config.CRIT_COST: wc / total_w,
    }

    product_input = {
        "product_name": name,
        "weekly_sales": parse_sales(sales_text),
        "current_stock": int(stock),
        "unit_price": float(price),
        "budget": float(budget),
        "pack_size": int(pack),
    }

    params = dict(config.DEFAULT_PARAMS, prior_high=float(prior), weights=weights)

    # Single entry point to AI pipeline (Brain_Tumor cell 23 pattern)
    try:
        result = pipeline.recommend(product_input, params)
    except ValueError as err:
        messages = (
            err.args[0]
            if err.args and isinstance(err.args[0], list)
            else [str(err)]
        )
        for msg in messages:
            st.error(msg)
        st.stop()
    except NotImplementedError as err:
        st.warning(f"Not implemented yet: {err}")
        st.stop()

    _record_history(result)

    # Render complete explainable flow: Summary -> Steps 1-2 -> Steps 3-4 (M3) -> Step 5 -> History & Assumptions
    _render_summary(result)

    st.divider()
    _render_step1_2_bayes(result)

    st.divider()
    inventory_view.render(result)

    st.divider()
    _render_step5_saw(result)

    st.divider()
    c_hist, c_assump = st.columns([1.2, 1])
    with c_hist:
        with st.expander("Riwayat rekomendasi sesi ini (Session history)"):
            st.dataframe(pd.DataFrame(st.session_state["history"]), width="stretch", hide_index=True)
    with c_assump:
        with st.expander("Asumsi dan keterbatasan (Assumptions & limitations)"):
            for assumption in result["assumptions"]:
                st.write("• " + assumption)


if __name__ == "__main__":
    main()
