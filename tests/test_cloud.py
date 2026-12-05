import unittest
from pathlib import Path
from unittest.mock import patch

from dashboard.data import read_manifest, BundleError
from dashboard.prediction import load_model

ROOT = Path(__file__).resolve().parents[1]


class CloudTests(unittest.TestCase):
    def test_active_bundle_uses_native_model_and_preprocessing_only(self):
        bundle = ROOT / 'artifacts/current'
        manifest = read_manifest(bundle)
        self.assertEqual(manifest.get('inference_format'), 'xgboost-ubjson-v1')
        self.assertNotIn('models/model_pipeline.joblib', manifest['artifacts'])
        self.assertTrue((bundle / 'models/xgboost.ubj').is_file())
        load_model.clear()
        with patch('dashboard.prediction.joblib.load', wraps=__import__('joblib').load) as loader:
            model = load_model(bundle, manifest['bundle_id'])
        self.assertEqual([Path(c.args[0]).name for c in loader.call_args_list], ['preprocessor.joblib'])
        self.assertEqual(list(model.classes_), [0, 1])

    def test_missing_native_model_is_reported_without_fallback(self):
        import tempfile
        import shutil
        with tempfile.TemporaryDirectory() as folder:
            bundle = Path(folder) / 'bundle'
            shutil.copytree(ROOT / 'artifacts/current', bundle)
            (bundle / 'models/xgboost.ubj').unlink(missing_ok=True)
            with self.assertRaises(BundleError):
                load_model(bundle, read_manifest(bundle)['bundle_id'])
