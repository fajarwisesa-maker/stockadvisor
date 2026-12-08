"""Tampilan bagian M3: Langkah 3 (skenario permintaan) dan Langkah 4 (pilihan beli).

Owner: Member 3. File ini berdiri sendiri: tidak bergantung pada file ui/ milik orang lain.

Gaya: panel abu muda berisi kartu putih, judul kartu di tengah, aksen hijau
(papan status di atas, grafik batang, tabel dengan batang mini).

Aturan file ini:
  * Hanya MENAMPILKAN. Tidak ada hitungan keputusan. Semua angka dibaca dari dict
    hasil pipeline.recommend() (result["demand"] dan result["table"]).
    Yang ada di sini hanya pengubahan format dan penskalaan batang agar enak dilihat.
  * Dipanggil oleh app.py (M5):   inventory_view.render(result)
  * Gaya (CSS) hanya mengenai elemen milik M3 (kelas "m3-..." dan container ber-key "m3_...").
    Latar halaman dan sidebar bukan urusan file ini; itu dipegang app.py (M5).
  * Bisa dites sendiri (tanpa menunggu M2/M5/M6):
        cd stockadvisor
        streamlit run ui/inventory_view.py
"""

import os
import sys

# Agar `import config` jalan juga saat file ini dijalankan sendirian
# (Streamlit hanya menaruh folder ui/ di sys.path, bukan folder stockadvisor).
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import altair as alt
import pandas as pd
import streamlit as st

import config
from ui import i18n

HIJAU_TUA, HIJAU, HIJAU_MUDA = "#1E5631", "#4CB963", "#A8DDB5"
H_GRAFIK = 215
ABU_BAR, MERAH, TEKS, TEKS_ABU, LATAR = "#B5B5B5", "#D0342C", "#333333", "#6B7280", "#ECECEC"

_CSS = """
<style>
div[class*="st-key-m3_panel"] {
    background: %(latar)s;
    border-radius: 8px;
    padding: 14px;
    gap: 14px;
    container-type: inline-size;
    container-name: m3panel;
    max-width: 100%%;
    box-sizing: border-box;
    overflow-x: hidden;
}
div[class*="st-key-m3_card"] {
    background: #fff;
    border-radius: 3px;
    padding: 0 18px 14px;
    gap: .4rem;
    box-shadow: 0 0 0 1px #E3E3E3;
    container-type: inline-size;
    container-name: m3card;
    max-width: 100%%;
    min-width: 0;
    box-sizing: border-box;
    overflow-x: hidden;
}
div[class*="st-key-m3_panel"] [data-testid="stColumn"],
div[class*="st-key-m3_card"] [data-testid="stColumn"] {
    min-width: 0 !important;
}
div[class*="st-key-m3_card"] [data-testid="stCaptionContainer"],
div[class*="st-key-m3_card"] [data-testid="stCaptionContainer"] p { color: %(abu)s !important; }
.m3-title { text-align: center; font-size: 16px; font-weight: 500; color: #444; padding: 14px 0 6px; overflow-wrap: break-word; }

.m3-top { display: flex; gap: 14px; align-items: stretch; }
.m3-top-left { flex: 1; min-width: 0; }
.m3-progress { height: 9px; background: #D9D9D9; border-radius: 5px; overflow: hidden; }
.m3-progress > span { display: block; height: 100%%; background: %(hijau)s; }
.m3-steps { display: flex; padding: 16px 0 4px; }
.m3-step { flex: 1; min-width: 0; text-align: center; border-right: 1px solid #CFCFCF; padding: 0 6px; }
.m3-step:last-child { border-right: none; }
.m3-step-name { font-size: 15px; color: #444; margin-bottom: 10px; overflow-wrap: break-word; }
.m3-step-value { font-size: 15px; font-weight: 600; color: %(teks)s; margin-top: 6px; overflow-wrap: break-word; }
.m3-step-sub { font-size: 11px; color: %(abu)s; margin-top: 2px; overflow-wrap: break-word; }
.m3-hero {
    background: %(hijau_muda)s;
    width: 210px;
    flex: none;
    text-align: center;
    padding: 14px 10px;
    border-radius: 3px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.m3-hero-title { font-size: 15px; color: #2b4a33; overflow-wrap: break-word; }
.m3-hero-value { font-size: 40px; font-weight: 700; color: #1b3a24; line-height: 1.15; margin-top: 6px; }
.m3-hero-sub { font-size: 12px; color: #2b4a33; margin-top: 4px; }

.m3-stats { padding-top: 24px; font-size: 13px; color: %(teks)s; }
.m3-stat-row { display: flex; justify-content: space-between; gap: 10px; margin-bottom: 18px; align-items: baseline; flex-wrap: wrap; }
.m3-stat-row b { font-size: 16px; white-space: nowrap; }
.m3-dot { display: inline-block; width: 11px; height: 11px; border-radius: 50%%; margin-right: 6px; vertical-align: middle; }

.m3-tbl-wrap { width: 100%%; max-width: 100%%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
.m3-tbl { width: 100%%; border-collapse: collapse; font-size: 13px; color: %(teks)s; }
.m3-tbl th { background: #EFEFEF; font-weight: 600; padding: 6px 8px; text-align: center; border-bottom: 1px solid #DDD; white-space: nowrap; }
.m3-tbl td { padding: 6px 8px; text-align: center; border-bottom: 1px solid #EEE; white-space: nowrap; }
.m3-tbl tr.m3-off td { color: #9A9A9A; }
.m3-tbl tr.m3-off td.m3-bad { color: %(merah)s; font-weight: 600; }
.m3-mini { display: inline-block; width: 52px; height: 7px; background: #E4E4E4; border-radius: 4px; vertical-align: middle; margin-right: 6px; overflow: hidden; }
.m3-mini > span { display: block; height: 100%%; border-radius: 4px; }

/* Responsive panel reflow (adapts whether sidebar is open or closed) */
@container m3panel (max-width: 840px) {
    [data-testid="stHorizontalBlock"]:not(div[class*="st-key-m3_card"] [data-testid="stHorizontalBlock"]) {
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        gap: 14px !important;
    }
    [data-testid="stHorizontalBlock"]:not(div[class*="st-key-m3_card"] [data-testid="stHorizontalBlock"]) > [data-testid="stColumn"] {
        width: 100%% !important;
        flex: 0 0 auto !important;
        max-width: 100%% !important;
    }
}
@container m3panel (max-width: 760px) {
    .m3-top { flex-direction: column; }
    .m3-hero { width: 100%%; padding: 12px 14px; }
    .m3-hero-value { font-size: 34px; }
    .m3-steps { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; padding: 12px 0 4px; }
    .m3-step { border-right: none; background: rgba(255, 255, 255, 0.72); border: 1px solid #DCDCDC; border-radius: 4px; padding: 10px 8px; }
}
@container m3panel (max-width: 420px) {
    div[class*="st-key-m3_card"] { padding: 0 12px 12px; }
    .m3-step-name { font-size: 13.5px; margin-bottom: 6px; }
    .m3-step-value { font-size: 14px; }
    .m3-hero-value { font-size: 30px; }
}

/* Responsive nested card columns (e.g. Biaya chart + stats) */
@container m3card (max-width: 560px) {
    [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        gap: 8px !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100%% !important;
        flex: 0 0 auto !important;
        max-width: 100%% !important;
    }
    .m3-stats {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        gap: 8px 16px;
        padding-top: 10px;
        border-top: 1px solid #EFEFEF;
    }
    .m3-stat-row {
        flex: 1 1 130px;
        margin-bottom: 4px;
        gap: 6px;
    }
    .m3-stat-row b { font-size: 15px; }
    .m3-tbl { font-size: 12px; }
    .m3-tbl th, .m3-tbl td { padding: 5px 6px; }
    .m3-mini { width: 40px; }
}
</style>
""" % {"latar": LATAR, "abu": TEKS_ABU, "hijau": HIJAU, "hijau_muda": HIJAU_MUDA, "teks": TEKS, "merah": MERAH}


# ---------------------------------------------------------------- potongan kecil
def _rp(x, lang=i18n.DEFAULT_LANG):
    """Format rupiah sesuai bahasa aktif: Rp105.000 (ID) / Rp105,000 (EN)."""
    return i18n.format_rp(x, lang)


def _judul(teks):
    st.markdown(f'<div class="m3-title">{teks}</div>', unsafe_allow_html=True)


def _ikon_centang():
    return ('<svg width="46" height="46" viewBox="0 0 46 46"><circle cx="23" cy="23" r="21" fill="%s"/>'
            '<path d="M13 24 l7 7 l13 -15" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" '
            'stroke-linejoin="round"/></svg>' % HIJAU)


def _ikon_cincin(proporsi):
    keliling = 163.36  # 2 * pi * 26
    return ('<svg width="54" height="54" viewBox="0 0 60 60"><circle cx="30" cy="30" r="26" fill="none" stroke="#DDD" stroke-width="6"/>'
            '<circle cx="30" cy="30" r="26" fill="none" stroke="%s" stroke-width="6" stroke-dasharray="%.1f %.1f" '
            'transform="rotate(-90 30 30)"/><text x="30" y="35" text-anchor="middle" font-size="14" font-weight="700" '
            'fill="%s">%d%%</text></svg>' % (HIJAU, proporsi * keliling, keliling, TEKS, round(proporsi * 100)))


def _ikon_angka(angka):
    return ('<svg width="46" height="46" viewBox="0 0 46 46"><circle cx="23" cy="23" r="20" fill="none" stroke="%s" stroke-width="3"/>'
            '<text x="23" y="29" text-anchor="middle" font-size="16" font-weight="700" fill="%s">%s</text></svg>' % (HIJAU, TEKS, angka))


def _papan_status(demand, n_layak, n_total, q_max, lang=i18n.DEFAULT_LANG):
    """Batang progres (peluang ramai) + empat status + kartu hijau di kanan."""
    t = lambda key, **kw: i18n.t(key, lang, **kw)
    langkah = [
        (t("m3_low_name"), _ikon_centang(), t("unit_suffix", n=demand["d_low"]), t("m3_low_sub")),
        (t("m3_high_name"), _ikon_centang(), t("unit_suffix", n=demand["d_high"]), t("m3_high_sub")),
        (t("m3_feas_name"), _ikon_cincin(n_layak / n_total if n_total else 0),
         t("m3_feas_val", n=n_layak, total=n_total), t("m3_feas_sub")),
        (t("m3_max_name"), _ikon_angka(q_max), t("m3_max_val", q_max=q_max), t("m3_max_sub")),
    ]
    item = "".join(
        f'<div class="m3-step"><div class="m3-step-name">{nama}</div>{ikon}'
        f'<div class="m3-step-value">{nilai}</div><div class="m3-step-sub">{ket}</div></div>'
        for nama, ikon, nilai, ket in langkah)
    lebar = f"{demand['p_high'] * 100:.0f}%"
    html = (
        '<div class="m3-top"><div class="m3-top-left">'
        f'<div class="m3-progress"><span style="width:{lebar}"></span></div>'
        f'<div class="m3-steps">{item}</div></div>'
        f'<div class="m3-hero"><div class="m3-hero-title">{t("m3_hero_title")}</div>'
        f'<div class="m3-hero-value">{demand["p_high"]:.0%}</div>'
        f'<div class="m3-hero-sub">{t("m3_hero_sub", p_low=demand["p_low"])}</div></div></div>')
    st.markdown(html, unsafe_allow_html=True)


def _gaya(chart):
    """Warna teks sumbu dan legenda gelap, supaya terbaca di kartu putih."""
    return (chart.properties(autosize=alt.AutoSizeParams(type="fit", contains="padding"),
                             padding={"top": 18, "left": 4, "right": 6, "bottom": 4})
            .configure_view(strokeWidth=0)
            .configure_axis(labelColor=TEKS, titleColor=TEKS, domainColor="#999", tickColor="#999",
                            labelFont="sans-serif", titleFont="sans-serif", labelFontSize=11, titleFontSize=12)
            .configure_legend(labelColor=TEKS, titleColor=TEKS, orient="bottom", direction="horizontal",
                              labelLimit=180))


def _chart_biaya(table, tinggi=H_GRAFIK, lang=i18n.DEFAULT_LANG):
    """Batang biaya tiap q: hijau = layak, abu = melebihi budget."""
    lbl_feas = i18n.t("m3_status_feas", lang)
    lbl_over = i18n.t("m3_status_over", lang)
    x_title = i18n.t("m3_cost_x", lang)
    y_title = i18n.t("m3_cost_y", lang)
    data = pd.DataFrame({
        "q": table[config.COL_Q],
        "biaya": table[config.COL_COST],
        "status": table[config.COL_FEASIBLE].map({True: lbl_feas, False: lbl_over}),
    })
    dasar = alt.Chart(data).encode(x=alt.X("q:O", title=x_title, axis=alt.Axis(labelAngle=0)))
    batang = dasar.mark_bar(width={"band": 0.68}).encode(
        y=alt.Y("biaya:Q", title=y_title, axis=alt.Axis(gridColor="#EEEEEE", format="~s")),
        color=alt.Color("status:N", scale=alt.Scale(domain=[lbl_feas, lbl_over], range=[HIJAU, ABU_BAR]),
                        legend=alt.Legend(orient="bottom", title=None)),
        tooltip=[alt.Tooltip("q:O", title="q"), alt.Tooltip("biaya:Q", format=",.0f", title=y_title),
                 alt.Tooltip("status:N", title=i18n.t("s5_tt_status", lang))])
    teks = dasar.mark_text(dy=-6, fontSize=10, color=TEKS, clip=False).encode(
        y="biaya:Q", text=alt.Text("biaya:Q", format="~s"))
    return (batang + teks).properties(height=tinggi, background="transparent")


def _chart_unit(table, kolom, judul_y, lang=i18n.DEFAULT_LANG):
    """Batang hijau tua dengan angka di atasnya (gaya kartu 'Workload')."""
    data = pd.DataFrame({"q": table[config.COL_Q], "unit": table[kolom]})
    dasar = alt.Chart(data).encode(x=alt.X("q:O", title=i18n.t("m3_cost_x", lang), axis=alt.Axis(labelAngle=0)))
    batang = dasar.mark_bar(width={"band": 0.68}, color=HIJAU_TUA).encode(
        y=alt.Y("unit:Q", title=judul_y, axis=alt.Axis(gridColor="#EEEEEE")),
        tooltip=[alt.Tooltip("q:O", title="q"), alt.Tooltip("unit:Q", format=".2f", title=judul_y)])
    teks = dasar.mark_text(dy=-6, fontSize=10, color=TEKS, clip=False).encode(
        y="unit:Q", text=alt.Text("unit:Q", format=".1f"))
    return (batang + teks).properties(height=H_GRAFIK, background="transparent")


def _mini(nilai, maks, warna):
    lebar = 0 if maks <= 0 else min(100, nilai / maks * 100)
    return (f'<span class="m3-mini"><span style="width:{lebar:.0f}%;background:{warna}"></span></span>{nilai:.2f}')


def _tabel_html(table, lang=i18n.DEFAULT_LANG):
    """Tabel pilihan beli dengan batang mini untuk kekurangan dan kelebihan."""
    t = lambda key: i18n.t(key, lang)
    maks_k = float(table[config.COL_SHORTAGE].max())
    maks_l = float(table[config.COL_EXCESS].max())
    over_tag = t("over_budget_tag")
    baris = []
    for _, r in table.iterrows():
        layak = bool(r[config.COL_FEASIBLE])
        kelas = "" if layak else ' class="m3-off"'
        biaya = _rp(r[config.COL_COST], lang) if layak else f"{_rp(r[config.COL_COST], lang)} {over_tag}"
        sel_biaya = "" if layak else ' class="m3-bad"'
        baris.append(
            f'<tr{kelas}><td>{int(r[config.COL_Q])}</td><td>{int(r[config.COL_POSITION])}</td>'
            f'<td{sel_biaya}>{biaya}</td>'
            f'<td>{_mini(float(r[config.COL_SHORTAGE]), maks_k, HIJAU_TUA)}</td>'
            f'<td>{_mini(float(r[config.COL_EXCESS]), maks_l, HIJAU)}</td></tr>')
    kepala = (f"<tr><th>{t('m3_tbl_q')}</th><th>{t('m3_tbl_pos')}</th><th>{t('m3_tbl_cost')}</th>"
              f"<th>{t('m3_tbl_short')}</th><th>{t('m3_tbl_excess')}</th></tr>")
    return f'<div class="m3-tbl-wrap"><table class="m3-tbl">{kepala}{"".join(baris)}</table></div>'


def _statistik_biaya(table, lang=i18n.DEFAULT_LANG):
    t = lambda key: i18n.t(key, lang)
    layak = table[table[config.COL_FEASIBLE]]
    n_layak, n_tidak = len(layak), len(table) - len(layak)
    tertinggi = _rp(layak[config.COL_COST].max(), lang) if n_layak else "-"
    warna_tidak = MERAH if n_tidak else HIJAU
    st.markdown(
        '<div class="m3-stats">'
        f'<div class="m3-stat-row"><span><span class="m3-dot" style="background:{HIJAU}"></span>{t("m3_stat_feas")}</span><b>{n_layak}</b></div>'
        f'<div class="m3-stat-row"><span><span class="m3-dot" style="background:{warna_tidak}"></span>{t("m3_stat_over")}</span>'
        f'<b style="color:{warna_tidak}">{n_tidak}</b></div>'
        f'<div class="m3-stat-row"><span>{t("m3_stat_max_cost")}</span><b>{tertinggi}</b></div></div>',
        unsafe_allow_html=True)


# ---------------------------------------------------------------- fungsi utama
def render(result, lang=i18n.DEFAULT_LANG):
    """Tampilkan Langkah 3 dan 4.

    result["demand"]: dict dengan kunci d_low, d_high, p_low, p_high
    result["table"] : DataFrame dengan kolom config.COL_Q, COL_POSITION, COL_COST,
                      COL_SHORTAGE, COL_EXCESS, COL_FEASIBLE (kolom SAW boleh ikut)
    lang            : kode bahasa ('id' atau 'en'), default Bahasa Indonesia.
    """
    lang = i18n.normalize_lang(lang)
    t = lambda key: i18n.t(key, lang)
    demand = result["demand"]
    table = result["table"]
    n_layak = int(table[config.COL_FEASIBLE].sum())
    q_max = int(table[config.COL_Q].max())

    st.markdown(_CSS, unsafe_allow_html=True)
    st.subheader(t("m3_heading"))

    with st.container(key="m3_panel"):
        # ---------------- Papan status (Langkah 3)
        _papan_status(demand, n_layak, len(table), q_max, lang=lang)

        # ---------------- Biaya (kiri) dan tabel (kanan)
        kiri, kanan = st.columns(2)
        with kiri:
            with st.container(key="m3_card_biaya"):
                _judul(t("m3_cost_title"))
                grafik, angka = st.columns([3, 1.6])
                with grafik:
                    st.altair_chart(_gaya(_chart_biaya(table, tinggi=300, lang=lang)), width="stretch", theme=None)
                with angka:
                    _statistik_biaya(table, lang=lang)
        with kanan:
            with st.container(key="m3_card_tabel"):
                _judul(t("m3_tbl_title"))
                st.markdown(_tabel_html(table, lang=lang), unsafe_allow_html=True)

        # ---------------- Kekurangan dan kelebihan
        kiri, kanan = st.columns(2)
        with kiri:
            with st.container(key="m3_card_kurang"):
                _judul(t("m3_short_title"))
                st.altair_chart(_gaya(_chart_unit(table, config.COL_SHORTAGE, t("m3_short_y"), lang=lang)),
                                width="stretch", theme=None)
                st.caption(t("m3_short_caption"))
        with kanan:
            with st.container(key="m3_card_lebih"):
                _judul(t("m3_excess_title"))
                st.altair_chart(_gaya(_chart_unit(table, config.COL_EXCESS, t("m3_excess_y"), lang=lang)),
                                width="stretch", theme=None)
                st.caption(t("m3_excess_caption"))


if __name__ == "__main__":
    # --- Hanya untuk tes sendiri: contoh P1 dari blueprint, dibangun dari modul M3 ---
    import demand_model
    import inventory

    DEMO_BASELINE = [30, 48, 35, 52, 33, 50, 36, 47]
    DEMO_STOCK, DEMO_PRICE = 10, 3000.0
    DEMO_BUDGET = float(os.environ.get("DEMO_BUDGET", 150000))
    DEMO_P_HIGH = 0.8

    _levels = demand_model.demand_levels(DEMO_BASELINE)
    _probs = demand_model.scenario_probs(DEMO_P_HIGH)
    _cands = inventory.generate_candidates(DEMO_STOCK, _levels["d_high"])
    _table = inventory.evaluate_candidates(
        _cands, DEMO_STOCK, DEMO_PRICE, DEMO_BUDGET, _levels, _probs)

    st.set_page_config(page_title="Tes tampilan M3", layout="wide")
    # Latar putih terang hanya untuk halaman tes ini; di aplikasi asli latar dipegang app.py (M5).
    st.markdown("<style>[data-testid='stAppViewContainer'],[data-testid='stMain']{background:#fff}"
                "[data-testid='stMain'] h1,[data-testid='stMain'] h3{color:#222}</style>",
                unsafe_allow_html=True)
    st.title("Tes tampilan M3 (data demo)")
    render({
        "demand": {**_levels, "p_low": _probs["low"], "p_high": _probs["high"]},
        "table": _table,
    })
