# M3 · Perhitungan Stok

**Tugasmu dalam 1 kalimat:** ubah peluang dari M2 jadi angka nyata, yaitu untuk tiap pilihan beli, berapa biaya, kurang, dan sisanya.

📁 File: `stockadvisor/demand_model.py` dan `stockadvisor/inventory.py`
🧪 Tes: `python -m pytest tests/test_demand.py tests/test_inventory.py`
🔗 Butuh: peluang dari M2 (di tes sudah disediakan angka contoh) · Hasilmu dipakai oleh: M4

---

## Bagian A · `demand_model.py`

### `demand_levels(baseline)`: berapa kebutuhan minggu sepi dan minggu ramai?
```
baseline = [30, 48, 35, 52, 33, 50, 36, 47]
median   = 41.5
≤ median : 30, 33, 35, 36 → rata-rata 33.5 → dibulatkan 34  (d_low)
> median : 47, 48, 50, 52 → rata-rata 49.25 → 49            (d_high)
→ {"median": 41.5, "d_low": 34, "d_high": 49}
```
Petunjuk:
```python
rendah = [x for x in baseline if x <= m]
tinggi = [x for x in baseline if x > m]
d_low  = round_half_up(sum(rendah) / len(rendah))
```
- Kalau `baseline` kosong → `raise ValueError`.
- Kalau semua angka sama (list `tinggi` kosong) → `d_low = d_high = round_half_up(median)`.
- Pakai `round_half_up` (sudah tersedia), **jangan** `round()` bawaan Python, karena `round(32.5)` hasilnya 32.

### `scenario_probs(p_high)`
Kembalikan `{"low": 1 - p_high, "high": p_high}`. Kalau `p_high` di luar 0–1 → `ValueError`.

---

## Bagian B · `inventory.py`

### `generate_candidates(stok, d_high, step)`: pilihan beli apa saja?
```
stok 10, d_high 49, step 5
q_max = max(5, ceil((49 − 10) / 5) × 5) = 40
→ [0, 5, 10, 15, 20, 25, 30, 35, 40]
```
Petunjuk: `math.ceil(...)` lalu `list(range(0, q_max + 1, step))`. Kalau stok < 0 atau step < 1 → `ValueError`.

### `expected_shortage` dan `expected_excess`: kira-kira kurang berapa dan sisa berapa?
Contoh beli 35, jadi stok total (position) = 45. Peluang sepi 0,2, ramai 0,8:
```
KURANG = 0.2 × max(0, 34 − 45) + 0.8 × max(0, 49 − 45) = 0 + 3.2 = 3.2
SISA   = 0.2 × max(0, 45 − 34) + 0.8 × max(0, 45 − 49) = 2.2 + 0 = 2.2
```
Satu baris `return` saja untuk masing-masing fungsi.

### `evaluate_candidates(...)`: gabungkan jadi satu tabel
Hasilnya tabel pandas dengan kolom **persis**: `q, position, cost, exp_shortage, exp_excess, feasible`.

| q | position | cost | exp_shortage | exp_excess | feasible |
|---|---|---|---|---|---|
| 0 | 10 | 0 | 36.0 | 0.0 | True |
| … | | | | | |
| 35 | 45 | 105000 | 3.2 | 2.2 | True |

Petunjuk (pola **Spam_detection_RFT cell 34**: satu kolom baru per hitungan):
```python
df = pd.DataFrame({config.COL_Q: candidates})
df[config.COL_POSITION] = current_stock + df[config.COL_Q]
df[config.COL_COST] = df[config.COL_Q] * unit_price
df[config.COL_SHORTAGE] = df[config.COL_POSITION].apply(
    lambda p: expected_shortage(p, levels["d_low"], levels["d_high"], probs["low"], probs["high"]))
# exp_excess: sama, tinggal ganti fungsinya
df[config.COL_FEASIBLE] = df[config.COL_COST] <= budget
```
- Baris yang melebihi budget **jangan dihapus**, cukup diberi `feasible = False`.
- Stok < 0, harga ≤ 0, atau budget < 0 → `ValueError` (cek di awal fungsi).

---

## Cek manual
Buat tabel di Excel untuk q = 0 sampai 40 dan cocokkan dengan §4.5 blueprint. Kalau Excel-mu cocok, kodenya pasti ikut cocok.

## Siap ditanya dosen
- **Kenapa permintaannya cuma 2 kemungkinan?** Supaya sederhana dan bisa dihitung manual. Peluang dari Bayes langsung menjadi bobot kedua kemungkinan itu.
- **Kenapa tidak membeli lebih dari 40?** Lebih dari itu tidak mengurangi kekurangan sama sekali, hanya menambah biaya dan sisa.
- **Asumsinya apa?** Barang datang sebelum minggu dimulai, dan pembeli yang tidak terlayani dianggap hilang.
