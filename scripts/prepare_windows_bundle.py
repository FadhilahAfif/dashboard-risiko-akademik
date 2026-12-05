"""Adapt this project's trusted Colab snapshot once; keep the source ZIP intact.

This recovers the native Model member of an XGBoost 3.4.1 UBJSON memory
snapshot. It is deliberately guarded for this bundle format, not a generic
pickle converter. No adaptation is published without full reference parity.
"""
import hashlib
import json
import platform
import shutil
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from unittest.mock import patch

import joblib
import numpy as np
import pandas as pd
from xgboost import Booster

ROOT = Path(__file__).resolve().parents[1]
CURRENT = ROOT / "artifacts/current"


class CaptureBooster:
    def __setstate__(self, state):
        self.saved_state = state


def main():
    manifest_path = CURRENT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if "source_bundle_id" in manifest:
        raise ValueError("Paket aktif sudah diadaptasi; tidak perlu konversi ulang")
    original_id = manifest["bundle_id"]
    archive = ROOT / f"dashboard_bundle_{original_id}.zip"
    if not archive.is_file():
        raise ValueError("Simpan ZIP sumber sebelum mengadaptasi model")
    for relative, metadata in manifest["artifacts"].items():
        path = (CURRENT / relative).resolve()
        if not path.is_relative_to(CURRENT.resolve()):
            raise ValueError("Path artefak di luar paket")
        if hashlib.sha256(path.read_bytes()).hexdigest() != metadata["sha256"]:
            raise ValueError(f"Checksum sumber tidak cocok: {relative}")
    if version("xgboost") != "3.4.1":
        raise ValueError("Pemulihan snapshot ini hanya diverifikasi untuk XGBoost 3.4.1")
    with patch("xgboost.core.Booster", CaptureBooster):
        pipeline = joblib.load(CURRENT / "models/model_pipeline.joblib")
    state = pipeline.named_steps["clf"]._Booster.saved_state
    if set(state) != {"handle"}:
        raise ValueError("Struktur snapshot tidak dikenali")
    payload = state["handle"]
    marker = b"L" + (5).to_bytes(8, "big", signed=True) + b"Model"
    if payload.count(marker) != 1 or payload[-1:] != b"}":
        raise ValueError("Struktur UBJSON tidak dikenali")
    start = payload.find(marker) + len(marker)
    model_bytes = bytearray(payload[start:-1])
    if not model_bytes.startswith(b"{L" + (7).to_bytes(8, "big", signed=True) + b"learner"):
        raise ValueError("Isi native Model tidak dikenali")
    booster = Booster()
    booster.load_model(model_bytes)
    pipeline.named_steps["clf"]._Booster = booster

    # Keep an immutable copy of the extracted source before changing the active model.
    source_copy = ROOT / "artifacts/colab" / original_id
    if source_copy.exists():
        raise ValueError("Salinan sumber sudah ada; periksa status adaptasi sebelum mengulang")
    shutil.copytree(CURRENT, source_copy)
    staging = ROOT / "tmp" / f"model-{original_id}-windows.joblib"
    staging.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, staging)
    reloaded = joblib.load(staging)
    schema = json.loads((CURRENT / "models/feature_schema.json").read_text(encoding="utf-8"))
    reference = pd.read_parquet(CURRENT / "data/prediction_reference.parquet")
    values = reference[schema["feature_order"]]
    predicted = reloaded.predict(values)
    scores = reloaded.predict_proba(values)[:, list(reloaded.classes_).index(1)]
    mismatches = int(np.count_nonzero(predicted != reference.y_pred.to_numpy()))
    max_error = float(np.max(np.abs(scores - reference.risk_score.to_numpy())))
    if mismatches or not np.isfinite(max_error) or max_error > 1e-6:
        raise ValueError(f"Parity pemulihan gagal: kelas={mismatches}, skor={max_error}")

    model_path = CURRENT / "models/model_pipeline.joblib"
    model_bytes = staging.read_bytes()
    manifest["source_bundle_id"] = original_id
    manifest["source_zip_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
    manifest["bundle_id"] = original_id + "-windows"
    manifest["adapted_at"] = datetime.now(timezone.utc).isoformat()
    manifest["runtime_python"] = platform.python_version()
    manifest["runtime_extra_dependencies"] = {"dill": version("dill")}
    manifest["adaptation"] = "Recovered native UBJSON Model from XGBoost snapshot; reserialized pipeline on Windows; no retraining"
    manifest["model_checks"] = dict(n_checked=len(reference), n_class_mismatches=mismatches, max_abs_score_error=max_error)
    model_info = manifest["artifacts"]["models/model_pipeline.joblib"]
    model_info["sha256"] = hashlib.sha256(model_bytes).hexdigest()
    model_info["size_bytes"] = len(model_bytes)
    model_path.write_bytes(model_bytes)
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(dict(bundle_id=manifest["bundle_id"], source_copy=str(source_copy),
                         **manifest["model_checks"]), indent=2))


if __name__ == "__main__":
    main()
