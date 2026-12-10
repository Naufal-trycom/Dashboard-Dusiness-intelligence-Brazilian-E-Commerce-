# Audit Dataset: Regenerasi dari Archive dengan Rujukan Ipbynb

Tanggal audit: 11 Desember 2026

Audit ini memverifikasi dataset bersih kanonis memakai data mentah lokal dan aturan pada notebook ETL. Audit tidak mengubah file dataset kanonis karena hasil regenerasi terbukti identik.

## Sumber yang dipakai

- Data mentah: sembilan file CSV Olist pada folder lokal `archive/` di workspace pemilik proyek. Folder itu berada di luar repo dan tidak ikut di-commit.
- Aturan cleaning: `Cleaning data/01_etl_cleaning_olist_colab.ipynb`, terutama fungsi `load_raw_tables`, `clean_orders`, `clean_order_items`, `clean_order_payments`, `clean_order_reviews`, `clean_products`, `clean_customers`, `clean_sellers`, `clean_geolocation`, `build_dim_date`, dan `build_data_dictionary`.
- Dataset publik sumber: Brazilian E-Commerce Public Dataset by Olist, https://doi.org/10.34740/KAGGLE/DSV/195341

Isi lain pada folder `archive`, yaitu `Emergency_Vehicles`, `Teachable_Machine_Data`, `Klasifikasi_Kendaraan_Darurat.ipynb`, dan berkas `.tm`, adalah arsip proyek lain dan tidak masuk audit ini.

## Inventaris data mentah

| Berkas | Baris | Kolom | Temuan utama |
|---|---:|---:|---|
| `olist_orders_dataset.csv` | 99.441 | 8 | `order_id` unik. Null pada `order_approved_at` 160, `order_delivered_carrier_date` 1.783, dan `order_delivered_customer_date` 2.965 |
| `olist_order_items_dataset.csv` | 112.650 | 7 | Pasangan `order_id` dan `order_item_id` unik |
| `olist_order_payments_dataset.csv` | 103.886 | 5 | Pasangan `order_id` dan `payment_sequential` unik. `not_defined` hanya 3 record |
| `olist_order_reviews_dataset.csv` | 99.224 | 7 | 551 order mempunyai lebih dari satu review sehingga dedup per `order_id` diperlukan |
| `olist_customers_dataset.csv` | 99.441 | 5 | `customer_id` unik |
| `olist_products_dataset.csv` | 32.951 | 9 | 610 produk tanpa kategori dan atribut turunan. Nama kolom mentah memakai ejaan `lenght` |
| `olist_sellers_dataset.csv` | 3.095 | 4 | `seller_id` unik |
| `olist_geolocation_dataset.csv` | 1.000.163 | 5 | 981.148 duplikat pada kode pos yang sama sehingga agregasi median per kode pos diperlukan |
| `product_category_name_translation.csv` | 71 | 2 | Dipakai untuk kategori Inggris pada produk |

Rentang pembelian pada data mentah adalah 4 September 2016 sampai 17 Oktober 2018. Status mentah terdiri atas delivered 96.478, shipped 1.107, canceled 625, unavailable 609, invoiced 314, processing 301, created 5, dan approved 2.

## Metode regenerasi

1. Sel kode ipynb untuk import, konstanta, dan seluruh fungsi ETL dieksekusi apa adanya.
2. Input memakai direktori `archive`. Cabang direktori ini sudah tersedia pada `load_raw_tables()` dan `load_raw_tables()` membaca sembilan file pada `REQUIRED_FILES`.
3. Pemetaan tabel mengikuti Langkah 4 pada ipynb.
4. Output regenerasi ditulis ke folder sementara di luar repo lalu dibandingkan dengan dataset yang ada.
5. Library memakai pandas seri 2.1 ke atas di bawah 3 melalui `uv run`, sesuai rentang pada `requirements.txt` aplikasi, tanpa membuat virtual environment proyek.

## Hasil diff

Hasil regenerasi **identik byte-per-byte** dengan `02_dataset_clean/` di root repo dan dengan salinan arsip `Cleaning data/Olist_Dataset_Clean_StarSchema/` untuk kesepuluh file berikut. Prefix SHA256 dicantumkan sebagai bukti pemeriksaan.

| Berkas | Baris hasil | SHA256 prefix |
|---|---:|---|
| `dim_orders_clean.csv` | 99.441 | `372f889d9f5549fd` |
| `fact_order_items_clean.csv` | 112.650 | `befb7053b851707b` |
| `fact_order_payments_clean.csv` | 103.886 | `b6bef35c727e0919` |
| `fact_order_reviews_dedup.csv` | 98.673 | `7e895e5d1f8aa7e7` |
| `dim_products_clean.csv` | 32.951 | `dbb127c6f791d672` |
| `dim_customers_clean.csv` | 99.441 | `7566a15bcad2f41f` |
| `dim_sellers_clean.csv` | 3.095 | `672937c7e961c96e` |
| `dim_geolocation_clean.csv` | 19.015 | `12d62e1cd78ec94c` |
| `dim_date.csv` | 791 | `70f419ae9a8dc34b` |
| `data_dictionary_clean.csv` | 71 | `c8f89202f5c1f74e` |

Kolom, urutan baris hasil, dan nilai terurai CSV juga identik. Tidak ada file dataset yang perlu diganti.

## Revalidasi aplikasi

Fungsi `load_clean_data`, `filter_by_grain`, dan `compute_kpis` pada `app.py` dijalankan terhadap `02_dataset_clean/`. Hasilnya:

| Skenario | Orders | GMV BRL | OTD | Review | AOV GMV aplikasi |
|---|---:|---:|---:|---:|---:|
| Periode penuh, delivered | 96.211 | 15.373.120,01 | 91,87% | 4,16 | 159,79 |
| Semua periode, delivered | 96.478 | 15.419.773,75 | 91,89% | 4,16 | 159,83 |
| Periode penuh, kategori Health Beauty | 8.610 | 1.407.759,78 | 91,02% | 4,23 | 163,50 |
| Periode penuh, state SP | 40.406 | 5.755.999,76 | 94,10% | 4,25 | 142,45 |
| Periode penuh, semua status | 99.092 | 15.786.203,57 | 91,87% | 4,09 | 159,31 |

Hasil ini mengonfirmasi catatan semesta pada `DECISIONS.md` dan `README.md`: filter kategori mempersempit kohor orders, sedangkan semua status mengubah GMV dan rata-rata review.

## Kesimpulan

- Dataset kanonis tetap `02_dataset_clean/` di root repo.
- Salinan pada `Cleaning data/Olist_Dataset_Clean_StarSchema/` terbukti identik, tetapi tetap diperlakukan sebagai arsip kemasan notebook.
- Data mentah archive tidak perlu masuk git karena dataset sumber adalah dataset publik ber-DOI.
- Audit ini adalah audit manual yang terdokumentasi, bukan rangkaian test otomatis. Repo tetap tidak mempunyai AppTest atau berkas test.
- Revisi Word dan deployment Streamlit berada di luar audit dataset ini.
