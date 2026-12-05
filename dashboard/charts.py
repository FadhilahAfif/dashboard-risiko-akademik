import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from sklearn.metrics import confusion_matrix, roc_curve, roc_auc_score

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


def finish(fig, title, height=330):
    fig.update_layout(title=dict(text=title, font=dict(size=17)), height=height,
        margin=dict(l=15, r=20, t=70, b=40), font=dict(family="sans-serif", size=12),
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
    fig = px.bar(risk.sort_values("pct_at_risk"), y="code_module", x="pct_at_risk", orientation="h", custom_data=["n_at_risk", "n_records"],
        color_discrete_sequence=["#b67543"], labels={"code_module": "Mata kuliah", "pct_at_risk": "Catatan berisiko (%)"})
    fig.update_traces(width=.5, hovertemplate="%{y}<br>Risiko aktual: %{x:.1f}%<br>%{customdata[0]:,.0f} dari %{customdata[1]:,.0f} catatan<extra></extra>")
    fig.update_xaxes(range=[0, 100])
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
    frame = composition.assign(payment_label=composition.payment_status.map({0: "Tertunggak", 1: "Terkini"}))
    fig = px.bar(frame, y="payment_label", x="pct_within_payment", orientation="h", color="target", barmode="stack",
        category_orders={"target": ["Dropout", "Enrolled", "Graduate"]},
        color_discrete_map={"Dropout": "#ba5454", "Enrolled": "#c48135", "Graduate": "#187d70"},
        custom_data=["count"], labels={"payment_label": "Status pembayaran", "pct_within_payment": "Komposisi status studi (%)", "target": "Status studi"})
    fig.update_xaxes(range=[0, 100], title="Komposisi (%)")
    fig.update_yaxes(title=None)
    fig.update_traces(width=.32, hovertemplate="%{y}<br>%{x:.1f}% · %{customdata[0]:,.0f} catatan<extra>%{fullData.name}</extra>")
    fig = finish(fig, "Pembayaran dan status studi", height=260)
    fig.update_layout(legend=dict(entrywidth=100, entrywidthmode="pixels", font_size=11))
    return fig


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


def outcome_chart(gold):
    counts = gold.final_result.value_counts().reindex(STATUS_ORDER, fill_value=0)
    fig = go.Figure(go.Bar(x=counts.values, y=counts.index, orientation="h", width=.45,
        marker_color=[STATUS_COLORS[s] for s in counts.index], text=counts.values, textposition="auto",
        hovertemplate="%{y}: %{x:,.0f} catatan<extra></extra>"))
    fig.update_xaxes(title="Catatan akademik", rangemode="tozero")
    fig.update_yaxes(autorange="reversed")
    return finish(fig, "Komposisi hasil akhir")


def period_risk_chart(data):
    periods = sorted(data.code_presentation.unique())
    modules = sorted(data.code_module.unique())
    def matrix(column):
        return data.pivot(index="code_module", columns="code_presentation", values=column).reindex(index=modules, columns=periods).to_numpy()
    z = matrix("pct_at_risk")
    counts = np.stack([matrix("n_records"), matrix("n_at_risk")], axis=-1)
    fig = go.Figure(go.Heatmap(x=periods, y=modules, z=z, zmin=0, zmax=100, colorscale="Blues",
        texttemplate="%{z:.0f}%", hoverongaps=False, customdata=counts, showscale=False,
        hovertemplate="%{y} · %{x}<br>Risiko: %{z:.1f}%<br>%{customdata[1]:,.0f} dari %{customdata[0]:,.0f} catatan<extra></extra>"))
    fig.update_xaxes(type="category", tickmode="array", tickvals=periods)
    fig.update_yaxes(autorange="reversed")
    return finish(fig, "Risiko mata kuliah × periode")


def credit_boxplot(gold):
    fig = px.box(gold, x="final_result", y="studied_credits", color="final_result", points="outliers",
        category_orders={"final_result": STATUS_ORDER}, color_discrete_map=STATUS_COLORS,
        labels={"final_result": "Status akhir", "studied_credits": "Kredit OULAD"})
    fig.update_layout(showlegend=False)
    return finish(fig, "Beban kredit menurut status akhir")


def subgroup_risk_chart(data, attribute):
    fig = px.bar(data, x="pct_at_risk", y=attribute, orientation="h", custom_data=["n_at_risk", "n_records"],
        color_discrete_sequence=["#267f78"], labels={"pct_at_risk": "Catatan berisiko (%)", attribute: "Kelompok"})
    fig.update_traces(width=.45, hovertemplate="%{y}<br>%{x:.1f}%<br>%{customdata[0]:,.0f} dari %{customdata[1]:,.0f} catatan<extra></extra>")
    fig.update_xaxes(range=[0,100])
    return finish(fig, "Risiko menurut subkelompok", max(280, 80 + 28 * len(data)))


UCI_COLORS = {"Dropout": "#ba5454", "Enrolled": "#c48135", "Graduate": "#187d70"}


def uci_grade_chart(uci):
    grade = "Curricular units 1st sem (grade)"
    fig = px.box(uci.loc[uci[grade].gt(0)], x="Target", y=grade, color="Target", points="outliers",
        color_discrete_map=UCI_COLORS, category_orders={"Target": list(UCI_COLORS)},
        labels={"Target": "Status studi", grade: "Nilai semester 1 (0–20)"})
    fig.update_layout(showlegend=False)
    fig.update_yaxes(range=[0,20])
    return finish(fig, "Distribusi nilai semester 1")


def semester_chart(trend):
    fig = px.line(trend, x="semester", y="mean_grade", color="target", markers=True,
        color_discrete_map=UCI_COLORS, custom_data=["n_records"],
        labels={"semester": "Semester", "mean_grade": "Rata-rata nilai (0–20)", "target": "Status studi"})
    fig.update_xaxes(tickmode="array", tickvals=[1,2], ticktext=["Semester 1", "Semester 2"])
    fig.update_yaxes(range=[0,20])
    fig.update_traces(hovertemplate="Semester %{x}<br>Rata-rata: %{y:.2f}<br>n=%{customdata[0]:,.0f}<extra>%{fullData.name}</extra>")
    return finish(fig, "Perbandingan nilai semester 1–2")


METRICS = {"roc_auc": "ROC-AUC", "recall": "Recall", "precision": "Precision", "f1": "F1"}


def metric_matrix_chart(results):
    data = results.copy()
    labels = [f"{r.model_name.replace('MLP Neural Net', 'MLP')} · {'A' if r.scenario_id == 'holdout_a' else 'B'}" for r in data.itertuples()]
    z = data[list(METRICS)].to_numpy()
    fig = go.Figure(go.Heatmap(x=list(METRICS.values()), y=labels, z=z, zmin=0, zmax=1,
        texttemplate="%{z:.3f}", colorscale="Blues", showscale=False,
        customdata=np.repeat(data.n_test.to_numpy()[:,None],4,axis=1),
        hovertemplate="%{y} · %{x}: %{z:.5f}<br>Catatan uji: %{customdata:,.0f}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickmode="array", tickvals=list(METRICS.values()))
    return finish(fig, "Perbandingan performa lengkap", 350)


def model_gap_chart(results, metric):
    wide = results.pivot(index="model_name", columns="scenario_id", values=metric)
    change = (wide["temporal_b"] - wide["holdout_a"]) * 100
    fig = go.Figure(go.Bar(x=change.values, y=change.index, orientation="h", width=.38,
        marker_color="#648fbc", text=change.values, texttemplate="%{text:+.2f}", textposition="auto",
        hovertemplate="%{y}<br>Test B − A: %{x:+.2f} poin persentase<extra></extra>"))
    fig.update_xaxes(title="Test B − A (poin persentase)", zeroline=True, zerolinecolor="#87969c")
    return finish(fig, f"Perubahan {METRICS[metric]} antar skenario", 280)


def confusion_chart(reference):
    values = confusion_matrix(reference.y_true, reference.y_pred, labels=[0,1])
    labels = ["Tidak<br>berisiko", "Berisiko"]
    fig = go.Figure(go.Heatmap(z=values, x=labels, y=labels, colorscale="Blues", showscale=False,
        texttemplate="%{z:,.0f}", hovertemplate="Aktual: %{y}<br>Prediksi: %{x}<br>%{z:,.0f} catatan<extra></extra>"))
    fig.update_xaxes(title="Prediksi")
    fig.update_yaxes(title="Aktual", autorange="reversed")
    return finish(fig, "Confusion matrix · XGBoost Test A", 350)


def roc_chart(reference):
    fpr, tpr, _ = roc_curve(reference.y_true, reference.risk_score)
    auc = roc_auc_score(reference.y_true, reference.risk_score)
    fig = go.Figure(go.Scatter(x=fpr, y=tpr, mode="lines", name=f"AUC {auc:.4f}", line=dict(color="#237f75", width=2),
        hovertemplate="FPR: %{x:.3f}<br>TPR: %{y:.3f}<extra></extra>"))
    fig.add_shape(type="line", x0=0, y0=0, x1=1, y1=1, line=dict(color="#a1adb2", dash="dot"))
    fig.update_xaxes(title="False positive rate", range=[0,1])
    fig.update_yaxes(title="True positive rate", range=[0,1])
    return finish(fig, f"Kurva ROC · AUC {auc:.4f}", 350)


def group_recall_chart(groups):
    frame = groups.copy()
    frame["tpr"] = frame.tpr.where(frame.eligible)
    frame["scenario"] = frame.scenario_id.map(SCENARIOS)
    fig = px.bar(frame, x="tpr", y="subgroup", color="scenario", orientation="h", barmode="group",
        color_discrete_sequence=["#267f78", "#648fbc"], custom_data=["tp", "n_positive", "n_total"],
        labels={"tpr": "Recall", "subgroup": "Kelompok", "scenario": "Skenario"})
    fig.update_xaxes(range=[0,1], tickformat=".0%")
    fig.update_traces(width=.28, hovertemplate="%{y}<br>Recall: %{x:.1%}<br>TP: %{customdata[0]} / positif aktual: %{customdata[1]}<br>Total kelompok: %{customdata[2]}<extra>%{fullData.name}</extra>")
    return finish(fig, "Recall tiap subkelompok", max(330, 110 + 35 * frame.subgroup.nunique()))
