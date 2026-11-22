# M5 · Tampilan & Penyambungan

**Tugasmu dalam 1 kalimat:** sambungkan semua bagian jadi satu fungsi `recommend()`, lalu tampilkan hasilnya di web Streamlit.

📁 File: `stockadvisor/pipeline.py` dan `stockadvisor/app.py`
🧪 Tes: `python -m pytest tests/test_end_to_end.py` (lulus kalau semua modul teman sudah jadi)
🔗 Kamu memakai hasil semua anggota. Kamu juga yang menyetujui perubahan nama di `config.py`.

---

## Bagian A · `pipeline.py` = jalur perakitan

`recommend()` memanggil fungsi teman **berurutan**. Urutannya sudah ditulis di docstring file:
```
cek input (M1) → kelas bukti (M2) → Bayes (M2) → level permintaan (M3)
→ pilihan beli (M3) → tabel (M3) → SAW (M4) → pilih terbaik (M4) → penjelasan (M6)
```
Kerangka:
```python
def recommend(product_input, params=None):
    p = dict(config.DEFAULT_PARAMS, **(params or {}))   # isi parameter default
    errors = data_io.validate_inputs(product_input)
    if errors:
        raise ValueError(errors)                       # list pesan → ditampilkan app

    sales = product_input["weekly_sales"]
    baseline, latest = sales[:-1], sales[-1]
    ev = bayesian_model.classify_evidence(baseline, latest, p["low_ratio"], p["high_ratio"])
    # ... lanjutkan sesuai pseudocode di docstring pipeline.py
```
**Warning yang wajib dibuat** (dicek tes):
- kalau `ev["warning"]` ada → masukkan ke daftar warnings
- kalau budget = 0 → pesan yang mengandung kata "budget"
- kalau budget membatasi pilihan → pesan yang mengandung kata "budget"
  Caranya: jalankan SAW sekali lagi dengan semua baris dianggap `feasible = True`. Kalau hasilnya lebih besar dari rekomendasi, berarti budget membatasi.

📓 Pola **Chatbot cell 5**: `ask_question()` membungkus model dan mengembalikan dict. `recommend()` juga begitu.
📓 Pola **NLP_Classification cell 12**: `Pipeline([...])` adalah rangkaian langkah yang punya nama. Rangkaian kita ditulis manual.

**Tidak perlu menunggu teman:** sementara bisa pakai hasil palsu supaya tampilan bisa dikerjakan duluan:
```python
def recommend(product_input, params=None):
    return {"recommended_q": 35, "warnings": [], "explanation": ["(contoh)"],
            "evidence": {}, "bayes": {}, "demand": {}, "table": pd.DataFrame(),
            "assumptions": config.ASSUMPTIONS}
```

---

## Bagian B · `app.py` = tampilan

Kerangkanya sudah jalan: `streamlit run app.py`. Yang perlu ditambah (blueprint §10):
1. Pilihan "Load sample product" (pakai `data_io.load_products` dan `build_product_input`)
2. Bagian **Langkah 1–5**: bukti → Bayes (tampilkan rumus beserta angkanya) → permintaan → tabel pilihan → skor SAW
3. Grafik skor: `st.bar_chart(result["table"].set_index("q")["score"])`
4. Tombol download CSV: `st.download_button("Download", result["table"].to_csv(index=False), "ranking.csv")`
5. Tombol **Demo mode** yang mengisi contoh P1 (cadangan kalau saat demo ada masalah)

**Aturan:** jangan ada rumus di `app.py`. Semua angka berasal dari `recommend()`.
📓 Pola **Brain_Tumor cell 23**: `gr.Interface(fn=predict_brain_tumor)`, artinya tampilan hanya memanggil satu fungsi.
📓 Pola **CIFAR cell 25 → 26**: hitung dulu, baru gambar.

---

## Checklist demo
- [ ] Isi contoh P1 → muncul "beli 35"
- [ ] Ubah minggu terakhir jadi 28 → "beli 25"
- [ ] Budget 60000 → "beli 20" dan muncul warning budget
- [ ] Stok diisi -3 → muncul pesan error, aplikasi tidak crash

## Siap ditanya dosen
- **Kenapa tampilan dipisah dari perhitungan?** Supaya semua hitungan bisa dites tanpa membuka web, dan tampilan bisa diganti tanpa merusak AI-nya.
