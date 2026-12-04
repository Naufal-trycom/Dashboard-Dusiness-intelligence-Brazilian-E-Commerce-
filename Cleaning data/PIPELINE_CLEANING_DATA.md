# Pipeline ETL & Pembersihan Data — Olist E-Commerce

Dokumentasi ringkas alur pembersihan data (*Extract, Transform, Load*) dari dataset mentah `Brazilian E-Commerce.zip` menjadi skema bintang (*Multi-Fact Star Schema*) bersih yang siap digunakan oleh dashboard Business Intelligence (`app.py`).

- **Notebook Sumber:** [`01_etl_cleaning_olist_colab.ipynb`](./01_etl_cleaning_olist_colab.ipynb)
- **Input Mentah:** [`Brazilian E-Commerce.zip`](./Brazilian%20E-Commerce.zip)
- **Output Bersih:** [`Olist_Dataset_Clean_StarSchema/`](./Olist_Dataset_Clean_StarSchema/)

---

## 1. Diagram Alur Pipeline

```mermaid
flowchart LR
    A["Brazilian E-Commerce.zip<br/>(Dataset Mentah Olist)"] --> B["1. Import & Konfigurasi"]
    B --> C["2. Ekstrak & Muat CSV Mentah"]
    C --> D["3. Pembersihan & Transformasi<br/>(Normalisasi, Deduplikasi, Validasi)"]
    D --> E["4. Bentuk Multi-Fact Star Schema<br/>(dim_* & fact_*)"]
    E --> F["5. Audit Baseline KPI<br/>(Verifikasi Angka)"]
    F --> G["6. Simpan & Kemas<br/>Olist_Dataset_Clean_StarSchema/"]
```

---

## 2. Tahapan Pipeline pada Notebook

1. **Langkah 1 — Import Library & Konfigurasi**
   Memuat pustaka pengolahan data (`pandas`, `numpy`, `pathlib`, `shutil`, `zipfile`) serta menyiapkan folder kerja.
2. **Langkah 2 — Penentuan Sumber `Brazilian E-Commerce.zip`**
   Menentukan lokasi arsip dataset mentah Olist (`INPUT_PATH`) dan mengekstraknya untuk dibaca ke dalam DataFrame.
3. **Langkah 3 — Definisi Fungsi Pembersihan & Transformasi Data**
   Menyiapkan fungsi modular seperti `normalize_text()` serta aturan pembersihan per entitas:
   - **Orders (`dim_orders_clean.csv`):** Parsing tanggal, perhitungan `delivery_lead_time_days`, `delivery_delay_days`, flag `is_late_delivery`, dan validasi siklus kirim (`is_valid_delivery_cycle`).
   - **Items (`fact_order_items_clean.csv`):** Perhitungan `total_item_value` (`price + freight_value`) pada granularitas item.
   - **Payments (`fact_order_payments_clean.csv`):** Penandaan transaksi pembayaran valid (`is_valid_payment`).
   - **Reviews (`fact_order_reviews_dedup.csv`):** Deduplikasi ulasan agar tepat 1 baris per `order_id` serta flag `has_comment`.
   - **Dimensi Pendukung:** Normalisasi kode pos 5 digit (`zfill(5)`) pada pelanggan, penjual, dan geolokasi, serta pembentukan `dim_date.csv` dengan flag periode operasional penuh (`is_full_operational_period`).
4. **Langkah 4 — Eksekusi Pipeline ETL & Simpan Dataset Bersih**
   Menjalankan seluruh transformasi secara berurutan dan menyimpan tabel bersih ke folder `Olist_Dataset_Clean_StarSchema/`.
5. **Langkah 5 — Audit Baseline KPI**
   Melakukan pengecekan angka *baseline* (Total Orders, Total GMV, Product Revenue, Freight, OTD Rate, Lead Time, dan Review Score) agar konsisten dengan dashboard dan laporan.
6. **Langkah 6 — Kemas Hasil Bersih ke ZIP**
   Mengarsipkan hasil akhir ke `Olist_Dataset_Clean_StarSchema.zip` untuk diunduh/dipakai di `02_dataset_clean/`.

---

## 3. Daftar Output Tabel Bersih (`Olist_Dataset_Clean_StarSchema/`)

| Nama File | Peran dalam Star Schema |
| :--- | :--- |
| `dim_orders_clean.csv` | Dimensi pesanan & metrik waktu pengiriman |
| `fact_order_items_clean.csv` | Tabel fakta item pesanan (`price`, `freight_value`, `total_item_value`) |
| `fact_order_payments_clean.csv` | Tabel fakta pembayaran (`payment_type`, `payment_value`, `is_valid_payment`) |
| `fact_order_reviews_dedup.csv` | Tabel fakta ulasan terdeduplikasi per `order_id` |
| `dim_products_clean.csv` | Dimensi produk & kategori berbahasa Inggris |
| `dim_customers_clean.csv` | Dimensi pelanggan & lokasi (`customer_state`, kode pos) |
| `dim_sellers_clean.csv` | Dimensi penjual & lokasi |
| `dim_geolocation_clean.csv` | Dimensi koordinat geolokasi kode pos Brasil |
| `dim_date.csv` | Dimensi kalender (`year_month`, `is_full_operational_period`) |
| `data_dictionary_clean.csv` | Kamus data deskripsi kolom |
