"""Streamlit interface for the StockAdvisor Bayes + SAW demo.

Run from this directory with: streamlit run app.py
"""

from pathlib import Path

import streamlit as st

import config
import data_io
import pipeline

st.set_page_config(
    page_title="StockAdvisor | Demo",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)


DATA_DIR = Path(__file__).parent / "data"


@st.cache_data
def load_sample_data():
    return (
        data_io.load_products(DATA_DIR / "sample_products.csv"),
        data_io.load_sales(DATA_DIR / "sample_sales.csv"),
    )


products_df, sales_df = load_sample_data()
sample_ids = products_df["product_id"].astype(str).tolist()
sample_names = dict(zip(
    products_df["product_id"].astype(str),
    products_df["name"].astype(str),
))


def load_selected_sample():
    """Copy the selected CSV product into the editable input controls."""
    selected_id = st.session_state["sample_selector"]
    if selected_id not in sample_ids:
        return

    sample = data_io.build_product_input(products_df, sales_df, selected_id)
    st.session_state["product_name"] = sample["product_name"]
    st.session_state["weekly_sales_text"] = ", ".join(
        str(value) for value in sample["weekly_sales"]
    )
    st.session_state["current_stock"] = sample["current_stock"]
    st.session_state["unit_price"] = sample["unit_price"]
    st.session_state["budget"] = sample["budget"]
    st.session_state["pack_size"] = sample["pack_size"]


def apply_demo(latest_sales=55, budget=150000):
    """Load the worked example, optionally applying a demo scenario."""
    sample = data_io.build_product_input(products_df, sales_df, "P1")
    sample["weekly_sales"][-1] = latest_sales
    sample["budget"] = budget
    st.session_state["sample_selector"] = "P1"
    st.session_state["product_name"] = sample["product_name"]
    st.session_state["weekly_sales_text"] = ", ".join(
        str(value) for value in sample["weekly_sales"]
    )
    st.session_state["current_stock"] = sample["current_stock"]
    st.session_state["unit_price"] = sample["unit_price"]
    st.session_state["budget"] = sample["budget"]
    st.session_state["pack_size"] = sample["pack_size"]
    st.session_state["run_demo"] = True


def run_main_demo():
    apply_demo()


def run_low_evidence_demo():
    apply_demo(latest_sales=28)


def run_limited_budget_demo():
    apply_demo(budget=60000)


def parse_sales(text):
    """Parse comma-separated sales while preserving invalid/blank entries."""
    values = []
    for token in text.split(","):
        value = token.strip()
        try:
            values.append(int(value))
        except ValueError:
            values.append(value)
    return values


def format_rupiah(value):
    return f"Rp{float(value):,.0f}".replace(",", ".")


st.title("📦 StockAdvisor")
st.caption(
    "Asisten keputusan stok mingguan untuk warung · "
    "Bayes memperkirakan peluang permintaan, SAW memilih jumlah pembelian."
)
st.info(
    "Data produk contoh bersifat sintetis. Rekomendasi membantu menjelaskan "
    "trade-off stok, bukan jaminan prediksi penjualan."
)

default_sample = data_io.build_product_input(products_df, sales_df, "P1")
initial_values = {
    "sample_selector": "P1",
    "product_name": default_sample["product_name"],
    "weekly_sales_text": ", ".join(
        str(value) for value in default_sample["weekly_sales"]
    ),
    "current_stock": default_sample["current_stock"],
    "unit_price": default_sample["unit_price"],
    "budget": default_sample["budget"],
    "pack_size": default_sample["pack_size"],
}
for key, value in initial_values.items():
    st.session_state.setdefault(key, value)

with st.sidebar:
    st.header("Input warung")
    sample_options = sample_ids + ["manual"]
    st.selectbox(
        "Pilih data contoh atau input sendiri",
        options=sample_options,
        format_func=lambda value: (
            f"{value} · {sample_names[value]}"
            if value in sample_names else "Input sendiri"
        ),
        key="sample_selector",
        on_change=load_selected_sample,
    )

    st.caption("Demo cepat — klik untuk mengisi data sekaligus menghitung.")
    demo_columns = st.columns(2)
    demo_columns[0].button(
        "Demo utama",
        use_container_width=True,
        on_click=run_main_demo,
    )
    demo_columns[1].button(
        "Bukti rendah",
        use_container_width=True,
        on_click=run_low_evidence_demo,
    )
    st.button(
        "Demo budget Rp60.000",
        use_container_width=True,
        on_click=run_limited_budget_demo,
    )

    with st.container():
        product_name = st.text_input("Nama produk", key="product_name")
        sales_text = st.text_input(
            "Penjualan mingguan, lama → terbaru",
            key="weekly_sales_text",
            help="Masukkan minimal 5 angka, pisahkan dengan koma.",
        )

        current_stock = st.number_input(
            "Stok sekarang (unit)",
            step=1,
            key="current_stock",
        )
        unit_price = st.number_input(
            "Harga beli per unit (Rp)",
            min_value=0.0,
            step=500.0,
            format="%.0f",
            key="unit_price",
        )
        budget = st.number_input(
            "Budget produk ini (Rp)",
            min_value=0.0,
            step=10000.0,
            format="%.0f",
            key="budget",
        )
        pack_size = st.number_input(
            "Ukuran kelipatan pembelian",
            min_value=1,
            step=1,
            key="pack_size",
        )

        with st.expander("Pengaturan lanjutan · semua nilai adalah asumsi"):
            prior = st.slider(
                "Prior peluang permintaan tinggi",
                min_value=0.05,
                max_value=0.95,
                value=config.DEFAULT_PRIOR_HIGH,
                step=0.05,
            )
            weight_shortage = st.slider(
                "Bobot kekurangan stok",
                min_value=0.0,
                max_value=1.0,
                value=config.DEFAULT_WEIGHTS[config.CRIT_SHORTAGE],
                step=0.05,
            )
            weight_excess = st.slider(
                "Bobot sisa stok",
                min_value=0.0,
                max_value=1.0,
                value=config.DEFAULT_WEIGHTS[config.CRIT_EXCESS],
                step=0.05,
            )
            weight_cost = st.slider(
                "Bobot biaya",
                min_value=0.0,
                max_value=1.0,
                value=config.DEFAULT_WEIGHTS[config.CRIT_COST],
                step=0.05,
            )

        submitted = st.button(
            "Hitung rekomendasi",
            type="primary",
            use_container_width=True,
        )

should_recommend = submitted or st.session_state.pop("run_demo", False)
if not should_recommend:
    st.subheader("Cara mencoba demo")
    st.markdown(
        "1. Pilih produk contoh di panel kiri, atau ubah input secara manual.\n"
        "2. Tekan **Hitung rekomendasi** untuk melihat alur keputusan.\n"
        "3. Coba **Bukti rendah**: penjualan terbaru berubah dari 55 menjadi "
        "28 unit. Bandingkan peluang permintaan dan rekomendasi."
    )
    st.stop()

weight_total = weight_shortage + weight_excess + weight_cost
if weight_total == 0:
    st.error("Atur minimal satu bobot lebih besar dari 0.")
    st.stop()

weights = {
    config.CRIT_SHORTAGE: weight_shortage / weight_total,
    config.CRIT_EXCESS: weight_excess / weight_total,
    config.CRIT_COST: weight_cost / weight_total,
}
product_input = {
    "product_name": product_name,
    "weekly_sales": parse_sales(sales_text),
    "current_stock": int(current_stock),
    "unit_price": float(unit_price),
    "budget": float(budget),
    "pack_size": int(pack_size),
}
params = dict(
    config.DEFAULT_PARAMS,
    prior_high=prior,
    weights=weights,
)

try:
    result = pipeline.recommend(product_input, params)
except ValueError as error:
    messages = (
        error.args[0]
        if error.args and isinstance(error.args[0], list)
        else [str(error)]
    )
    for message in messages:
        st.error(message)
    st.stop()

evidence = result["evidence"]
bayes = result["bayes"]
demand = result["demand"]
table = result["table"]
recommended_row = result["recommended_row"]

st.divider()
st.header(f"Hasil rekomendasi · {result['product_name']}")
st.success(
    f"**Beli {result['recommended_q']} unit** "
    f"(kelipatan {product_input['pack_size']})"
)

summary_columns = st.columns(4)
summary_columns[0].metric(
    "Bukti minggu lalu",
    evidence["class"].title(),
    (
        "Rasio tidak tersedia"
        if evidence["ratio"] is None
        else f"Rasio {evidence['ratio']:.2f}×"
    ),
)
summary_columns[1].metric(
    "Peluang permintaan tinggi",
    f"{bayes['posterior']:.0%}",
)
summary_columns[2].metric(
    "Stok setelah beli",
    f"{recommended_row[config.COL_POSITION]:g} unit",
)
summary_columns[3].metric(
    "Biaya pembelian",
    format_rupiah(recommended_row[config.COL_COST]),
    f"dari {format_rupiah(product_input['budget'])}",
)

for warning in result["warnings"]:
    st.warning(warning)

st.subheader("Penjelasan singkat")
for sentence in result["explanation"]:
    st.write(f"- {sentence}")

steps_tab, ranking_tab, input_tab = st.tabs(
    ["Alur keputusan", "Alternatif & SAW", "Data yang digunakan"]
)

with steps_tab:
    st.subheader("Langkah 1–2 · Bukti dan Bayes")
    if evidence["ratio"] is None:
        st.write(
            f"Median baseline penjualan adalah {evidence['baseline_median']:g}; "
            "karena baseline nol, bukti dikategorikan normal dan prior dipakai."
        )
    else:
        st.write(
            f"Median baseline **{evidence['baseline_median']:g} unit**; "
            f"minggu terakhir **{evidence['latest']} unit** "
            f"(rasio **{evidence['ratio']:.3f}**) → "
            f"bukti **{evidence['class']}**."
        )

    st.latex(
        rf"P(H\mid E)=\frac{{P(E\mid H)P(H)}}{{P(E)}}"
        rf"=\frac{{{bayes['lik_high']:g}\times{bayes['prior']:.2f}}}"
        rf"{{{bayes['p_evidence']:.4f}}}"
        rf"={bayes['posterior']:.4f}"
    )
    st.caption(
        "P(H) adalah prior; likelihood dan bobot adalah asumsi tim, "
        "bukan hasil pengukuran."
    )

    st.subheader("Langkah 3 · Skenario permintaan")
    demand_columns = st.columns(3)
    demand_columns[0].metric("Permintaan rendah", f"{demand['d_low']} unit")
    demand_columns[1].metric("Permintaan tinggi", f"{demand['d_high']} unit")
    demand_columns[2].metric(
        "Peluang skenario rendah / tinggi",
        f"{demand['p_low']:.0%} / {demand['p_high']:.0%}",
    )

    st.subheader("Langkah 4–5 · Konsekuensi dan skor")
    st.markdown(
        "Untuk setiap jumlah pembelian, sistem menghitung biaya, perkiraan "
        "kekurangan, dan sisa stok. SAW memberi skor lebih tinggi pada "
        "alternatif yang menyeimbangkan ketiganya; pilihan di luar budget "
        "tidak ikut dirangking."
    )
    st.write(
        f"Pada rekomendasi **{result['recommended_q']} unit**, perkiraan "
        f"kekurangan {recommended_row[config.COL_SHORTAGE]:.1f} unit, "
        f"sisa {recommended_row[config.COL_EXCESS]:.1f} unit, dan skor "
        f"SAW {recommended_row[config.COL_SCORE]:.4f}."
    )

with ranking_tab:
    st.subheader("Peringkat semua alternatif")
    st.caption(
        "Baris yang tidak memenuhi budget tetap ditampilkan, tetapi tidak "
        "mendapat skor atau peringkat."
    )
    display_names = {
        config.COL_Q: "Beli (unit)",
        config.COL_POSITION: "Stok setelah beli",
        config.COL_COST: "Biaya (Rp)",
        config.COL_SHORTAGE: "Perkiraan kekurangan",
        config.COL_EXCESS: "Perkiraan sisa",
        config.COL_FEASIBLE: "Sesuai budget",
        config.COL_R_SHORTAGE: "Rating kekurangan",
        config.COL_R_EXCESS: "Rating sisa",
        config.COL_R_COST: "Rating biaya",
        config.COL_SCORE: "Skor SAW",
        config.COL_RANK: "Peringkat",
    }
    st.dataframe(
        table.rename(columns=display_names),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Biaya (Rp)": st.column_config.NumberColumn(format="Rp %.0f"),
            "Perkiraan kekurangan": st.column_config.NumberColumn(format="%.2f"),
            "Perkiraan sisa": st.column_config.NumberColumn(format="%.2f"),
            "Rating kekurangan": st.column_config.NumberColumn(format="%.3f"),
            "Rating sisa": st.column_config.NumberColumn(format="%.3f"),
            "Rating biaya": st.column_config.NumberColumn(format="%.3f"),
            "Skor SAW": st.column_config.NumberColumn(format="%.4f"),
        },
    )

    chart_data = table.loc[
        table[config.COL_SCORE].notna(),
        [config.COL_Q, config.COL_SCORE],
    ].set_index(config.COL_Q)[config.COL_SCORE]
    st.subheader("Perbandingan skor SAW")
    st.bar_chart(
        chart_data,
        x_label="Jumlah pembelian (unit)",
        y_label="Skor SAW",
    )

    csv_data = table.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh tabel ranking (CSV)",
        data=csv_data,
        file_name="stockadvisor_ranking.csv",
        mime="text/csv",
    )

with input_tab:
    st.subheader("Input yang dihitung")
    st.write(f"**Produk:** {result['product_name']}")
    st.write(f"**Penjualan dari lama ke terbaru:** {product_input['weekly_sales']}")
    st.write(f"**Stok sekarang:** {product_input['current_stock']} unit")
    st.write(f"**Harga beli:** {format_rupiah(product_input['unit_price'])} per unit")
    st.write(f"**Budget:** {format_rupiah(product_input['budget'])}")
    st.write(f"**Kelipatan pembelian:** {product_input['pack_size']} unit")

with st.expander("Asumsi dan keterbatasan"):
    st.markdown(
        "- Data contoh bersifat sintetis; sesuaikan dengan catatan penjualan "
        "warung untuk demo yang lebih relevan.\n"
        "- Prior, likelihood Bayes, ambang bukti, dan bobot SAW adalah asumsi "
        "ilustratif tim.\n"
        "- Permintaan minggu depan disederhanakan menjadi dua skenario "
        "(rendah dan tinggi); musim atau hari raya tidak diprediksi otomatis.\n"
        "- Perhitungan yang benar secara matematis tidak menjamin prediksi "
        "akurat untuk warung sungguhan."
    )
