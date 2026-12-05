"""Export the trusted pipeline to native XGBoost + preprocessing, without fit."""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dashboard.data import read_manifest, artifact_path
from dashboard.prediction import load_model, check_prediction_parity


def main():
    current = ROOT / 'artifacts/current'
    manifest = read_manifest(current)
    if manifest.get('inference_format') == 'xgboost-ubjson-v1':
        raise ValueError('Paket sudah memakai format deployment portable.')
    original = artifact_path(current, 'models/model_pipeline.joblib', manifest['bundle_id'])
    pipeline = joblib.load(original)
    staging = ROOT / 'tmp/cloud-bundle'
    if staging.exists():
        raise ValueError('Staging sudah ada; periksa hasil ekspor sebelumnya.')
    shutil.copytree(current, staging)
    joblib.dump(pipeline[:-1], staging / 'models/preprocessor.joblib')
    pipeline.named_steps['clf'].save_model(staging / 'models/xgboost.ubj')
    old_id = manifest['bundle_id']
    manifest['parent_bundle_id'] = old_id
    manifest['bundle_id'] = old_id.removesuffix('-windows') + '-portable-v1'
    manifest['inference_format'] = 'xgboost-ubjson-v1'
    manifest['adaptation'] = 'Native XGBClassifier UBJSON + fitted sklearn preprocessing; no retraining'
    del manifest['artifacts']['models/model_pipeline.joblib']
    for name in ['models/preprocessor.joblib', 'models/xgboost.ubj']:
        data = (staging / name).read_bytes()
        manifest['artifacts'][name] = dict(sha256=hashlib.sha256(data).hexdigest(), size_bytes=len(data))
    (staging / 'models/model_pipeline.joblib').unlink()
    (staging / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    reference = pd.read_parquet(staging / 'data/prediction_reference.parquet')
    schema = json.loads((staging / 'models/feature_schema.json').read_text(encoding='utf-8'))
    result = check_prediction_parity(load_model(staging, manifest['bundle_id']), reference, schema)
    if result['n_class_mismatches'] or result['max_abs_score_error'] > 1e-6:
        raise ValueError(f'Parity gagal: {result}')
    backup = ROOT / 'artifacts/windows' / old_id
    if backup.exists():
        raise ValueError('Backup sudah ada; periksa sebelum mengganti paket aktif.')
    shutil.copytree(current, backup)
    for name in ['models/preprocessor.joblib', 'models/xgboost.ubj', 'manifest.json']:
        shutil.copy2(staging / name, current / name)
    original.unlink()  # The full source bundle is retained in artifacts/windows/.
    print(json.dumps(dict(bundle_id=manifest['bundle_id'], **result), indent=2))


if __name__ == '__main__':
    main()
