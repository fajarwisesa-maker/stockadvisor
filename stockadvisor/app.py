"""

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
from ui import i18n, inventory_view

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
[data-testid="stMain"] {
    overflow-x: hidden;
}
[data-testid="stMainBlockContainer"] {
    padding-left: clamp(0.75rem, 3vw, 2.75rem) !important;
    padding-right: clamp(0.75rem, 3vw, 2.75rem) !important;
    padding-top: 2.25rem !important;
    max-width: 100%% !important;
    box-sizing: border-box !important;
    container-type: inline-size;
    container-name: main;
}
[data-testid="stSidebar"] {
    background: #F5F6F5;
    border-right: 1px solid #E3E3E3;
    color: %(teks)s;
    overflow-x: hidden;
}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    overflow-x: hidden;
}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding-left: 1rem !important;
    padding-right: 1rem !important;
    box-sizing: border-box;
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
    padding: 12px !important;
    box-sizing: border-box;
    container-type: inline-size;
    container-name: sbform;
    overflow-x: hidden;
}
[data-testid="stSidebar"] [data-testid="stColumn"] {
    min-width: 0 !important;
}
@container sbform (max-width: 340px) {
    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        gap: 0.5rem !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100%% !important;
        flex: 0 0 auto !important;
        max-width: 100%% !important;
    }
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
    white-space: normal !important;
    line-height: 1.35 !important;
}

/* Buttons aligned with green palette (override sidebar p color for primary buttons!) */
button[kind="primary"],
[data-testid="stFormSubmitButton"] button,
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button {
    background-color: %(hijau_tua)s !important;
    border-color: %(hijau_tua)s !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    min-height: 40px;
}
button[kind="primary"] p,
[data-testid="stFormSubmitButton"] button p,
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button p {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}
button[kind="primary"]:hover,
[data-testid="stFormSubmitButton"] button:hover,
[data-testid="stSidebar"] [data-testid="stFormSubmitButton"] button:hover {
    background-color: #164225 !important;
    border-color: #164225 !important;
}
button[kind="secondary"],
[data-testid="stDownloadButton"] button {
    background-color: #FFFFFF !important;
    border: 1px solid #C9D1CB !important;
    color: %(hijau_tua)s !important;
    font-weight: 600 !important;
    min-height: 40px;
    height: auto !important;
    padding: 0.45rem 0.85rem !important;
}
button[kind="secondary"] p,
[data-testid="stDownloadButton"] button p,
[data-testid="stSidebar"] button[kind="secondary"] p {
    color: %(hijau_tua)s !important;
    font-weight: 600 !important;
    white-space: normal !important;
    line-height: 1.25 !important;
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
    container-type: inline-size;
    container-name: m5panel;
    max-width: 100%%;
    box-sizing: border-box;
    overflow-x: hidden;
}
div[class*="st-key-m5_card"] {
    background: #FFFFFF;
    border-radius: 3px;
    padding: 0 18px 14px;
    gap: .4rem;
    box-shadow: 0 0 0 1px #E3E3E3;
    container-type: inline-size;
    container-name: m5card;
    max-width: 100%%;
    min-width: 0;
    box-sizing: border-box;
    overflow-x: hidden;
}
div[class*="st-key-m5_panel"] [data-testid="stColumn"],
div[class*="st-key-m5_card"] [data-testid="stColumn"],
div[class*="st-key-m5_footer"] [data-testid="stColumn"] {
    min-width: 0 !important;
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
    overflow-wrap: break-word;
}

/* Top status strip + green hero card (same geometry as M3) */
.m5-top { display: flex; gap: 14px; align-items: stretch; }
.m5-top-left { flex: 1; min-width: 0; }
.m5-progress { height: 9px; background: #D9D9D9; border-radius: 5px; overflow: hidden; }
.m5-progress > span { display: block; height: 100%%; background: %(hijau)s; }
.m5-steps { display: flex; padding: 14px 0 4px; }
.m5-step { flex: 1; min-width: 0; text-align: center; border-right: 1px solid #CFCFCF; padding: 0 6px; }
.m5-step:last-child { border-right: none; }
.m5-step-name { font-size: 15px; color: #444444; margin-bottom: 8px; overflow-wrap: break-word; }
.m5-step-value { font-size: 15px; font-weight: 600; color: %(teks)s; margin-top: 6px; overflow-wrap: break-word; }
.m5-step-sub { font-size: 11px; color: %(abu)s; margin-top: 2px; overflow-wrap: break-word; }
.m5-hero {
    background: %(hijau_muda)s;
    width: 220px;
    flex: none;
    text-align: center;
    padding: 14px 10px;
    border-radius: 3px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.m5-hero-title { font-size: 15px; color: #2b4a33; overflow-wrap: break-word; }
.m5-hero-value { font-size: 40px; font-weight: 700; color: #1b3a24; line-height: 1.15; margin-top: 4px; }
.m5-hero-sub { font-size: 12px; color: #2b4a33; margin-top: 4px; overflow-wrap: break-word; }

/* Compact badge pills for evidence class & SAW weights */
.m5-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 8px 12px;
    justify-content: space-between;
    align-items: center;
    background: #FFFFFF;
    border-radius: 3px;
    padding: 10px 14px;
    box-shadow: 0 0 0 1px #E3E3E3;
    font-size: 13px;
    color: %(teks)s;
}
.m5-strip-group {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
}
.m5-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: #F5F6F5;
    border: 1px solid #E3E3E3;
    border-radius: 999px;
    padding: 3px 10px;
    font-size: 12.5px;
    color: %(teks)s;
    white-space: nowrap;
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
.m5-explain-list li { margin-bottom: 6px; overflow-wrap: break-word; }
.m5-formula-box {
    background: #F8FAF8;
    border: 1px solid #DCE8DF;
    border-left: 4px solid %(hijau_tua)s;
    border-radius: 4px;
    padding: 12px 14px;
    font-size: 13.5px;
    line-height: 1.65;
    color: %(teks)s;
    min-width: 0;
    overflow-wrap: break-word;
}
.m5-formula-head {
    font-family: monospace;
    font-size: 12.5px;
    color: %(hijau_tua)s;
    background: %(hijau_bg)s;
    padding: 6px 8px;
    border-radius: 3px;
    margin-bottom: 8px;
    white-space: normal;
    overflow-wrap: anywhere;
}
.m5-formula-final {
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px dashed #C7DCCB;
    font-weight: 600;
    color: %(hijau_tua)s;
}

/* Tables matching M3's .m3-tbl — horizontal scroll strictly contained in card */
.m5-tbl-wrap { width: 100%%; max-width: 100%%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
.m5-tbl { width: 100%%; border-collapse: collapse; font-size: 13px; color: %(teks)s; }
.m5-tbl th { background: #EFEFEF; font-weight: 600; padding: 6px 8px; text-align: center; border-bottom: 1px solid #DDD; white-space: nowrap; }
.m5-tbl td { padding: 6px 8px; text-align: center; border-bottom: 1px solid #EEE; white-space: nowrap; }
.m5-tbl tr.m5-best td { background: %(hijau_bg)s; font-weight: 600; color: %(hijau_tua)s; }
.m5-tbl tr.m5-off td { color: #9A9A9A; }
.m5-tbl tr.m5-off td.m5-bad { color: %(merah)s; font-weight: 600; }
.m5-tbl td.m5-hi-col, .m5-tbl th.m5-hi-col { background: %(hijau_bg)s; color: %(hijau_tua)s; font-weight: 600; }
.m5-mini {
    display: inline-block;
    width: 48px;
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
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-end;
    gap: 8px 14px;
    border-bottom: 2px solid %(hijau_muda)s;
    padding-bottom: 10px;
    margin-bottom: 14px;
}
.m5-header > div:first-child {
    flex: 1 1 240px;
    min-width: 0;
}
.m5-header-title { font-size: clamp(22px, 3vw, 28px); font-weight: 700; color: %(hijau_tua)s; line-height: 1.2; }
.m5-header-sub { font-size: 13px; color: %(abu)s; margin-top: 3px; line-height: 1.4; }
.m5-header-tag {
    background: %(hijau_bg)s;
    color: %(hijau_tua)s;
    border: 1px solid %(hijau_muda)s;
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    max-width: 100%%;
}

/* Responsive reflow across phone, tablet, laptop, desktop & Edge 100%%/125%% zoom */
@container main (max-width: 760px) {
    div[class*="st-key-m5_footer"] [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        gap: 10px !important;
    }
    div[class*="st-key-m5_footer"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100%% !important;
        flex: 0 0 auto !important;
        max-width: 100%% !important;
    }
}
@container main (max-width: 440px) {
    div[class*="st-key-m5_panel"],
    div[class*="st-key-m3_panel"] {
        padding: 10px !important;
        gap: 10px !important;
    }
    .m5-header { align-items: flex-start; }
    .m5-header-tag { font-size: 11.5px; }
}
@container m5panel (max-width: 840px) {
    [data-testid="stHorizontalBlock"]:not(div[class*="st-key-m5_card"] [data-testid="stHorizontalBlock"]) {
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        gap: 14px !important;
    }
    [data-testid="stHorizontalBlock"]:not(div[class*="st-key-m5_card"] [data-testid="stHorizontalBlock"]) > [data-testid="stColumn"] {
        width: 100%% !important;
        flex: 0 0 auto !important;
        max-width: 100%% !important;
    }
}
@container m5panel (max-width: 760px) {
    .m5-top { flex-direction: column; }
    .m5-hero { width: 100%%; padding: 12px 14px; }
    .m5-hero-value { font-size: 34px; }
    .m5-steps { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; padding: 12px 0 4px; }
    .m5-step { border-right: none; background: rgba(255, 255, 255, 0.72); border: 1px solid #DCDCDC; border-radius: 4px; padding: 10px 8px; }
}
@container m5panel (max-width: 420px) {
    div[class*="st-key-m5_card"] { padding: 0 12px 12px; }
    .m5-step-name { font-size: 13.5px; margin-bottom: 6px; }
    .m5-step-value { font-size: 14px; }
    .m5-hero-value { font-size: 30px; }
    .m5-strip { padding: 8px 10px; font-size: 12px; }
    .m5-chip { font-size: 11.5px; padding: 3px 8px; }
}
@container m5card (max-width: 640px) {
    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        gap: 10px !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100%% !important;
        flex: 0 0 auto !important;
        max-width: 100%% !important;
    }
    .m5-tbl { font-size: 12px; }
    .m5-tbl th, .m5-tbl td { padding: 5px 6px; }
    .m5-mini { width: 38px; }
    .m5-formula-box { padding: 10px 12px; font-size: 12.5px; }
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

def _rp(x, lang=i18n.DEFAULT_LANG):
    """Format Rupiah according to the active UI language."""
    return i18n.format_rp(x, lang)


def _judul(teks):
    st.markdown(f'<div class="m5-title">{html.escape(teks)}</div>', unsafe_allow_html=True)


def _gaya(chart):
    """Dark axis & legend text so charts stay crisp inside white cards."""
    return (
        chart.properties(
            autosize=alt.AutoSizeParams(type="fit", contains="padding"),
            padding={"top": 18, "left": 4, "right": 6, "bottom": 4},
        )
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=TEKS,
            titleColor=TEKS,
            domainColor="#999999",
            tickColor="#999999",
            labelFont="sans-serif",
            titleFont="sans-serif",
            labelFontSize=11,
            titleFontSize=12,
        )
        .configure_legend(
            labelColor=TEKS,
            titleColor=TEKS,
            orient="bottom",
            direction="horizontal",
            labelLimit=180,
        )
    )


def _ikon_lingkaran(teks, warna=HIJAU, isi=False):
    label = str(teks)
    fsize = 10 if len(label) >= 5 else (11.5 if len(label) == 4 else 13)
    y_pos = 27 if fsize <= 11.5 else 28
    if isi:
        return (
            f'<svg width="46" height="46" viewBox="0 0 46 46">'
            f'<circle cx="23" cy="23" r="21" fill="{warna}"/>'
            f'<text x="23" y="{y_pos}" text-anchor="middle" font-size="{fsize}" font-weight="700" '
            f'fill="#FFFFFF">{html.escape(label)}</text></svg>'
        )
    return (
        f'<svg width="46" height="46" viewBox="0 0 46 46">'
        f'<circle cx="23" cy="23" r="20" fill="none" stroke="{warna}" stroke-width="3"/>'
        f'<text x="23" y="{y_pos}" text-anchor="middle" font-size="{fsize}" font-weight="700" '
        f'fill="{TEKS}">{html.escape(label)}</text></svg>'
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
    """Initialize defaults once so language switches, Demo Mode, and CSV downloads preserve state."""
    if "lang" not in st.session_state:
        st.session_state["lang"] = i18n.DEFAULT_LANG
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

def _render_summary(result, lang):
    """Top recommendation hero panel + warnings + M6 explanation."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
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

    st.subheader(t("summary_heading", product=result["product_name"]))

    with st.container(key="m5_panel_summary"):
        steps = [
            (t("sum_pos_name"), _ikon_lingkaran(pos, HIJAU_TUA),
             t("unit_suffix", n=pos), t("sum_pos_sub", stock=inp["current_stock"], q=q)),
            (t("sum_cost_name"), _ikon_lingkaran("Rp", HIJAU),
             _rp(cost, lang), t("sum_cost_sub", budget=_rp(inp["budget"], lang))),
            (t("sum_short_name"), _ikon_lingkaran(f"{shortage:.1f}", HIJAU_TUA),
             t("unit_decimal", n=shortage), t("sum_short_sub")),
            (t("sum_excess_name"), _ikon_lingkaran(f"{excess:.1f}", HIJAU),
             t("unit_decimal", n=excess), t("sum_excess_sub")),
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
            f'<div class="m5-hero-title">{t("sum_hero_title", product=prod_name)}</div>'
            f'<div class="m5-hero-value">{t("unit_suffix", n=q)}</div>'
            f'<div class="m5-hero-sub">{t("sum_hero_sub", score=score, rank=rank)}</div>'
            '</div></div>'
        )
        st.markdown(hero_html, unsafe_allow_html=True)

        for w in result["warnings"]:
            st.warning(i18n.translate_warning(w, lang))

        with st.container(key="m5_card_explain"):
            _judul(t("explain_title"))
            bullets = "".join(
                f"<li>{html.escape(sentence)}</li>"
                for sentence in i18n.translate_explanation(result["explanation"], lang)
            )
            st.markdown(f'<ul class="m5-explain-list">{bullets}</ul>', unsafe_allow_html=True)


def _chart_weekly_sales(sales, median_val, lang):
    """Weekly sales bar chart highlighting latest evidence week against baseline median."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    n = len(sales)
    prefix = t("s12_week_prefix")
    labels = [f"{prefix}{i}" for i in range(1, n + 1)]
    role_base = t("s12_role_baseline")
    role_latest = t("s12_role_latest")
    roles = [role_base] * (n - 1) + [role_latest]
    df = pd.DataFrame({
        "minggu": labels,
        "penjualan": sales,
        "peran": roles,
        "median": [median_val] * n,
    })

    base = alt.Chart(df).encode(
        x=alt.X("minggu:O", sort=labels, title=t("s12_sales_x"), axis=alt.Axis(labelAngle=0))
    )
    bars = base.mark_bar(width={"band": 0.68}).encode(
        y=alt.Y("penjualan:Q", title=t("s12_sales_y"), axis=alt.Axis(gridColor="#EEEEEE")),
        color=alt.Color(
            "peran:N",
            scale=alt.Scale(domain=[role_base, role_latest], range=[HIJAU_MUDA, HIJAU_TUA]),
            legend=alt.Legend(orient="bottom", title=None),
        ),
        tooltip=[
            alt.Tooltip("minggu:O", title=t("s12_tt_week")),
            alt.Tooltip("penjualan:Q", title=t("s12_tt_sales")),
            alt.Tooltip("peran:N", title=t("s12_tt_role")),
        ],
    )
    texts = base.mark_text(dy=-6, fontSize=10, color=TEKS, clip=False).encode(
        y="penjualan:Q",
        text=alt.Text("penjualan:Q", format=".0f"),
    )
    med_rule = alt.Chart(pd.DataFrame({"median": [median_val]})).mark_rule(
        color=TEKS, strokeDash=[5, 4], strokeWidth=2
    ).encode(y="median:Q")

    return (bars + texts + med_rule).properties(height=H_GRAFIK, background="transparent")


def _chart_belief(prior, posterior, lang):
    """Prior vs Posterior P(high demand) bar chart."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    order = [t("s12_belief_prior"), t("s12_belief_post")]
    df = pd.DataFrame({"tahap": order, "peluang": [prior, posterior]})
    base = alt.Chart(df).encode(
        x=alt.X(
            "tahap:O",
            sort=order,
            title=t("s12_belief_x"),
            scale=alt.Scale(paddingOuter=0.35),
            axis=alt.Axis(labelAngle=0),
        )
    )
    bars = base.mark_bar(width={"band": 0.48}).encode(
        y=alt.Y("peluang:Q", title=t("s12_belief_y"), scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format="%", gridColor="#EEEEEE")),
        color=alt.Color("tahap:N", scale=alt.Scale(domain=order, range=[ABU_BAR, HIJAU]), legend=None),
        tooltip=[
            alt.Tooltip("tahap:O", title=t("s12_tt_stage")),
            alt.Tooltip("peluang:Q", format=".1%", title=t("s12_tt_prob")),
        ],
    )
    texts = base.mark_text(dy=-6, fontSize=11, fontWeight="bold", color=TEKS, clip=False).encode(
        y="peluang:Q",
        text=alt.Text("peluang:Q", format=".1%"),
    )
    return (bars + texts).properties(height=H_GRAFIK, background="transparent")


def _chart_likelihoods(lik_high, lik_low, ev_class, lang):
    """P(E | H) vs P(E | L) for the observed evidence class."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    order = [t("s12_state_high"), t("s12_state_low")]
    ev_disp = i18n.evidence_label(ev_class, lang)
    df = pd.DataFrame({"kondisi": order, "likelihood": [lik_high, lik_low]})
    base = alt.Chart(df).encode(
        x=alt.X(
            "kondisi:O",
            sort=order,
            title=t("s12_lik_x", ev=ev_disp),
            scale=alt.Scale(paddingOuter=0.35),
            axis=alt.Axis(labelAngle=0),
        )
    )
    bars = base.mark_bar(width={"band": 0.48}).encode(
        y=alt.Y("likelihood:Q", title=t("s12_lik_y"), scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(format=".0%", gridColor="#EEEEEE")),
        color=alt.Color("kondisi:N", scale=alt.Scale(domain=order, range=[HIJAU_TUA, HIJAU_MUDA]), legend=None),
        tooltip=[
            alt.Tooltip("kondisi:O", title=t("s12_tt_state")),
            alt.Tooltip("likelihood:Q", format=".2f", title=t("s12_tt_val")),
        ],
    )
    texts = base.mark_text(dy=-6, fontSize=11, fontWeight="bold", color=TEKS, clip=False).encode(
        y="likelihood:Q",
        text=alt.Text("likelihood:Q", format=".2f"),
    )
    return (bars + texts).properties(height=H_GRAFIK, background="transparent")


def _likelihood_table_html(likelihoods, observed_class, lang):
    """HTML likelihood table highlighting the observed evidence column."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    headers = [f'<tr><th>{html.escape(t("s12_lik_tbl_state"))}</th>']
    for cls in config.EVIDENCE_CLASSES:
        hi = ' class="m5-hi-col"' if cls == observed_class else ""
        cls_lbl = i18n.evidence_label(cls, lang)
        headers.append(f'<th{hi}>E = {html.escape(cls_lbl)}</th>')
    headers.append("</tr>")

    rows_html = []
    state_labels = [
        (config.STATE_HIGH, t("s12_state_high")),
        (config.STATE_LOW, t("s12_state_low")),
    ]
    for state_key, label in state_labels:
        cells = [f"<td><b>{html.escape(label)}</b></td>"]
        for cls in config.EVIDENCE_CLASSES:
            hi = ' class="m5-hi-col"' if cls == observed_class else ""
            val = float(likelihoods[state_key][cls])
            cells.append(f"<td{hi}>{val:.2f}</td>")
        rows_html.append(f'<tr>{"".join(cells)}</tr>')

    return f'<div class="m5-tbl-wrap"><table class="m5-tbl">{"".join(headers)}{"".join(rows_html)}</table></div>'


def _render_step1_2_bayes(result, lang):
    """Step 1 (Evidence) & Step 2 (Bayesian Update) matching M3's panel/card style."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    ev = result["evidence"]
    bf = result["bayes_formula"]
    params = result["params"]
    sales = result["input"]["weekly_sales"]

    ev_class = str(ev["class"])
    ev_upper = i18n.evidence_label(ev_class, lang, upper=True)
    ratio_text = t("s12_ratio_zero") if ev["ratio"] is None else t("s12_ratio_text", ratio=ev["ratio"])
    ev_color = {
        config.EVIDENCE_HIGH: HIJAU_TUA,
        config.EVIDENCE_NORMAL: HIJAU,
        config.EVIDENCE_LOW: ABU_BAR,
    }.get(ev_class, HIJAU)

    st.subheader(t("s12_heading"))

    with st.container(key="m5_panel_bayes"):
        # Top status bar (matches M3's _papan_status)
        langkah = [
            (t("s12_usual_name"), _ikon_lingkaran(f"{ev['baseline_median']:g}", HIJAU),
             t("unit_suffix", n=f"{ev['baseline_median']:g}"), t("s12_usual_sub")),
            (t("s12_latest_name"), _ikon_lingkaran(ev["latest"], HIJAU_TUA),
             t("unit_suffix", n=ev["latest"]), t("s12_latest_sub")),
            (t("s12_ev_name"), _ikon_lingkaran(ev_upper, ev_color, isi=True),
             ev_upper, t("s12_ev_sub", ratio_text=ratio_text, low=params["low_ratio"], high=params["high_ratio"])),
            (t("s12_prior_name"), _ikon_cincin(bf["prior_high"]),
             f"{bf['prior_high']:.0%}", t("s12_prior_sub")),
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
            f'<div class="m5-hero-title">{t("s12_hero_title")}</div>'
            f'<div class="m5-hero-value">{bf["posterior"]:.1%}</div>'
            f'<div class="m5-hero-sub">{t("s12_hero_sub", prior=bf["prior_high"], post=bf["posterior"])}</div>'
            '</div></div>'
        )
        st.markdown(top_html, unsafe_allow_html=True)

        # Charts row: Sales history vs median (left) & Belief + Likelihood (right)
        kiri, kanan = st.columns([1.2, 1])
        with kiri:
            with st.container(key="m5_card_sales"):
                _judul(t("s12_sales_title"))
                st.altair_chart(
                    _gaya(_chart_weekly_sales(sales, ev["baseline_median"], lang)),
                    width="stretch",
                    theme=None,
                )
                st.caption(t("s12_sales_caption", n=len(sales) - 1))
        with kanan:
            with st.container(key="m5_card_belief"):
                _judul(t("s12_belief_title"))
                c_bel, c_lik = st.columns(2)
                with c_bel:
                    st.altair_chart(
                        _gaya(_chart_belief(bf["prior_high"], bf["posterior"], lang)),
                        width="stretch",
                        theme=None,
                    )
                with c_lik:
                    st.altair_chart(
                        _gaya(_chart_likelihoods(bf["lik_high"], bf["lik_low"], ev_class, lang)),
                        width="stretch",
                        theme=None,
                    )
                st.caption(t("s12_belief_caption"))

        # Bayes formula card with substituted numbers + likelihood table
        with st.container(key="m5_card_formula"):
            _judul(t("s12_formula_title"))
            col_f, col_t = st.columns([1.45, 1])
            with col_f:
                formula_html = (
                    '<div class="m5-formula-box">'
                    '<div class="m5-formula-head">'
                    'P(H | E) = P(E | H) · P(H) / [ P(E | H) · P(H) + P(E | L) · (1 − P(H)) ]'
                    '</div>'
                    f'<div>• {html.escape(t("s12_formula_num_high"))}: P(E|H) × P(H) = <b>{bf["lik_high"]:.2f}</b> × <b>{bf["prior_high"]:.2f}</b> = <b>{bf["num_high"]:.4f}</b></div>'
                    f'<div>• {html.escape(t("s12_formula_num_low"))}: P(E|L) × (1 − P(H)) = <b>{bf["lik_low"]:.2f}</b> × <b>{bf["prior_low"]:.2f}</b> = <b>{bf["num_low"]:.4f}</b></div>'
                    f'<div>• {html.escape(t("s12_formula_pe"))} = {bf["num_high"]:.4f} + {bf["num_low"]:.4f} = <b>{bf["p_evidence"]:.4f}</b></div>'
                    f'<div class="m5-formula-final">'
                    f'P(H | E) = {bf["num_high"]:.4f} ÷ {bf["p_evidence"]:.4f} = {bf["posterior"]:.4f} ({bf["posterior"]:.1%})'
                    f'</div></div>'
                )
                st.markdown(formula_html, unsafe_allow_html=True)
            with col_t:
                st.markdown(
                    _likelihood_table_html(params["likelihoods"], ev_class, lang),
                    unsafe_allow_html=True,
                )
                st.caption(t("s12_lik_caption"))


def _chart_saw_scores(table, recommended_q, lang):
    """SAW score bar chart per candidate q, highlighting the recommended winner."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    lbl_rec = t("s5_status_rec")
    lbl_feas = t("s5_status_feas")
    feasible = table[table[config.COL_FEASIBLE]].copy()
    status = [
        lbl_rec if int(q) == int(recommended_q) else lbl_feas
        for q in feasible[config.COL_Q]
    ]
    data = pd.DataFrame({
        "q": feasible[config.COL_Q],
        "score": feasible[config.COL_SCORE],
        "status": status,
    })
    base = alt.Chart(data).encode(
        x=alt.X("q:O", title=t("s5_chart_x"), axis=alt.Axis(labelAngle=0))
    )
    bars = base.mark_bar(width={"band": 0.66}).encode(
        y=alt.Y("score:Q", title=t("s5_chart_y"), scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(gridColor="#EEEEEE")),
        color=alt.Color(
            "status:N",
            scale=alt.Scale(domain=[lbl_rec, lbl_feas], range=[HIJAU_TUA, HIJAU]),
            legend=alt.Legend(orient="bottom", title=None),
        ),
        tooltip=[
            alt.Tooltip("q:O", title=t("s5_tt_q")),
            alt.Tooltip("score:Q", format=".4f", title=t("s5_tt_score")),
            alt.Tooltip("status:N", title=t("s5_tt_status")),
        ],
    )
    texts = base.mark_text(dy=-6, fontSize=9.5, color=TEKS, clip=False).encode(
        y="score:Q",
        text=alt.Text("score:Q", format=".2f"),
    )
    return (bars + texts).properties(height=270, background="transparent")


def _saw_table_html(table, recommended_q, lang):
    """Styled SAW ranking table matching M3's table styling."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    over_tag = t("over_budget_tag")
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

        cost_txt = _rp(r[config.COL_COST], lang) if layak else f"{_rp(r[config.COL_COST], lang)} {over_tag}"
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
        f"<tr><th>{t('s5_tbl_rank')}</th><th>{t('s5_tbl_q')}</th><th>{t('s5_tbl_cost')}</th>"
        f"<th>{t('s5_tbl_rs')}</th><th>{t('s5_tbl_re')}</th><th>{t('s5_tbl_rc')}</th>"
        f"<th>{t('s5_tbl_score')}</th></tr>"
    )
    return f'<div class="m5-tbl-wrap"><table class="m5-tbl">{header}{"".join(rows_html)}</table></div>'


def _render_step5_saw(result, lang):
    """Step 5: SAW weights, reference scales, score chart, ranking table & CSV export."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    table = result["table"]
    weights = result["params"]["weights"]
    refs = result["refs"]
    recommended_q = result["recommended_q"]

    st.subheader(t("s5_heading"))

    with st.container(key="m5_panel_saw"):
        # Weights & fixed reference scales strip
        strip_html = (
            '<div class="m5-strip">'
            f'<div class="m5-strip-group"><b>{html.escape(t("s5_weights_label"))}</b>'
            f'<span class="m5-chip">{html.escape(t("s5_crit_short"))} <b>{weights[config.CRIT_SHORTAGE]:.0%}</b></span>'
            f'<span class="m5-chip">{html.escape(t("s5_crit_excess"))} <b>{weights[config.CRIT_EXCESS]:.0%}</b></span>'
            f'<span class="m5-chip">{html.escape(t("s5_crit_cost"))} <b>{weights[config.CRIT_COST]:.0%}</b></span></div>'
            f'<div class="m5-strip-group"><b>{html.escape(t("s5_refs_label"))}</b>'
            f'<span class="m5-chip">U = <b>{t("unit_suffix", n=int(refs[config.REF_UNITS]))}</b></span>'
            f'<span class="m5-chip">C_ref = <b>{_rp(refs[config.REF_COST], lang)}</b></span></div>'
            '</div>'
        )
        st.markdown(strip_html, unsafe_allow_html=True)

        kiri, kanan = st.columns([1, 1.35])
        with kiri:
            with st.container(key="m5_card_saw_chart"):
                _judul(t("s5_chart_title"))
                if config.COL_Q in table.columns and config.COL_SCORE in table.columns:
                    st.altair_chart(
                        _gaya(_chart_saw_scores(table, recommended_q, lang)),
                        width="stretch",
                        theme=None,
                    )
                    st.caption(t("s5_chart_caption"))
                else:
                    st.warning(t("s5_chart_missing"))

        with kanan:
            with st.container(key="m5_card_saw_table"):
                _judul(t("s5_tbl_title"))
                st.markdown(_saw_table_html(table, recommended_q, lang), unsafe_allow_html=True)
                st.caption(t("s5_tbl_caption"))

        # Export card
        with st.container(key="m5_card_export"):
            _judul(t("s5_export_title"))
            c_btn, c_info = st.columns([1.8, 2.2])
            csv_data = table.to_csv(index=False).encode("utf-8")
            with c_btn:
                st.download_button(
                    label=t("s5_download_btn"),
                    data=csv_data,
                    file_name="ranking.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with c_info:
                st.caption(t("s5_export_caption", n=len(table)))

            with st.expander(t("s5_raw_expander")):
                st.dataframe(table, width="stretch")


def _record_history(result):
    """Store language-neutral run entries so language switching translates history without duplicates."""
    entry = {
        "product": result["product_name"],
        "latest": int(result["input"]["weekly_sales"][-1]),
        "stock": int(result["input"]["current_stock"]),
        "budget": float(result["input"]["budget"]),
        "evidence": str(result["evidence"]["class"]),
        "posterior": float(result["bayes"]["posterior"]),
        "recommended_q": int(result["recommended_q"]),
        "score": float(result["recommended_row"][config.COL_SCORE]),
    }
    history = st.session_state["history"]
    if not history or history[0] != entry:
        history.insert(0, entry)
        del history[10:]


def _history_dataframe(history, lang):
    """Format stored session history into a localized DataFrame."""
    t = lambda key: i18n.t(key, lang)
    rows = [
        {
            t("hist_col_product"): e["product"],
            t("hist_col_latest"): e["latest"],
            t("hist_col_stock"): e["stock"],
            t("hist_col_budget"): _rp(e["budget"], lang),
            t("hist_col_ev"): i18n.evidence_label(e["evidence"], lang),
            t("hist_col_phigh"): f"{e['posterior']:.1%}",
            t("hist_col_q"): e["recommended_q"],
            t("hist_col_score"): f"{e['score']:.4f}",
        }
        for e in history
    ]
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Main app
# --------------------------------------------------------------------------

def main():
    st.set_page_config(page_title="StockAdvisor", page_icon="📦", layout="wide")
    st.markdown(_PAGE_CSS, unsafe_allow_html=True)
    _init_session_state()

    # Sidebar: Language selector, Demo mode, Sample product loader, and Input form
    with st.sidebar:
        lang = st.selectbox(
            i18n.t("lang_label", st.session_state["lang"]),
            options=[i18n.LANG_ID, i18n.LANG_EN],
            format_func=lambda code: i18n.LANGUAGE_OPTIONS[code],
            key="lang",
        )
        t = lambda key, **kw: i18n.t(key, lang, **kw)

        st.divider()
        st.markdown(t("sidebar_title"))
        st.caption(t("sidebar_caption"))

        st.button(
            t("demo_btn"),
            on_click=_on_demo_mode,
            width="stretch",
            help=t("demo_help"),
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
                t("sample_select_label"),
                options=sample_ids,
                format_func=lambda pid: sample_labels[pid],
                key="selected_sample_id",
            )
            st.button(
                t("sample_load_btn"),
                on_click=_on_load_sample,
                args=(products_df, sales_df),
                width="stretch",
            )
        except Exception as err:
            st.caption(t("sample_missing", err=err))

        st.divider()

        with st.form("inputs"):
            name = st.text_input(t("field_product"), key="inp_name")
            sales_text = st.text_input(t("field_sales"), key="inp_sales")

            c1, c2 = st.columns(2)
            stock = c1.number_input(t("field_stock"), step=1, key="inp_stock")
            pack = c2.number_input(t("field_pack"), min_value=1, step=1, key="inp_pack")

            price = c1.number_input(t("field_price"), step=500.0, key="inp_price")
            budget = c2.number_input(t("field_budget"), step=10000.0, key="inp_budget")

            with st.expander(t("adv_expander")):
                prior = st.slider(t("adv_prior"), 0.05, 0.95, step=0.05, key="adv_prior")
                ws = st.slider(t("adv_ws"), 0.0, 1.0, step=0.05, key="adv_ws")
                we = st.slider(t("adv_we"), 0.0, 1.0, step=0.05, key="adv_we")
                wc = st.slider(t("adv_wc"), 0.0, 1.0, step=0.05, key="adv_wc")

            st.form_submit_button(t("submit_btn"), type="primary", width="stretch")

    # Main page header
    st.markdown(
        '<div class="m5-header">'
        '<div>'
        '<div class="m5-header-title">📦 StockAdvisor</div>'
        f'<div class="m5-header-sub">{html.escape(t("header_sub"))}</div>'
        '</div>'
        f'<div class="m5-header-tag">{html.escape(t("header_tag"))}</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # Auto-normalize SAW weight sliders (input validation only)
    total_w = ws + we + wc
    if total_w == 0:
        st.error(t("err_zero_weights"))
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
            st.error(i18n.translate_validation_error(msg, lang))
        st.stop()
    except NotImplementedError as err:
        st.warning(t("err_not_impl", err=err))
        st.stop()

    _record_history(result)

    # Render complete explainable flow: Summary -> Steps 1-2 -> Steps 3-4 (M3) -> Step 5 -> History & Assumptions
    _render_summary(result, lang)

    st.divider()
    _render_step1_2_bayes(result, lang)

    st.divider()
    inventory_view.render(result, lang=lang)

    st.divider()
    _render_step5_saw(result, lang)

    st.divider()
    with st.container(key="m5_footer"):
        c_hist, c_assump = st.columns([1.2, 1])
        with c_hist:
            with st.expander(t("hist_expander")):
                st.dataframe(
                    _history_dataframe(st.session_state["history"], lang),
                    width="stretch",
                    hide_index=True,
                )
        with c_assump:
            with st.expander(t("assump_expander")):
                for assumption in i18n.translate_assumptions(result["assumptions"], lang):
                    st.write("• " + assumption)


if __name__ == "__main__":
    main()
