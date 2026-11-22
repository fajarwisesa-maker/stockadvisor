# M4 · SAW

**Tugasmu dalam 1 kalimat:** beri nilai tiap pilihan beli memakai bobot, lalu pilih yang skornya tertinggi.

📁 File: `stockadvisor/saw_engine.py`
🧪 Tes: `python -m pytest tests/test_saw.py`
🔗 Butuh: tabel dari M3 (di tes sudah disediakan) · Hasilmu dipakai oleh: M5 dan M6

---

## Ide SAW (seperti nilai rapor)
Tiga kriteria, semuanya **makin kecil makin bagus**:

| Kriteria | Bobot | Nilai 0–1 |
|---|---|---|
| Kekurangan (ES) | 0,5 | `1 − ES / U` |
| Sisa (EX) | 0,3 | `1 − EX / U` |
| Biaya (C) | 0,2 | `1 − C / C_ref` |

`skor = 0.5 × nilai_kurang + 0.3 × nilai_sisa + 0.2 × nilai_biaya`

`U` dan `C_ref` sudah diberikan lewat parameter `refs`:
- `refs["units"]` = U = 50 (stok + q_max)
- `refs["cost"]` = C_ref = 120.000 (harga × q_max)

## Contoh baris q = 35 (cek pakai kalkulator)
```
ES = 3.2   → 1 − 3.2/50     = 0.936
EX = 2.2   → 1 − 2.2/50     = 0.956
C  = 105000→ 1 − 105000/120000 = 0.125
skor = 0.5×0.936 + 0.3×0.956 + 0.2×0.125 = 0.7798   ✅ tertinggi
```

## Fungsi 1: `saw_rank(df, weights, refs)`
Langkah:
1. **Cek dulu** (kalau salah → `raise ValueError`):
   - `refs` tidak boleh `None`
   - tidak ada bobot yang negatif, dan jumlah bobot = 1 (`abs(sum(...) - 1) > 1e-9` berarti salah)
   - kolom yang dibutuhkan harus ada
   - minimal satu baris `feasible == True`
2. `out = df.copy()`. **Jangan ubah tabel aslinya.**
3. Tambahkan kolom `r_shortage`, `r_excess`, `r_cost`. Kalau `C_ref == 0`, isi `r_cost = 1`.
4. Hitung skor. Baris yang tidak feasible diberi skor kosong (NaN):
   ```python
   skor = w_s * out[config.COL_R_SHORTAGE] + ___ + ___
   out[config.COL_SCORE] = skor.where(out[config.COL_FEASIBLE])
   ```
5. Beri ranking: 1 = terbaik. Kalau skornya sama, q yang lebih kecil menang. Baris yang tidak feasible diberi rank NaN.
   ```python
   out[config.COL_RANK] = float("nan")
   layak = out[out[config.COL_FEASIBLE]].copy()
   layak["_s"] = layak[config.COL_SCORE].round(9)          # supaya 0.7798000001 dianggap sama
   urutan = layak.sort_values(["_s", config.COL_Q], ascending=[False, True]).index
   for i, idx in enumerate(urutan, 1):
       out.loc[idx, config.COL_RANK] = i
   ```

## Fungsi 2: `select_best(ranked_df)`
Ambil `q` dari baris yang `rank == 1`, lalu kembalikan sebagai `int`.

📓 Pola **CIFAR cell 25 → 26**: confusion matrix dihitung dulu, baru digambar. File-mu hanya menghitung; grafiknya urusan M5.

---

## Siap ditanya dosen (penting!)
- **Kenapa tidak pakai rumus SAW buku (min/x)?** Kalau nilai terbaiknya 0 (misalnya biaya beli 0), rumus itu membagi dengan nol.
- **Kenapa tidak pakai min-max?** Sudah kami coba: dengan min-max, hasilnya selalu "beli 25", baik peluang ramai 80% maupun 17%. Artinya Bayes jadi tidak berpengaruh. Skala tetap (U, C_ref) membuat Bayes tetap berpengaruh.
- **Kenapa budget tidak dijadikan kriteria?** Budget adalah batas keras. Kalau dijadikan kriteria juga, biaya akan terhitung dua kali.
- **Bobotnya dari mana?** Asumsi tim: kehabisan barang paling merugikan warung. Coba ubah bobot (misalnya biaya 50%) dan hasilnya berubah jadi "beli 0". Ini menunjukkan kenapa bobot harus dijelaskan alasannya.
