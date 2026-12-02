# reports/

[`laporan_temuan_eda.md`](laporan_temuan_eda.md) adalah **laporan temuan EDA untuk pemilik bimbel**: bahasa sehari-hari, 13 grafik, dan tabel rekomendasi. Teksnya ditulis manual (tidak dibuat ulang oleh notebook), jadi perbarui jika angka di notebook 02 berubah.

`figures/` berisi semua grafik dari notebook 02 dan 03. Grafik dibuat ulang setiap kali notebook dijalankan, jadi **jangan diedit manual**. Semua grafik hanya memakai data anonim.

## Indeks grafik

### Notebook 02: EDA
| File | Isi | Bagian |
|---|---|---|
| `01_jenjang_durasi.png` | Sesi per jenjang & distribusi durasi | §2 |
| `02_tren_bulanan.png` | Sesi, murid aktif, dan sesi per murid per bulan + periode libur | §3 |
| `03_tren_mingguan.png` | Sesi per minggu + rata-rata bergerak 4 minggu | §3.1 |
| `03b_ramadan_harian.png` | Sesi harian di sekitar Ramadan & libur Lebaran 2026 | §3.2 |
| `04_hari_jam.png` | Sesi per hari & per jam mulai | §4 |
| `05_heatmap_hari_jam.png` | Heatmap hari × jam mulai | §4 |
| `06_jam_per_jenjang.png` | Distribusi jam mulai per jenjang | §4 |
| `07_kelompok_per_jenjang.png` | Kelompok mapel utama per jenjang | §5 |
| `08_top_mapel_jenjang.png` | 8 mapel teratas untuk TK, SD, SMP | §5 |
| `09_komposisi_mapel_bulanan.png` | Komposisi kelompok mapel per bulan | §5.1 |
| `10_jeda_antar_sesi.png` | Distribusi jeda antar-sesi (dasar ambang churn 45 hari) | §6.1 |
| `10b_sensitivitas_ambang.png` | Murid berhenti & "alarm palsu" untuk ambang 14–120 hari | §6.1.1 |
| `11_murid_baru_berhenti.png` | Murid baru vs berhenti per bulan | §6.2 |
| `12_bulan_aktif.png` | Distribusi jumlah bulan aktif per murid | §6.3 |
| `13_kohort.png` | Heatmap retensi kohort per kuartal | §6.4 |
| `14_sumber_info.png` | Kanal pendaftaran murid baru | §6.6 |
| `15_tutor_teraktif.png` | 15 tutor dengan sesi terbanyak (masih aktif vs sudah tidak aktif) | §7.1 |
| `16_tutor_bulanan.png` | Tutor aktif & rata-rata sesi per tutor per bulan | §7.2 |
| `17_konsentrasi.png` | Kurva konsentrasi sesi pada tutor & murid | §7.3 |
| `18_sekolah_teratas.png` | 10 sekolah asal murid terbanyak (ID anonim) | §7.5 |

### Notebook 03: Model churn
| File | Isi | Bagian |
|---|---|---|
| `19_keterlambatan_laporan.png` | Sesi per minggu menjelang akhir data (laporan belum lengkap) | §1.1 |
| `20_churn_per_bulan.png` | Tingkat churn per bulan di panel | §2.3 |
| `21_fitur_vs_churn.png` | Tingkat churn menurut fitur | §3 |
| `22_hasil_model.png` | Kurva presisi–recall & presisi top-5 per metode | §7.1 |
| `23_odds_ratio.png` | Odds ratio regresi logistik | §8.1 |
| `24_permutation_importance.png` | *Permutation importance* (regresi logistik & random forest) | §8.2 |
| `25_pohon_keputusan.png` | Diagram pohon keputusan | §8.3 |

