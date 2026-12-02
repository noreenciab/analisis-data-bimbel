"""Dashboard analisis bimbel privat home-visit (Sampit, 2025–2026).

Jalankan dari folder proyek:
    streamlit run app/streamlit_app.py

Dashboard hanya membaca file publik & anonim di data/processed/ (hasil notebook 01–03).
Tidak ada model yang dilatih ulang di sini.
"""
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"

st.set_page_config(page_title="Dashboard Bimbel Home-Visit", page_icon="📚", layout="wide")

# ---------------------------------------------------------------------------
# Konstanta (sama dengan notebook 02 & 03)
# ---------------------------------------------------------------------------
PALET = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
ABU = "#9c9c9c"
BIRU_SEKUENSIAL = ["#f4f9ff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
URUT_JENJANG = ["Pra-sekolah", "TK", "SD", "SMP", "SMA", "Umum"]
WARNA_JENJANG = {"SD": PALET[0], "TK": PALET[1], "SMP": PALET[2], "Pra-sekolah": PALET[3], "SMA": PALET[4], "Umum": ABU}
URUT_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
AMBANG_CHURN = 45
BULAN_LENGKAP = ("2025-05", "2026-09")          # April 2025 & Oktober 2026 tidak lengkap
LIBUR = pd.DataFrame([
    ("2025-06-20", "2025-07-13", "Libur kenaikan kelas"),
    ("2025-12-20", "2026-01-04", "Libur semester"),
    ("2026-02-19", "2026-03-29", "Ramadan & libur Lebaran"),
    ("2026-06-20", "2026-07-12", "Libur kenaikan kelas"),
], columns=["mulai", "selesai", "periode"]).assign(mulai=lambda d: pd.to_datetime(d.mulai),
                                                    selesai=lambda d: pd.to_datetime(d.selesai))
NAMA_FITUR = {
    "hari_sejak_sesi_terakhir": "Hari tanpa sesi", "sesi_bulan_ini": "Sesi bulan ini", "sesi_bulan_lalu": "Sesi bulan lalu",
    "perubahan_sesi": "Perubahan jumlah sesi", "lama_bulan": "Lama berlangganan", "porsi_malam": "Porsi sesi malam",
    "murid_awal_data": "Murid lama (sebelum Jun 2025)", "ganti_tutor": "Ganti tutor", "akhir_semester": "Bulan akhir semester",
    "jenjang_TK": "Jenjang TK", "jenjang_SD": "Jenjang SD", "jenjang_SMP/SMA": "Jenjang SMP/SMA",
    "jenis_sekolah_Negeri": "Sekolah negeri", "jenis_sekolah_Swasta": "Sekolah swasta",
    "jenis_sekolah_Tidak diketahui": "Sekolah tidak diketahui",
    "kelompok_mapel_Al-Qur'an": "Mapel Al-Qur'an", "kelompok_mapel_Calistung": "Mapel Calistung",
    "kelompok_mapel_Akademik": "Mapel akademik", "kelompok_mapel_Lainnya": "Mapel lainnya",
    "sumber_info_Instagram": "Daftar via Instagram", "sumber_info_Teman": "Daftar via teman",
    "sumber_info_Lainnya": "Daftar via keluarga/WA", "sumber_info_Tidak diketahui": "Sumber info tidak diketahui",
}
NAMA_BULAN = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun", 7: "Jul", 8: "Agu",
              9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}


LABEL_BULAN_ID = ("['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']"
                  "[month(datum.value)] + ' ' + year(datum.value)")


def sumbu_bulan():
    return alt.Axis(labelExpr=LABEL_BULAN_ID, labelAngle=0, tickCount="month", labelOverlap=True)


def angka(x, desimal=0):
    """Format angka gaya Indonesia: 5.305 / 0,61"""
    s = f"{x:,.{desimal}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def label_bulan(p):
    p = pd.Period(p, "M")
    return f"{NAMA_BULAN[p.month]} {p.year}"


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
@st.cache_data
def muat_data():
    sesi = pd.read_csv(DATA / "sesi_bersih.csv", parse_dates=["tanggal"])
    sesi["bulan"] = sesi["tanggal"].dt.to_period("M")
    sesi["bulan_ts"] = sesi["bulan"].dt.to_timestamp()
    murid = pd.read_csv(DATA / "dim_murid.csv", parse_dates=["sesi_pertama", "sesi_terakhir"])
    mapel = pd.read_csv(DATA / "dim_mapel.csv")
    metrik = pd.read_csv(DATA / "model_metrik.csv")
    prediksi = pd.read_csv(DATA / "model_prediksi_uji.csv")
    risiko = pd.read_csv(DATA / "risiko_churn_terbaru.csv")
    odds = pd.read_csv(DATA / "model_odds_ratio.csv")
    sekolah = pd.read_csv(DATA / "dim_sekolah.csv")          # hanya ID, jenjang, negeri/swasta (tanpa nama)
    return sesi, murid, mapel, metrik, prediksi, risiko, odds, sekolah


sesi, murid, mapel, metrik, prediksi, risiko, odds, dim_sekolah = muat_data()
AKHIR_DATA = sesi["tanggal"].max()


def tampilkan(chart):
    st.altair_chart(chart, width="stretch")


def lapisan_libur(mulai, selesai):
    lb = LIBUR[(LIBUR.selesai >= mulai) & (LIBUR.mulai <= selesai)]
    return alt.Chart(lb).mark_rect(color="#000000", opacity=0.06).encode(
        x="mulai:T", x2="selesai:T", tooltip=[alt.Tooltip("periode:N", title="Periode")])


def grafik_garis(df, kolom, judul, warna, mulai, selesai, tinggi=240):
    df = df.assign(label=df.bulan_ts.dt.to_period("M").map(label_bulan))
    # tooltip di encoding dasar -> garis & titik menampilkan tooltip yang sama
    dasar = alt.Chart(df).encode(
        x=alt.X("bulan_ts:T", title=None, axis=sumbu_bulan()),
        y=alt.Y(f"{kolom}:Q", title=None, scale=alt.Scale(zero=True)),
        tooltip=[alt.Tooltip("label:N", title="Bulan"), alt.Tooltip(f"{kolom}:Q", title=judul)])
    garis = dasar.mark_line(color=warna, strokeWidth=2)
    titik = dasar.mark_circle(color=warna, size=70, opacity=1)
    return (lapisan_libur(mulai, selesai) + garis + titik).properties(height=tinggi, title=judul)


# ---------------------------------------------------------------------------
# Header & filter
# ---------------------------------------------------------------------------
st.title("Analisis Bimbel Privat Home-Visit")
st.caption(
    f"Sampit, Kalimantan Tengah · {angka(len(sesi))} sesi les · {sesi.murid_id.nunique()} murid · "
    f"{sesi.loc[sesi.tutor_id != 'T00', 'tutor_id'].nunique()} tutor · Apr 2025 – Okt 2026. "
    "Semua murid, tutor, dan sekolah ditampilkan sebagai **ID anonim** (S001, T01, SCH01) demi privasi anak.")

with st.sidebar:
    st.header("Filter")
    opsi_bulan = [str(p) for p in pd.period_range(*BULAN_LENGKAP, freq="M")]
    rentang = st.select_slider("Periode", options=opsi_bulan, value=(opsi_bulan[0], opsi_bulan[-1]),
                               format_func=label_bulan)
    jenjang_ada = [j for j in URUT_JENJANG if j in set(sesi.jenjang)]
    pilih_jenjang = st.multiselect("Jenjang", jenjang_ada, default=jenjang_ada)
    st.caption("Filter berlaku untuk tab **Ringkasan**, **Pola layanan**, dan **Tutor & sekolah**. "
               "April 2025 dan Oktober 2026 tidak ditampilkan karena datanya tidak lengkap.")

mulai_f, selesai_f = pd.Period(rentang[0], "M"), pd.Period(rentang[1], "M")
f = sesi[sesi.bulan.between(mulai_f, selesai_f) & sesi.jenjang.isin(pilih_jenjang)]
if f.empty:
    st.warning("Tidak ada data untuk filter ini. Pilih minimal satu jenjang.")
    st.stop()
ts_mulai, ts_selesai = mulai_f.to_timestamp(), selesai_f.to_timestamp(how="end")

tab_ringkas, tab_pola, tab_retensi, tab_tutor, tab_churn, tab_tentang = st.tabs(
    ["Ringkasan", "Pola layanan", "Retensi murid", "Tutor & sekolah", "Risiko churn", "Tentang proyek"])

# ---------------------------------------------------------------------------
# Tab 1: Ringkasan
# ---------------------------------------------------------------------------
with tab_ringkas:
    n_bulan = f.bulan.nunique()
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total sesi", angka(len(f)))
    k2.metric("Rata-rata sesi per bulan", angka(len(f) / n_bulan))
    k3.metric("Total murid", f.murid_id.nunique(),
              help="Jumlah murid berbeda yang punya minimal satu sesi di periode terpilih. "
                   "Berbeda dari 'murid aktif per bulan' di grafik bawah, yang dihitung per bulan.")
    k4.metric("Total tutor", f.loc[f.tutor_id != "T00", "tutor_id"].nunique())

    bulanan = f.groupby("bulan_ts").agg(sesi=("murid_id", "size"), murid_aktif=("murid_id", "nunique")).reset_index()
    bulanan["sesi_per_murid"] = (bulanan.sesi / bulanan.murid_aktif).round(1)

    tampilkan(grafik_garis(bulanan, "sesi", "Jumlah sesi per bulan", PALET[0], ts_mulai, ts_selesai, 280))
    c1, c2 = st.columns(2)
    with c1:
        tampilkan(grafik_garis(bulanan, "murid_aktif", "Murid aktif per bulan", PALET[1], ts_mulai, ts_selesai))
        st.caption("**Murid aktif** = murid yang punya **minimal satu sesi les** di bulan tersebut. "
                   "Murid yang masih terdaftar tapi tidak les sama sekali bulan itu (misalnya sedang libur) tidak dihitung, "
                   "karena data hanya mencatat sesi yang terjadi.")
    with c2:
        tampilkan(grafik_garis(bulanan, "sesi_per_murid", "Rata-rata sesi per murid aktif", PALET[2], ts_mulai, ts_selesai))
        st.caption("Jumlah sesi bulan itu dibagi jumlah murid aktif. Angka ini menunjukkan seberapa sering "
                   "rata-rata murid les dalam sebulan (misalnya 8 ≈ dua kali seminggu).")
    st.caption("Area abu-abu = libur sekolah / Ramadan (arahkan kursor untuk melihat nama periodenya).")

    # --- proporsi murid per jenjang -----------------------------------------
    # Satu murid dihitung sekali, menurut jenjang di sesi terakhirnya dalam periode terpilih,
    # supaya total proporsi = 100% walaupun ada murid yang naik jenjang (mis. TK -> SD).
    jenjang_akhir = f.sort_values("tanggal").groupby("murid_id").jenjang.last()
    n_pindah = int((f.groupby("murid_id").jenjang.nunique() > 1).sum())
    pj = jenjang_akhir.value_counts().rename("murid").rename_axis("jenjang").reset_index()
    pj["porsi"] = pj.murid / pj.murid.sum()
    pj["porsi_sesi"] = pj.jenjang.map(f.jenjang.value_counts() / len(f)).fillna(0)
    pj["label"] = [f"{n} murid ({p:.0%})" for n, p in zip(pj.murid, pj.porsi)]
    urut_pj = [j for j in URUT_JENJANG if j in set(pj.jenjang)]

    c1, c2 = st.columns(2)
    with c1:
        dasar = alt.Chart(pj).encode(
            y=alt.Y("jenjang:N", sort=urut_pj, title=None),
            x=alt.X("murid:Q", title="jumlah murid", scale=alt.Scale(domain=[0, pj.murid.max() * 1.45])),
            tooltip=[alt.Tooltip("jenjang:N", title="Jenjang"), alt.Tooltip("murid:Q", title="Murid"),
                     alt.Tooltip("porsi:Q", title="Porsi murid", format=".0%"),
                     alt.Tooltip("porsi_sesi:Q", title="Porsi sesi", format=".0%")])
        bar = dasar.mark_bar(cornerRadiusEnd=3).encode(
            color=alt.Color("jenjang:N", scale=alt.Scale(domain=urut_pj, range=[WARNA_JENJANG[j] for j in urut_pj]),
                            legend=None))
        teks = dasar.mark_text(align="left", dx=5, fontSize=12, color="#191919").encode(text="label:N")
        tampilkan((bar + teks).properties(height=alt.Step(34), title="Proporsi murid per jenjang"))
        st.caption(f"Setiap murid dihitung **sekali**, menurut jenjang di sesi terakhirnya dalam periode terpilih. "
                   f"Ada {n_pindah} murid yang tercatat di lebih dari satu jenjang (misalnya naik dari TK ke SD), "
                   "dan mereka masuk ke jenjang terakhirnya.")
    with c2:
        st.markdown("**Murid vs sesi per jenjang**")
        tabel_pj = pj.set_index("jenjang").reindex(urut_pj)[["porsi", "porsi_sesi"]].mul(100).reset_index()
        st.dataframe(
            tabel_pj, hide_index=True, width="stretch",
            column_config={
                "jenjang": st.column_config.TextColumn("Jenjang"),
                "porsi": st.column_config.ProgressColumn("Porsi murid", min_value=0, max_value=100, format="%.0f%%"),
                "porsi_sesi": st.column_config.ProgressColumn("Porsi sesi", min_value=0, max_value=100, format="%.0f%%"),
            })
        st.caption("Jika porsi sesi lebih besar daripada porsi murid, murid jenjang itu rata-rata les lebih sering.")

    with st.expander("Temuan utama", expanded=True):
        st.markdown(
            "- **Volume aktivitas bimbel tumbuh** dari sekitar 200–270 sesi/bulan (pertengahan 2025) menjadi 360–430 sesi/bulan.\n"
            "- **Penurunan musiman mengikuti kalender sekolah.** Bimbel tidak punya libur resmi, "
            "orang tua sendiri yang menghentikan les sementara saat libur sekolah.\n"
            "- **Studi kasus Ramadan 2026:** saat puasa dengan sekolah tetap masuk, sesi per minggu turun 21%. "
            "Saat libur sekolah Lebaran (16–27 Mar), sesi turun **90%**. Penggerak utamanya adalah libur sekolah, bukan puasa.\n"
            "- Sekitar **76% sesi** adalah murid SD, dan durasi hampir selalu 60 menit.")

# ---------------------------------------------------------------------------
# Tab 2: Pola layanan
# ---------------------------------------------------------------------------
with tab_pola:
    hj = (f.dropna(subset=["jam_mulai_int"]).query("8 <= jam_mulai_int <= 20")
            .groupby(["hari", "jam_mulai_int"]).size().reset_index(name="sesi"))
    hj["jam"] = hj.jam_mulai_int.astype(int).map(lambda j: f"{j:02d}.00")
    dasar = alt.Chart(hj).encode(
        x=alt.X("jam:O", title="jam mulai", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("hari:N", sort=URUT_HARI, title=None),
        # tooltip di encoding dasar -> kotak & teks angka menampilkan tooltip yang sama
        tooltip=[alt.Tooltip("hari:N", title="Hari"), alt.Tooltip("jam:O", title="Jam"), alt.Tooltip("sesi:Q", title="Sesi")])
    kotak = dasar.mark_rect(cornerRadius=3, stroke="white", strokeWidth=2).encode(
        color=alt.Color("sesi:Q", scale=alt.Scale(range=BIRU_SEKUENSIAL), legend=alt.Legend(title="sesi")))
    teks = dasar.mark_text(fontSize=10).encode(
        text="sesi:Q",
        color=alt.condition(alt.datum.sesi > hj.sesi.max() * 0.55, alt.value("white"), alt.value("#191919")))
    tampilkan((kotak + teks).properties(height=280, title="Kapan les paling ramai? (hari × jam mulai)"))

    c1, c2 = st.columns(2)
    with c1:
        jj = [j for j in ["TK", "SD", "SMP"] if j in pilih_jenjang]
        if jj:
            dj = (f[f.jenjang.isin(jj)].dropna(subset=["jam_mulai_int"])
                    .groupby(["jenjang", "jam_mulai_int"]).size().rename("n").reset_index())
            dj["porsi"] = dj.n / dj.groupby("jenjang").n.transform("sum")
            dj = dj[dj.jam_mulai_int.between(8, 20)]
            garis = alt.Chart(dj).mark_line(point=alt.OverlayMarkDef(size=50), strokeWidth=2).encode(
                x=alt.X("jam_mulai_int:Q", title="jam mulai", scale=alt.Scale(domain=[8, 20]), axis=alt.Axis(tickMinStep=1)),
                y=alt.Y("porsi:Q", title="porsi sesi", axis=alt.Axis(format="%")),
                color=alt.Color("jenjang:N", sort=jj, scale=alt.Scale(domain=jj, range=[WARNA_JENJANG[j] for j in jj]),
                                legend=alt.Legend(title=None, orient="top")),
                tooltip=[alt.Tooltip("jenjang:N", title="Jenjang"), alt.Tooltip("jam_mulai_int:Q", title="Jam"),
                         alt.Tooltip("porsi:Q", title="Porsi", format=".0%")])
            tampilkan(garis.properties(height=300, title="Jam les menurut jenjang"))
    with c2:
        kj = f[f.kelompok_utama != "Tidak terkategori"].groupby(["jenjang", "kelompok_utama"]).size().rename("n").reset_index()
        kj["porsi"] = kj.n / kj.groupby("jenjang").n.transform("sum")
        urut_k = f.kelompok_utama.value_counts().index.drop("Tidak terkategori", errors="ignore").tolist()
        urut_j = [j for j in URUT_JENJANG if j in set(kj.jenjang) and j != "Umum"]
        kj = kj[kj.jenjang.isin(urut_j)]
        dasar = alt.Chart(kj).encode(
            x=alt.X("kelompok_utama:N", sort=urut_k, title=None,
                    axis=alt.Axis(labelAngle=-40, labelLimit=160, labelOverlap=False, labelAlign="right")),
            y=alt.Y("jenjang:N", sort=urut_j, title=None),
            tooltip=[alt.Tooltip("jenjang:N", title="Jenjang"), alt.Tooltip("kelompok_utama:N", title="Kelompok mapel"),
                     alt.Tooltip("porsi:Q", title="Porsi sesi", format=".0%"), alt.Tooltip("n:Q", title="Sesi")])
        kotak = dasar.mark_rect(cornerRadius=3, stroke="white", strokeWidth=2).encode(
            color=alt.Color("porsi:Q", scale=alt.Scale(range=BIRU_SEKUENSIAL, domain=[0, 1]), legend=None))
        teks = dasar.mark_text(fontSize=10).encode(
            text=alt.Text("porsi:Q", format=".0%"),
            color=alt.condition(alt.datum.porsi > 0.5, alt.value("white"), alt.value("#191919")))
        tampilkan((kotak + teks).properties(height=300, title="Mapel utama per jenjang (% sesi per baris)"))

    st.markdown(
        "**Temuan:** Senin–Rabu paling sibuk; jam puncak 13.00–16.00 dan 18.00 (jam 17.00 hampir kosong). "
        "TK les lebih awal, SMP sampai malam. Pra-sekolah/TK didominasi Calistung, SD paling beragam "
        "(Mengaji, Matematika, Bahasa), SMP didominasi Matematika dan Bahasa Inggris.")

# ---------------------------------------------------------------------------
# Tab 3: Retensi
# ---------------------------------------------------------------------------
with tab_retensi:
    m = murid.copy()
    m["hari_sejak_terakhir"] = (AKHIR_DATA - m.sesi_terakhir).dt.days
    m["status"] = np.where(m.hari_sejak_terakhir >= AMBANG_CHURN, "Berhenti", "Masih aktif")
    m["bulan_masuk"] = m.sesi_pertama.dt.to_period("M")
    berhenti = m[m.status == "Berhenti"]

    st.markdown(f"Murid dianggap **berhenti** jika tidak ada sesi selama **≥ {AMBANG_CHURN} hari** "
                "(dipilih dari analisis jeda antar-sesi: 95% jeda ≤ 13 hari).")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Murid berhenti", len(berhenti))
    k2.metric("Masih aktif", int((m.status == "Masih aktif").sum()))
    BANTU_BULAN_AKTIF = ("Bulan aktif = jumlah bulan kalender yang berbeda di mana murid punya minimal satu sesi. "
                         "Bulan tanpa sesi sama sekali (misalnya saat libur) tidak dihitung.")
    k3.metric("Median bulan aktif (yang berhenti)", int(berhenti.n_bulan_aktif.median()),
              help=BANTU_BULAN_AKTIF + " Median = nilai tengah, artinya separuh murid yang berhenti memiliki bulan aktif ≤ angka ini.")
    k4.metric("Berhenti dalam ≤ 2 bulan aktif", f"{(berhenti.n_bulan_aktif <= 2).mean():.0%}",
              help="Persentase murid berhenti yang hanya les di 1–2 bulan kalender. ")

    c1, c2 = st.columns(2)
    with c1:
        masuk = m.groupby("bulan_masuk").size().rename("Murid baru")
        keluar = berhenti.groupby(berhenti.sesi_terakhir.dt.to_period("M")).size().rename("Murid berhenti")
        arus = pd.concat([masuk, keluar], axis=1).fillna(0).loc["2025-06":"2026-09"].reset_index(names="bulan")
        arus["bulan_ts"] = arus.bulan.dt.to_timestamp()
        arus["label"] = arus.bulan.map(label_bulan)
        arus = arus.melt(id_vars=["bulan", "bulan_ts", "label"], var_name="arah", value_name="n")
        arus["nilai"] = np.where(arus.arah == "Murid berhenti", -arus.n, arus.n)
        bar = alt.Chart(arus).mark_bar(width=12, cornerRadius=2).encode(
            x=alt.X("bulan_ts:T", title=None, axis=sumbu_bulan()),
            y=alt.Y("nilai:Q", title="jumlah murid", axis=alt.Axis(labelExpr="abs(datum.value)")),
            color=alt.Color("arah:N", scale=alt.Scale(domain=["Murid baru", "Murid berhenti"], range=[PALET[0], PALET[1]]),
                            legend=alt.Legend(title=None, orient="top")),
            tooltip=[alt.Tooltip("label:N", title="Bulan"), alt.Tooltip("arah:N", title=" "),
                     alt.Tooltip("n:Q", title="Jumlah")])
        tampilkan(bar.properties(height=300, title="Murid baru vs murid berhenti per bulan"))
        st.caption("Bar 'berhenti' di bulan-bulan terakhir lebih pendek karena sebagian murid belum melewati 45 hari "
                   "tanpa sesi saat data berakhir.")
    with c2:
        tb = m.groupby(["n_bulan_aktif", "status"]).size().rename("murid").reset_index()
        bar = alt.Chart(tb).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, stroke="white", strokeWidth=1.5).encode(
            x=alt.X("n_bulan_aktif:O", title="jumlah bulan aktif", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("murid:Q", title="jumlah murid", stack=True),
            color=alt.Color("status:N", scale=alt.Scale(domain=["Berhenti", "Masih aktif"], range=[PALET[1], PALET[0]]),
                            legend=alt.Legend(title=None, orient="top")),
            order=alt.Order("status:N", sort="ascending"),
            tooltip=[alt.Tooltip("n_bulan_aktif:O", title="Bulan aktif"), alt.Tooltip("status:N", title="Status"),
                     alt.Tooltip("murid:Q", title="Murid")])
        tampilkan(bar.properties(height=300, title="Berapa lama murid bertahan?"))
        st.caption("**Bulan aktif** = jumlah bulan kalender yang berbeda di mana murid punya **minimal satu sesi**. "
                   "Bulan tidak harus berurutan. Contoh: murid yang les Januari, Februari, lalu libur sebulan penuh dan "
                   "kembali di April punya 3 bulan aktif, bukan 4. Satu sesi saja di sebuah bulan sudah dihitung "
                   "satu bulan aktif.")

    # kohort per kuartal
    aktif = sesi[["murid_id", "bulan"]].drop_duplicates().merge(m[["murid_id", "bulan_masuk"]], on="murid_id")
    aktif["bulan_ke"] = (aktif.bulan - aktif.bulan_masuk).apply(lambda d: d.n)
    aktif["kohort"] = aktif.bulan_masuk.dt.asfreq("Q").astype(str).str.replace("Q", " K")
    ukuran = aktif[aktif.bulan_ke == 0].groupby("kohort").murid_id.nunique()
    kohort = (aktif[aktif.bulan_ke <= 12].groupby(["kohort", "bulan_ke"]).murid_id.nunique()
                .div(ukuran, level="kohort").rename("retensi").reset_index())
    akhir_q = pd.Period(BULAN_LENGKAP[1], "M")
    kohort["maks"] = kohort.kohort.map(lambda k: (akhir_q - pd.Period(k.replace(" K", "Q"), "Q").asfreq("M", "end")).n)
    kohort = kohort[kohort.bulan_ke <= kohort.maks]
    kohort["label"] = kohort.kohort.map(lambda k: f"{k} (n={ukuran[k]})")
    dasar = alt.Chart(kohort).encode(
        x=alt.X("bulan_ke:O", title="bulan ke- (0 = bulan mulai)", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("label:N", title=None, sort=sorted(kohort.label.unique())),
        tooltip=[alt.Tooltip("kohort:N", title="Kohort"), alt.Tooltip("bulan_ke:O", title="Bulan ke-"),
                 alt.Tooltip("retensi:Q", title="Masih les", format=".0%")])
    kotak = dasar.mark_rect(cornerRadius=3, stroke="white", strokeWidth=2).encode(
        color=alt.Color("retensi:Q", scale=alt.Scale(range=BIRU_SEKUENSIAL, domain=[0, 1]), legend=None))
    teks = dasar.mark_text(fontSize=10).encode(
        text=alt.Text("retensi:Q", format=".0%"),
        color=alt.condition(alt.datum.retensi > 0.6, alt.value("white"), alt.value("#191919")))
    tampilkan((kotak + teks).properties(height=260, title="Retensi kohort: % murid yang masih les N bulan setelah mulai"))
    st.caption(
        "**Cara membaca:** setiap baris adalah satu **kohort**, yaitu murid yang sesi pertamanya jatuh di kuartal yang sama "
        "(K1 = Jan–Mar, K2 = Apr–Jun, K3 = Jul–Sep, K4 = Okt–Des). "
        "**Bulan ke-N** = N bulan kalender setelah bulan sesi pertama, dihitung berurutan termasuk bulan saat murid tidak les "
        "(bulan ke-0 = bulan mulai). Contoh: murid yang mulai Januari, bulan ke-3-nya adalah April. "
        "Ini berbeda dari **bulan aktif**, yang hanya menghitung bulan yang ada sesinya. "
        "Setiap kotak = % murid kohort itu yang punya minimal satu sesi di bulan ke-N. Persentase bisa **naik lagi** "
        "(misalnya 61% → 73%) karena murid yang libur sebulan lalu kembali les dihitung lagi. "
        "Kotak kosong = bulan yang belum terjadi saat data berakhir.")
    st.markdown(
        "**Temuan:** masa paling rawan adalah **1–3 bulan pertama**, dan murid paling banyak berhenti di akhir semester "
        "(Des–Jan, Jun–Jul). Kohort 2025 K2 terlihat paling setia karena banyak di antaranya kemungkinan murid lama yang "
        "sudah les sebelum pencatatan dimulai. Murid yang datang dari rekomendasi **Teman** lebih setia daripada murid dari "
        "**Instagram** (44% vs 63% berhenti; jumlah murid kecil).")

# ---------------------------------------------------------------------------
# Tab 4: Tutor & sekolah
# ---------------------------------------------------------------------------
with tab_tutor:
    st.markdown(
        "Layanan home-visit sepenuhnya bergantung pada tutor, dan bisnis yang bergantung pada sedikit tutor, murid, atau "
        "sekolah lebih rentan. Tab ini menjawab: **siapa tutor paling aktif, bagaimana beban kerjanya, seberapa terpusat "
        "sesinya, dan dari sekolah mana murid berasal.** Filter periode & jenjang di sidebar berlaku di sini.")

    # --- data tutor (T00 = tutor tidak diketahui, dikeluarkan) ---------------
    ft = f[f.tutor_id != "T00"]
    terakhir_t = sesi[sesi.tutor_id != "T00"].groupby("tutor_id").tanggal.max()      # status dari SELURUH data
    status_t = pd.Series(np.where((AKHIR_DATA - terakhir_t).dt.days >= AMBANG_CHURN, "Sudah tidak aktif", "Masih aktif"),
                         index=terakhir_t.index)
    pt = (ft.groupby("tutor_id").agg(sesi=("murid_id", "size"), murid=("murid_id", "nunique"),
                                     bulan_aktif=("bulan", "nunique"))
            .sort_values("sesi", ascending=False))
    pt["status"] = status_t.reindex(pt.index)
    pt["porsi"] = pt.sesi / pt.sesi.sum()
    tb = ft.groupby("bulan_ts").agg(tutor_aktif=("tutor_id", "nunique"), sesi=("murid_id", "size")).reset_index()
    tb["sesi_per_tutor"] = (tb.sesi / tb.tutor_aktif).round(1)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Tutor", len(pt), help="Tutor berbeda yang punya minimal satu sesi di periode & jenjang terpilih.")
    k2.metric("Masih aktif di akhir data", f"{(pt.status == 'Masih aktif').sum()} dari {len(pt)}",
              help=f"Masih aktif = ada sesi dalam {AMBANG_CHURN} hari terakhir sebelum akhir data "
                   f"({AKHIR_DATA:%d %b %Y}), aturan yang sama dengan murid. Dihitung dari seluruh data, bukan hanya "
                   "periode terpilih.")
    k3.metric("Porsi sesi 5 tutor teratas", f"{pt.porsi.head(5).sum():.0%}",
              help="Seberapa besar bimbel bergantung pada segelintir tutor.")
    if len(tb):
        akhir_tb = tb.iloc[-1]
        k4.metric(f"Sesi per tutor ({label_bulan(akhir_tb.bulan_ts.to_period('M'))})", angka(akhir_tb.sesi_per_tutor, 1),
                  delta=f"{akhir_tb.sesi_per_tutor - tb.sesi_per_tutor.median():+.1f} vs median".replace(".", ","),
                  delta_color="inverse",
                  help="Rata-rata sesi per tutor aktif di bulan terakhir periode terpilih, dibandingkan median "
                       "bulanan. Merah = beban lebih tinggi dari biasanya.")

    # --- tutor paling aktif --------------------------------------------------
    top_t = pt.head(15).reset_index()
    top_t["label"] = [f"{s} sesi · {m} murid · {b} bln" for s, m, b in zip(top_t.sesi, top_t.murid, top_t.bulan_aktif)]
    dasar = alt.Chart(top_t).encode(
        y=alt.Y("tutor_id:N", sort=list(top_t.tutor_id), title=None),
        x=alt.X("sesi:Q", title="jumlah sesi", scale=alt.Scale(domain=[0, top_t.sesi.max() * 1.45]),
                axis=alt.Axis(tickCount=8)),
        tooltip=[alt.Tooltip("tutor_id:N", title="Tutor"), alt.Tooltip("sesi:Q", title="Sesi"),
                 alt.Tooltip("murid:Q", title="Murid"), alt.Tooltip("bulan_aktif:Q", title="Bulan aktif"),
                 alt.Tooltip("porsi:Q", title="Porsi sesi", format=".0%"), alt.Tooltip("status:N", title="Status")])
    bar = dasar.mark_bar(cornerRadiusEnd=3).encode(
        color=alt.Color("status:N", scale=alt.Scale(domain=["Masih aktif", "Sudah tidak aktif"], range=[PALET[0], ABU]),
                        legend=alt.Legend(title=None, orient="top")))
    teks = dasar.mark_text(align="left", dx=5, fontSize=11, color="#191919").encode(text="label:N")
    tampilkan((bar + teks).properties(height=alt.Step(24), title="15 tutor dengan sesi terbanyak"))
    st.caption("**Bulan aktif** = jumlah bulan kalender yang ada sesinya. Abu-abu = tutor yang sudah tidak mengajar "
               f"≥ {AMBANG_CHURN} hari di akhir data.")

    # --- tutor aktif & beban per bulan ---------------------------------------
    c1, c2 = st.columns(2)
    with c1:
        tampilkan(grafik_garis(tb, "tutor_aktif", "Tutor aktif per bulan", PALET[6], ts_mulai, ts_selesai))
        st.caption("Tutor aktif = tutor yang punya minimal satu sesi di bulan tersebut.")
    with c2:
        tampilkan(grafik_garis(tb, "sesi_per_tutor", "Rata-rata sesi per tutor aktif", PALET[1], ts_mulai, ts_selesai))
        st.caption("Jumlah sesi dibagi jumlah tutor aktif. Kalau sesi naik tapi tutor tidak bertambah, beban per tutor naik.")

    # --- konsentrasi -----------------------------------------------------------
    st.subheader("Seberapa terpusat sesi pada sedikit tutor & murid?")
    sesi_murid = f.groupby("murid_id").size()
    kurva = []
    for nama, jumlah in [("Tutor", pt.sesi), ("Murid", sesi_murid)]:
        j = jumlah.sort_values(ascending=False).to_numpy()
        k = np.arange(1, len(j) + 1)
        kurva.append(pd.DataFrame({"x": np.r_[0, k / len(j)], "y": np.r_[0, np.cumsum(j) / j.sum()],
                                   "kelompok": f"{nama} ({len(j)})",
                                   "keterangan": ["titik awal"] + [f"{i} {nama.lower()} teratas" for i in k]}))
    kurva = pd.concat(kurva)
    dom_k = list(kurva.kelompok.unique())
    c1, c2 = st.columns([3, 2])
    with c1:
        garis = alt.Chart(kurva).mark_line(strokeWidth=2).encode(
            x=alt.X("x:Q", title="% tutor / murid (diurutkan dari sesi terbanyak)", axis=alt.Axis(format="%")),
            y=alt.Y("y:Q", title="% total sesi (kumulatif)", axis=alt.Axis(format="%")),
            color=alt.Color("kelompok:N", scale=alt.Scale(domain=dom_k, range=[PALET[6], PALET[0]]),
                            legend=alt.Legend(title=None, orient="top")),
            tooltip=[alt.Tooltip("keterangan:N", title=" "), alt.Tooltip("x:Q", title="% dari kelompok", format=".0%"),
                     alt.Tooltip("y:Q", title="% total sesi", format=".0%")])
        rata = alt.Chart(pd.DataFrame({"x": [0, 1], "y": [0, 1]})).mark_line(
            color=ABU, strokeDash=[4, 4], strokeWidth=1).encode(
            x="x:Q", y="y:Q", tooltip=alt.value("Merata sempurna: setiap tutor/murid memegang porsi sesi yang sama"))
        tampilkan((rata + garis).properties(height=320))
    with c2:
        def porsi_atas(jumlah, n):
            return jumlah.sort_values(ascending=False).head(n).sum() / jumlah.sum()
        n20 = max(1, round(len(sesi_murid) * 0.2))
        st.dataframe(pd.DataFrame({
            "Kelompok": ["1 tutor teratas", "5 tutor teratas", "10 tutor teratas", "10 murid teratas",
                         f"20% murid teratas ({n20} murid)"],
            "Porsi sesi": [100 * porsi_atas(pt.sesi, 1), 100 * porsi_atas(pt.sesi, 5), 100 * porsi_atas(pt.sesi, 10),
                           100 * porsi_atas(sesi_murid, 10), 100 * porsi_atas(sesi_murid, n20)]}),
            hide_index=True, width="stretch",
            column_config={"Porsi sesi": st.column_config.ProgressColumn("Porsi sesi", min_value=0, max_value=100,
                                                                         format="%.0f%%")})
        st.caption("Garis putus-putus di grafik = kondisi merata sempurna. Makin jauh kurva melengkung ke atas, "
                   "makin terpusat sesinya pada segelintir tutor/murid.")

    # --- asal sekolah ------------------------------------------------------------
    st.subheader("Asal sekolah murid")
    sk = (f.dropna(subset=["sekolah_id"]).groupby("sekolah_id")
            .agg(murid=("murid_id", "nunique"), sesi=("murid_id", "size"), tutor=("tutor_id", "nunique"))
            .join(dim_sekolah.set_index("sekolah_id")[["jenjang", "jenis_sekolah"]])
            .sort_values(["murid", "sesi"], ascending=False).reset_index())
    sk["porsi_sesi"] = sk.sesi / len(f)
    sk["nama_label"] = [f"{i} ({j}, {k})" for i, j, k in zip(sk.sekolah_id, sk.jenjang, sk.jenis_sekolah)]
    sk["label"] = [f"{m} murid · {angka(s)} sesi ({p:.0%})" for m, s, p in zip(sk.murid, sk.sesi, sk.porsi_sesi)]
    top_s = sk.head(10)
    urut_js = [j for j in URUT_JENJANG if j in set(top_s.jenjang)]
    c1, c2 = st.columns([3, 2])
    with c1:
        dasar = alt.Chart(top_s).encode(
            y=alt.Y("nama_label:N", sort=list(top_s.nama_label), title=None, axis=alt.Axis(labelLimit=200)),
            x=alt.X("murid:Q", title="jumlah murid", scale=alt.Scale(domain=[0, top_s.murid.max() * 1.6])),
            tooltip=[alt.Tooltip("sekolah_id:N", title="Sekolah"), alt.Tooltip("jenjang:N", title="Jenjang"),
                     alt.Tooltip("jenis_sekolah:N", title="Negeri/Swasta"), alt.Tooltip("murid:Q", title="Murid"),
                     alt.Tooltip("sesi:Q", title="Sesi"), alt.Tooltip("porsi_sesi:Q", title="Porsi sesi", format=".0%"),
                     alt.Tooltip("tutor:Q", title="Tutor yang mengajar")])
        bar = dasar.mark_bar(cornerRadiusEnd=3).encode(
            color=alt.Color("jenjang:N", scale=alt.Scale(domain=urut_js, range=[WARNA_JENJANG[j] for j in urut_js]),
                            legend=alt.Legend(title="Jenjang", orient="top")))
        teks = dasar.mark_text(align="left", dx=5, fontSize=11, color="#191919").encode(text="label:N")
        tampilkan((bar + teks).properties(height=alt.Step(26), title="10 sekolah asal murid terbanyak"))
    with c2:
        jenis = f.sort_values("tanggal").groupby("murid_id").jenis_sekolah.last()
        k1, k2 = st.columns(2)
        k1.metric("Sekolah", len(sk))
        k2.metric("Sekolah dengan 1 murid", int((sk.murid == 1).sum()))
        porsi_jenis = jenis.value_counts(normalize=True)
        k1.metric("Murid sekolah swasta", f"{porsi_jenis.get('Swasta', 0):.0%}")
        k2.metric("Murid sekolah negeri", f"{porsi_jenis.get('Negeri', 0):.0%}")
        st.caption(f"Porsi dihitung dari {jenis.notna().sum()} murid yang sekolahnya tercatat "
                   f"({jenis.isna().sum()} murid tidak pernah punya data sekolah), menurut sekolah terakhir "
                   "yang tercatat di periode terpilih.")
    st.caption("Nama sekolah **sengaja tidak ditampilkan**: nama sekolah ditambah kelas bisa membantu mengenali seorang "
               "anak. Sekolah hanya ditampilkan sebagai ID, jenjang, dan negeri/swasta. Murid yang pindah jenjang "
               "(misalnya TK → SD) bisa terhitung di dua sekolah. Jika jumlah murid sama, urutan ditentukan jumlah sesi.")

    with st.expander("Temuan utama (seluruh periode, semua jenjang)", expanded=True):
        st.markdown(
            "- **Pergantian tutor tinggi:** hanya 14 dari 35 tutor yang masih aktif di akhir data. Tutor paling banyak "
            "berhenti di akhir semester (Des 2025, Jul 2026), sama seperti pola murid.\n"
            "- **Beban per tutor naik tajam:** tutor aktif turun ke 12–14 di Agu–Sep 2026, saat sesi justru di puncak, "
            "sehingga beban mencapai **±31 sesi per tutor di September 2026** (biasanya ±15–25). Rekrutmen tutor layak "
            "jadi prioritas.\n"
            "- **Konsentrasi:** 5 tutor memegang 37% sesi, dan 10 murid (8%) menyumbang 33% sesi. Kehilangan satu tutor "
            "utama atau satu keluarga langganan langsung terasa di volume.\n"
            "- **Satu sekolah dominan:** SCH06 (SD swasta) menyumbang 24 murid dan ±30% sesi, kemungkinan karena "
            "rekomendasi dari mulut ke mulut di komunitas orang tuanya. Sebaliknya, 30 dari 56 sekolah hanya punya 1 murid.")

# ---------------------------------------------------------------------------
# Tab 5: Risiko churn
# ---------------------------------------------------------------------------
with tab_churn:
    st.markdown(
        "**Pertanyaan:** setiap akhir bulan, murid mana yang berisiko berhenti? Model dilatih dengan data Jun 2025 – Feb 2026 "
        "dan diuji pada Mar – Jul 2026, bulan-bulan yang belum pernah dilihat model.")

    st.subheader("Hasil: model ML tidak mengalahkan aturan sederhana")
    c1, c2 = st.columns([5, 3])
    with c1:
        tabel = metrik.copy()
        st.dataframe(
            tabel, hide_index=True, width="stretch",
            column_config={
                "model": st.column_config.TextColumn("Metode"),
                "ROC-AUC": st.column_config.NumberColumn(format="%.2f", help="0,5 = acak, 1 = sempurna"),
                "PR-AUC": st.column_config.NumberColumn(format="%.2f", help="Ketepatan daftar teratas; acak ≈ tingkat churn"),
                "Presisi top-5/bulan": st.column_config.ProgressColumn(
                    "Presisi top-5/bulan", min_value=0, max_value=1, format="percent",
                    help="Dari 5 murid dengan skor tertinggi tiap bulan, berapa persen yang benar-benar berhenti"),
                "ROC-AUC 95%": st.column_config.TextColumn("ROC 95%", help="Rentang ketidakpastian 95% (bootstrap per murid)"),
                "PR-AUC 95%": st.column_config.TextColumn("PR 95%", help="Rentang ketidakpastian 95% (bootstrap per murid)"),
            })
    with c2:
        st.markdown(
            "- Aturan **\"urutkan menurut hari tanpa sesi\"** dan **regresi logistik** setara. Rentang ketidakpastiannya saling tumpang tindih.\n"
            "- Pohon keputusan & random forest lebih buruk karena *overfitting* pada data kecil.\n"
            "- Murid yang nantinya berhenti biasanya **sudah ±15 hari tidak les** di akhir bulan. Peringatan muncul sekitar "
            "30 hari sebelum churn terkonfirmasi.\n"
            "- 28% churn tidak terdeteksi, karena murid berhenti tanpa absen dulu.")

    with st.expander("Apa saja metode yang dibandingkan?"):
        mt = metrik.set_index("model")
        acak, aturan = mt.loc["Acak (tanpa model)"], mt.loc["Aturan: hari tanpa sesi"]
        tingkat_churn = prediksi.churn.mean()
        n_bulan_uji = prediksi.bulan.nunique()
        st.markdown(f"""
Semua metode mengerjakan tugas yang sama: **setiap akhir bulan, mengurutkan murid aktif dari yang paling berisiko berhenti**.
Bedanya hanya pada cara memberi skor. Dua metode pertama adalah **patokan (*baseline*)**: cara paling sederhana yang
harus dikalahkan sebuah model supaya layak dipakai. Nantinya, pemilik bimbel akan menghubungi beberapa murid yang paling berisiko berhenti.

#### 1. Acak (tanpa model)
Setiap murid diberi **angka acak** antara 0 dan 1, lalu diurutkan berdasarkan angka itu. Ini seperti **mengundi** murid mana
yang dihubungi, tanpa melihat data apa pun.

- **Gunanya:** menunjukkan hasil yang didapat "hanya karena kebetulan". Metode yang skornya tidak jauh dari acak berarti
  tidak berguna.
- **Nilai teoretisnya:** ROC-AUC 0,5, sedangkan presisi dan PR-AUC sama dengan **tingkat churn** di data uji
  ({tingkat_churn:.0%}). Kalau murid dipilih secara acak, peluang terpilihnya murid yang memang akan berhenti
  ya sebesar tingkat churn.
- **Hasil di tabel:** ROC-AUC {angka(acak['ROC-AUC'], 2)}, PR-AUC {angka(acak['PR-AUC'], 2)}, presisi top-5
  {acak['Presisi top-5/bulan']:.0%}. Presisi dan PR-AUC-nya lebih tinggi dari teori karena ini hanya **satu kali undian**
  dengan sedikit data: periode uji hanya {n_bulan_uji} bulan × 5 murid = {n_bulan_uji * 5} pilihan, dan
  {round(acak['Presisi top-5/bulan'] * n_bulan_uji * 5)} di antaranya kebetulan murid yang berhenti (teorinya sekitar
  {round(tingkat_churn * n_bulan_uji * 5)}). Rentang ketidakpastian PR-AUC-nya ({acak['PR-AUC 95%'].replace('.', ',')})
  masih mencakup nilai teoretis {angka(tingkat_churn, 2)}. Jadi angka ini sebaiknya dibaca sebagai "hasil keberuntungan",
  bukan kemampuan.

#### 2. Aturan: hari tanpa sesi
Di akhir setiap bulan, hitung **sudah berapa hari sejak sesi terakhir** setiap murid, lalu urutkan dari yang paling lama.
Contoh: murid yang terakhir les tanggal 10 Juli punya 21 hari tanpa sesi pada 31 Juli, sehingga ia berada di atas murid
yang terakhir les tanggal 28 Juli (3 hari).

- **Tidak ada pelatihan, tidak ada fitur lain**: hanya satu angka yang bisa dihitung pemilik bimbel dari rekap laporan
  atau spreadsheet, tanpa *machine learning*.
- **Kenapa masuk akal:** churn jarang terjadi tiba-tiba. Biasanya murid mulai jarang les, lalu menghilang. Saat akhir
  bulan, murid yang nantinya berhenti median-nya **sudah ±15 hari tidak les**, sedangkan murid yang bertahan baru ±2 hari.
- **Hasilnya:** ROC-AUC {angka(aturan['ROC-AUC'], 2)}, presisi top-5 {aturan['Presisi top-5/bulan']:.0%}. Hasil ini
  **setara dengan regresi logistik**. Inilah temuan utama proyek: model ML tidak memberi tambahan akurasi yang meyakinkan
  di atas aturan sederhana ini.
- **Kelemahannya:** murid yang masih les di minggu terakhir bulan lalu tiba-tiba berhenti (misalnya orang tua memutuskan
  di akhir semester) mendapat skor rendah, sehingga tidak tertangkap.

#### 3–5. Model *machine learning*
Ketiganya dilatih dengan data Jun 2025 – Feb 2026, memakai 13 fitur (hari tanpa sesi, jumlah sesi bulan ini dan bulan
lalu, lama berlangganan, jenjang, jenis sekolah, kelompok mapel, sumber info pendaftaran, bulan akhir semester, dll.).

| Model | Cara kerja singkat | Hasil |
|---|---|---|
| **Regresi logistik** | Setiap fitur punya satu bobot; skor = gabungan berbobot semua fitur | Setara aturan sederhana; dipakai sebagai model akhir karena bobotnya bisa dijelaskan |
| **Pohon keputusan** | Serangkaian aturan "jika–maka" bertingkat (maksimal 3 tingkat) | Lebih buruk; terlalu kasar untuk data sekecil ini |
| **Random forest** | Gabungan 200 pohon keputusan yang hasilnya dirata-rata | Lebih buruk; terlalu fleksibel sehingga "menghafal" kebetulan di data latih (*overfitting*) |
""")

    with st.expander("Apa arti ROC, PR, ROC-AUC, dan PR-AUC?"):
        y_uji = prediksi.churn.to_numpy()
        n_uji, n_churn = len(y_uji), int(y_uji.sum())
        st.markdown(f"""
Model tidak langsung berkata "berhenti" atau "bertahan". Ia memberi **skor risiko** untuk setiap murid, lalu kita memilih
**batas (threshold)**: murid dengan skor di atas batas dianggap berisiko. Batas yang rendah menandai banyak murid
(banyak yang tertangkap, tapi banyak juga alarm palsu). Batas yang tinggi menandai sedikit murid (lebih tepat, tapi banyak
yang lolos). Kurva ROC dan PR menggambarkan **semua kemungkinan batas sekaligus**, sehingga kita bisa menilai model
tanpa harus memilih satu batas dulu.

Istilah dasarnya (di data uji: {n_uji} baris murid-bulan, {n_churn} di antaranya churn):

| Istilah | Pertanyaan yang dijawab |
|---|---|
| **Recall** (= *true positive rate*) | Dari semua murid yang **benar-benar berhenti**, berapa persen yang **tertangkap** model? |
| **Presisi** | Dari semua murid yang **ditandai berisiko**, berapa persen yang **benar-benar berhenti**? |
| ***False positive rate*** | Dari semua murid yang **bertahan**, berapa persen yang **salah ditandai** berisiko (alarm palsu)? |

- **Kurva ROC** (*Receiver Operating Characteristic*): recall (sumbu tegak) vs *false positive rate* (sumbu datar).
  Kurva yang menempel ke **pojok kiri atas** berarti model menangkap banyak murid churn dengan sedikit alarm palsu.
- **Kurva PR** (*Precision–Recall*): presisi (sumbu tegak) vs recall (sumbu datar). Kurva yang tetap **tinggi di kiri**
  berarti murid di urutan teratas daftar memang kebanyakan akan berhenti.
- **AUC** (*Area Under the Curve*) = **luas daerah di bawah kurva**, dari 0 sampai 1. Satu angka yang merangkum seluruh kurva.

| Metrik | Cara membaca | Nilai acak | Sempurna |
|---|---|---|---|
| **ROC-AUC** | Peluang model memberi skor lebih tinggi kepada murid yang berhenti daripada murid yang bertahan, jika keduanya dipilih acak | 0,5 | 1 |
| **PR-AUC** | Rata-rata ketepatan daftar "berisiko" di semua tingkat recall | ≈ tingkat churn ({n_churn / n_uji:.0%} di data uji) | 1 |

**Mengapa memakai keduanya?** Hanya sekitar {n_churn / n_uji:.0%} baris yang churn (data **tidak seimbang**). ROC-AUC bisa
terlihat bagus walaupun daftar teratasnya masih banyak alarm palsu, karena murid yang bertahan jumlahnya jauh lebih banyak.
PR-AUC lebih "jujur" untuk kasus seperti ini, karena langsung mengukur ketepatan daftar yang akan dibaca pemilik bimbel.

**Kolom ROC 95% dan PR 95%** adalah rentang ketidakpastian: kalau murid uji diambil ulang secara acak ratusan kali
(*bootstrap per murid*), 95% hasilnya jatuh di rentang itu. Rentang yang saling tumpang tindih berarti perbedaan antar-metode
belum bisa dipastikan nyata.
""")

        def kurva(y, skor):
            # titik-titik kurva ROC & PR untuk semua batas skor (tanpa scikit-learn)
            urut = np.argsort(-skor, kind="mergesort")
            y, skor = y[urut], skor[urut]
            ujung = np.r_[np.flatnonzero(np.diff(skor)), len(y) - 1]      # batas terakhir tiap nilai skor (menangani skor kembar)
            tp, fp = np.cumsum(y)[ujung], np.cumsum(1 - y)[ujung]
            recall, fpr, presisi = tp / y.sum(), fp / (1 - y).sum(), tp / (tp + fp)
            return np.r_[0, fpr], np.r_[0, recall], np.r_[0, recall], np.r_[1, presisi]

        data_roc, data_pr = [], []
        for nama, skor in [("Regresi logistik", prediksi.skor_model.to_numpy()),
                           ("Aturan: hari tanpa sesi", prediksi.hari_sejak_sesi_terakhir.to_numpy().astype(float))]:
            fpr, tpr, rec, pre = kurva(y_uji, skor)
            auc = np.trapezoid(tpr, fpr)
            data_roc.append(pd.DataFrame({"x": fpr, "y": tpr, "metode": f"{nama} (AUC {angka(auc, 2)})"}))
            data_pr.append(pd.DataFrame({"x": rec, "y": pre, "metode": nama}))
        # domain eksplisit: warna sama dengan bagian lain (regresi logistik = biru, aturan = kuning)
        dom_roc = [d.metode.iloc[0] for d in data_roc]
        dom_pr = [d.metode.iloc[0] for d in data_pr]
        data_roc, data_pr = pd.concat(data_roc), pd.concat(data_pr)
        legenda = alt.Legend(title=None, orient="bottom", direction="vertical", labelLimit=400)

        c1, c2 = st.columns(2)
        with c1:
            garis = alt.Chart(data_roc).mark_line(strokeWidth=2).encode(
                x=alt.X("x:Q", title="false positive rate (alarm palsu)", scale=alt.Scale(domain=[0, 1])),
                y=alt.Y("y:Q", title="recall (churn tertangkap)", scale=alt.Scale(domain=[0, 1])),
                color=alt.Color("metode:N", scale=alt.Scale(domain=dom_roc, range=[PALET[0], PALET[3]]), legend=legenda),
                tooltip=[alt.Tooltip("metode:N", title="Metode"),
                         alt.Tooltip("x:Q", title="Alarm palsu", format=".0%"),
                         alt.Tooltip("y:Q", title="Churn tertangkap", format=".0%")])
            acak = alt.Chart(pd.DataFrame({"x": [0, 1], "y": [0, 1]})).mark_line(
                color=ABU, strokeDash=[4, 4], strokeWidth=1).encode(
                x="x:Q", y="y:Q", tooltip=alt.value("Garis acak: ROC-AUC = 0,5"))
            tampilkan((acak + garis).properties(height=320, title="Kurva ROC (data uji)"))
            st.caption("Garis putus-putus = tebakan acak. Luas di bawah kurva = ROC-AUC.")
        with c2:
            garis = alt.Chart(data_pr).mark_line(strokeWidth=2, interpolate="step-after").encode(
                x=alt.X("x:Q", title="recall (churn tertangkap)", scale=alt.Scale(domain=[0, 1])),
                y=alt.Y("y:Q", title="presisi (ketepatan daftar)", scale=alt.Scale(domain=[0, 1])),
                color=alt.Color("metode:N", scale=alt.Scale(domain=dom_pr, range=[PALET[0], PALET[3]]), legend=legenda),
                tooltip=[alt.Tooltip("metode:N", title="Metode"),
                         alt.Tooltip("x:Q", title="Churn tertangkap", format=".0%"),
                         alt.Tooltip("y:Q", title="Presisi", format=".0%")])
            acak = alt.Chart(pd.DataFrame({"y": [n_churn / n_uji]})).mark_rule(
                color=ABU, strokeDash=[4, 4], strokeWidth=1).encode(
                y="y:Q", tooltip=alt.value(f"Garis acak: presisi = tingkat churn ({n_churn / n_uji:.0%})"))
            tampilkan((acak + garis).properties(height=320, title="Kurva PR (data uji)"))
            st.caption("Garis putus-putus = tebakan acak (presisi = tingkat churn). Luas di bawah kurva ≈ PR-AUC. "
                       "Perhatikan bentuknya: regresi logistik **100% tepat di urutan paling atas** (sampai ±30% churn "
                       "tertangkap), sedangkan aturan sederhana sedikit lebih baik kalau ingin menangkap lebih banyak murid. "
                       "Karena itu PR-AUC keduanya hampir sama.")

    st.divider()
    st.subheader("Coba sendiri: prediksi vs kenyataan")
    st.caption("Pilih bulan di periode uji. Daftar disusun hanya dari informasi sampai akhir bulan itu, "
               "lalu dibandingkan dengan apa yang benar-benar terjadi.")
    c1, c2, c3 = st.columns(3)
    bulan_uji = sorted(prediksi.bulan.unique())
    pb = c1.selectbox("Bulan", bulan_uji, index=len(bulan_uji) - 1, format_func=label_bulan)
    metode = c2.radio("Urutkan murid menurut kolom", ["Skor model (regresi logistik)", "Hari tanpa sesi (aturan sederhana)"])
    top_n = c3.slider("Jumlah murid yang dihubungi", 3, 10, 5)

    d = prediksi[prediksi.bulan == pb].copy()
    kunci = "skor_model" if metode.startswith("Skor") else "hari_sejak_sesi_terakhir"
    d = d.sort_values([kunci, "skor_model"], ascending=False).reset_index(drop=True)
    d["Peringkat"] = d.index + 1
    d["Kenyataan"] = np.where(d.churn == 1, "Berhenti", "Bertahan")
    atas = d.head(top_n)
    tepat = int(atas.churn.sum())
    total_churn = int(d.churn.sum())
    k1, k2, k3 = st.columns([1, 2, 2])     # label k2 & k3 panjang, jadi diberi ruang lebih
    k1.metric("Murid aktif bulan ini", len(d))
    k2.metric(f"Dari {top_n} di daftar, berapa yang memang berhenti?", f"{tepat} dari {top_n}",
              help=f"Kalau owner menghubungi {top_n} murid teratas, sebanyak ini yang ternyata benar-benar berhenti setelah "
                   "bulan itu. Makin tinggi, makin sedikit waktu terbuang untuk murid yang sebenarnya akan bertahan. "
                   "Istilah teknisnya: **presisi**.")
    k3.metric("Dari semua yang berhenti, berapa yang masuk daftar?",
              f"{tepat} dari {total_churn}" if total_churn else "tidak ada yang berhenti",
              help="Dari semua murid yang benar-benar berhenti setelah bulan itu, sebanyak ini yang sempat masuk daftar "
                   "(sehingga masih bisa dihubungi). Sisanya lolos, dan tercantum di bawah tabel. Istilah teknisnya: **recall**.")

    kolom = {"Peringkat": st.column_config.NumberColumn("#", width="small"),
             "murid_id": st.column_config.TextColumn("Murid"),
             "skor_model": st.column_config.ProgressColumn("Skor model", min_value=0, max_value=1, format="%.2f"),
             "hari_sejak_sesi_terakhir": st.column_config.NumberColumn("Hari tanpa sesi"),
             "sesi_bulan_ini": st.column_config.NumberColumn("Sesi bulan ini"),
             "jenjang": st.column_config.TextColumn("Jenjang"),
             "Kenyataan": st.column_config.TextColumn("Kenyataan")}
    st.dataframe(
        atas[list(kolom)].style.map(lambda v: "color: #c0392b; font-weight: 600" if v == "Berhenti" else "", subset=["Kenyataan"]),
        hide_index=True, width="stretch", column_config=kolom)
    lolos = d[(d.churn == 1) & (d.Peringkat > top_n)]
    if len(lolos):
        st.caption(f"Murid yang berhenti tapi **tidak** masuk daftar: {', '.join(lolos.murid_id)} "
                   f"(peringkat {', '.join(map(str, lolos.Peringkat))}).")

    st.divider()
    st.subheader("Daftar murid aktif yang paling berisiko berhenti, per September 2026")
    st.caption("Skor dari model akhir (dilatih s.d. Jul 2026). Skor **bukan peluang**, tapi urutan prioritas. "
               "Sesi 22–30 Sep mungkin sebagian belum dilaporkan saat data diekspor.")
    st.dataframe(
        risiko[["peringkat", "murid_id", "skor_risiko", "hari_sejak_sesi_terakhir", "sesi_bulan_ini",
                "sesi_bulan_lalu", "lama_bulan", "jenjang", "kelompok_mapel"]],
        hide_index=True, width="stretch", height=390,
        column_config={
            "peringkat": st.column_config.NumberColumn("#", width="small"),
            "murid_id": st.column_config.TextColumn("Murid"),
            "skor_risiko": st.column_config.ProgressColumn("Skor risiko", min_value=0, max_value=1, format="%.2f"),
            "hari_sejak_sesi_terakhir": st.column_config.NumberColumn("Hari tanpa sesi", width="small"),
            "sesi_bulan_ini": st.column_config.NumberColumn("Sesi Sep", width="small"),
            "sesi_bulan_lalu": st.column_config.NumberColumn("Sesi Agu", width="small"),
            "lama_bulan": st.column_config.NumberColumn("Lama (bln)", width="small"),
            "jenjang": st.column_config.TextColumn("Jenjang"),
            "kelompok_mapel": st.column_config.TextColumn("Mapel"),
        })
    st.divider()
    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Apa yang dipelajari model?")
        o = odds.copy()
        o["arah"] = np.where(o.odds_ratio > 1, "menaikkan risiko", "menurunkan risiko")
        o["fitur"] = o.fitur.map(NAMA_FITUR).fillna(o.fitur)
        o["satu"] = 1.0
        o = o[(o.odds_ratio / 1).sub(1).abs() >= 0.10]      # tampilkan hanya fitur dengan efek >= 10%
        bar = alt.Chart(o).mark_bar(cornerRadius=2).encode(
            y=alt.Y("fitur:N", sort=alt.EncodingSortField("odds_ratio", order="descending"), title=None,
                    axis=alt.Axis(labelLimit=220, labelOverlap=False)),
            x=alt.X("odds_ratio:Q", title="odds ratio (skala log)",
                    scale=alt.Scale(type="log", domain=[0.5, 2.5], nice=False, clamp=True),
                    axis=alt.Axis(values=[0.5, 0.75, 1, 1.5, 2, 2.5], format=".2~f")),
            x2="satu:Q",
            color=alt.Color("arah:N", scale=alt.Scale(domain=["menaikkan risiko", "menurunkan risiko"],
                                                      range=[PALET[7], PALET[0]]),
                            legend=alt.Legend(title=None, orient="bottom", direction="vertical")),
            tooltip=[alt.Tooltip("fitur:N", title="Fitur"), alt.Tooltip("odds_ratio:Q", title="Odds ratio", format=".2f")])
        garis = alt.Chart(pd.DataFrame({"x": [1]})).mark_rule(color="#666666").encode(
            x="x:Q", tooltip=alt.value("Odds ratio = 1: tidak ada efek"))
        tampilkan((bar + garis).properties(height=alt.Step(24)))
    with c2:
        st.markdown(
            "**Cara membaca:** angka di atas 1 berarti fitur itu **menaikkan** risiko churn, di bawah 1 **menurunkan**. "
            "Untuk fitur angka, nilainya per kenaikan 1 simpangan baku.\n\n"
            "- Sinyal terkuat: **hari tanpa sesi** (×2,2) dan **sesi bulan ini** (×0,6).\n"
            "- Murid TK dan murid dari Instagram sedikit lebih berisiko; murid dari rekomendasi teman lebih setia.\n"
            "- Ini hubungan statistik, **bukan sebab-akibat**. Contohnya, \"ganti tutor\" menurunkan risiko kemungkinan karena "
            "murid yang aktif lebih sering mendapat tutor tambahan.\n\n"
            "Fitur dengan efek < 10% tidak ditampilkan.")

# ---------------------------------------------------------------------------
# Tab 6: Tentang
# ---------------------------------------------------------------------------
with tab_tentang:
    st.markdown(f"""
### Tentang proyek
Proyek portofolio data science dari data operasional nyata sebuah bimbel privat home-visit di Sampit, Kalimantan Tengah.
Datanya adalah laporan sesi les yang diisi tutor lewat Google Form dan rekap tagihan (Apr 2025 – Okt 2026).

| Tahap | Isi |
|---|---|
| **1. Data cleaning** | >2.700 variasi teks mapel → 24 mapel resmi; tanggal tertukar akibat *locale*; nama tidak konsisten → ID anonim stabil; 152 variasi nama sekolah → 56 |
| **2. EDA** | tren & musim, pola hari/jam, mapel per jenjang, retensi & kohort, studi kasus Ramadan, profil tutor & asal sekolah |
| **3. Model churn** | panel murid × bulan, split berbasis waktu, GroupKFold, perbandingan dengan baseline, bootstrap per murid |
| **4. Dashboard** | halaman ini (Streamlit + Altair), hanya membaca file hasil |

### Keputusan metodologi penting
- **Definisi churn:** ≥ {AMBANG_CHURN} hari tanpa sesi, diuji sensitivitasnya terhadap 30/60/90 hari.
- **Tanpa kebocoran data:** fitur model hanya memakai informasi sampai akhir bulan prediksi.
- **Laporan terlambat:** tutor melapor hingga 30 hari setelah sesi, sehingga data dianggap lengkap s.d. 21 Sep 2026.
- **Jujur terhadap baseline:** model ML dibandingkan dengan aturan sederhana, dan hasilnya setara.

### Keterbatasan
- Data hanya mencatat sesi yang **terjadi**. Tidak ada data pembatalan, absen, atau alasan berhenti.
- Jumlah murid kecil (122), sehingga semua angka retensi dan model memiliki ketidakpastian yang lebar.
- Kalender libur sekolah memakai perkiraan kalender nasional.

### Privasi
Data berisi nama anak di bawah umur. Data mentah dan pemetaan nama ↔ ID **tidak dipublikasikan**.
Dashboard ini hanya memakai ID anonim (`S001`, `T01`, `SCH01`).
""")
