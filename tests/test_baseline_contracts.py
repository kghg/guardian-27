"""Offline checks for the development baseline. No real browser launch."""
import contextlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.wheel_lock import checked_lock

EXT = ROOT / "extension"


class Options(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts = []
        self.inside = False
        self.inline = []
        self.ids = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data:
            self.ids.append(data["id"])
        self.inline.extend(k for k, v in attrs if k.startswith("on"))
        if tag == "script":
            self.inside = True
            self.scripts.append(data.get("src"))

    def handle_endtag(self, tag):
        if tag == "script":
            self.inside = False

    def handle_data(self, data):
        if self.inside and data.strip():
            self.inline.append("script")


class BaselineContracts(unittest.TestCase):
    def test_options_and_manifest(self):
        manifest = json.loads((EXT / "manifest.json").read_text())
        self.assertEqual(manifest["manifest_version"], 3)
        self.assertEqual(set(manifest["permissions"]), {
            "storage", "tabs", "webNavigation", "alarms", "declarativeNetRequest", "scripting"})
        self.assertEqual(set(manifest["optional_host_permissions"]), {"http://*/*", "https://*/*"})
        self.assertEqual(manifest["options_page"], "options.html")
        page = Options()
        page.feed((EXT / "options.html").read_text(encoding="utf8"))
        page.close()
        self.assertFalse(page.inline)
        self.assertEqual(len(page.ids), len(set(page.ids)))
        self.assertTrue({"serverUrl", "token", "save", "test"} <= set(page.ids))
        self.assertEqual(page.scripts, ["locked_search_data.js", "locked_search_fuzzy_exceptions.js",
                                        "search_routes.js", "secure_ipc.js", "options.js"])
        paths = page.scripts + [manifest["background"]["service_worker"]]
        for entry in manifest["content_scripts"]:
            paths.extend(entry.get("js", []))
            paths.extend(entry.get("css", []))
        for entry in manifest["web_accessible_resources"]:
            paths.extend(entry["resources"])
        rules = manifest["declarative_net_request"]["rule_resources"]
        self.assertEqual(len(rules), len({r["id"] for r in rules}))
        paths.extend(r["path"] for r in rules)
        for path in paths:
            target = EXT / path
            self.assertTrue(target.resolve().is_relative_to(EXT) and target.is_file(), path)

    def test_installed_probe_contract_only(self):
        manifest = json.loads((EXT / "manifest.json").read_text())
        ids = [r["id"] for r in manifest["declarative_net_request"]["rule_resources"] if r["enabled"]]
        api = MagicMock()
        browser = api.sync_playwright.return_value.__enter__.return_value.chromium
        context = browser.launch_persistent_context.return_value
        worker = MagicMock()
        context.service_workers = [worker]
        for version, rules, valid in [(manifest["version"], ids, True),
                                      ("stale", ids, False), (manifest["version"], [], False)]:
            with self.subTest(version=version, valid=valid), patch.dict(
                    sys.modules, {"playwright": MagicMock(), "playwright.sync_api": api}
            ), contextlib.redirect_stdout(io.StringIO()):
                context.close.reset_mock()
                worker.evaluate.return_value = dict(manifest=version, rules=rules, css="function")
                with contextlib.nullcontext() if valid else self.assertRaises(SystemExit):
                    runpy.run_path(str(ROOT / "tests/browser_v26_installed.py"))
                context.close.assert_called_once()

    def test_reference_pins(self):
        for req, lock in [("rules", "linux-cp313-x86_64"), ("visual", "bundled-wheels")]:
            pins = [line.strip().lower() for line in (ROOT / f"requirements-{req}.txt").read_text().splitlines()
                    if line.strip() and not line.startswith("#")]
            locked = checked_lock(ROOT / "manifests" / f"{lock}.candidate.lock")
            self.assertCountEqual(pins, [line.split()[0].lower() for line in locked.splitlines()])


if __name__ == "__main__":
    unittest.main()
