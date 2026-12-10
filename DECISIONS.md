# Keputusan Acuan Repo

Tanggal penetapan: 11 Desember 2026

Dokumen ini membekukan acuan yang dipakai untuk menyelaraskan laporan, dokumentasi repo, dan perilaku aplikasi. Jika dokumen lain bertentangan dengan kode dan data kanonis, kode dan data yang menang.

## Hierarki kebenaran

1. **Sumber mentah dan aturan ETL:** sembilan CSV mentah Olist pada folder lokal `archive/` di workspace pemilik proyek, dengan `Cleaning data/01_etl_cleaning_olist_colab.ipynb` sebagai rujukan utama aturan cleaning. Dataset publik sumbernya ber-DOI https://doi.org/10.34740/KAGGLE/DSV/195341.
2. **Runtime:** `app.py` dan dataset kanonis `02_dataset_clean/` di root repo.
3. **Dokumentasi:** `README.md`, `Cleaning data/PIPELINE_CLEANING_DATA.md`, `AUDIT_DATASET.md`, dan laporan tugas akhir harus disesuaikan dengan dua tingkat di atas.

## Keputusan yang dibekukan

### 1. Dataset bersih kanonis

- Folder kanonis untuk aplikasi adalah `02_dataset_clean/` di root repo: 9 tabel star schema dan `data_dictionary_clean.csv`.
- Folder `Cleaning data/Olist_Dataset_Clean_StarSchema/` adalah salinan arsip hasil pengemasan notebook, bukan folder runtime utama.
- `app.py` memang mengenal folder arsip itu sebagai fallback, tetapi pilihan utamanya tetap `02_dataset_clean/`.
- Verifikasi regenerasi pada 11 Desember 2026 memakai sembilan file mentah archive dan fungsi ipynb apa adanya menghasilkan salinan yang identik byte-per-byte dengan kedua salinan cleaned di repo untuk kesepuluh file output. Karena itu dataset kanonis tidak diganti. Rincian dan hash ada pada `AUDIT_DATASET.md`.
- Duplikasi file yang sudah ter-commit tidak dihapus pada tahap ini. Perbaikan `.gitignore` hanya mencegah penambahan salinan baru sejenis.

### 2. Baseline headline

- Baseline verifikasi yang dipakai untuk pemeriksaan angka adalah semesta `delivered` semua periode, yaitu saat toggle periode penuh dimatikan. Nilainya tercantum pada Bab 6 README.
- Tampilan default dashboard berbeda: toggle periode penuh aktif dan status default `delivered`. Angka default itu adalah periode Januari 2017 sampai Agustus 2018, bukan baseline verifikasi semua periode.
- Laporan wajib memberi label semesta pada setiap angka agar kedua baseline tidak tercampur.

### 3. Status pengujian

- Repo tidak berisi AppTest, pytest, unittest, berkas test, atau simulasi flat join yang tersimpan sebagai artefak.
- Klaim pengujian yang sah menurut repo adalah audit baseline manual pada notebook ETL Langkah 5, tabel baseline README, dan audit regenerasi dataset yang hasilnya dicatat pada `AUDIT_DATASET.md`.
- Pembuatan rangkaian test otomatis adalah pekerjaan tambahan di luar keputusan ini, bukan pekerjaan yang sudah ada di repo.

### 4. Cakupan template laporan

- Halaman lembar persetujuan dan pengesahan tidak dikejar sampai sempurna pada tahap ini.
- Template tidak diikuti seratus persen. Fokus diarahkan ke isi Bab I sampai Bab V, angka yang terverifikasi, dan konsistensi dengan repo.
- Placeholder identitas pribadi tetap tugas pemilik laporan untuk mengisi.

## Perilaku app yang harus ditulis apa adanya

- Filter kategori membatasi orders terlebih dahulu. Total orders, OTD, lead time, review, dan pembayaran kemudian dihitung pada kohor order yang mengandung kategori terpilih.
- AOV di `app.py` adalah Total GMV terfilter dibagi Total Orders terfilter. Definisi ini berbeda dari AOV Produk pada audit notebook yang memakai `price` saja.
- Denominator pembanding pada insight memakai semesta terfilter yang sama untuk periode, status, state, atau kategori yang relevan. Kata “nasional” tidak boleh dibaca sebagai semua periode dan semua status.
- Jika status pesanan dikosongkan atau diubah, GMV mengikuti status terpilih. GMV semua status bukan GMV terkirim saja.
- Pembayaran yang dipakai dashboard hanya record valid menurut `is_valid_payment`. Jumlah transaksi pada grafik pembayaran adalah jumlah record pembayaran, bukan jumlah order unik.
- Peta geografi memakai satu titik median lat/lng per negara bagian, bukan satu titik per pelanggan.
- `dim_sellers_clean.csv` dimuat dan diperiksa skemanya, tetapi belum dipakai pada filter atau grafik dashboard.

## Di luar cakupan tahap ini

- Tidak ada refactor skema data atau perubahan file CSV kanonis.
- Tidak ada perubahan perilaku agregasi `filter_by_grain()` dan `compute_kpis()`.
- Tidak ada penghapusan folder duplikat atau zip mentah yang sudah ter-commit.
- Tidak ada penggantian nama repo.
- Tidak ada revisi `.docx`; itu tahap tersendiri setelah dokumentasi repo dan angka terverifikasi.
