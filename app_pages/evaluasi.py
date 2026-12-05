import pandas as pd
import streamlit as st
from dashboard import ui, charts

manifest = ui.page_context()
st.title("Evaluasi model")
st.caption("Snapshot seluruh set uji · Filter OULAD tidak mengubah hasil evaluasi pada halaman ini.")
results = ui.table("model_metrics", manifest)
metric = st.radio("Metrik perbandingan", ["ROC-AUC", "Recall"], horizontal=True, key="comparison_metric")
ui.plot(charts.model_comparison_chart(results, "roc_auc" if metric == "ROC-AUC" else "recall"), "g8")
st.caption("Test A: pembagian acak 75/25 per catatan. Test B: latihan pada periode lain, uji pada 2014J. Model demo prediksi adalah XGBoost Test A.")
with st.expander("Tabel performa lengkap", expanded=False):
    view = results.assign(scenario_id=results.scenario_id.map(charts.SCENARIOS)).rename(columns={"scenario_id": "Skenario", "model_name": "Model", "roc_auc": "ROC-AUC", "recall": "Recall", "precision": "Precision", "f1": "F1", "n_train": "Catatan latihan", "n_test": "Catatan uji"})
    st.dataframe(view.round(4), hide_index=True, width="stretch")
fairness = ui.table("fairness_summary", manifest)
ui.plot(charts.fairness_chart(fairness), "g9")
st.caption("EOD adalah recall tertinggi dikurangi recall terendah di antara kelompok yang layak. Positif aktual minimal 20 per kelompok; setidaknya dua kelompok diperlukan. Ambang 0,05 mengikuti notebook, bukan jaminan keadilan keseluruhan.")
with st.expander("Rincian audit dan ukuran subkelompok"):
    st.caption("Kelompok pembanding: A = tidak melaporkan disabilitas; B = melaporkan disabilitas. M/F dan kelompok usia mengikuti kode dataset sumber.")
    view = fairness.copy()
    view["status"] = view.eod.map(lambda v: "Tidak cukup kelompok" if pd.isna(v) else "Di bawah ambang" if v < .05 else "Perlu ditinjau")
    view["attribute"] = view.attribute.map(lambda v: charts.ATTRIBUTES[v].replace("<br>", " "))
    st.dataframe(view.round(4), hide_index=True, width="stretch")
    st.dataframe(ui.table("fairness_groups", manifest).round(4), hide_index=True, width="stretch")
importance = ui.table("feature_importance", manifest)
ui.plot(charts.importance_chart(importance), "g10")
st.caption("Importance menjelaskan pengaruh fitur secara global pada XGBoost Test A. Nilai ini bukan alasan khusus sebuah prediksi dan tidak membuktikan hubungan sebab-akibat.")
ui.source_details(manifest)
