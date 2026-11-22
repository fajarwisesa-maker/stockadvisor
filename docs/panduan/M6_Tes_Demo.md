# M6 · Tes, Penjelasan & Demo

**Tugasmu dalam 1 kalimat:** pastikan semua bagian benar, buat penjelasan hasil yang mudah dipahami, dan siapkan demo.

📁 File: `stockadvisor/explanations.py`, folder `stockadvisor/tests/`
🧪 Tes: `python -m pytest` (semua tes) dan `python -m pytest tests/test_explanations.py`
🔗 Kamu bekerja dengan semua anggota, terutama M5 saat penyambungan.

---

## Bagian A · `explain(result)`: kalimat penjelasan

Input-nya dict hasil `recommend()`. Output-nya list berisi 3–5 kalimat. Tes mengecek bahwa kalimatnya **memuat angka**: 55, 41.5, 80%, 35.

Contoh hasil:
```
"Last week (55) was 33% above your usual 41.5, so high demand is likely (80%)."
"Ordering 35 brings stock to 45: expected shortage 3.2, expected leftover 2.2, cost Rp105,000 of Rp150,000."
```
Petunjuk:
```python
def explain(result):
    try:
        ev = result["evidence"]
        b = result["bayes"]
        row = result["recommended_row"]
        kalimat = [
            f"Last week ({ev['latest']}) ... usual {ev['baseline_median']:g} ...",
            f"... likely ({b['posterior'] * 100:.0f}%).",
            f"Ordering {result['recommended_q']} ...",
        ]
        kalimat += [w for w in result["warnings"] if "budget" in w.lower()]
        return kalimat
    except Exception:
        return ["No explanation available for this result."]   # tidak boleh crash
```
`{x:g}` menghasilkan `41.5` (bukan `41.500000`), sedangkan `{x*100:.0f}` menghasilkan `80`.
Boleh ditulis dalam Bahasa Indonesia, asal angkanya tetap muncul.

📓 Pelajaran dari **Iris cell 37**: notebook itu ditutup dengan "explanation????" karena penjelasannya tidak pernah ditulis. Jangan sampai project kita begitu.

---

## Bagian B · Penjaga tes
Tes sudah ditulis (84 tes, sesuai matriks T1–T14 di blueprint §9). Tugasmu:
1. Tiap hari jalankan `python -m pytest`, lalu laporkan jumlah yang lulus di grup.
2. Kalau tes milik teman gagal, beri tahu orangnya dan kirim pesan errornya.
3. Kalau ada yang ingin **mengubah tes**, minta alasannya dan cek hitungannya dulu. Tesnya sudah dicek dan benar.
4. Ambil screenshot hasil akhir `84 passed` untuk laporan.

Cara membaca hasil tes:
```
tests/test_saw.py::test_tie_goes_to_smaller_q FAILED
E   assert 10 == 5
```
Artinya fungsi mengembalikan 10, padahal seharusnya 5 (aturan skor seri: pilih q kecil).

📓 Pola **DL_RNN cell 5**: `print(len(texts) == ...)` adalah sanity check. Tes kita memakai cara yang sama, tapi otomatis dengan `assert`.

---

## Bagian C · Demo 2 menit
| Waktu | Yang ditunjukkan |
|---|---|
| 0:00 | Masalah Bu Sari: mi instan habis minggu lalu |
| 0:20 | Isi data P1 |
| 0:40 | Langkah 1–2: bukti tinggi → peluang ramai 80% |
| 1:00 | Tabel + SAW → beli 35 |
| 1:25 | Ubah minggu lalu jadi 28 → beli 25 (**Bayes berpengaruh**) |
| 1:45 | Budget 60.000 → beli 20 + warning |
| 2:00 | Penutup + keterbatasan |

Cadangan: rekam video demo, plus tombol Demo mode di app.

## Bagian D · Keterbatasan (wajib ada di laporan)
- Peluang dan bobot adalah asumsi, bukan hasil pengukuran.
- Hanya ada 2 tingkat permintaan, dan musim/hari raya hanya lewat prior manual.
- Rumusnya benar ≠ prediksinya pasti akurat untuk warung sungguhan.
