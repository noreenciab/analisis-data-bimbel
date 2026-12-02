# notebooks/

Tiga notebook yang dijalankan **berurutan**. Setiap langkah dijelaskan di sel markdown (bahasa Indonesia), termasuk *mengapa* keputusan diambil.

| Notebook | Isi | Input | Output | Waktu jalan* |
|---|---|---|---|---|
| [`01_data_cleaning.ipynb`](01_data_cleaning.ipynb) | Menggabungkan 3 sumber laporan, memperbaiki tanggal, mengubah nama → ID anonim, normalisasi sekolah & mapel, menghapus laporan ganda | `data/raw/`, `data/private/`, `data/reference/` | `data/processed/sesi_bersih.csv`, `dim_*.csv` | ±20 detik |
| [`02_eda.ipynb`](02_eda.ipynb) | Tren & musim, studi kasus Ramadan, pola hari/jam, mapel per jenjang, retensi & kohort, definisi churn + analisis sensitivitas, profil tutor & murid, asal sekolah | `data/processed/` | `reports/figures/01–18` | ±20 detik |
| [`03_model_churn.ipynb`](03_model_churn.ipynb) | Panel murid × bulan, split berbasis waktu, baseline vs regresi logistik / pohon keputusan / random forest, interpretasi, uji ambang 60 hari | `data/processed/` | `models/churn_model.joblib`, `data/processed/panel_churn.csv` & `model_*.csv`, `reports/figures/19–25` | ±50 detik |

\* Diukur pada laptop biasa (Windows, Python 3.13).

## Cara menjalankan
Dari folder utama proyek:
```bash
pip install -r requirements.txt
jupyter notebook notebooks/02_eda.ipynb          # buka lalu Run All

# atau tanpa membuka Jupyter:
jupyter nbconvert --to notebook --execute --inplace notebooks/02_eda.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_model_churn.ipynb
```

**Notebook 01 tidak bisa dijalankan dari repo publik**, karena membutuhkan data mentah dan file mapping nama yang tidak dipublikasikan (data berisi nama anak). Hasilnya sudah tersedia di `data/processed/`, sehingga notebook 02, 03, dan dashboard bisa langsung dijalankan.

## Di mana penjelasan keputusannya?
| Notebook | Ringkasan keputusan & alasannya |
|---|---|
| 01 Data cleaning | [`data/README.md`](../data/README.md#keputusan-cleaning): masalah data mentah, keputusan cleaning, validasi mapping nama |
| 02 EDA | Di bawah ini |
| 03 Model churn | [`models/README.md`](../models/README.md#desain--hasil-model): bentuk data, validasi, hasil vs baseline |

## Keputusan & temuan EDA (notebook 02)

Grafiknya tersimpan di `reports/figures/` (lihat [indeks](../reports/README.md)). Bagian ini hanya memakai ID anonim.

### Cakupan data
| Keputusan | Alasan |
|---|---|
| Tren bulanan hanya memakai **Mei 2025 – Sep 2026 (17 bulan lengkap)** | April 2025 (mulai 15 Apr) dan Oktober 2026 (berakhir 21 Okt) hanya terekam sebagian, sehingga akan tampak seperti "anjlok" palsu |
| Tren mingguan memakai 78 minggu penuh | Minggu pertama dan terakhir terpotong |
| `T00` tidak dihitung sebagai tutor | `T00` adalah placeholder "tutor tidak diketahui" (2 sesi). Tutor riil = 35 |
| Baris ber-flag (`flag_tanggal` 3, `flag_durasi` 28) **tidak dibuang**, kecuali `flag_durasi` di analisis durasi | Jumlahnya < 1% dan tidak mengubah pola besar |

*Catatan tambahan (ditemukan di tahap model):* data diekspor sekitar 21 Okt 2026, dan tutor sering melapor terlambat (99% laporan masuk dalam 30 hari). Jadi sesi setelah sekitar 21 Sep 2026 belum lengkap. Status "berhenti/masih aktif" di EDA memakai 21 Okt sebagai akhir data, sehingga murid dengan sesi terakhir di pertengahan September bisa saja masih punya sesi yang belum dilaporkan. Model churn sudah memperhitungkan hal ini.

### Definisi churn (murid berhenti)
| Keputusan | Alasan |
|---|---|
| Murid dianggap **berhenti** jika tidak ada sesi **≥ 45 hari** sebelum akhir data | Data tidak punya kolom "berhenti". 95% jeda antar-sesi ≤ 13 hari; hanya 29 jeda > 45 hari yang diikuti murid kembali les |
| Murid dengan sesi terakhir setelah 6 Sep 2026 berstatus **masih aktif** | Belum lewat 45 hari saat data berakhir, jadi statusnya belum bisa dinilai (*right-censoring*) |
| 35 murid yang muncul di Apr–Mei 2025 **dikeluarkan** dari perbandingan retensi | Kemungkinan besar sudah les sebelum pencatatan dimulai (*left-censoring*), sehingga lama berlangganannya terlihat lebih pendek dari kenyataan |
| Analisis kanal pemasaran hanya untuk murid yang mulai **sejak Juni 2025** | Formulir pendaftaran (sumber `sumber_info`) baru dipakai sejak Juni 2025 |

### Analisis sensitivitas ambang churn
Ambang 45 hari adalah pilihan analis, jadi diuji terhadap ambang lain:

| Ambang | Murid berhenti (dari 122) | Murid "alarm palsu"* |
|---|---:|---:|
| 30 hari | 79 | 40 |
| **45 hari** | **75** | **24** |
| 60 hari | 75 | 15 |
| 90 hari | 70 | 4 |

\* Murid yang pernah tidak les selama ≥ ambang, lalu kembali. Di model, murid seperti ini akan salah dilabeli "berhenti".

- Ambang 30 → 45 hari: hanya 4 murid yang berganti status. Semuanya bersesi terakhir di pertengahan Sep 2026 (efek *censoring*).
- Ambang 45 dan 60 hari memberi status **identik** untuk setiap murid.
- Arah semua perbandingan (jenjang, jenis sekolah, kanal) tidak berubah di rentang 30–60 hari, jadi temuan retensi **robust**.
- Ambang 30 hari ditolak karena lebih pendek dari libur sekolah terpanjang. Pilihan 45 vs 60 hari untuk label model diuji di notebook 03, dan 45 hari dipertahankan.

### Konfirmasi pemilik data
| Fakta | Dampak |
|---|---|
| Bimbel **tidak punya periode libur resmi**. Saat libur sekolah, orang tua sendiri yang menghentikan les sementara | Penurunan sesi saat libur adalah **perilaku pelanggan**, bukan kebijakan. Jeda karena libur bukan churn |

### Temuan utama
| Topik | Temuan |
|---|---|
| Skala | ~307 sesi/bulan. SD ~76% sesi, TK ~14%. Durasi hampir selalu 60 menit |
| Tren | Tumbuh dari ~200–270 sesi/bulan (pertengahan 2025) ke ~360–430. Lembah musiman mengikuti **kalender sekolah**: Jun 2025, Des 2025, Mar 2026, Jun–Jul 2026 |
| Hari & jam | Senin–Rabu paling sibuk; akhir pekan ~12%. Dua puncak: 13.00–16.00 dan 18.00; 17.00 hampir kosong. Makin tinggi jenjang, makin sore/malam jam lesnya |
| Mapel | Pra-sekolah/TK = Calistung; SD = Mengaji, Matematika, Muraja'ah, Bahasa Inggris; SMP = Matematika & Bahasa Inggris. Al-Qur'an adalah kelompok layanan terbesar. **Porsi Calistung menyusut tajam di paruh kedua 2026** (~6% di Sep 2026) |
| Retensi | Median murid yang berhenti: 3 bulan aktif; 43% berhenti dalam ≤ 2 bulan aktif. Masa rawan = 1–3 bulan pertama. Murid paling banyak berhenti di akhir semester/tahun ajaran (Des–Jan, Jun–Jul) |
| Tutor | 14 dari 35 tutor masih aktif. 5 tutor teratas memegang 37% sesi. Tutor aktif turun ke 12–14 di Agu–Sep 2026, sehingga beban naik ke **30,9 sesi/tutor** (Sep 2026), tertinggi selama periode data. Tutor baru langsung mendapat beban besar |
| Murid & sekolah | 10 murid (8%) = 33% sesi; semuanya SD, 9 dari 10 murid lama sejak awal pencatatan, 6 dari 10 belajar mengaji/muraja'ah. Top 5 sekolah: SCH06, SCH07, SCH04, SCH05, SCH03. **SCH06 (SD swasta) = 24 murid dan ±30% sesi**; 30 dari 56 sekolah hanya punya 1 murid. Nama sekolah tidak dipublikasikan |
| Faktor retensi (awal, n kecil) | Murid yang mulai di TK paling sering berhenti (70%). Swasta 69% vs negeri 45%, tetapi 28 dari 30 murid TK bersekolah swasta (*confounding*). Murid dari rekomendasi **Teman** lebih setia (44% berhenti) daripada **Instagram** (63%) |

### Studi kasus Ramadan 2026
Tanggal resmi: 1 Ramadan 19 Feb 2026, libur sekolah Idulfitri 16–27 Mar 2026, Idulfitri 21 Mar 2026 (sumber: sidang isbat Kemenag & SEB 3 Menteri tentang pembelajaran Ramadan 1447 H).

| Fase | Median sesi/minggu | Perubahan |
|---|---:|---:|
| 6 minggu sebelum Ramadan | 87 | |
| Ramadan, sekolah masuk | 69 | −21% |
| Libur sekolah Lebaran (2 minggu) | 8,5 | −90% |
| 6 minggu sesudah | 102 | +17% |

- Penurunan Maret 2026 sebagian besar disebabkan **2 minggu libur sekolah Lebaran**, bukan puasa sebulan penuh.
- Selama puasa, sesi malam (≥ 17.00) turun dari 24% ke 5%, dan sesi berpindah ke pagi/siang.
- Batasan: Ramadan baru teramati sekali (Ramadan 2025 terjadi sebelum data dimulai), dan efek libur sekolah tidak bisa dipisahkan dari efek Idulfitri.

### Dari EDA ke model
- EDA merekomendasikan **prediksi churn murid**: target sudah terdefinisi, dan nilai bisnisnya tinggi (peringatan dini).
- Rencana awal memakai fitur dari 2 bulan pertama setiap murid. Rencana ini **diganti** di notebook 03 dengan panel murid × bulan, karena format per murid hanya menyisakan ±40 murid.
- Pelajaran yang tetap dipakai: hindari *data leakage* (contoh: "pernah ganti tutor" berkorelasi dengan lama berlangganan hanya karena murid yang lama les punya lebih banyak kesempatan ganti tutor), pakai model sederhana, dan analisis jenjang bersama jenis sekolah karena saling tercampur.
- Kalau nanti membuat *forecasting*: data berupa 78 titik mingguan (bukan 17 bulanan). Fitur utama = **minggu libur sekolah**; Ramadan hanya sebagai fitur tambahan.
- Pertanyaan bisnis terbuka: kenapa murid TK baru semakin sedikit di 2026?
