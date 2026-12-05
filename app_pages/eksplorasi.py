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
        ui.plot(charts.coverage_chart(metrics.coverage_by_module(selected)), "g5")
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
        ui.plot(charts.payment_chart(composition), "g6")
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
        ui.plot(charts.complaints_chart(categories), "g7")
    st.caption("Pengaduan berasal dari populasi terpisah dan tidak dihubungkan ke identitas mahasiswa OULAD.")
    ui.source_details(manifest)
