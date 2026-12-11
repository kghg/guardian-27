import hashlib, json, pathlib, unittest
from guardian import Guardian, DEFAULT_CONFIG
import domain_public
R = pathlib.Path(__file__).resolve().parents[1]
class RevOPublicDomains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Guardian(dict(DEFAULT_CONFIG, protection_profile="rules-only", semantic_required=False))
    def test_pins_and_counts(self):
        prov = json.loads((R / "policy/domain_public/provenance.json").read_text())
        for f in ("adult_public.txt", "bypass.txt"):
            self.assertEqual(hashlib.sha256((R / "policy/domain_public" / f).read_bytes()).hexdigest(), prov[f]["sha256"])
            self.assertEqual(len(domain_public.load(f)), prov[f]["count"])
    def test_dnr_rules_cover_lists_exactly(self):
        for f, rs in (("adult_public.txt", "adult_public_lists.json"), ("bypass.txt", "bypass_endpoints.json")):
            rules = json.loads((R / "extension" / rs).read_text())
            names = [d for r in rules for d in r["condition"]["requestDomains"]]
            self.assertEqual(set(names), set(domain_public.load(f))); self.assertEqual(len(names), len(set(names)))
            self.assertTrue(all(r["condition"]["resourceTypes"] == ["main_frame", "sub_frame"] and r["action"]["type"] == "block" for r in rules))
    def test_block_subdomains_and_bypass(self):
        a = sorted(domain_public.load("adult_public.txt"))[100]; b = sorted(domain_public.load("bypass.txt"))[100]
        for u in (f"https://{a}/", f"https://x.y.{a}/p", f"https://{b}/"):
            self.assertEqual(self.g.check_url(u)["decision"], "block", u)
        self.assertNotIn("domain-list", self.g.check_url(f"https://{a}.invalid/")["reasons"])
    def test_reviewed_exceptions_and_protected(self):
        for u in ("https://www.cafepress.com/", "https://suruga-ya.jp/", "https://tailscale.com/", "https://ngrok.com/", "https://www.google.com/", "https://www.youtube.com/", "https://github.com/"):
            self.assertNotIn("domain-list", self.g.check_url(u)["reasons"], u)
    def test_tamper_rejected(self):
        import tempfile, shutil
        with tempfile.TemporaryDirectory() as d:
            shutil.copy(R / "policy/domain_public/bypass.txt", d); p = pathlib.Path(d) / "bypass.txt"; p.write_bytes(p.read_bytes() + b"evil.example\n")
            with self.assertRaises(ValueError): domain_public.load("bypass.txt", root=d)
    def test_manifest_rulesets(self):
        m = json.loads((R / "extension/manifest.json").read_text()); ids = {r["id"]: r for r in m["declarative_net_request"]["rule_resources"]}
        for i in ("adult_public_lists", "bypass_endpoints", "domain_exceptions"): self.assertTrue(ids[i]["enabled"])
if __name__ == "__main__": unittest.main()
