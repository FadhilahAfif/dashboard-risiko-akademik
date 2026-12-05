import streamlit as st
from dashboard import ui, metrics, charts

manifest = ui.page_context()
gold = ui.table("gold_students", manifest)
modules, periods = ui.oulad_filters(gold, manifest)
selected = metrics.filter_oulad(gold, modules, periods)
summary = metrics.overview_metrics(selected)
st.title("Risiko akademik mahasiswa")
st.caption("OULAD · Hasil historis dan aktivitas belajar · " + (", ".join(periods) if periods else "Tidak ada periode dipilih"))
st.divider()
cols = st.columns(4)
cols[0].metric("Catatan akademik", ui.number(summary["academic_records"]))
cols[0].caption("Mahasiswa × mata kuliah × periode")
cols[1].metric("Mahasiswa unik", ui.number(summary["unique_students"]))
cols[1].caption("Dihitung ulang pada pilihan ini")
cols[2].metric("Hasil akhir berisiko", ui.percent(summary["risk_rate"]))
cols[2].caption(f"{ui.number(summary['risk_count'])} catatan Fail / Withdrawn")
cols[3].metric("Memiliki aktivitas LMS", ui.percent(summary["lms_coverage"]))
cols[3].caption("Berdasarkan pengamatan hingga hari ke-90")
st.divider()
if selected.empty:
    st.info("Tidak ada catatan untuk pilihan ini. Pilih mata kuliah/periode atau reset filter di sidebar.")
else:
    risk = metrics.risk_by_module(selected)
    scores = metrics.valid_assessment_scores(selected)
    weekly = metrics.filter_oulad(ui.table("weekly_activity", manifest), modules, periods)
    st.subheader("Aktivitas dan hasil akhir")
    left, right = st.columns([1.3, 1], gap="medium")
    with left:
        if weekly.empty:
            st.info("Tidak tersedia log mingguan untuk pilihan ini.")
        else:
            ui.plot(charts.weekly_activity_chart(metrics.weekly_trend(weekly)), "g1")
            st.caption("Rata-rata dihitung dari mahasiswa aktif unik pada tiap minggu/status. Data setelah hari ke-90 hanya untuk analisis deskriptif.")
    with right:
        ui.plot(charts.outcome_chart(selected), "outcomes")
    st.subheader("Di mana risiko terkonsentrasi?")
    left, right = st.columns(2, gap="medium")
    with left:
        ui.plot(charts.risk_chart(risk), "g2")
    with right:
        ui.plot(charts.period_risk_chart(metrics.risk_by_period(selected)), "period_risk")
        st.caption("Sel kosong berarti tidak ada catatan, bukan risiko 0%.")
        st.caption("Risiko aktual = Fail atau Withdrawn ÷ seluruh catatan mata kuliah dalam filter.")
    st.subheader("Bagaimana sebaran nilainya?")
    left, right = st.columns(2, gap="medium")
    if scores.empty:
        st.info("Belum ada nilai asesmen valid pada pilihan ini; distribusi nilai tidak tersedia.")
    else:
        with left:
            ui.plot(charts.score_histogram(scores), "g3")
        with right:
            ui.plot(charts.score_boxplot(scores), "g4")
    st.caption(f"{ui.number(summary['missing_score_count'])} catatan belum memiliki nilai. Penanda kosong dikeluarkan dari distribusi; nilai 0 tetap dihitung.")
    highest = risk.sort_values(["pct_at_risk", "code_module"], ascending=[False, True]).iloc[0]
    st.subheader("Temuan pada pilihan ini")
    st.write(f"Mata kuliah {highest.code_module} memiliki proporsi risiko aktual tertinggi: {ui.percent(highest.pct_at_risk)}, dari {ui.number(highest.n_records)} catatan. Tinjau pola aktivitas dan asesmennya bersama dosen wali sebelum menentukan bentuk bantuan.")
    st.caption("Perbandingan ini bersifat deskriptif dan tidak membuktikan penyebab risiko.")
ui.source_details(manifest, selected)
