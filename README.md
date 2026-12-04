# Brazilian E-Commerce BI Dashboard (Olist)

Aplikasi dashboard Business Intelligence interaktif berbasis **Python, Pandas, Streamlit, dan Plotly** untuk menganalisis kinerja penjualan, logistik pengiriman, kepuasan ulasan pelanggan, dan metode pembayaran pada **Brazilian E-Commerce Public Dataset by Olist**.

> **Tautan Dashboard Publik (Opsional):** `https://dashboard-dusiness-intelligence-brazilian-e-commerce-git-upxbx.streamlit.app/`

## 1. Struktur Folder Proyek

Pastikan susunan berkas berada dalam satu folder utama seperti berikut agar aplikasi dapat membaca dataset secara otomatis tanpa *broken path*:

```text
olist-bi-dashboard/
├── app.py
├── requirements.txt
├── README.md
└── 02_dataset_clean/
    ├── dim_orders_clean.csv
    ├── fact_order_items_clean.csv
    ├── fact_order_payments_clean.csv
    ├── fact_order_reviews_dedup.csv
    ├── dim_products_clean.csv
    ├── dim_customers_clean.csv
    ├── dim_sellers_clean.csv
    ├── dim_geolocation_clean.csv
    ├── dim_date.csv
    └── data_dictionary_clean.csv
```

## 2. Prasyarat & Requirements

- **Python:** versi 3.9 atau lebih baru (disarankan Python 3.10 / 3.11).
- **Paket Python (`requirements.txt`):**

```text
streamlit>=1.36.0
pandas>=2.1.0
numpy>=1.26.0
plotly>=5.22.0
```

## 3. Cara Instalasi & Menjalankan Secara Lokal

### A. Persiapan Folder & Dataset
1. Ekstrak arsip `Olist_Dataset_Clean_StarSchema.zip` ke dalam folder bernama `02_dataset_clean/`.
2. Letakkan `app.py`, `requirements.txt`, `README.md`, dan folder `02_dataset_clean/` di dalam satu direktori proyek yang sama.

### B. Membuat Virtual Environment & Menginstal Paket

**Windows (PowerShell / Command Prompt):**
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### C. Menjalankan Dashboard
```bash
streamlit run app.py
```
Browser akan otomatis terbuka pada alamat `http://localhost:8501`. Untuk menghentikan aplikasi, tekan `Ctrl + C` di terminal.

## 4. Cara Penggunaan Dashboard

1. **Sidebar Filter Interaktif (Panel Kiri):**
   - **Hanya Periode Penuh Operasional (Jan 2017 – Agu 2018):** Aktif secara default (`True`) agar grafik tren bulanan tidak terdistorsi oleh bulan parsial di akhir 2016 dan September–Oktober 2018. Matikan toggle ini jika ingin melihat seluruh rentang data (2016–2018).
   - **Rentang Tahun-Bulan (`year_month`):** Geser slider untuk memfokuskan analisis pada periode tertentu (misalnya lonjakan Black Friday `2017-11`).
   - **Status Pesanan (`order_status`):** Default terkunci pada `delivered` agar metrik GMV dan kinerja pengiriman akurat.
   - **State Pelanggan (`customer_state`) & Kategori Produk:** Pilih satu atau beberapa negara bagian/kategori untuk menyaring seluruh grafik secara bersamaan.
2. **Zona Atas (5 KPI Summary Cards):** Menampilkan ringkasan cepat *Total Orders*, *Total GMV (Item + Ongkir)*, *On-Time Delivery Rate* (dengan indikator warna SLA), *Avg Delivery Lead Time* (+ Median), dan *Avg Review Score*.
3. **Zona Tengah (Tren & Kategori):**
   - Arahkan kursor (*hover*) ke titik/batang pada **Tren Bulanan** untuk melihat perbandingan Jumlah Order, Total GMV, dan Product Revenue.
   - Arahkan kursor pada **Top 10 Kategori Produk** untuk melihat rincian *custom tooltip* (GMV, Product Revenue, Jumlah Item, dan Rata-rata Ongkir).
4. **Zona Bawah (3 Tab Analisis):**
   - **Pengiriman vs Kepuasan Ulasan:** Membandingkan rata-rata `review_score` pesanan tepat waktu vs terlambat serta distribusi kategori keterlambatan (`delivery_delay_days`).
   - **Distribusi Geografis Pelanggan:** Peta sebar Brasil (berkoordinat valid tanpa perlu Mapbox token) dan peringkat Top 10 negara bagian.
   - **Metode Pembayaran & Ringkasan Tabel:** Komposisi `payment_type` valid (`is_valid_payment == True`) dan tabel ringkasan yang dapat diunduh langsung ke `.csv` lewat tombol **Unduh Ringkasan (.CSV)**.

## 5. Publikasi Gratis ke Streamlit Community Cloud (Untuk Google Classroom)

Agar dosen dapat langsung membuka dashboard melalui tautan web tanpa perlu menginstal Python:
1. Buat repositori publik baru di **GitHub** (misalnya `olist-bi-dashboard`).
2. Unggah `app.py`, `requirements.txt`, `README.md`, dan folder `02_dataset_clean/` (seluruh 9 CSV bersih) ke repositori tersebut.
3. Buka [share.streamlit.io](https://www.google.com/search?q=https%3A%2F%2Fshare.streamlit.io%2F), masuk dengan akun GitHub, lalu klik **Create app**.
4. Pilih repositori, branch `main`, dan isi **Main file path** dengan `app.py`, lalu klik **Deploy!**.
5. Salin tautan publik (`.streamlit.app`) ke formulir pengumpulan Google Classroom dan Lampiran Makalah PDF.

## 6. Arsitektur Data & Baseline Verifikasi

Aplikasi menerapkan pemisahan granularitas ketat (**Multi-Fact Star Schema**) sehingga tabel `fact_order_items_clean`, `fact_order_payments_clean`, dan `fact_order_reviews_dedup` tidak pernah digabung datar sebelum agregasi (*zero double-counting*). Saat toggle periode penuh dimatikan dan status dikunci pada `delivered`, angka *baseline* verifikasi adalah:

| Metrik Utama | Granularitas Sumber | Nilai Baseline Aktual |
| :--- | :--- | :---: |
| **Total Orders (Delivered)** | `dim_orders_clean.csv` | **96.478** |
| **Total GMV (Item + Ongkir)** | `fact_order_items_clean.csv` | **BRL 15.419.773,75** |
| **Product Revenue (`price`)** | `fact_order_items_clean.csv` | **BRL 13.221.498,11** |
| **Total Freight (`freight_value`)** | `fact_order_items_clean.csv` | **BRL 2.198.275,64** |
| **On-Time Delivery Rate** | `dim_orders_clean.csv` (`is_valid_delivery_cycle == True`) | **91,89%** (n = 96.470) |
| **Avg / Median Lead Time** | `dim_orders_clean.csv` (`is_valid_delivery_cycle == True`) | **12,56 / 10,22 hari** |
| **Avg Review Score (Delivered)** | `fact_order_reviews_dedup.csv` | **4,16 / 5,00** (Seluruh status: **4,09**) |

## 7. Troubleshooting Singkat

- **`FileNotFoundError: Berkas CSV tidak ditemukan`:** Pastikan 9 file CSV berada langsung di dalam folder `02_dataset_clean/` (tidak bersarang di subfolder tambahan) satu direktori dengan `app.py`.
- **Perintah `streamlit` tidak dikenali di terminal:** Pastikan *virtual environment* sudah aktif, atau jalankan dengan `python -m streamlit run app.py`.
- **Tampilan peta tidak muncul saat offline:** Peta `scatter_geo` menggunakan geometri bawaan Plotly sehingga tetap tampil tanpa token API eksternal.
