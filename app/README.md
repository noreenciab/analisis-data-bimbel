# app/: Dashboard Streamlit

Dashboard interaktif untuk menjelajahi hasil analisis dan model churn.

**Versi online:** https://dashboard-data-bimbel.streamlit.app/

```bash
# dari folder utama proyek
pip install -r app/requirements.txt
streamlit run app/streamlit_app.py
```
Lalu buka `http://localhost:8501`.

## Isi
| Tab | Isi |
|---|---|
| **Ringkasan** | KPI, tren bulanan (sesi, murid aktif, sesi per murid) dengan arsiran libur sekolah/Ramadan, proporsi murid per jenjang |
| **Pola layanan** | Heatmap hari × jam, jam les per jenjang, mapel utama per jenjang |
| **Retensi murid** | Murid baru vs berhenti per bulan, lama bertahan (bulan aktif), heatmap kohort |
| **Tutor & sekolah** | Tutor paling aktif (masih aktif vs berhenti), tutor aktif & beban per tutor per bulan, kurva konsentrasi sesi, 10 sekolah asal murid (ID saja), porsi negeri vs swasta |
| **Risiko churn** | Perbandingan metode, penjelasan ROC/PR, kurva ROC & PR, simulasi "prediksi vs kenyataan" per bulan uji, daftar risiko September 2026, odds ratio |
| **Tentang proyek** | Tahapan, keputusan metodologi, keterbatasan, privasi |

Filter **periode** dan **jenjang** di sidebar berlaku untuk tab Ringkasan, Pola layanan, dan Tutor & sekolah.

## Desain
- **Tidak melatih model.** Dashboard hanya membaca CSV di `data/processed/` (output notebook 01 & 03), sehingga ringan dan tidak bergantung pada scikit-learn. Kurva ROC/PR dihitung ulang dengan numpy.
- **Hanya ID anonim** yang ditampilkan.
- Tema warna ada di [`.streamlit/config.toml`](../.streamlit/config.toml). Palet grafik sama dengan notebook.

## File
| File | Isi |
|---|---|
| `streamlit_app.py` | Seluruh aplikasi (satu file) |
| `requirements.txt` | Dependensi ringan khusus dashboard: streamlit, pandas, numpy, altair. **Versi dikunci (`==`)** ke versi yang sudah diuji; naikkan versinya dengan sengaja, lalu uji lokal sebelum push |
| `screenshots/` | Screenshot dashboard untuk README utama (diambil manual, perbarui jika tampilan berubah) |

## Memperbarui data
Jalankan ulang `notebooks/03_model_churn.ipynb`. Notebook itu menulis ulang `model_metrik.csv`, `model_prediksi_uji.csv`, `model_odds_ratio.csv`, dan `risiko_churn_terbaru.csv`. Dashboard otomatis memakai versi terbaru setelah halaman di-refresh (data di-*cache*; klik **Rerun** atau mulai ulang Streamlit jika perlu).

## Hosting (Streamlit Community Cloud)
1. Push repo ke GitHub (pastikan `data/raw/` dan `data/private/` tidak ikut, sudah diatur di `.gitignore`).
2. Di [share.streamlit.io](https://share.streamlit.io), pilih repo, lalu isi **Main file path**: `app/streamlit_app.py`.
3. Streamlit Cloud otomatis memakai `app/requirements.txt` (dicari di folder file utama terlebih dulu).
4. Di **Advanced settings**, pilih Python 3.13.

Setiap push ke branch `main` otomatis memperbarui dashboard online.
