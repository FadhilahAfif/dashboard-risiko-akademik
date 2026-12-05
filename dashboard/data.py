import hashlib
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
BUNDLE_DIR = ROOT / "artifacts/current"
NUMERIC = ["num_of_prev_attempts", "studied_credits", "date_registration", "mid_total_clicks",
    "mid_active_days", "mid_unique_resources", "mid_avg_click_per_event", "mid_avg_score",
    "mid_submitted_count", "mid_avg_submit_delay"]
CATEGORICAL = ["code_module", "highest_education"]
FEATURES = NUMERIC + CATEGORICAL
KEYS = ["code_module", "code_presentation", "id_student"]
TABLES = {
    "gold_students": ("parquet", KEYS + FEATURES + ["record_key", "final_result", "at_risk", "has_lms_activity"]),
    "weekly_activity": ("parquet", KEYS + ["record_key", "week", "final_result", "total_clicks"]),
    "uci_students": ("parquet", ["Tuition fees up to date", "Target"]),
    "helpdesk_categories": ("csv", ["category", "count"]),
    "model_metrics": ("csv", ["scenario_id", "model_name", "roc_auc", "recall", "precision", "f1", "n_train", "n_test"]),
    "fairness_summary": ("csv", ["scenario_id", "model_name", "attribute", "tpr_max", "tpr_min", "eod", "eligible_groups"]),
    "fairness_groups": ("csv", ["scenario_id", "model_name", "attribute", "subgroup", "n_total", "n_positive", "tp", "tpr", "eligible"]),
    "feature_importance": ("csv", ["model_id", "feature_name", "importance"]),
    "prediction_reference": ("parquet", KEYS + FEATURES + ["record_key", "y_true", "y_pred", "risk_score"]),
}


class BundleError(ValueError):
    pass


def read_manifest(bundle_dir: Path) -> dict:
    try:
        manifest = json.loads((Path(bundle_dir) / "manifest.json").read_text(encoding="utf-8"))
        if (manifest["schema_version"] != 1 or not isinstance(manifest["bundle_id"], str)
                or not manifest["bundle_id"] or manifest["model_id"] != "xgboost_holdout_a"
                or not isinstance(manifest["artifacts"], dict) or not isinstance(manifest["counts"], dict)):
            raise ValueError("Skema paket tidak didukung")
        return manifest
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise BundleError(f"Manifest tidak dapat dibaca. Periksa artifacts/current/manifest.json. ({exc})") from exc


def verify_artifact(bundle_dir: Path, relative_path: str, expected_sha256: str) -> Path:
    root = Path(bundle_dir).resolve()
    path = (root / relative_path).resolve()
    if not path.is_relative_to(root):
        raise BundleError("Path artefak berada di luar paket.")
    try:
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected_sha256:
            raise BundleError(f"Checksum {relative_path} berbeda. Pulihkan paket lengkap yang terverifikasi.")
    except OSError as exc:
        raise BundleError(f"Berkas {relative_path} tidak tersedia. Pulihkan berkas dari paket dashboard.") from exc
    return path


def artifact_path(bundle_dir, relative_path, bundle_id):
    manifest = read_manifest(bundle_dir)
    if manifest["bundle_id"] != bundle_id:
        raise BundleError("Paket berubah. Muat ulang halaman untuk memakai bundle terbaru.")
    try:
        digest = manifest["artifacts"][relative_path]["sha256"]
    except (KeyError, TypeError) as exc:
        raise BundleError(f"Metadata artefak {relative_path} tidak lengkap.") from exc
    return verify_artifact(bundle_dir, relative_path, digest)


@st.cache_data(show_spinner=False)
def load_table(bundle_dir: Path, table_name: str, bundle_id: str) -> pd.DataFrame:
    if table_name not in TABLES:
        raise BundleError("Nama tabel tidak dikenal.")
    fmt, required = TABLES[table_name]
    path = artifact_path(bundle_dir, f"data/{table_name}.{fmt}", bundle_id)
    try:
        frame = pd.read_parquet(path) if fmt == "parquet" else pd.read_csv(path)
        missing = set(required) - set(frame)
        if missing:
            raise ValueError(f"Kolom wajib tidak lengkap: {', '.join(sorted(missing))}")
        if len(frame) != read_manifest(bundle_dir)["counts"][table_name]:
            raise ValueError("Jumlah baris berbeda dari manifest")
        if table_name in {"gold_students", "prediction_reference", "weekly_activity"}:
            key_columns = KEYS + (["week"] if table_name == "weekly_activity" else [])
            if frame[key_columns].isna().any().any() or frame.duplicated(key_columns).any():
                raise ValueError("Identitas kosong atau duplikat")
            expected_key = frame[KEYS].astype(str).agg("|".join, axis=1)
            if not expected_key.equals(frame.record_key):
                raise ValueError("record_key tidak sesuai identitas")
        if table_name == "gold_students":
            if not frame.at_risk.eq(frame.final_result.isin(["Fail", "Withdrawn"]).astype(int)).all():
                raise ValueError("Label risiko aktual tidak sesuai hasil akhir")
        return frame
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise BundleError(f"Tabel {table_name} tidak valid: {exc}") from exc


@st.cache_data(show_spinner=False)
def load_feature_schema(bundle_dir: Path, bundle_id: str) -> dict:
    path = artifact_path(bundle_dir, "models/feature_schema.json", bundle_id)
    try:
        schema = json.loads(path.read_text(encoding="utf-8"))
        if schema["schema_version"] != 1 or schema["feature_order"] != FEATURES:
            raise ValueError("Urutan fitur tidak sesuai model")
        return schema
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise BundleError(f"Skema fitur tidak valid: {exc}") from exc
