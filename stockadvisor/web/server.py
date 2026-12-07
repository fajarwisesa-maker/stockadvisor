"""Server web cadangan StockAdvisor (FastAPI).

Jalankan dari folder stockadvisor:
    py -3.11 -m uvicorn web.server:app --port 8000
lalu buka http://127.0.0.1:8000

Aturan: server ini TIDAK menghitung keputusan. Semua hitungan Bayes + SAW
tetap di pipeline.recommend(). Server hanya:
  1. menerima input dari halaman web,
  2. memanggil recommend(),
  3. mengubah hasilnya (DataFrame, NaN) menjadi JSON,
  4. menerjemahkan pesan validasi ke bahasa Indonesia + nama field-nya.
"""

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # folder stockadvisor
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from fastapi import Body, FastAPI  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

import config  # noqa: E402
import data_io  # noqa: E402
import pipeline  # noqa: E402

STATIC = os.path.join(HERE, "static")

app = FastAPI(title="StockAdvisor web", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.middleware("http")
async def tanpa_cache(request, call_next):
    """Supaya browser selalu memuat CSS/JS terbaru (penting saat file diubah sebelum demo)."""
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        if not request.url.path.startswith("/static/fonts/"):
            response.headers["Cache-Control"] = "no-cache"
    return response

# Pesan validasi dari data_io.validate_inputs() -> (field di halaman, pesan Indonesia)
PESAN = {
    "Product name required": ("product_name", "Nama produk belum diisi."),
    "Enter at least 5 weeks of sales": ("weekly_sales", f"Isi penjualan minimal {config.MIN_WEEKS} minggu."),
    "Sales must be whole numbers >= 0": ("weekly_sales", "Penjualan harus angka bulat, 0 atau lebih."),
    "Stock cannot be negative": ("current_stock", "Stok harus angka bulat, 0 atau lebih."),
    "Unit price must be greater than 0": ("unit_price", "Harga beli harus lebih dari Rp0."),
    "Budget cannot be negative": ("budget", "Budget tidak boleh minus."),
    "Pack size must be at least 1": ("pack_size", "Kelipatan beli minimal 1."),
}

# Peringatan dari pipeline -> teks Indonesia (dicocokkan dari awal kalimat)
PERINGATAN = [
    ("Your budget limits the order", "budget",
     "Budget membatasi belanja. Tanpa batas budget, saran kami {extra} unit."),
    ("Budget is Rp0", "budget_zero", "Budget Rp0, jadi belum bisa belanja minggu ini."),
    ("no sales history", "no_history",
     "Belum ada riwayat penjualan, jadi saran hanya memakai tebakan awal."),
]


def _bersih(v):
    """Ubah nilai numpy/NaN menjadi tipe JSON biasa."""
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        return None
    return v


def _rows(df):
    return [{k: _bersih(v) for k, v in rec.items()} for rec in df.to_dict("records")]


def _peringatan(warnings):
    hasil = []
    for w in warnings:
        kode, teks = "other", w
        for awal, k, t in PERINGATAN:
            if w.startswith(awal) or awal in w:
                extra = "".join(ch for ch in w.split("suggest")[-1] if ch.isdigit()) if k == "budget" else ""
                kode, teks = k, t.format(extra=extra)
                break
        teks_en = w[:1].upper() + w[1:]
        if not teks_en.endswith("."):
            teks_en += "."
        hasil.append({"code": kode, "text": teks, "text_en": teks_en})
    return hasil


def _params(raw):
    """Ambil prior dan bobot dari halaman. Bobot dinormalkan agar jumlahnya 1."""
    raw = raw or {}
    params = {}
    errors = []
    if "prior_high" in raw:
        try:
            prior = float(raw["prior_high"])
            if not 0 < prior < 1:
                raise ValueError
            params["prior_high"] = prior
        except (TypeError, ValueError):
            errors.append({"field": "prior_high", "text": "Tebakan awal harus di antara 0 dan 1.",
                           "text_en": "The starting guess must be between 0 and 1."})
    if "weights" in raw:
        try:
            w = {k: float(raw["weights"][k]) for k in config.DEFAULT_WEIGHTS}
            total = sum(w.values())
            if any(v < 0 for v in w.values()) or total <= 0:
                raise ValueError
            params["weights"] = {k: v / total for k, v in w.items()}
        except (TypeError, ValueError, KeyError):
            errors.append({"field": "weights", "text": "Bobot harus angka 0 atau lebih, minimal satu di atas 0.",
                           "text_en": "Weights must be 0 or more, with at least one above 0."})
    return params, errors


# Terjemahan config.ASSUMPTIONS untuk halaman web (urutan sama dengan config.py)
ASUMSI_ID = [
    "Belanja ulang sekali seminggu; barang datang sebelum minggu dimulai (tanpa waktu tunggu).",
    "Pembeli yang tidak terlayani karena stok habis dianggap hilang, tidak menunggu.",
    "Permintaan minggu depan dianggap salah satu dari dua tingkat (sepi atau ramai), diambil dari riwayat toko sendiri.",
    "Hanya minggu terakhir yang dipakai sebagai bukti Bayes.",
    "Ambang bukti (0,8 / 1,2), tabel peluang, tebakan awal, dan bobot SAW adalah asumsi ilustrasi tim.",
    "Setiap produk diputuskan terpisah dengan budget-nya sendiri.",
    "Hitungan yang benar secara matematis belum membuktikan peluangnya akurat di dunia nyata.",
]


@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC, "index.html"))


@app.get("/api/products")
def products():
    prod = data_io.load_products(os.path.join(ROOT, "data", "sample_products.csv"))
    sales = data_io.load_sales(os.path.join(ROOT, "data", "sample_sales.csv"))
    out = []
    for _, row in prod.iterrows():
        inp = data_io.build_product_input(prod, sales, row["product_id"])
        out.append({"id": row["product_id"], "unit": str(row["unit"]), "input": inp})
    return {
        "products": out,
        "defaults": {"prior_high": config.DEFAULT_PRIOR_HIGH, "weights": config.DEFAULT_WEIGHTS,
                     "pack_size": config.DEFAULT_PACK_SIZE, "min_weeks": config.MIN_WEEKS},
        "assumptions": ASUMSI_ID if len(ASUMSI_ID) == len(config.ASSUMPTIONS) else config.ASSUMPTIONS,
        "assumptions_en": config.ASSUMPTIONS,
    }


@app.post("/api/recommend")
def recommend(body: dict = Body(...)):
    product_input = body.get("product_input")
    params, param_errors = _params(body.get("params"))
    if param_errors:
        return JSONResponse(status_code=422, content={"errors": param_errors})

    try:
        res = pipeline.recommend(product_input, params)
    except ValueError as e:
        pesan = e.args[0] if e.args else str(e)
        daftar = pesan if isinstance(pesan, list) else [str(pesan)]
        errors = []
        for m in daftar:
            if m.endswith(" is required"):
                errors.append({"field": m.split(" ")[0], "text": "Data ini wajib diisi.", "text_en": "This field is required."})
            else:
                field, teks = PESAN.get(m, (None, m))
                errors.append({"field": field, "text": teks, "text_en": m if m.endswith(".") else m + "."})
        return JSONResponse(status_code=422, content={"errors": errors})

    return {
        "product_name": res["product_name"],
        "evidence": {k: _bersih(v) for k, v in res["evidence"].items()},
        "bayes": {k: _bersih(v) for k, v in res["bayes"].items()},
        "demand": {k: _bersih(v) for k, v in res["demand"].items()},
        "table": _rows(res["table"]),
        "recommended_q": int(res["recommended_q"]),
        "recommended_row": {k: _bersih(v) for k, v in res["recommended_row"].items()},
        "warnings": _peringatan(res["warnings"]),
        "explanation_en": res["explanation"],
        "params_used": {"prior_high": params.get("prior_high", config.DEFAULT_PRIOR_HIGH),
                        "weights": params.get("weights", config.DEFAULT_WEIGHTS)},
        "columns": {"q": config.COL_Q, "position": config.COL_POSITION, "cost": config.COL_COST,
                    "shortage": config.COL_SHORTAGE, "excess": config.COL_EXCESS,
                    "feasible": config.COL_FEASIBLE, "score": config.COL_SCORE, "rank": config.COL_RANK},
    }
