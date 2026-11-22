# M1 · Data & Cek Input

**Tugasmu dalam 1 kalimat:** siapkan data penjualan yang dipakai aplikasi, dan pastikan input yang salah ditolak dengan pesan yang jelas.

📁 File: `stockadvisor/data_io.py`, `stockadvisor/data/`, `stockadvisor/config.py`
🧪 Tes: `python -m pytest tests/test_validation.py`
🔗 Semua anggota memakai format datamu, jadi kerjakan paling awal.

---

## Bagian A · Data

### Format (sudah ada, jangan ganti nama kolom)
`data/sample_products.csv`
```
product_id,name,unit,unit_price,current_stock,pack_size,budget
P1,Mi instan,bungkus,3000,10,5,150000
```
`data/sample_sales.csv` (satu baris per minggu; minggu terakhir = "minggu lalu")
```
product_id,week,units_sold
P1,1,30
P1,2,48
...
P1,9,55
```

### Aturan penting
- **P1, P2, dan P3 jangan diubah.** Tes memakai angka persis itu (P1 = contoh hitungan di blueprint §4.5).
- Data tambahan (publik atau dari warung asli) simpan di **file terpisah**, misalnya `data/real_products.csv` dan `data/real_sales.csv`, dengan format kolom yang sama.

### Sumber data tambahan (pilih salah satu)
1. **Catatan warung dekat rumah/kampus** (paling meyakinkan untuk presentasi): minta penjualan mingguan 9 minggu untuk 3–5 barang. Minta izin pemiliknya, dan jangan cantumkan nama pemilik atau nama warung.
2. **Data publik Kaggle**: cari dataset penjualan retail harian, misalnya *"Store Item Demand Forecasting Challenge"*. Jumlahkan penjualannya per minggu (lihat kode di bawah). Cek lisensi dataset dan tulis sumbernya di README.
3. **Buat sendiri** (sintetis): boleh, asal ditulis jelas di laporan bahwa datanya buatan.

Mengubah data harian menjadi mingguan:
```python
import pandas as pd
df = pd.read_csv("train.csv", parse_dates=["date"])        # data harian
df = df[(df.store == 1) & (df.item.isin([1, 2, 3]))]       # pilih 1 toko, 3 barang
df["week"] = df["date"].dt.to_period("W")
mingguan = df.groupby(["item", "week"])["sales"].sum().reset_index()
mingguan = mingguan.groupby("item").tail(9)                # 9 minggu terakhir
```
⚠️ Harga, stok, dan budget biasanya tidak ada di data publik. Isi sendiri dan tandai sebagai **asumsi**.

📓 Pelajaran dari **Spam_detection_RFT cell 19**: `read_csv` dipanggil tanpa `header=None` pada file yang tidak punya judul kolom, akibatnya SMS pertama "hilang" karena dianggap judul. File kita **punya** judul kolom, jadi cukup `pd.read_csv(path)`, lalu cek nama kolomnya.

---

## Bagian B · Kode `data_io.py`

### `load_products(path)` dan `load_sales(path)`
```python
df = pd.read_csv(path)
if list(df.columns) != PRODUCT_COLUMNS:
    raise ValueError("Kolom file produk tidak sesuai")
return df
```
Untuk sales, urutkan dulu: `df.sort_values(["product_id", "week"])`.

### `build_product_input(products_df, sales_df, product_id)`
Ambil 1 produk dan ubah jadi dict seperti ini:
```python
{"product_name": "Mi instan", "weekly_sales": [30, 48, 35, 52, 33, 50, 36, 47, 55],
 "current_stock": 10, "unit_price": 3000.0, "budget": 150000.0, "pack_size": 5}
```
Ubah angkanya ke `int()` dan `float()` biasa. Tipe angka bawaan pandas bisa membuat tes gagal.

### `validate_inputs(inp)`: TIDAK BOLEH error, selalu kembalikan list pesan
```python
errors = []
if inp["current_stock"] < 0:
    errors.append("Stock cannot be negative")
...
return errors          # [] artinya semua input benar
```
Yang harus dicek (lihat docstring di file):
| Input | Ditolak kalau |
|---|---|
| kunci tidak ada | `"budget is required"` (cek dulu sebelum yang lain) |
| `product_name` | kosong |
| `weekly_sales` | kurang dari 5 minggu, ada huruf, ada angka minus, ada desimal (2.5) |
| `current_stock` | minus |
| `unit_price` | 0 atau minus |
| `budget` | minus (**0 boleh**) |
| `pack_size` | kurang dari 1 |

Cara cek "bilangan bulat" yang benar:
```python
isinstance(x, int) and not isinstance(x, bool)   # True ikut dihitung int di Python, jadi harus dikecualikan
```

---

## Siap ditanya dosen
- **Datanya asli?** Jawab jujur sesuai sumbernya: sintetis, publik, atau dari warung (sebutkan).
- **Kenapa input salah tidak bikin aplikasi crash?** Karena validasi mengembalikan daftar pesan, lalu tampilan menampilkannya satu per satu.
