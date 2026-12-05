import pandas as pd
import streamlit as st
from dashboard import ui, charts

manifest = ui.page_context()
st.title("Evaluasi model")
st.caption("Snapshot seluruh set uji · Filter OULAD tidak mengubah hasil evaluasi.")
results = ui.table("model_metrics", manifest)
deployed = results.loc[results.scenario_id.eq("holdout_a") & results.model_name.eq("XGBoost")].iloc[0]
st.markdown("**Model pada dashboard: XGBoost · Test A**")
st.caption(f"{ui.number(deployed.n_train)} catatan latihan / {ui.number(deployed.n_test)} catatan uji")
for col, (key, label) in zip(st.columns(4), charts.METRICS.items()):
    col.metric(label, f"{deployed[key]:.3f}".replace(".", ",") if key in ["roc_auc", "f1"] else ui.percent(deployed[key] * 100))
performance, diagnostics, fairness_tab, interpretation = st.tabs(["Performa", "Kesalahan prediksi", "Keadilan", "Pengaruh fitur"])
with performance:
    ui.plot(charts.metric_matrix_chart(results), "metric_matrix")
    st.caption("A = pembagian acak 75/25 per catatan. B = latihan pada periode lain, uji pada 2014J. Warna memakai rentang tetap 0–1; nilai lebih tinggi lebih baik.")
    left, right = st.columns(2, gap="medium")
    with left:
        metric = st.selectbox("Metrik perubahan", list(charts.METRICS), format_func=charts.METRICS.get, key="gap_metric")
        ui.plot(charts.model_gap_chart(results, metric), "model_gap")
    with right:
        st.markdown("**Dua populasi pengujian**")
        st.write("Grafik menunjukkan Test B dikurangi Test A dalam poin persentase. Perubahan tidak otomatis menunjukkan penyebab tertentu karena populasi pengujiannya berbeda.")
        st.caption("XGBoost adalah model demo yang dipilih pada proyek; hasil tiap metrik tetap dibandingkan untuk ketiga model.")
    with st.expander("Tabel performa lengkap"):
        st.dataframe(results.rename(columns={"scenario_id": "Skenario", "model_name": "Model"}).round(4), hide_index=True, width="stretch")
with diagnostics:
    reference = ui.table("prediction_reference", manifest)
    st.caption(f"XGBoost Test A · seluruh {ui.number(len(reference))} catatan reference · kelas 1 = Fail / Withdrawn")
    left, right = st.columns(2, gap="medium")
    with left:
        ui.plot(charts.confusion_chart(reference), "confusion")
    with right:
        ui.plot(charts.roc_chart(reference), "roc")
    missed = int(((reference.y_true == 1) & (reference.y_pred == 0)).sum())
    false_alarm = int(((reference.y_true == 0) & (reference.y_pred == 1)).sum())
    st.write(f"{ui.number(missed)} catatan berisiko terlewat (false negative); {ui.number(false_alarm)} catatan tidak berisiko ditandai berisiko (false positive).")
    st.caption("Kelas memakai keluaran predict yang tersimpan; ROC memakai skor tanpa pembulatan. Prediksi per catatan untuk model/skenario lain belum tersedia pada paket.")
with fairness_tab:
    fairness = ui.table("fairness_summary", manifest)
    ui.plot(charts.fairness_chart(fairness), "g9")
    st.caption("EOD = recall tertinggi dikurangi terendah pada kelompok layak. Ambang 0,05 mengikuti notebook; ini bukan jaminan keadilan keseluruhan.")
    attributes = {key: label.replace("<br>", " ") for key, label in charts.ATTRIBUTES.items()}
    attribute = st.selectbox("Atribut audit", list(attributes), format_func=attributes.get, key="fairness_attribute")
    groups = ui.table("fairness_groups", manifest)
    selected = groups.loc[groups.attribute.eq(attribute)]
    left, right = st.columns(2, gap="medium")
    with left:
        ui.plot(charts.group_recall_chart(selected), "group_recall")
    with right:
        st.markdown("**Ukuran kelompok uji**")
        st.dataframe(selected[["scenario_id", "subgroup", "n_total", "n_positive", "tp", "eligible"]], hide_index=True, width="stretch")
        st.caption("Kelompok dengan <20 positif aktual tidak ditampilkan sebagai recall 0. EOD memerlukan setidaknya dua kelompok layak.")
    with st.expander("Rincian audit dan arti kelompok"):
        st.caption("A = tidak melaporkan disabilitas; B = melaporkan disabilitas. M/F dan kelompok usia mengikuti kode sumber.")
        view = fairness.copy()
        view["status"] = view.eod.map(lambda v: "Tidak cukup kelompok" if pd.isna(v) else "Di bawah ambang" if v < .05 else "Perlu ditinjau")
        st.dataframe(view.round(4), hide_index=True, width="stretch")
with interpretation:
    left, right = st.columns([1.6, 1], gap="medium")
    with left:
        ui.plot(charts.importance_chart(ui.table("feature_importance", manifest)), "g10")
    with right:
        st.markdown("**Pengaruh fitur global**")
        st.write("Importance menjelaskan pengaruh fitur pada XGBoost Test A secara keseluruhan. Nilai ini bukan alasan khusus sebuah prediksi dan tidak membuktikan sebab-akibat.")
ui.source_details(manifest)
