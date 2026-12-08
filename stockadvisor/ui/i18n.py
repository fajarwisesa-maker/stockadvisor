"""Shared internationalization (i18n) helpers for StockAdvisor UI.

Keeps Bahasa Indonesia (default) and English translations in one place so
app.py and ui/inventory_view.py stay consistent without modifying core
model, validation, or pipeline return contracts.
"""

import re

LANG_ID = "id"
LANG_EN = "en"
DEFAULT_LANG = LANG_ID

LANGUAGE_OPTIONS = {
    LANG_ID: "Bahasa Indonesia",
    LANG_EN: "English",
}

EVIDENCE_LABELS = {
    LANG_ID: {"low": "rendah", "normal": "normal", "high": "tinggi"},
    LANG_EN: {"low": "low", "normal": "normal", "high": "high"},
}

FIELD_LABELS_ID = {
    "product_name": "Nama produk",
    "weekly_sales": "Penjualan mingguan",
    "current_stock": "Stok saat ini",
    "unit_price": "Harga beli per unit",
    "budget": "Budget",
    "pack_size": "Ukuran pak",
}

ASSUMPTIONS_ID = {
    "Restocking happens once per week; the order arrives before the week starts (lead time 0).":
        "Restok dilakukan seminggu sekali; barang datang sebelum minggu dimulai (waktu tunggu 0).",
    "Demand that cannot be served is lost, not back-ordered.":
        "Permintaan yang tidak terlayani dianggap hilang, bukan ditunda ke minggu berikutnya.",
    "Next week's demand is one of two levels (low or high), taken from this shop's own history.":
        "Permintaan minggu depan berada pada salah satu dari dua level (sepi atau ramai), diambil dari riwayat toko ini sendiri.",
    "Only the most recent week is used as Bayesian evidence.":
        "Hanya penjualan minggu terakhir yang digunakan sebagai bukti Bayes.",
    "Evidence thresholds (0.8 / 1.2), the likelihood table, prior and SAW weights are illustrative team assumptions.":
        "Batas kelas bukti (0,8 / 1,2), tabel likelihood, prior, dan bobot SAW adalah asumsi ilustratif tim.",
    "Each product is decided separately with its own budget.":
        "Setiap produk diputuskan secara terpisah dengan budget masing-masing.",
    "A mathematically correct calculation does not prove the probabilities are accurate in real life.":
        "Perhitungan yang benar secara matematis tidak membuktikan bahwa peluang tersebut akurat di dunia nyata.",
}

TRANSLATIONS = {
    LANG_ID: {
        # Sidebar
        "lang_label": "🌐 Bahasa",
        "sidebar_title": "### 📦 Input Produk",
        "sidebar_caption": "Pilih contoh produk, aktifkan mode demo, atau ubah angka di bawah.",
        "demo_btn": "Mode demo (P1 Mi instan)",
        "demo_help": "Isi ulang contoh kerja P1 (beli 35 unit) dengan parameter default.",
        "sample_select_label": "Produk contoh",
        "sample_load_btn": "Muat produk contoh",
        "sample_missing": "CSV produk contoh tidak tersedia ({err}); gunakan Mode demo atau input manual.",
        "field_product": "Nama produk",
        "field_sales": "Penjualan mingguan, lama → baru (pisah koma)",
        "field_stock": "Stok saat ini (unit)",
        "field_pack": "Ukuran pak",
        "field_price": "Harga beli / unit (Rp)",
        "field_budget": "Budget (Rp)",
        "adv_expander": "Lanjutan: prior & bobot SAW (asumsi)",
        "adv_prior": "Prior P(permintaan ramai)",
        "adv_ws": "Bobot: kekurangan stok",
        "adv_we": "Bobot: kelebihan stok",
        "adv_wc": "Bobot: biaya beli",
        "submit_btn": "Hitung Rekomendasi",

        # Header
        "header_sub": (
            "Rekomendasi jumlah restok warung — penalaran Bayes + "
            "Simple Additive Weighting (SAW). Data contoh bersifat sintetis."
        ),
        "header_tag": "Bayes + SAW · AI yang Dapat Dijelaskan",

        # Errors
        "err_zero_weights": "Minimal satu bobot SAW harus lebih besar dari 0.",
        "err_not_impl": "Belum diimplementasikan: {err}",

        # Units & formatting
        "unit_suffix": "{n} unit",
        "unit_decimal": "{n:.2f} unit",
        "over_budget_tag": "(melebihi budget)",

        # Summary section
        "summary_heading": "Ringkasan Rekomendasi · {product}",
        "sum_pos_name": "Posisi stok",
        "sum_pos_sub": "stok {stock} + beli {q}",
        "sum_cost_name": "Biaya beli",
        "sum_cost_sub": "dari budget {budget}",
        "sum_short_name": "Perkiraan kurang",
        "sum_short_sub": "rata-rata tidak terlayani",
        "sum_excess_name": "Perkiraan sisa",
        "sum_excess_sub": "rata-rata tersisa",
        "sum_hero_title": "Rekomendasi beli · {product}",
        "sum_hero_sub": "Skor SAW {score:.4f} · Peringkat #{rank}",
        "explain_title": "Kenapa rekomendasi ini dipilih?",

        # Step 1-2: Evidence & Bayes
        "s12_heading": "Langkah 1 & 2 · Bukti penjualan dan pembaruan Bayes",
        "s12_usual_name": "Penjualan biasa",
        "s12_usual_sub": "median minggu sebelumnya",
        "s12_latest_name": "Minggu terakhir",
        "s12_latest_sub": "bukti terbaru (w_n)",
        "s12_ev_name": "Kelas bukti (E)",
        "s12_ratio_text": "rasio {ratio:.3f}×",
        "s12_ratio_zero": "median = 0",
        "s12_ev_sub": "{ratio_text} (batas {low}/{high})",
        "s12_prior_name": "Prior P(H)",
        "s12_prior_sub": "keyakinan awal (asumsi)",
        "s12_hero_title": "Posterior P(H | E)",
        "s12_hero_sub": "Prior {prior:.0%} → Posterior {post:.1%}",

        "s12_sales_title": "Penjualan mingguan vs median (garis putus-putus)",
        "s12_week_prefix": "M",
        "s12_sales_x": "minggu (lama → baru)",
        "s12_sales_y": "penjualan (unit)",
        "s12_role_baseline": "baseline",
        "s12_role_latest": "minggu terakhir",
        "s12_tt_week": "Minggu",
        "s12_tt_sales": "Penjualan (unit)",
        "s12_tt_role": "Peran",
        "s12_sales_caption": (
            "Median dihitung dari {n} minggu baseline saja "
            "(minggu terakhir dipakai sebagai bukti)."
        ),

        "s12_belief_title": "Perubahan keyakinan & likelihood bukti",
        "s12_belief_prior": "Prior",
        "s12_belief_post": "Posterior",
        "s12_belief_x": "keyakinan P(ramai)",
        "s12_belief_y": "peluang ramai",
        "s12_tt_stage": "Tahap",
        "s12_tt_prob": "Peluang",
        "s12_state_high": "Ramai (H)",
        "s12_state_low": "Sepi (L)",
        "s12_lik_x": "P(E={ev} | keadaan)",
        "s12_lik_y": "likelihood",
        "s12_tt_state": "Keadaan",
        "s12_tt_val": "Nilai",
        "s12_belief_caption": "Pembaruan prior → posterior serta peluang munculnya bukti di tiap keadaan.",

        "s12_formula_title": "Rumus Bayes dengan angka tersubstitusi",
        "s12_formula_num_high": "Pembilang (ramai)",
        "s12_formula_num_low": "Bagian sepi",
        "s12_formula_pe": "Peluang bukti P(E)",
        "s12_lik_tbl_state": "Keadaan",
        "s12_lik_caption": "Tabel likelihood P(E | keadaan) adalah asumsi tim (kolom aktif disorot hijau).",

        # Step 3-4: Inventory view (M3)
        "m3_heading": "Langkah 3 & 4 · Skenario permintaan dan pilihan beli",
        "m3_low_name": "Sepi (D_L)",
        "m3_low_sub": "rata-rata minggu ≤ median",
        "m3_high_name": "Ramai (D_H)",
        "m3_high_sub": "rata-rata minggu &gt; median",
        "m3_feas_name": "Pilihan layak",
        "m3_feas_val": "{n} dari {total}",
        "m3_feas_sub": "biaya ≤ budget",
        "m3_max_name": "Batas beli",
        "m3_max_val": "q maks = {q_max}",
        "m3_max_sub": "lebih dari ini hanya menambah biaya",
        "m3_hero_title": "Peluang minggu depan ramai",
        "m3_hero_sub": "Peluang sepi {p_low:.0%}",
        "m3_cost_title": "Biaya tiap pilihan beli",
        "m3_cost_x": "jumlah beli q (unit)",
        "m3_cost_y": "biaya (Rp)",
        "m3_status_feas": "layak",
        "m3_status_over": "melebihi budget",
        "m3_stat_feas": "Pilihan layak",
        "m3_stat_over": "Melebihi budget",
        "m3_stat_max_cost": "Biaya layak tertinggi",
        "m3_tbl_title": "Tabel pilihan beli",
        "m3_tbl_q": "q (beli)",
        "m3_tbl_pos": "posisi stok",
        "m3_tbl_cost": "biaya",
        "m3_tbl_short": "kekurangan (unit)",
        "m3_tbl_excess": "kelebihan (unit)",
        "m3_short_title": "Kekurangan stok per pilihan beli",
        "m3_short_y": "kekurangan (unit)",
        "m3_short_caption": "Rata-rata unit yang tidak terlayani di dua skenario permintaan.",
        "m3_excess_title": "Kelebihan stok per pilihan beli",
        "m3_excess_y": "kelebihan (unit)",
        "m3_excess_caption": "Rata-rata unit yang tersisa di dua skenario permintaan.",

        # Step 5: SAW & Export
        "s5_heading": "Langkah 5 · Pemeringkatan SAW dan ekspor hasil",
        "s5_weights_label": "Bobot SAW (asumsi):",
        "s5_crit_short": "Kekurangan",
        "s5_crit_excess": "Kelebihan",
        "s5_crit_cost": "Biaya",
        "s5_refs_label": "Skala referensi tetap:",
        "s5_chart_title": "Grafik skor SAW per pilihan beli",
        "s5_chart_x": "jumlah beli q (unit)",
        "s5_chart_y": "skor SAW",
        "s5_status_rec": "rekomendasi",
        "s5_status_feas": "layak",
        "s5_tt_q": "q (unit)",
        "s5_tt_score": "Skor SAW",
        "s5_tt_status": "Status",
        "s5_chart_caption": (
            "Skor tertinggi menang (seri → pilih q lebih kecil). "
            "Pilihan di atas budget tidak diberi peringkat."
        ),
        "s5_chart_missing": "Visualisasi SAW tidak tersedia karena kolom yang dibutuhkan tidak lengkap.",
        "s5_tbl_title": "Tabel peringkat SAW lengkap",
        "s5_tbl_rank": "Rank",
        "s5_tbl_q": "q (beli)",
        "s5_tbl_cost": "Biaya",
        "s5_tbl_rs": "r_kurang",
        "s5_tbl_re": "r_lebih",
        "s5_tbl_rc": "r_biaya",
        "s5_tbl_score": "Skor SAW",
        "s5_tbl_caption": "Semua kriteria bertipe biaya (makin kecil makin baik → rating makin dekat 1).",
        "s5_export_title": "Ekspor & data tabel lengkap",
        "s5_download_btn": "Unduh Hasil SAW (CSV)",
        "s5_export_caption": (
            "Ekspor seluruh {n} baris kandidat (termasuk rating r_shortage, "
            "r_excess, r_cost, skor SAW, dan peringkat) ke file ranking.csv."
        ),
        "s5_raw_expander": "Lihat tabel data mentah (DataFrame)",

        # Footer: History & Assumptions
        "hist_expander": "Riwayat rekomendasi sesi ini",
        "hist_col_product": "Produk",
        "hist_col_latest": "Minggu terakhir",
        "hist_col_stock": "Stok",
        "hist_col_budget": "Budget",
        "hist_col_ev": "Bukti",
        "hist_col_phigh": "P(ramai)",
        "hist_col_q": "Rekomendasi q",
        "hist_col_score": "Skor SAW",
        "assump_expander": "Asumsi dan keterbatasan",
    },
    LANG_EN: {
        # Sidebar
        "lang_label": "🌐 Language",
        "sidebar_title": "### 📦 Product Inputs",
        "sidebar_caption": "Choose a sample product, activate Demo mode, or enter custom values below.",
        "demo_btn": "Demo mode (P1 Mi instan)",
        "demo_help": "Reset to the P1 worked example (order 35 units) with default parameters.",
        "sample_select_label": "Sample product",
        "sample_load_btn": "Load sample product",
        "sample_missing": "Sample CSV unavailable ({err}); use Demo mode or manual inputs.",
        "field_product": "Product",
        "field_sales": "Weekly sales, oldest → newest (comma separated)",
        "field_stock": "Current stock (units)",
        "field_pack": "Pack size",
        "field_price": "Purchase price / unit (Rp)",
        "field_budget": "Budget (Rp)",
        "adv_expander": "Advanced: prior & SAW weights (assumptions)",
        "adv_prior": "Prior P(high demand)",
        "adv_ws": "Weight: shortage",
        "adv_we": "Weight: excess",
        "adv_wc": "Weight: cost",
        "submit_btn": "Recommend",

        # Header
        "header_sub": (
            "Restock advice for small shops — Bayesian reasoning + "
            "Simple Additive Weighting (SAW). Sample data is synthetic."
        ),
        "header_tag": "Bayes + SAW · Explainable AI",

        # Errors
        "err_zero_weights": "At least one weight must be greater than 0.",
        "err_not_impl": "Not implemented yet: {err}",

        # Units & formatting
        "unit_suffix": "{n} units",
        "unit_decimal": "{n:.2f} units",
        "over_budget_tag": "(over budget)",

        # Summary section
        "summary_heading": "Recommendation Summary · {product}",
        "sum_pos_name": "Stock position",
        "sum_pos_sub": "stock {stock} + order {q}",
        "sum_cost_name": "Purchase cost",
        "sum_cost_sub": "of {budget} budget",
        "sum_short_name": "Expected shortage",
        "sum_short_sub": "avg. unmet demand",
        "sum_excess_name": "Expected excess",
        "sum_excess_sub": "avg. leftover stock",
        "sum_hero_title": "Recommended order · {product}",
        "sum_hero_sub": "SAW score {score:.4f} · Rank #{rank}",
        "explain_title": "Why this recommendation?",

        # Step 1-2: Evidence & Bayes
        "s12_heading": "Steps 1 & 2 · Sales evidence and Bayesian update",
        "s12_usual_name": "Usual sales",
        "s12_usual_sub": "median of baseline weeks",
        "s12_latest_name": "Latest week",
        "s12_latest_sub": "latest evidence (w_n)",
        "s12_ev_name": "Evidence class (E)",
        "s12_ratio_text": "ratio {ratio:.3f}×",
        "s12_ratio_zero": "median = 0",
        "s12_ev_sub": "{ratio_text} (cutoffs {low}/{high})",
        "s12_prior_name": "Prior P(H)",
        "s12_prior_sub": "initial belief (assumption)",
        "s12_hero_title": "Posterior P(H | E)",
        "s12_hero_sub": "Prior {prior:.0%} → Posterior {post:.1%}",

        "s12_sales_title": "Weekly sales vs. median (dashed line)",
        "s12_week_prefix": "W",
        "s12_sales_x": "week (oldest → newest)",
        "s12_sales_y": "sales (units)",
        "s12_role_baseline": "baseline",
        "s12_role_latest": "latest week",
        "s12_tt_week": "Week",
        "s12_tt_sales": "Sales (units)",
        "s12_tt_role": "Role",
        "s12_sales_caption": (
            "Median is computed from the {n} baseline weeks only "
            "(the latest week is used as evidence)."
        ),

        "s12_belief_title": "Belief update & evidence likelihood",
        "s12_belief_prior": "Prior",
        "s12_belief_post": "Posterior",
        "s12_belief_x": "belief P(high)",
        "s12_belief_y": "P(high demand)",
        "s12_tt_stage": "Stage",
        "s12_tt_prob": "Probability",
        "s12_state_high": "High (H)",
        "s12_state_low": "Low (L)",
        "s12_lik_x": "P(E={ev} | state)",
        "s12_lik_y": "likelihood",
        "s12_tt_state": "State",
        "s12_tt_val": "Value",
        "s12_belief_caption": "Prior → posterior belief update and how likely the observed evidence is under each state.",

        "s12_formula_title": "Bayes' formula with substituted numbers",
        "s12_formula_num_high": "Numerator (high)",
        "s12_formula_num_low": "Low-demand term",
        "s12_formula_pe": "Evidence probability P(E)",
        "s12_lik_tbl_state": "State",
        "s12_lik_caption": "The likelihood table P(E | state) is a team assumption (active column highlighted in green).",

        # Step 3-4: Inventory view (M3)
        "m3_heading": "Steps 3 & 4 · Demand scenario and order candidates",
        "m3_low_name": "Low (D_L)",
        "m3_low_sub": "mean of weeks ≤ median",
        "m3_high_name": "High (D_H)",
        "m3_high_sub": "mean of weeks &gt; median",
        "m3_feas_name": "Feasible options",
        "m3_feas_val": "{n} of {total}",
        "m3_feas_sub": "cost ≤ budget",
        "m3_max_name": "Max order",
        "m3_max_val": "q max = {q_max}",
        "m3_max_sub": "ordering more only adds cost",
        "m3_hero_title": "Chance next week is busy",
        "m3_hero_sub": "Quiet week chance {p_low:.0%}",
        "m3_cost_title": "Cost per order candidate",
        "m3_cost_x": "order quantity q (units)",
        "m3_cost_y": "cost (Rp)",
        "m3_status_feas": "feasible",
        "m3_status_over": "over budget",
        "m3_stat_feas": "Feasible options",
        "m3_stat_over": "Over budget",
        "m3_stat_max_cost": "Highest feasible cost",
        "m3_tbl_title": "Order candidates table",
        "m3_tbl_q": "q (order)",
        "m3_tbl_pos": "stock position",
        "m3_tbl_cost": "cost",
        "m3_tbl_short": "shortage (units)",
        "m3_tbl_excess": "excess (units)",
        "m3_short_title": "Expected shortage per candidate",
        "m3_short_y": "shortage (units)",
        "m3_short_caption": "Average unmet demand across the two demand scenarios.",
        "m3_excess_title": "Expected excess per candidate",
        "m3_excess_y": "excess (units)",
        "m3_excess_caption": "Average leftover stock across the two demand scenarios.",

        # Step 5: SAW & Export
        "s5_heading": "Step 5 · SAW ranking and CSV export",
        "s5_weights_label": "SAW weights (assumptions):",
        "s5_crit_short": "Shortage",
        "s5_crit_excess": "Excess",
        "s5_crit_cost": "Cost",
        "s5_refs_label": "Fixed reference scales:",
        "s5_chart_title": "SAW score by order quantity",
        "s5_chart_x": "order quantity q (units)",
        "s5_chart_y": "SAW score",
        "s5_status_rec": "recommended",
        "s5_status_feas": "feasible",
        "s5_tt_q": "q (units)",
        "s5_tt_score": "SAW score",
        "s5_tt_status": "Status",
        "s5_chart_caption": (
            "Highest score wins (ties go to the smaller q). "
            "Over-budget candidates are not ranked."
        ),
        "s5_chart_missing": "SAW visualization is unavailable because required columns are missing.",
        "s5_tbl_title": "Full SAW ranking table",
        "s5_tbl_rank": "Rank",
        "s5_tbl_q": "q (order)",
        "s5_tbl_cost": "Cost",
        "s5_tbl_rs": "r_shortage",
        "s5_tbl_re": "r_excess",
        "s5_tbl_rc": "r_cost",
        "s5_tbl_score": "SAW score",
        "s5_tbl_caption": "All criteria are cost criteria (lower is better → rating closer to 1).",
        "s5_export_title": "Export & raw ranking table",
        "s5_download_btn": "Download SAW Results (CSV)",
        "s5_export_caption": (
            "Export all {n} candidate rows (including r_shortage, "
            "r_excess, r_cost ratings, SAW score, and rank) to ranking.csv."
        ),
        "s5_raw_expander": "View raw data table (DataFrame)",

        # Footer: History & Assumptions
        "hist_expander": "Session recommendation history",
        "hist_col_product": "Product",
        "hist_col_latest": "Latest week",
        "hist_col_stock": "Stock",
        "hist_col_budget": "Budget",
        "hist_col_ev": "Evidence",
        "hist_col_phigh": "P(high)",
        "hist_col_q": "Recommended q",
        "hist_col_score": "SAW score",
        "assump_expander": "Assumptions and limitations",
    },
}


def normalize_lang(lang):
    """Return a valid language code ('id' or 'en'), defaulting to Bahasa Indonesia."""
    return lang if lang in TRANSLATIONS else DEFAULT_LANG


def t(key, lang=DEFAULT_LANG, **kwargs):
    """Look up a translated UI string and interpolate format placeholders."""
    code = normalize_lang(lang)
    text = TRANSLATIONS[code].get(key, TRANSLATIONS[DEFAULT_LANG].get(key, key))
    return text.format(**kwargs) if kwargs else text


def evidence_label(ev_class, lang=DEFAULT_LANG, upper=False):
    """Translate evidence class ('low', 'normal', 'high') for display."""
    code = normalize_lang(lang)
    label = EVIDENCE_LABELS[code].get(str(ev_class).lower(), str(ev_class))
    return label.upper() if upper else label


def format_rp(amount, lang=DEFAULT_LANG):
    """Format Rupiah amounts with locale-appropriate thousands separator."""
    code = normalize_lang(lang)
    formatted = f"{amount:,.0f}"
    if code == LANG_ID:
        formatted = formatted.replace(",", ".")
    return "Rp" + formatted


def translate_validation_error(msg, lang=DEFAULT_LANG):
    """Translate data_io.validate_inputs() error messages into the selected language."""
    code = normalize_lang(lang)
    text = str(msg)
    if code == LANG_EN:
        return text

    exact = {
        "Input must be a dictionary": "Input harus berupa kamus (dictionary).",
        "Product name required": "Nama produk wajib diisi.",
        "Sales must be whole numbers >= 0": "Penjualan harus berupa bilangan bulat ≥ 0.",
        "Stock cannot be negative": "Stok tidak boleh negatif.",
        "Unit price must be greater than 0": "Harga beli per unit harus lebih dari 0.",
        "Budget cannot be negative": "Budget tidak boleh negatif.",
        "Pack size must be at least 1": "Ukuran pak minimal 1.",
    }
    if text in exact:
        return exact[text]

    m_weeks = re.match(r"^Enter at least (\d+) weeks of sales$", text)
    if m_weeks:
        return f"Masukkan minimal {m_weeks.group(1)} minggu data penjualan."

    m_req = re.match(r"^([a-z_]+) is required$", text)
    if m_req:
        field = FIELD_LABELS_ID.get(m_req.group(1), m_req.group(1))
        return f"{field} wajib diisi."

    return text


def translate_warning(msg, lang=DEFAULT_LANG):
    """Translate pipeline & Bayesian model warnings into the selected language."""
    code = normalize_lang(lang)
    text = str(msg)
    if code == LANG_EN:
        return text

    exact = {
        "no sales history; recommendation uses prior only":
            "Belum ada riwayat penjualan; rekomendasi hanya menggunakan prior.",
        "Demand history is zero; the recommendation is 0.":
            "Riwayat permintaan bernilai nol; rekomendasi beli adalah 0 unit.",
        "Budget is Rp0, so no units can be ordered.":
            "Budget sebesar Rp0 sehingga tidak ada unit yang dapat dibeli.",
    }
    if text in exact:
        return exact[text]

    m_zero = re.match(
        r"^Budget is Rp0, so no units can be ordered \(without the budget limit we would suggest (\d+) units\)\.$",
        text,
    )
    if m_zero:
        return (
            f"Budget sebesar Rp0 sehingga tidak ada unit yang dapat dibeli "
            f"(tanpa batas budget, sistem menyarankan {m_zero.group(1)} unit)."
        )

    m_lim = re.match(
        r"^Your budget limits the order: without it we would suggest (\d+) units\.$",
        text,
    )
    if m_lim:
        return (
            f"Budget membatasi jumlah beli: tanpa batas budget, "
            f"sistem menyarankan {m_lim.group(1)} unit."
        )

    return text


def _translate_explanation_sentence_id(sentence):
    """Translate one sentence from explanations.explain() to Bahasa Indonesia."""
    text = str(sentence)

    m_no_hist = re.match(
        r"^Last week's sales \(([^)]+)\) are being compared with a baseline that has no recorded sales\.$",
        text,
    )
    if m_no_hist:
        return (
            f"Penjualan minggu lalu ({m_no_hist.group(1)} unit) dibandingkan dengan "
            "data baseline yang belum memiliki catatan penjualan."
        )

    m_cmp = re.match(
        r"^Last week, ([^ ]+) units were sold, (\d+)% (above|below) the usual sales level \(([^)]+)\); the evidence is ([a-z]+)\.$",
        text,
    )
    if m_cmp:
        latest, pct, direction, med, cls = m_cmp.groups()
        dir_id = "di atas" if direction == "above" else "di bawah"
        cls_id = evidence_label(cls, LANG_ID)
        return (
            f"Minggu lalu terjual {latest} unit, {pct}% {dir_id} penjualan biasa "
            f"({med} unit); kelas buktinya {cls_id}."
        )

    m_prob = re.match(
        r"^The probability of high demand next week is (\d+)%\.$",
        text,
    )
    if m_prob:
        return f"Peluang permintaan ramai minggu depan adalah {m_prob.group(1)}%."

    m_rec = re.match(
        r"^Recommendation: buy (\d+) units, bringing stock to ([^;]+); expected shortage is ([^ ]+) units and expected excess is ([^ ]+) units\.$",
        text,
    )
    if m_rec:
        qty, pos, es, ex = m_rec.groups()
        return (
            f"Rekomendasi: beli {qty} unit sehingga posisi stok menjadi {pos} unit; "
            f"perkiraan kekurangan {es} unit dan perkiraan sisa {ex} unit."
        )

    m_cost = re.match(
        r"^The purchase costs Rp([0-9,]+) from a budget of Rp([0-9,]+)\.$",
        text,
    )
    if m_cost:
        cost_id = m_cost.group(1).replace(",", ".")
        budget_id = m_cost.group(2).replace(",", ".")
        return f"Biaya pembelian sebesar Rp{cost_id} dari budget Rp{budget_id}."

    exact = {
        "The budget limits the order quantity available.":
            "Budget membatasi jumlah pembelian yang tersedia.",
        "An explanation is not available for this result.":
            "Penjelasan belum tersedia untuk hasil ini.",
        "Plain-language explanation is pending Member 6's implementation in explanations.py.":
            "Penjelasan bahasa sehari-hari menunggu implementasi Member 6 di explanations.py.",
    }
    return exact.get(text, text)


def translate_explanation(sentences, lang=DEFAULT_LANG):
    """Translate list of explanation sentences from explanations.explain()."""
    code = normalize_lang(lang)
    if code == LANG_EN:
        return [str(s) for s in sentences]
    return [_translate_explanation_sentence_id(s) for s in sentences]


def translate_assumptions(assumptions, lang=DEFAULT_LANG):
    """Translate config.ASSUMPTIONS into the active language."""
    code = normalize_lang(lang)
    if code == LANG_EN:
        return [str(a) for a in assumptions]
    return [ASSUMPTIONS_ID.get(str(a), str(a)) for a in assumptions]
