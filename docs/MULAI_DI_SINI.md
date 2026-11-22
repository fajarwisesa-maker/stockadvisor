# 👋 Mulai di Sini

Baca file ini **pertama kali**. Butuh waktu sekitar 15 menit. Setelah itu, buka panduan tugasmu sendiri di folder `docs/panduan/`.

Kalau bingung, urutan mencari jawaban:
1. Panduan tugasmu → `docs/panduan/M?_....md`
2. Bagian FAQ di bawah
3. Tanya AI pakai `docs/AI_CONTEXT.md` (caranya ada di file itu)
4. Tanya di grup (bukan japri ke lead), supaya jawabannya berguna untuk semua

---

## 1. Kita bikin apa?

Aplikasi web sederhana untuk pemilik warung. Pemilik warung mengisi:
- penjualan per minggu (misalnya 9 minggu terakhir)
- stok sekarang
- harga beli per barang
- budget belanja

Aplikasi menjawab: **"Beli 35 bungkus"**, lengkap dengan alasannya.

## 2. Alurnya (ini yang paling penting)

```
 Data warung (M1)
      │
      ▼
 ① Minggu lalu rendah / normal / tinggi?        ← M2
 ② Bayes: peluang minggu depan ramai = 80%      ← M2
      │
      ▼
 ③ Kalau ramai butuh 49, kalau sepi butuh 34    ← M3
 ④ Coba beli 0, 5, 10 … 40 → hitung biaya,      ← M3
    kurangnya, sisanya
      │
      ▼
 ⑤ SAW: kasih nilai tiap pilihan, ambil terbaik ← M4
      │
      ▼
 ⑥ "Beli 35" + penjelasan                       ← M6
      │
      ▼
 ⑦ Ditampilkan di web Streamlit                 ← M5
```

Semua bagian disambung oleh satu fungsi: `recommend()` di `pipeline.py` (tugas M5).

## 3. Contoh lengkap yang harus semua orang pahami

Produk: mi instan. Stok 10, harga Rp3.000, budget Rp150.000.
Penjualan 8 minggu sebelumnya: 30, 48, 35, 52, 33, 50, 36, 47. **Minggu lalu: 55.**

| Langkah | Hasil |
|---|---|
| Penjualan "biasanya" (median) | 41,5 |
| 55 ÷ 41,5 = 1,33 → lebih dari 1,2 | minggu lalu **tinggi** |
| Bayes | peluang minggu depan ramai **80%** |
| Minggu sepi butuh / minggu ramai butuh | **34 / 49** bungkus |
| Coba semua pilihan beli, beri nilai SAW | skor tertinggi di **35** |
| **Rekomendasi** | **beli 35 bungkus** |

Kalau minggu lalu cuma laku **28** → peluang ramai turun ke 17% → rekomendasi **beli 25**.
👉 Ini bukti AI-nya benar-benar berpikir: datanya berubah, jawabannya ikut berubah.

## 4. Isi folder

```
AI Agent Project/
├── docs/
│   ├── MULAI_DI_SINI.md          ← kamu di sini
│   ├── StockAdvisor_Blueprint.md ← rencana lengkap (detail, untuk referensi)
│   ├── panduan/                  ← panduan per tugas (M1–M6)
│   ├── PANDUAN_GITHUB.md         ← cara kerja bareng di GitHub
│   └── AI_CONTEXT.md             ← tempel ke ChatGPT/Claude untuk bertanya
├── stockadvisor/                 ← KODE KITA
│   ├── config.py                 ← semua angka asumsi (jangan asal ubah)
│   ├── data_io.py                ← M1
│   ├── bayesian_model.py         ← M2
│   ├── demand_model.py           ← M3
│   ├── inventory.py              ← M3
│   ├── saw_engine.py             ← M4
│   ├── explanations.py           ← M6
│   ├── pipeline.py               ← M5
│   ├── app.py                    ← M5
│   ├── data/                     ← data contoh (M1)
│   └── tests/                    ← tes otomatis
└── Practice/                     ← notebook latihan (hanya untuk belajar)
```

## 5. Konsep "kerangka" dan "tes" (wajib paham)

**Kerangka:** setiap file sudah berisi nama fungsi dan penjelasannya, tapi isinya masih:
```python
raise NotImplementedError("Member 2: implement posterior_high")
```
Tugasmu adalah **mengganti baris itu dengan kode yang benar.** Nama fungsi dan inputnya jangan diubah, karena file teman bergantung pada nama itu.

**Tes:** file di `tests/` adalah "kunci jawaban otomatis". Contohnya:
```python
def test_posterior_values():
    assert posterior_high(0.5, "high")["posterior"] == 0.8
```
Artinya: kalau fungsimu dipanggil dengan 0,5 dan "high", hasilnya harus 0,8.
- ✅ Tes lulus = kodemu benar
- ❌ Tes gagal = ada yang salah di **kodemu** (jangan ubah tesnya)

Cara menjalankan (dari dalam folder `stockadvisor`):
```
python -m pytest tests/test_bayes.py
```
Hasilnya misalnya `12 passed` (semua aman) atau `3 failed` (baca pesan errornya, di situ tertulis bedanya).

## 6. Hubungan dengan notebook latihan

Kita **tidak** memakai model di notebook (CNN, LSTM, chatbot). Yang kita ambil hanya **cara menulis kodenya**:

| Kebiasaan | Dari notebook | Dipakai di |
|---|---|---|
| Satu fungsi kecil per langkah | Spam_detection_RFT (cell 7–15) | semua file |
| Angka → kategori pakai batas | DL_RNN (cell 11: `pred > 0.5`) | M2 |
| Hitung dulu, baru tampilkan | CIFAR (cell 25 → 26) | M5 |
| Tampilan cukup memanggil 1 fungsi | Brain_Tumor (cell 23, Gradio) | M5 |
| Fungsi yang mengembalikan dict | Chatbot (cell 5) | semua |

Kamu **tidak perlu paham** isi CNN/LSTM untuk mengerjakan project ini.

## 7. Python dasar yang dipakai (cuma ini)

```python
angka = [30, 48, 35]              # list
angka[-1]                         # elemen terakhir → 35
angka[:-1]                        # semua kecuali terakhir → [30, 48]
from statistics import median
median([30, 48, 35])              # nilai tengah → 35
hasil = {"kelas": "high", "p": 0.8}   # dict
hasil["p"]                        # → 0.8
max(0, 5 - 10)                    # → 0 (tidak boleh minus)
[x for x in angka if x > 32]      # filter → [48, 35]
raise ValueError("pesan")         # hentikan & beri pesan error
```
Untuk M3, M4, dan M5 ditambah sedikit **pandas** (tabel). Contohnya ada di panduan masing-masing.

## 8. Setup sekali saja

1. Install Python 3.10+ (atau pakai Google Colab).
2. Ambil kode dari GitHub (lihat `PANDUAN_GITHUB.md`).
3. Buka terminal di folder `stockadvisor`, lalu jalankan:
   ```
   pip install -r requirements.txt
   python -m pytest
   ```
   Di awal, hampir semua tes akan **gagal**. Itu normal, karena kodenya memang belum ditulis.

## 9. FAQ

**Q: Apa itu Bayes, singkatnya?**
A: Mulai dari tebakan (50% ramai), lihat bukti (minggu lalu laku banyak), lalu perbarui tebakan (jadi 80%).

**Q: Apa itu SAW, singkatnya?**
A: Seperti nilai rapor berbobot. Tiap pilihan dapat nilai 0–1 untuk tiap kriteria, dikali bobot, lalu dijumlah. Skor tertinggi menang.

**Q: Angka 0,6 / 0,15 / bobot 50% itu dari mana?**
A: Asumsi tim, tertulis di `config.py`. Di laporan wajib ditulis sebagai *asumsi*, bukan fakta.

**Q: Datanya asli?**
A: Data contoh buatan sendiri (sintetis). Boleh diganti data publik atau data warung asli. Jangan klaim prediksinya akurat untuk dunia nyata.

**Q: Fileku butuh hasil dari file teman yang belum jadi. Gimana?**
A: Tes-mu sudah memakai angka contoh, jadi kamu bisa kerja duluan tanpa menunggu teman.

**Q: Tesku gagal dan aku tidak paham errornya.**
A: Salin pesan error + kodemu, lalu tanya AI pakai `AI_CONTEXT.md`. Kalau masih buntu lebih dari 1 hari, tulis di grup.

**Q: Boleh pakai ChatGPT/Claude?**
A: Boleh, untuk **belajar dan mencari error**. Tapi kamu harus bisa menjelaskan sendiri kodemu ke dosen. Kalau tidak bisa, berarti belum selesai.
