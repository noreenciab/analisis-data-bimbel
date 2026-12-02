# models/

| File | Isi |
|---|---|
| `churn_model.joblib` | Model prediksi churn murid (regresi logistik), output `notebooks/03_model_churn.ipynb` |

## Isi file
`churn_model.joblib` adalah dictionary:

| Kunci | Isi |
|---|---|
| `model` | `sklearn.pipeline.Pipeline`: praproses (*standardize* fitur angka + *one-hot* fitur kategori) → `LogisticRegression(class_weight="balanced", C=0.1)` |
| `fitur` | Daftar 13 nama kolom yang dibutuhkan model, sesuai urutan |
| `ambang_hari` | 45: definisi churn (tidak ada sesi ≥ 45 hari) |
| `dilatih_sampai` | `"2026-07"`: bulan terakhir data latih |

## Cara memakai
```python
import joblib
import pandas as pd

paket = joblib.load("models/churn_model.joblib")
panel = pd.read_csv("data/processed/panel_churn.csv")

X = panel[panel.bulan == "2026-09"][paket["fitur"]].copy()
kolom_biner = ["murid_awal_data", "ganti_tutor", "akhir_semester"]
X[kolom_biner] = X[kolom_biner].astype(int)          # model dilatih dengan 0/1, bukan True/False
skor = paket["model"].predict_proba(X)[:, 1]
```
Fitur dibuat oleh fungsi `buat_panel()` di notebook 03. Untuk data baru, panel harus dibangun dengan cara yang sama.

## Hal yang perlu diperhatikan
- **Skor bukan peluang.** Model dilatih dengan kelas seimbang, jadi skor 0,8 ≠ "80% pasti berhenti". Pakai skor sebagai **urutan prioritas**.
- **Setara dengan aturan sederhana.** Di data uji, model ini tidak lebih akurat daripada mengurutkan murid berdasarkan "hari sejak sesi terakhir". Lihat [hasil di bawah](#hasil-data-uji-marjul-2026).
- **Versi library:** disimpan dengan scikit-learn 1.9.1. Versi lain mungkin memunculkan peringatan atau gagal memuat file.
- Dashboard (`app/`) **tidak** memuat file ini. Dashboard membaca hasil prediksi yang sudah disimpan sebagai CSV.

## Desain & hasil model

> Ringkasan keputusan di `notebooks/03_model_churn.ipynb` beserta alasannya. Hanya memakai ID anonim.

**Pertanyaan bisnis:** setiap akhir bulan, murid mana yang berisiko berhenti les?

### Bentuk data & label
| Keputusan | Alasan |
|---|---|
| **Panel murid × bulan aktif**, bukan satu baris per murid | Format per murid (fitur 2 bulan pertama) hanya menyisakan ±40 murid dan 3–14 churn. Panel memberi 614 baris berlabel, 99 murid, dan 95 churn, sekaligus sesuai cara model dipakai (daftar risiko setiap akhir bulan) |
| Label: sesi berikutnya ≥ **45 hari** setelah sesi terakhir bulan ini, atau tidak ada lagi | Konsisten dengan definisi churn di EDA. Ambang 60 hari diuji dan tidak memperbaiki model |
| Data dianggap **lengkap s.d. 21 Sep 2026** (30 hari sebelum ekspor) | Tutor melapor terlambat: 21% sesi dilaporkan > 14 hari kemudian, dan 99% masuk dalam 30 hari. Label hanya dibuat jika periode pengamatannya selesai sebelum tanggal ini, sehingga bulan berlabel terakhir = Juli 2026 |
| Panel dimulai Juni 2025 | Fitur "bulan lalu" butuh riwayat lengkap, dan April–Mei 2025 adalah awal pencatatan |
| Pra-sekolah digabung ke TK, SMA/Umum ke SMP | Kelompok sangat kecil membuat model mudah menyimpulkan dari 1–2 murid |

### Fitur
| Keputusan | Alasan |
|---|---|
| Setiap fitur hanya memakai sesi **s.d. akhir bulan itu** | Mencegah *data leakage*. Kolom agregat `dim_murid` (total sesi, sesi terakhir) sengaja tidak dipakai |
| Fitur kalender = `akhir_semester` (Juni/Desember) | Versi pertama ("libur dimulai ≤ 45 hari lagi") cacat: bernilai `False` di bulan Juni karena libur sudah dimulai sebelum akhir bulan. Fitur diganti, dan keputusan diambil dari *cross-validation* di data latih saja |
| `sumber_info` boleh dipakai | Diketahui sejak pendaftaran |

### Validasi
| Keputusan | Alasan |
|---|---|
| Split **berdasarkan waktu**: latih Jun 2025–Feb 2026, uji Mar–Jul 2026 | Model dipakai untuk memprediksi bulan mendatang. Split acak akan terlalu optimis |
| *Hyperparameter* dipilih dengan **GroupKFold per murid** di data latih | Baris milik satu murid tidak boleh tersebar di lipatan latih dan validasi |
| Metrik: ROC-AUC, PR-AUC, **presisi top-5 per bulan** + rentang 95% (*bootstrap per murid*) | Data tidak seimbang (~15% churn), jadi akurasi menyesatkan. Top-5 mencerminkan kapasitas owner menghubungi orang tua |
| Dibandingkan dengan baseline **acak** dan **aturan "hari tanpa sesi"** | Model baru berguna kalau mengalahkan cara sederhana |

### Hasil (data uji Mar–Jul 2026)
| | ROC-AUC | PR-AUC | Presisi top-5/bulan |
|---|---|---|---|
| Acak | 0,50 | 0,29 | 32% |
| Aturan: hari tanpa sesi | **0,86** | 0,59 | **68%** |
| Regresi logistik | 0,80 | **0,61** | 60% |
| Pohon keputusan | 0,77 | 0,43 | 48% |
| Random forest | 0,78 | 0,45 | 44% |

- **Model ML tidak mengalahkan aturan sederhana.** Regresi logistik setara dengan aturan (rentang ketidakpastian tumpang tindih). Pohon keputusan dan random forest *overfit*.
- Sinyal utama: **hari sejak sesi terakhir** dan **jumlah sesi bulan ini**. Saat akhir bulan, murid yang nantinya berhenti median-nya sudah 15 hari tidak les (murid yang bertahan: 2 hari). Peringatan muncul sekitar 30 hari sebelum churn terkonfirmasi.
- **28% churn tidak terdeteksi**, karena murid masih les dalam 7 hari terakhir sebelum berhenti.
- Label 60 hari tidak memperbaiki hasil, jadi **ambang 45 hari dipertahankan**.
- Model akhir = regresi logistik: akurasinya setara aturan sederhana, tetapi skornya menggabungkan beberapa sinyal dan bobotnya bisa dijelaskan.

### Catatan untuk pemakaian
- Daftar risiko realistis dibuat sekitar 3 minggu setelah akhir bulan, setelah laporan tutor masuk.
- Mencatat **alasan berhenti** akan membantu memahami churn yang tidak terdeteksi dari pola kehadiran.
