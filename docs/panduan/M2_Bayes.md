# M2 · Bayes

**Tugasmu dalam 1 kalimat:** tentukan apakah minggu lalu rendah, normal, atau tinggi, lalu hitung berapa persen peluang minggu depan ramai.

📁 File: `stockadvisor/bayesian_model.py`
🧪 Tes: `python -m pytest tests/test_bayes.py`
🔗 Hasilmu dipakai oleh: M3 (peluangnya) dan M6 (penjelasan)

---

## Fungsi 1: `classify_evidence(baseline, latest)`

**Input → Output**
```
baseline = [30, 48, 35, 52, 33, 50, 36, 47]   (minggu-minggu sebelumnya)
latest   = 55                                  (minggu lalu)
→ {"baseline_median": 41.5, "latest": 55, "ratio": 1.325,
   "class": "high", "warning": None}
```

**Logika (bahasa manusia)**
1. Cari nilai tengah (median) dari baseline → 41,5. Ini penjualan "biasanya".
2. Bagi minggu lalu dengan median: 55 ÷ 41,5 = 1,325.
3. Kalau di bawah 0,8 → `"low"`. Kalau di atas 1,2 → `"high"`. Selain itu → `"normal"`.
4. Kasus khusus: kalau median = 0 (belum pernah laku), pembagian tidak bisa dilakukan. Kembalikan `"normal"`, `ratio` = `None`, dan warning `"no sales history; recommendation uses prior only"`.

**Petunjuk kode (isi bagian `___`)**
```python
def classify_evidence(baseline, latest, low_ratio=config.LOW_RATIO, high_ratio=config.HIGH_RATIO):
    m = float(median(baseline))
    if m == 0:
        return {"baseline_median": m, "latest": latest, "ratio": None,
                "class": config.EVIDENCE_NORMAL,
                "warning": "no sales history; recommendation uses prior only"}
    ratio = ___ / ___
    if ratio < low_ratio:
        kelas = config.EVIDENCE_LOW
    elif ___:
        kelas = ___
    else:
        kelas = ___
    return {"baseline_median": m, "latest": latest, "ratio": ratio,
            "class": kelas, "warning": None}
```
📓 Mirip dengan **DL_RNN cell 11**: `np.where(pred > 0.5, 1, 0)` mengubah angka jadi kategori pakai batas. Bedanya, kita memakai 2 batas.

---

## Fungsi 2: `posterior_high(prior, evidence, likelihoods)`

**Rumus Bayes**
```
            P(E|H) × P(H)
P(H|E) = ─────────────────────────────────
          P(E|H) × P(H) + P(E|L) × (1 − P(H))
```
- H = minggu depan ramai, L = sepi, E = bukti (low/normal/high)
- P(H) = prior = 0,5
- P(E|H) dan P(E|L) diambil dari tabel di `config.DEFAULT_LIKELIHOODS`

**Contoh hitungan (cek pakai kalkulator)**
```
bukti "high":  P(E|H) = 0.60, P(E|L) = 0.15
atas  = 0.60 × 0.5 = 0.30
bawah = 0.30 + 0.15 × 0.5 = 0.375
hasil = 0.30 / 0.375 = 0.80   ✅
```
Untuk "normal" hasilnya 0,4615, untuk "low" hasilnya 0,1667.

**Logika**
1. Cek dulu: prior harus di antara 0 dan 1 (tidak boleh tepat 0 atau 1). Kalau tidak → `raise ValueError(...)`.
2. Cek: `evidence` harus salah satu dari `config.EVIDENCE_CLASSES`.
3. Cek: tiap baris tabel likelihood jumlahnya harus 1. Gunakan `abs(sum(row.values()) - 1) > 1e-9` untuk mendeteksi yang salah.
4. Ambil `lik_high = likelihoods["high"][evidence]` dan `lik_low = likelihoods["low"][evidence]`.
5. Hitung `p_evidence` (bagian bawah rumus) dan `posterior`.
6. Kembalikan dict berisi `prior`, `lik_high`, `lik_low`, `p_evidence`, `posterior`.

📓 Bandingkan dengan **Iris cell 27** (`GaussianNB`): di sana Bayes tersembunyi di dalam library. Kita menghitung manual supaya dosen bisa melihat setiap angkanya. **Jangan pakai GaussianNB.**

---

## Error yang sering muncul
| Error | Artinya |
|---|---|
| `NameError: median` | lupa `from statistics import median` (sebenarnya sudah ada di atas file) |
| `KeyError: 'high'` | salah ketik kunci dict; pakai `config.STATE_HIGH`, jangan ketik string sendiri |
| `assert 0.79999 == 0.8` gagal | tidak akan terjadi karena tes memakai `pytest.approx`; kalau gagal, berarti rumusnya yang salah |

## Siap ditanya dosen
- **Kenapa prior 0,5?** Karena "ramai" dan "sepi" kita definisikan dengan membagi data di median, jadi masing-masing separuh.
- **Kenapa hanya 1 minggu yang jadi bukti?** Supaya tidak perlu mengasumsikan penjualan harian saling bebas (independen).
- **Likelihood-nya dari mana?** Asumsi tim, tertulis di `config.py`. *Opsional:* bisa diestimasi dari data histori (fungsi `estimate_likelihoods`, tugas tambahan).
