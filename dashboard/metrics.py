import pandas as pd


def filter_oulad(frame, modules, periods):
    return frame[frame.code_module.isin(modules) & frame.code_presentation.isin(periods)].copy()


def overview_metrics(gold):
    n = len(gold)
    risk = int(gold.at_risk.sum())
    return dict(academic_records=n, unique_students=gold.id_student.nunique(), risk_count=risk,
        risk_rate=risk / n * 100 if n else None,
        lms_coverage=gold.has_lms_activity.mean() * 100 if n else None,
        missing_score_count=int(gold.mid_avg_score.lt(0).sum()))


def risk_by_module(gold):
    result = gold.groupby("code_module", as_index=False).agg(n_records=("at_risk", "size"), n_at_risk=("at_risk", "sum"))
    result["pct_at_risk"] = result.n_at_risk / result.n_records * 100
    return result


def risk_by_period(gold):
    result = gold.groupby(["code_module", "code_presentation"], as_index=False).agg(
        n_records=("at_risk", "size"), n_at_risk=("at_risk", "sum"))
    result["pct_at_risk"] = result.n_at_risk / result.n_records * 100
    return result


def risk_by_group(gold, attribute):
    result = gold.groupby(attribute, as_index=False, dropna=False).agg(
        n_records=("at_risk", "size"), n_at_risk=("at_risk", "sum"))
    result[attribute] = result[attribute].fillna("Tidak tersedia").astype(str)
    result["pct_at_risk"] = result.n_at_risk / result.n_records * 100
    return result


def uci_semester_trend(uci):
    rows = []
    for status, frame in uci.groupby("Target", sort=True):
        for semester, ordinal in [(1, "1st"), (2, "2nd")]:
            values = frame[f"Curricular units {ordinal} sem (grade)"]
            rows.append(dict(target=status, semester=semester, mean_grade=values.mean(),
                             n_records=int(values.count())))
    return pd.DataFrame(rows)


def coverage_by_module(gold):
    result = gold.groupby("code_module", as_index=False).agg(n_records=("has_lms_activity", "size"), n_with_lms=("has_lms_activity", "sum"))
    result["pct_has_lms"] = result.n_with_lms / result.n_records * 100
    return result


def valid_assessment_scores(gold):
    return gold[gold.mid_avg_score.between(0, 100)].copy()


def weekly_trend(weekly):
    columns = ["week", "final_result", "total_clicks", "active_students", "clicks_per_active_student"]
    if weekly.empty:
        return pd.DataFrame(columns=columns)
    result = weekly.groupby(["week", "final_result"]).agg(
        total_clicks=("total_clicks", "sum"), active_students=("id_student", "nunique"))
    index = pd.MultiIndex.from_product([range(17), sorted(weekly.final_result.unique())], names=["week", "final_result"])
    result = result.reindex(index).reset_index()
    result["clicks_per_active_student"] = result.total_clicks / result.active_students
    return result[columns]


def uci_payment_composition(uci):
    index = pd.MultiIndex.from_product([sorted(uci["Tuition fees up to date"].dropna().unique()),
        ["Dropout", "Enrolled", "Graduate"]], names=["payment_status", "target"])
    grouped = uci.groupby(["Tuition fees up to date", "Target"]).size()
    grouped.index.names = ["payment_status", "target"]
    result = grouped.reindex(index, fill_value=0).rename("count").reset_index()
    totals = result.groupby("payment_status")["count"].transform("sum")
    result["pct_within_payment"] = result["count"] / totals * 100
    return result
