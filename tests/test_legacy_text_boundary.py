"""No training packages, external models or browsing data required."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]


class LegacyBoundary(unittest.TestCase):
    def test_engine_independent(self):
        with patch.dict(sys.modules, {"text_ml": None}), patch.object(
                sys, "path", [str(ROOT)] + sys.path):
            from guardian import Guardian, DEFAULT_CONFIG
            config = dict(DEFAULT_CONFIG, blocklist=str(ROOT / "blocklist.example.txt"))
            with self.assertRaisesRegex(ValueError, "legacy pickle/joblib"):
                Guardian(dict(config, trusted_local_model=True))
            engine = Guardian(dict(config, protection_profile="rules-only"))
            self.assertIn("decision", engine.check_text("weather forecast"))

    def test_legacy_api(self):
        modules = {n: Mock() for n in (
            "joblib", "sklearn", "sklearn.feature_extraction.text",
            "sklearn.linear_model", "sklearn.metrics", "sklearn.pipeline")}
        with patch.dict(sys.modules, modules), patch.object(
                sys, "path", [str(ROOT)] + sys.path):
            spec = importlib.util.spec_from_file_location("legacy", ROOT / "text_ml.py")
            legacy = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(legacy)
            with self.assertRaisesRegex(ValueError, "legacy pickle loading disabled"):
                legacy.HybridFilter.load("unused")
            modules["joblib"].load.assert_not_called()
            rules, model = Mock(), Mock()
            rules.check.return_value = {"blocked": False, "score": 0}
            model.predict_proba.return_value = [[0.4, 0.6]]
            with patch("builtins.open", side_effect=AssertionError("unexpected log")):
                result = legacy.HybridFilter(rules, model).check("synthetic")
            self.assertEqual(result["decision"], "review")


if __name__ == "__main__":
    unittest.main()
