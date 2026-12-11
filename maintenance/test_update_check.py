#!/usr/bin/env python3
"""Offline tests for update_check.py (mocked official APIs, no network)."""
import hashlib, json, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import update_check as uc

H = "a" * 64
REG = {"project": "Guardian", "packages": [{"ecosystem": "PyPI", "name": "onnxruntime", "version": "1.23.2"},
                                           {"ecosystem": "PyPI", "name": "pillow", "version": "13.0.0"},
                                           {"ecosystem": "PyPI", "name": "brotli", "version": "1.2.0"}],
       "requirement_files": [],
       "sources": [{"id": "NudeNet-weights", "kind": "github_release", "repo": "notAI-tech/NudeNet", "version": "v3.4-weights"},
                   {"id": "Brotli", "kind": "github_release", "repo": "google/brotli", "version": "v1.2.0"},
                   {"id": "Node.js", "kind": "github_release", "repo": "nodejs/node", "version": "v22.16.0"}]}

def fake(responses):
    def query(url, payload=None):
        for k, v in responses.items():
            if k in url:
                return v(payload) if callable(v) else v
        raise ValueError("unexpected url " + url)
    return query

def pypi(version, sha=H):
    return {"info": {"version": version}, "urls": [{"filename": "x-%s-cp313-cp313-manylinux_2_28_x86_64.whl" % version, "packagetype": "bdist_wheel",
                                                     "digests": {"sha256": sha}, "upload_time": "2026-11-13T11:07:15"}]}

BASE = {"pypi.org/pypi/onnxruntime/json": pypi("1.32.0"), "pypi.org/pypi/pillow/json": pypi("13.0.0"),
        "pypi.org/pypi/brotli/json": pypi("1.2.1"),
        "api.osv.dev": lambda p: {"results": [{"vulns": [{"id": "CVE-2026-111497"}]} if q["package"]["name"] == "brotli" else {} for q in p["queries"]]},
        "repos/notAI-tech/NudeNet/releases/latest": {"tag_name": "v3.4-weights", "assets": [{"name": "640m.onnx", "size": 1, "digest": None}]},
        "repos/google/brotli/releases/latest": {"tag_name": "v1.2.1", "published_at": "2026-10-21T19:27:34Z", "assets": [{"name": "a.tar.gz", "size": 2, "digest": "sha256:" + H}]},
        "repos/nodejs/node/releases/latest": {"tag_name": "v27.0.0-alpha.1", "assets": []},
        "nodejs.org/dist/index.json": [{"version": "v26.15.0", "lts": "Krypton", "date": "2026-12-01"}, {"version": "v22.22.9", "lts": "Jod", "date": "2026-11-01"}]}

class Versions(unittest.TestCase):
    def test_parse_and_compare(self):
        self.assertEqual(uc.compare("1.23.2", "v1.32.0"), -1)
        self.assertEqual(uc.compare("13.0.0", "13.0.0"), 0)
        self.assertEqual(uc.compare("2.5.5", "2.3.5"), 1)
        self.assertEqual(uc.compare("76.1", "release-79.1"), -1)
        self.assertEqual(uc.compare("1.0", "1.0rc1"), 1)
        self.assertIsNone(uc.compare("4.13.0.92", "95"))     # scheme mismatch -> human review
        self.assertIsNone(uc.compare("main", "latest"))
    def test_prerelease_never_proposed(self):
        self.assertEqual(uc.classify("v22.16.0", "v27.0.0-alpha.1", []), "REVIEW_PRERELEASE")
    def test_security_classification(self):
        self.assertEqual(uc.classify("1.2.0", "1.2.1", ["CVE-x"]), "SECURITY_UPDATE")
        self.assertEqual(uc.classify("1.2.1", "1.2.1", ["CVE-x"]), "ADVISORY_NO_FIX_RELEASED")
        self.assertEqual(uc.classify("1.2.1", "1.2.1", []), "UP_TO_DATE")

class Plan(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = pathlib.Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def plan(self, resp=BASE):
        return uc.check(REG, self.root, query=fake(resp), read=lambda u: b"", workers=2)
    def test_statuses(self):
        p = self.plan(); s = {(i["kind"], i["component"]): i for i in p["items"]}
        self.assertEqual(s[("pypi", "onnxruntime")]["status"], "UPDATE_AVAILABLE")
        self.assertEqual(s[("pypi", "pillow")]["status"], "UP_TO_DATE")
        self.assertEqual(s[("pypi", "brotli")]["status"], "SECURITY_UPDATE")
        self.assertEqual(s[("github_release", "NudeNet-weights")]["status"], "UP_TO_DATE")
        self.assertEqual(s[("github_release", "Brotli")]["publisher_digests"][0]["sha256"], H)
        node = s[("nodejs_dist", "Node.js")]
        self.assertEqual((node["latest_same_major"], node["status"]), ("v22.22.9", "UPDATE_AVAILABLE"))
        self.assertEqual(uc.exit_code(p), 4)
        self.assertFalse(p["activation"])
    def test_plan_hash_is_content_addressed(self):
        a, b = self.plan(), self.plan()
        self.assertEqual(a["plan_sha256"], b["plan_sha256"])
        body = json.dumps(a["items"], sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(body).hexdigest(), a["plan_sha256"])
    def test_bad_publisher_digest_is_error_not_clean(self):
        r = dict(BASE); r["pypi.org/pypi/pillow/json"] = pypi("13.0.0", sha="not-a-hash")
        p = self.plan(r)
        self.assertIn("pillow", [e["component"] for e in p["errors"]]); self.assertEqual(uc.exit_code(p), 2)
    def test_network_failure_is_error(self):
        r = dict(BASE); r["api.osv.dev"] = lambda p: (_ for _ in ()).throw(OSError("down"))
        self.assertEqual(uc.exit_code(self.plan(r)), 2)
    def test_online_flag_required(self):
        with self.assertRaises(SystemExit): uc.main([])
    def test_approval_rejects_edited_plan(self):
        p = self.plan(); f = self.root / "plan.json"
        p["items"][0]["latest"] = "9.9.9"; f.write_text(json.dumps(p))
        self.assertEqual(uc.main(["--online", "--approve", p["plan_sha256"], "--plan", str(f), "--stage", str(self.root / "s")]), 2)
        self.assertFalse((self.root / "s").exists())

class Npm(unittest.TestCase):
    def test_npm_sources(self):
        reg = dict(REG, sources=REG["sources"] + [{"id": "nsfwjs", "kind": "npm", "package": "nsfwjs", "version": "4.2.1"},
                                                  {"id": "tfjs", "kind": "npm", "package": "@tensorflow/tfjs", "version": "4.22.0"}])
        r = dict(BASE)
        r["registry.npmjs.org/nsfwjs/latest"] = {"version": "4.4.0", "dist": {"integrity": "sha512-AAAA"}}
        r["registry.npmjs.org/@tensorflow%2Ftfjs/latest"] = {"version": "4.22.0", "dist": {"integrity": "sha512-BBBB"}}
        with tempfile.TemporaryDirectory() as t:
            p = uc.check(reg, pathlib.Path(t), query=fake(r), read=lambda u: b"", workers=2)
        s = {(i["kind"], i["component"]): i for i in p["items"]}
        self.assertEqual(s[("npm", "nsfwjs")]["status"], "UPDATE_AVAILABLE")
        self.assertEqual(s[("npm", "nsfwjs")]["latest_integrity"], "sha512-AAAA")
        self.assertEqual(s[("npm", "@tensorflow/tfjs")]["status"], "UP_TO_DATE")
    def test_npm_without_integrity_is_error(self):
        reg = dict(REG, sources=[{"id": "nsfwjs", "kind": "npm", "package": "nsfwjs", "version": "4.2.1"}])
        r = dict(BASE); r["registry.npmjs.org/nsfwjs/latest"] = {"version": "4.4.0", "dist": {}}
        with tempfile.TemporaryDirectory() as t:
            p = uc.check(reg, pathlib.Path(t), query=fake(r), read=lambda u: b"", workers=2)
        self.assertIn("nsfwjs", [e["component"] for e in p["errors"]])

if __name__ == "__main__":
    unittest.main(verbosity=2)
