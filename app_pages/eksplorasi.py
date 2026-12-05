import streamlit as st
from dashboard import ui, metrics, charts

manifest = ui.page_context()
st.title("Eksplorasi data")
st.caption("Kualitas data dan analisis pendukung dari tiga populasi yang berbeda.")
source = st.radio("Sumber analisis", ["OULAD", "UCI", "Helpdesk"], horizontal=True, key="source_choice")
if source == "OULAD":
    gold = ui.table("gold_students", manifest)
    modules, periods = ui.oulad_filters(gold, manifest)
    selected = metrics.filter_oulad(gold, modules, periods)
    summary = metrics.overview_metrics(selected)
    a, b = st.columns(2)
    a.metric("Catatan akademik", ui.number(len(selected)))
    b.metric("Belum memiliki nilai", ui.number(summary["missing_score_count"]))
    if selected.empty:
        st.info("Tidak ada catatan untuk pilihan filter ini.")
    else:
        left, right = st.columns(2, gap="medium")
        with left:
            ui.plot(charts.coverage_chart(metrics.coverage_by_module(selected)), "g5")
        with right:
            ui.plot(charts.credit_boxplot(selected), "credits")
            st.caption("Kredit OULAD mengikuti sumber; bukan konversi SKS Indonesia.")
        attributes = {key: label.replace("<br>", " ") for key, label in charts.ATTRIBUTES.items()}
        attribute = st.selectbox("Kelompok pembanding", list(attributes), format_func=attributes.get, key="eda_group")
        left, right = st.columns(2, gap="medium")
        with left:
            subgroup = metrics.risk_by_group(selected, attribute)
            ui.plot(charts.subgroup_risk_chart(subgroup, attribute), "subgroup_risk")
        with right:
            st.markdown("**Ukuran subkelompok**")
            st.dataframe(subgroup.rename(columns={attribute: "Kelompok", "n_records": "Catatan", "n_at_risk": "Berisiko", "pct_at_risk": "Risiko (%)"}).round(1), hide_index=True, width="stretch")
            st.caption("A = tidak melaporkan disabilitas; B = melaporkan disabilitas. Kode kelompok lainnya mengikuti sumber. Perbandingan ini bersifat deskriptif.")
        with st.expander("Lihat rincian catatan pada filter ini"):
            view = selected[["id_student", "code_module", "code_presentation", "final_result", "studied_credits", "mid_total_clicks", "mid_avg_score"]].copy()
            view["mid_avg_score"] = view.mid_avg_score.mask(view.mid_avg_score.lt(0))
            view.columns = ["ID mahasiswa", "Mata kuliah", "Periode", "Status akhir", "Kredit OULAD", "Klik hingga hari 90", "Nilai asesmen"]
            st.dataframe(view, hide_index=True, width="stretch")
    ui.source_details(manifest, selected)
elif source == "UCI":
    uci = ui.table("uci_students", manifest)
    st.metric("Catatan mahasiswa UCI", ui.number(len(uci)))
    st.caption("Seluruh dataset UCI · Filter mata kuliah/periode OULAD tidak berlaku di sini.")
    composition = metrics.uci_payment_composition(uci)
    if uci.empty:
        st.info("Data UCI tidak tersedia pada paket ini.")
    else:
        left, right = st.columns(2, gap="medium")
        with left:
            ui.plot(charts.payment_chart(composition), "g6")
            totals = composition.groupby("payment_status")["count"].sum()
            st.caption(" · ".join(f"{'Tertunggak' if status == 0 else 'Pembayaran terkini'}: n={ui.number(n)}" for status, n in totals.items()))
        with right:
            grade = "Curricular units 1st sem (grade)"
            if uci[grade].gt(0).any():
                ui.plot(charts.uci_grade_chart(uci), "uci_grades")
            else:
                st.info("Tidak tersedia nilai semester 1 di atas 0.")
            st.caption(f"Distribusi mengikuti notebook: nilai >0; {ui.number(uci[grade].le(0).sum())} nilai nol tidak masuk boxplot.")
        left, right = st.columns(2, gap="medium")
        with left:
            ui.plot(charts.semester_chart(metrics.uci_semester_trend(uci)), "uci_semesters")
        with right:
            st.markdown("**Membaca nilai antarsemester**")
            st.write("Rata-rata memakai seluruh catatan tiap status, termasuk nilai 0, seperti notebook. Populasi tiap status sama pada kedua semester.")
            st.caption("Nilai UCI berskala 0–20. Grafik ini tidak membuktikan penyebab perubahan nilai.")
        with st.expander("Jumlah tiap kategori pembayaran dan status studi"):
            st.dataframe(composition.rename(columns={"payment_status": "Status pembayaran (0/1)", "target": "Status studi", "count": "Jumlah", "pct_within_payment": "Persentase dalam grup"}), hide_index=True)
    st.caption("Status pembayaran adalah variabel biaya kuliah pada sumber UCI, bukan transaksi UKT kampus pengguna. Hubungan pada grafik tidak membuktikan sebab-akibat.")
    ui.source_details(manifest)
else:
    categories = ui.table("helpdesk_categories", manifest)
    st.metric("Pengaduan pada data helpdesk", ui.number(categories["count"].sum()))
    st.caption("Split train yang digunakan notebook · Semua kategori ditampilkan · Filter OULAD tidak berlaku.")
    if categories.empty:
        st.info("Data kategori pengaduan tidak tersedia.")
    else:
        left, right = st.columns(2, gap="medium")
        with left:
            ui.plot(charts.complaints_chart(categories), "g7")
        with right:
            view = categories.assign(persentase=categories["count"] / categories["count"].sum() * 100)
            st.dataframe(view.rename(columns={"category": "Kategori", "count": "Jumlah", "persentase": "Persentase (%)"}).round(1), hide_index=True, width="stretch")
    st.caption("Pengaduan berasal dari populasi terpisah dan tidak dihubungkan ke identitas mahasiswa OULAD.")
    ui.source_details(manifest)
