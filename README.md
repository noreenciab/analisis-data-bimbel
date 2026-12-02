# Analisis Sesi Les Bimbel Privat Home-Visit (2025–2026)

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-data-bimbel.streamlit.app/)

> **Dashboard interaktif: [dashboard-data-bimbel.streamlit.app](https://dashboard-data-bimbel.streamlit.app/)**
>
> Tahap selesai: **cleaning → EDA → model churn → dashboard → hosting**.

| Ringkasan: tren & proporsi murid | Risiko churn: hasil model & simulasi |
|---|---|
| ![Tab Ringkasan dashboard](app/screenshots/ringkasan.png) | ![Tab Risiko churn dashboard](app/screenshots/risiko_churn.png) |

*Dashboard yang tidak dikunjungi beberapa hari akan "tidur"; klik tombol untuk menyalakannya (±30 detik).*

## Ringkasan
Data laporan sesi dari sebuah bimbel privat home-visit di Sampit, Kalimantan Tengah. Datanya mencakup sekitar **5.300 sesi**, **122 murid**, dan **35 tutor** selama 18 bulan (Mei 2025 – Oktober 2026). Data aslinya diisi bebas oleh tutor lewat Google Form dan rekap spreadsheet tagihan, sehingga sangat tidak konsisten.

## Hasil utama
- **Tren & musim:** volume tumbuh dari sekitar 200–270 menjadi 360–430 sesi/bulan. Penurunan musiman mengikuti **kalender sekolah**: saat libur Lebaran 2026, sesi turun 90%, sedangkan saat puasa dengan sekolah tetap masuk hanya turun 21%.
- **Retensi:** masa paling rawan adalah 1–3 bulan pertama. Murid paling banyak berhenti di akhir semester.
- **Tutor & sekolah:** 5 tutor memegang 37% sesi, dan hanya 14 dari 35 tutor yang masih aktif, sehingga beban per tutor naik ke ±31 sesi/bulan di akhir data. Satu SD swasta menyumbang ±30% sesi.
- **Laporan untuk pemilik bimbel:** [ringkasan temuan & rekomendasi](reports/laporan_temuan_eda.md) dalam bahasa sehari-hari.
- **Model churn:** regresi logistik (PR-AUC 0,61) **setara dengan aturan sederhana** "urutkan murid menurut hari tanpa sesi" (0,59). Model yang lebih kompleks justru *overfit*. Peringatan muncul sekitar 30 hari sebelum churn terkonfirmasi.

## Struktur
```
├── data/
│   ├── raw/                  # data mentah (tidak dipublikasikan)
│   ├── private/              # master ID ↔ nama, mapping, catatan/ (tidak dipublikasikan)
│   ├── reference/
│   │   └── kategori_mapel.csv  # kamus 24 mapel resmi + kata kunci (bisa diedit)
│   └── processed/            # dataset bersih & anonim
│       ├── sesi_bersih.csv   # tabel fakta: 1 baris = 1 sesi les
│       ├── dim_murid.csv     # 1 baris = 1 murid (tanpa nama) + sumber info pendaftaran
│       ├── dim_tutor.csv     # 1 baris = 1 tutor (tanpa nama)
│       ├── dim_sekolah.csv   # 1 baris = 1 sekolah (jenjang, negeri/swasta)
│       ├── dim_mapel.csv     # 24 mapel + kelompok + jumlah sesi
│       ├── panel_churn.csv   # panel murid × bulan untuk model churn
│       └── model_*.csv, risiko_churn_terbaru.csv  # hasil model untuk dashboard
├── notebooks/
│   ├── 01_data_cleaning.ipynb
│   ├── 02_eda.ipynb
│   └── 03_model_churn.ipynb
├── app/
│   ├── streamlit_app.py      # dashboard interaktif
│   └── requirements.txt      # dependensi ringan khusus dashboard
├── models/churn_model.joblib # model churn (regresi logistik)
├── reports/
│   ├── laporan_temuan_eda.md # laporan temuan untuk pemilik bimbel
│   └── figures/              # grafik dari notebook 02 & 03
└── requirements.txt
```

Setiap folder punya README sendiri:

| Folder | Isi README |
|---|---|
| [`data/`](data/README.md) | Alur data, *star schema*, **kamus data**, masalah data mentah, keputusan cleaning, validasi mapping nama |
| [`notebooks/`](notebooks/README.md) | Urutan notebook, cara menjalankan, **keputusan & temuan EDA** (definisi churn, sensitivitas, studi kasus Ramadan) |
| [`app/`](app/README.md) | Isi dashboard, cara menjalankan, langkah hosting |
| [`models/`](models/README.md) | Isi file model, contoh kode, **desain & hasil model churn** |
| [`reports/`](reports/README.md) | [Laporan temuan untuk pemilik bimbel](reports/laporan_temuan_eda.md), indeks semua grafik beserta bagian notebook asalnya |

### Model data (star schema)
```
   dim_murid ─┐
   dim_tutor ─┼── sesi_bersih ── dim_mapel
 dim_sekolah ─┘
```
ID (`S001`, `T01`, `SCH01`) bersifat **stabil**. Master file privat menjadi sumber kebenaran, sehingga ID lama tidak berubah walaupun ada data baru atau mapping yang dikoreksi.

## Tantangan cleaning (highlight)
| Masalah | Solusi |
|---|---|
| Data Oktober 2025 hanya ada di rekap tagihan (53 sheet, 1 per murid) | Parser per sheet, lalu disesuaikan dengan skema Google Form |
| Tanggal di rekap **tertukar hari/bulan** karena perbedaan locale (2 Okt terbaca 10 Feb) | Didiagnosis dari campuran tipe datetime/teks, lalu diperbaiki dengan aturan berbeda per tipe |
| Tanggal salah ketik | Divalidasi terhadap timestamp laporan, lalu dipilih kandidat perbaikan dengan selisih yang wajar |
| Nama tidak konsisten, typo, nama kembar | Mapping manual yang diverifikasi lewat relasi tutor–murid–sekolah (bukan fuzzy matching buta) |
| Durasi berupa teks bebas (`16.00 - 16. 45`, `1400-15.00`, `16.0p-17.00`) | Parser berbasis token: jam mulai, jam selesai, dan durasi dalam menit |
| Lebih dari 2.700 variasi mata pelajaran | Kamus 24 mapel resmi, multi-label berbasis kata kunci (99,8% sesi terkategori) |
| Data pribadi anak | Anonimisasi ID. Foto dan teks bebas dihapus dari versi publik |
| Mapping nama perlu dibuktikan | Divalidasi terhadap 24 rekap tagihan bulanan, dan 2 mapping dikoreksi ([detail](data/README.md#validasi-mapping-nama)) |

## Keterbatasan data
- Hanya mencatat **sesi yang terjadi**. Tidak ada catatan pembatalan atau ketidakhadiran.
- April 2025 dan Oktober 2026 adalah bulan yang tidak lengkap.
- Tutor melapor hingga 30 hari setelah sesi, sehingga data dianggap lengkap s.d. 21 Sep 2026.
- Jumlah murid kecil (122), sehingga angka retensi dan hasil model memiliki ketidakpastian yang lebar.

## Cara menjalankan
```bash
pip install -r requirements.txt

# dashboard (hanya membutuhkan data/processed/)
streamlit run app/streamlit_app.py

# notebook analisis
jupyter notebook notebooks/02_eda.ipynb
jupyter notebook notebooks/03_model_churn.ipynb
```
*Catatan: notebook 01 membutuhkan data mentah dan file mapping di `data/raw` dan `data/private`, yang tidak dipublikasikan demi privasi. Notebook 02, 03, dan dashboard cukup memakai `data/processed/`.*

## Roadmap
- [x] 01 Data cleaning
- [x] 02 Exploratory data analysis
- [x] 03 Model: prediksi churn murid
- [x] 04 Dashboard interaktif (Streamlit)
- [x] 05 Hosting ([Streamlit Community Cloud](https://dashboard-data-bimbel.streamlit.app/))
