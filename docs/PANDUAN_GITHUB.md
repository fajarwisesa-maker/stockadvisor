# Panduan GitHub (untuk pemula)

Semua kode dan progres ada di **1 repo GitHub**. Lead membuat repo, anggota mengerjakan di "branch" masing-masing, lalu digabung lewat **Pull Request (PR)**.

Kalau command line terasa sulit, pakai **GitHub Desktop** (https://desktop.github.com). Langkahnya sama, hanya pakai tombol.

---

## 1. Sekali saja: lead menyiapkan repo
1. Buat repo baru di GitHub, misalnya `stockadvisor`, lalu undang 5 anggota (Settings → Collaborators).
2. Upload isi folder `AI Agent Project` (tanpa `Practice.zip`).
3. Buat **Issues**, satu per tugas, lalu assign ke orangnya (daftar di bagian 5).
4. Buat **Project board** (tab Projects → Board) dengan kolom: `To do` · `In progress` · `Review` · `Done`.

## 2. Sekali saja: tiap anggota
```
git clone https://github.com/<akun-lead>/stockadvisor.git
cd stockadvisor/stockadvisor
pip install -r requirements.txt
```

## 3. Alur kerja harian (5 langkah)
```
git checkout main
git pull                          # 1. ambil update terbaru
git checkout -b m2-bayes          # 2. buat branch sendiri (cukup sekali; besok pakai: git checkout m2-bayes)
# ... kerjakan kode ...
python -m pytest tests/test_bayes.py   # 3. cek tes
git add bayesian_model.py
git commit -m "M2: classify_evidence selesai, 6 tes lulus"   # 4. simpan
git push -u origin m2-bayes       # 5. kirim ke GitHub
```
Nama branch: `m1-data`, `m2-bayes`, `m3-stok`, `m4-saw`, `m5-app`, `m6-tes`.

## 4. Menggabungkan kerja (Pull Request)
1. Di GitHub muncul tombol **"Compare & pull request"**. Klik.
2. Judul: `M2: bayesian_model selesai`. Di deskripsi tulis `Closes #2` (nomor issue-mu).
3. Minta **1 reviewer** (teman yang menjadi backup-mu).
4. Reviewer mengecek: tesnya lulus, kodenya bisa dijelaskan, dan tidak ada file teman yang ikut terubah.
5. Setelah disetujui, klik **Merge**. Issue otomatis pindah ke Done.

**Aturan emas:**
- ❌ Jangan push langsung ke `main`.
- ❌ Jangan edit file milik anggota lain. Kalau perlu perubahan, minta lewat komentar.
- ❌ Jangan ubah file `tests/` atau nama di `config.py` tanpa persetujuan M5 & M6.

## 5. Daftar Issues yang dibuat lead

| # | Judul | Assign | Target |
|---|---|---|---|
| 1 | M1: data sampel + `validate_inputs` | M1 | Hari 5 |
| 2 | M2: `classify_evidence` + `posterior_high` | M2 | Hari 5 |
| 3 | M3: `demand_model.py` + `inventory.py` | M3 | Hari 5 |
| 4 | M4: `saw_rank` + `select_best` | M4 | Hari 5 |
| 5 | M2+M3+M4: hitung ulang tabel §4.5 di Excel | M2, M3, M4 | Hari 3 |
| 6 | M5: tampilan dengan `recommend()` palsu | M5 | Hari 7 |
| 7 | M5: `pipeline.py` sambung semua modul | M5 | Hari 8 |
| 8 | M6: `explain()` | M6 | Hari 10 |
| 9 | M6: semua 84 tes lulus | M6 | Hari 15 |
| 10 | Semua: bagian laporan masing-masing | semua | Hari 17 |
| 11 | M5+M6: latihan demo + rekam video | M5, M6 | Hari 18 |

## 6. Cara melihat progres
- **Project board**: lihat kartu ada di kolom mana.
- **Tab Pull requests**: lihat apa yang sedang di-review.
- **Laporan di grup WA** tiap hari: `sudah apa / mau apa / ada kendala apa`.
- M6 menulis jumlah tes yang lulus tiap hari, misalnya: *"Hari 6: 41/84 lulus"*.

## 7. Kalau ada masalah
| Masalah | Solusi |
|---|---|
| `git push` ditolak | `git pull origin main` dulu, lalu push lagi |
| Muncul "merge conflict" | Jangan panik. Tanya di grup dan kirim screenshot-nya. Ini biasanya terjadi kalau ada yang mengedit file orang lain. |
| Salah commit | Selama belum di-merge, tinggal perbaiki dan commit lagi |
