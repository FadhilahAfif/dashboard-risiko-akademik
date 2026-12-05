"""Verify the received Colab bundle and reproduce its held-out predictions."""
import hashlib
import json
import platform
from importlib.metadata import version
from pathlib import Path

import sys
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "artifacts/current"
sys.path.insert(0, str(ROOT))
from dashboard.prediction import load_model


def main():
    manifest = json.loads((BUNDLE / "manifest.json").read_text(encoding="utf-8"))
    schema = json.loads((BUNDLE / "models/feature_schema.json").read_text(encoding="utf-8"))
    if manifest["schema_version"] != 1:
        raise ValueError("Versi skema tidak didukung")
    expected_versions = {**manifest["training_versions"], **manifest.get("runtime_extra_dependencies", {})}
    for name, expected_version in expected_versions.items():
        if version(name) != expected_version:
            raise ValueError(f"Versi {name} berbeda dari pelatihan")
    for relative, info in manifest["artifacts"].items():
        path = (BUNDLE / relative).resolve()
        if not path.is_relative_to(BUNDLE.resolve()):
            raise ValueError("Path artefak di luar paket")
        if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
            raise ValueError(f"Checksum tidak cocok: {relative}")

    # Reuse the trusted export rules from the notebook shipped with this project.
    notebook = json.loads((ROOT / "notebooks/HigherEducation_EWS_Dashboard.ipynb").read_text(encoding="utf-8"))
    cell = next(c for c in notebook["cells"] if "dashboard-export-helpers" in c.get("metadata", {}).get("tags", []))
    helpers = {}
    exec(compile("".join(cell["source"]), "notebook-export-helpers", "exec"), helpers)
    tables = {}
    for name, file_format in helpers["TABLE_FORMATS"].items():
        path = BUNDLE / "data" / f"{name}.{file_format}"
        tables[name] = pd.read_parquet(path) if file_format == "parquet" else pd.read_csv(path)
        if len(tables[name]) != manifest["counts"][name]:
            raise ValueError(f"Jumlah baris tidak cocok: {name}")
    data_checks = helpers["validate_export_tables"](tables, schema)

    model = load_model(BUNDLE, manifest["bundle_id"])
    reference = tables["prediction_reference"]
    features = reference[schema["feature_order"]]
    labels = model.predict(features)
    scores = model.predict_proba(features)[:, list(model.classes_).index(1)]
    mismatches = int(np.count_nonzero(labels != reference.y_pred.to_numpy()))
    max_error = float(np.max(np.abs(scores - reference.risk_score.to_numpy())))
    if mismatches or not np.isfinite(max_error) or max_error > 1e-6:
        raise ValueError(f"Prediksi tidak cocok: kelas={mismatches}, selisih skor={max_error}")

    measured = dict(roc_auc=roc_auc_score(reference.y_true, scores),
                    recall=recall_score(reference.y_true, labels),
                    precision=precision_score(reference.y_true, labels),
                    f1=f1_score(reference.y_true, labels))
    stored = tables["model_metrics"].query("scenario_id == 'holdout_a' and model_name == 'XGBoost'").iloc[0]
    for name, actual in measured.items():
        if abs(actual - float(stored[name])) > 1e-10:
            raise ValueError(f"Metrik tidak cocok: {name}")

    gold = tables["gold_students"]
    sensitive = ["kelompok_pembanding", "jenis_kelamin", "kelompok_usia", "tingkat_kemiskinan_wilayah"]
    aligned = reference[["record_key"]].merge(gold[["record_key"] + sensitive], on="record_key", validate="one_to_one")
    fairness, _ = helpers["fairness_tables"](reference.y_true, labels, aligned[sensitive], "holdout_a")
    stored_fairness = tables["fairness_summary"].query("scenario_id == 'holdout_a'").set_index("attribute")
    for _, row in fairness.iterrows():
        if not np.isclose(row.eod, stored_fairness.loc[row.attribute, "eod"], atol=1e-10, rtol=0, equal_nan=True):
            raise ValueError(f"Audit tidak cocok: {row.attribute}")

    report = dict(bundle_id=manifest["bundle_id"], source_bundle_id=manifest.get("source_bundle_id", manifest["bundle_id"]), status="passed",
        local_python=platform.python_version(), local_os=platform.system(), training_python=manifest["python_version"],
        dependency_versions={name: version(name) for name in expected_versions},
        counts=manifest["counts"], data_checks=data_checks,
        academic_risk_count=int(gold.at_risk.sum()), unique_students=int(gold.id_student.nunique()),
        local_model_checks=dict(n_checked=len(reference), n_class_mismatches=mismatches, max_abs_score_error=max_error),
        holdout_a_metrics_recomputed=measured, holdout_a_fairness_recomputed=True)
    report_path = ROOT / "docs/bundle-validation.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
