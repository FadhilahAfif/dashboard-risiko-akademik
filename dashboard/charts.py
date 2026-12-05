import plotly.express as px
import plotly.graph_objects as go
import numpy as np

STATUS_ORDER = ["Distinction", "Pass", "Fail", "Withdrawn"]
STATUS_COLORS = {"Distinction": "#187d70", "Pass": "#397fa6", "Fail": "#c48135", "Withdrawn": "#ba5454"}
SCENARIOS = {"holdout_a": "Test A · acak 75/25", "temporal_b": "Test B · periode 2014J"}
ATTRIBUTES = {"kelompok_pembanding": "Laporan<br>disabilitas", "jenis_kelamin": "Jenis<br>kelamin",
              "kelompok_usia": "Kelompok<br>usia", "tingkat_kemiskinan_wilayah": "Kemiskinan<br>wilayah"}
FEATURE_LABELS = {
    "code_module": "Mata kuliah", "highest_education": "Pendidikan terakhir",
    "num_of_prev_attempts": "Percobaan sebelumnya", "studied_credits": "Beban kredit OULAD",
    "date_registration": "Hari registrasi relatif", "mid_total_clicks": "Total klik LMS",
    "mid_active_days": "Hari aktif LMS", "mid_unique_resources": "Sumber belajar unik",
    "mid_avg_click_per_event": "Rata-rata klik per event", "mid_avg_score": "Nilai asesmen",
    "mid_submitted_count": "Asesmen dikumpulkan", "mid_avg_submit_delay": "Keterlambatan rata-rata (hari)",
}


def finish(fig, title, height=380):
    fig.update_layout(title=dict(text=title, font=dict(size=17)), height=height,
        margin=dict(l=25, r=20, t=95, b=45), font=dict(family="sans-serif", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hoverlabel=dict(font_size=13))
    fig.update_xaxes(showgrid=False, automargin=True)
    fig.update_yaxes(gridcolor="rgba(130,150,160,.18)", zeroline=False, automargin=True)
    return fig


def weekly_activity_chart(trend):
    fig = px.line(trend, x="week", y="clicks_per_active_student", color="final_result", markers=True,
        color_discrete_map=STATUS_COLORS, category_orders={"final_result": STATUS_ORDER},
        labels={"week": "Minggu", "clicks_per_active_student": "Klik / mahasiswa aktif", "final_result": "Status akhir"},
        custom_data=["active_students", "total_clicks"])
    fig.update_traces(connectgaps=False, line_width=2,
        hovertemplate="Minggu %{x}<br>Klik / mahasiswa aktif: %{y:.1f}<br>Mahasiswa aktif: %{customdata[0]:,.0f}<br>Total klik: %{customdata[1]:,.0f}<extra>%{fullData.name}</extra>")
    fig.add_vline(x=13, line_dash="dot", line_color="#7a8a91", annotation_text="Setelah hari 90", annotation_position="top left")
    fig.update_xaxes(range=[0, 16], dtick=2)
    return finish(fig, "Aktivitas LMS per minggu")


def risk_chart(risk):
    fig = px.bar(risk, x="code_module", y="pct_at_risk", custom_data=["n_at_risk", "n_records"],
        color_discrete_sequence=["#b67543"], labels={"code_module": "Mata kuliah", "pct_at_risk": "Catatan berisiko (%)"})
    fig.update_traces(hovertemplate="%{x}<br>Risiko aktual: %{y:.1f}%<br>%{customdata[0]:,.0f} dari %{customdata[1]:,.0f} catatan<extra></extra>")
    fig.update_yaxes(range=[0, 100])
    return finish(fig, "Risiko aktual per mata kuliah")


def score_histogram(scores):
    # Pre-bin so the rightmost interval includes perfect scores of 100.
    counts, edges = np.histogram(scores.mid_avg_score, bins=20, range=(0, 100))
    intervals = [[f"{a:g} ≤ nilai {'≤' if i == 19 else '<'} {b:g}"]
                 for i, (a, b) in enumerate(zip(edges[:-1], edges[1:]))]
    fig = go.Figure(go.Bar(x=(edges[:-1] + edges[1:]) / 2, y=counts, width=5,
        marker_color="#267f78", marker_line_width=0, customdata=intervals,
        hovertemplate="%{customdata[0]}<br>%{y:,.0f} catatan<extra></extra>"))
    fig.update_layout(bargap=0)
    fig.update_xaxes(range=[0, 100], title="Rata-rata nilai asesmen")
    fig.update_yaxes(title="Jumlah catatan")
    return finish(fig, "Distribusi nilai hingga hari ke-90")


def score_boxplot(scores):
    fig = px.box(scores, x="final_result", y="mid_avg_score", color="final_result", points="outliers",
        category_orders={"final_result": STATUS_ORDER}, color_discrete_map=STATUS_COLORS,
        labels={"final_result": "Status akhir", "mid_avg_score": "Rata-rata nilai asesmen"})
    fig.update_layout(showlegend=False)
    fig.update_yaxes(range=[0, 100])
    return finish(fig, "Nilai menurut status akhir")


def coverage_chart(coverage):
    fig = px.bar(coverage, x="code_module", y="pct_has_lms", color_discrete_sequence=["#397fa6"],
        custom_data=["n_with_lms", "n_records"], labels={"code_module": "Mata kuliah", "pct_has_lms": "Memiliki log LMS (%)"})
    fig.update_yaxes(range=[0, 100])
    fig.update_traces(hovertemplate="%{x}<br>Cakupan: %{y:.1f}%<br>%{customdata[0]:,.0f} dari %{customdata[1]:,.0f} catatan<extra></extra>")
    return finish(fig, "Cakupan aktivitas LMS")


def payment_chart(composition):
    frame = composition.assign(payment_label=composition.payment_status.map({0: "Tertunggak", 1: "Pembayaran terkini"}))
    fig = px.bar(frame, x="payment_label", y="pct_within_payment", color="target", barmode="stack",
        category_orders={"target": ["Dropout", "Enrolled", "Graduate"]},
        color_discrete_map={"Dropout": "#ba5454", "Enrolled": "#c48135", "Graduate": "#187d70"},
        custom_data=["count"], labels={"payment_label": "Status pembayaran", "pct_within_payment": "Komposisi status studi (%)", "target": "Status studi"})
    fig.update_yaxes(range=[0, 100])
    fig.update_traces(hovertemplate="%{x}<br>%{y:.1f}% · %{customdata[0]:,.0f} catatan<extra>%{fullData.name}</extra>")
    return finish(fig, "Pembayaran dan status studi")


def complaints_chart(categories):
    frame = categories.sort_values("count")
    fig = px.bar(frame, x="count", y="category", orientation="h", text="count", color_discrete_sequence=["#397fa6"],
        labels={"count": "Jumlah pengaduan", "category": "Kategori"})
    return finish(fig, "Kategori pengaduan mahasiswa")


def model_comparison_chart(metrics, metric):
    frame = metrics.assign(scenario=metrics.scenario_id.map(SCENARIOS))
    fig = px.bar(frame, x="model_name", y=metric, color="scenario", barmode="group",
        color_discrete_sequence=["#267f78", "#648fbc"], labels={"model_name": "Model", metric: "ROC-AUC" if metric == "roc_auc" else "Recall", "scenario": "Skenario"})
    fig.update_yaxes(range=[0, 1])
    fig.update_traces(hovertemplate="%{x}<br>%{y:.4f}<extra>%{fullData.name}</extra>")
    return finish(fig, "Perbandingan performa model")


def fairness_chart(summary):
    frame = summary.assign(scenario=summary.scenario_id.map(SCENARIOS), attribute_label=summary.attribute.map(ATTRIBUTES))
    fig = px.bar(frame, x="attribute_label", y="eod", color="scenario", barmode="group",
        color_discrete_sequence=["#267f78", "#648fbc"], labels={"attribute_label": "", "eod": "Selisih recall (EOD)", "scenario": "Skenario"})
    fig.add_hline(y=.05, line_dash="dot", line_color="#aa6943", annotation_text="Ambang 0,05", annotation_position="top left")
    fig.update_yaxes(rangemode="tozero")
    return finish(fig, "Audit perbedaan recall · XGBoost")


def importance_chart(importance):
    frame = importance[importance.model_id.eq("xgboost_holdout_a")].nlargest(10, "importance").sort_values("importance").copy()
    def label(name):
        name = name.removeprefix("num__").removeprefix("cat__")
        if name.startswith("code_module_"):
            return "Mata kuliah " + name.removeprefix("code_module_")
        if name.startswith("highest_education_"):
            return "Pendidikan: " + name.removeprefix("highest_education_")
        return FEATURE_LABELS.get(name, name)
    frame["label"] = frame.feature_name.map(label)
    fig = px.bar(frame, x="importance", y="label", orientation="h", custom_data=["feature_name"],
        color_discrete_sequence=["#267f78"], labels={"importance": "Importance", "label": ""})
    return finish(fig, "Pengaruh fitur global · Top 10", height=440)
