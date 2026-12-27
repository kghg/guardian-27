"""No network, real browser or user files needed."""
import json
import unittest
from tools import build_trial_kit as kit


class TrialKitTests(unittest.TestCase):
    def setUp(self):
        self.files = {
            "manifest.json": json.dumps({
                "manifest_version": 3,
                "background": {"service_worker": "worker.js"},
                "options_page": "options.html",
                "content_scripts": [{"js": ["content.js"], "css": ["style.css"]}],
                "web_accessible_resources": [{"resources": ["page.html"]}],
                "declarative_net_request": {"rule_resources": [{"path": "rules.json"}]},
            }),
            "rules.json": '[{"id":1}]',
            **dict.fromkeys(["worker.js", "options.html", "content.js", "style.css", "page.html"], b"x"),
        }

    def test_complete(self):
        kit.validate_extension(self.files)

    def test_missing_or_empty_resource(self):
        for name in self.files.keys() - {"manifest.json", "rules.json"}:
            with self.subTest(name=name), self.assertRaises(ValueError):
                kit.validate_extension({**self.files, name: b""})

    def test_invalid_rules(self):
        for data in ("[]", "{}", "["):
            with self.subTest(data=data), self.assertRaises(ValueError):
                kit.validate_extension({**self.files, "rules.json": data})
        del self.files["rules.json"]
        with self.assertRaises(KeyError):
            kit.validate_extension(self.files)
