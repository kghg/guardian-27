import json, pathlib, tempfile, unittest, hashlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import monitor as m

class MonitorTests(unittest.TestCase):
    def test_integrity_and_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d); (p/"a").write_bytes(b"a")
            h=hashlib.sha256(b"a").hexdigest()
            self.assertEqual(m.verify_integrity(p,{"a":h})["status"],"PASS")
            (p/"a").write_bytes(b"b")
            self.assertEqual(m.verify_integrity(p,{"a":h})["changed"],["a"])
            self.assertEqual(m.verify_integrity(p,{"missing":h})["missing"],["missing"])
    def test_path_escape_and_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d); (p/"link").symlink_to("/etc/passwd")
            result=m.verify_integrity(p,{"../x":"0"*64,"link":"0"*64})
            self.assertEqual(result["errors"],["../x","link"])
    def test_packages_and_ranges(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d); (p/"requirements.txt").write_text("Pillow==12.3.0\nfoo>=1,<2\n")
            pkgs=m.version_candidates({"packages":[],"requirement_files":["requirements.txt"]},p)
            self.assertEqual(pkgs[0]["version"],None)
            self.assertEqual(pkgs[1]["version"],"12.3.0")
            self.assertEqual(m.latest(pkgs[1],lambda url:{"info":{"version":"13.0.0"}})["status"],"REVIEW_VERSION_DIFFERENCE")
    def test_normalized_python_names(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d); (p/"requirements.txt").write_text("backports.strenum==1.2.3\n")
            pkgs=m.version_candidates({"packages":[{"ecosystem":"PyPI","name":"backports_strenum","version":None}],"requirement_files":["requirements.txt"]},p)
            self.assertEqual(len(pkgs),1)
            self.assertEqual(pkgs[0]["version"],"1.2.3")
    def test_conflicting_pins(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d); (p/"requirements.txt").write_text("a==1\na==2\n")
            with self.assertRaises(ValueError): m.version_candidates({"packages":[],"requirement_files":["requirements.txt"]},p)
    def test_osv_advisories_and_incomplete(self):
        p=[{"name":"Pillow","version":"12.3.0","ecosystem":"PyPI"}]
        r=m.advisories(p,lambda url,payload:{"results":[{"vulns":[{"id":"CVE-2026-112403"}]}]})
        self.assertEqual(r[0]["status"],"ADVISORY_FOUND")
        with self.assertRaises(ValueError): m.advisories(p,lambda *a:{"results":[]})
        r=m.advisories(p,lambda *a:{"results":[{"next_page_token":"more"}]})
        self.assertEqual(r[0]["status"],"INCOMPLETE")
    def test_hf_no_hash_is_not_match(self):
        s={"kind":"hf","repo":"ggml-org/whisper-vad","assets":[{"name":"a","sha256":"0"*64}]}
        result=m.source_metadata(s,lambda url:{"sha":"abc","siblings":[{"rfilename":"a"}]})
        self.assertEqual(result["assets"][0]["status"],"UPSTREAM_HASH_UNAVAILABLE")
    def test_hf_hash_change(self):
        s={"kind":"hf","repo":"ggml-org/whisper-vad","assets":[{"name":"a","sha256":"0"*64}]}
        result=m.source_metadata(s,lambda url:{"sha":"abc","siblings":[{"rfilename":"a","lfs":{"sha256":"1"*64}}]})
        self.assertEqual(result["assets"][0]["status"],"REVIEW_CHANGE")
    def test_nonapproved_hosts_rejected_before_network(self):
        for url in ["http://pypi.org/x","https://example.com/x","https://pypi.org@evil.org/x","https://pypi.org:444/x"]:
            with self.assertRaises(ValueError): m.request(url)
    def test_untrusted_identifiers_rejected(self):
        with self.assertRaises(ValueError): m.safe_id("bad\n::error")
    def test_redirect_rejected(self):
        with self.assertRaises(ValueError): m.NoRedirect().redirect_request(None,None,None,None,None,None)
    def test_manual_source_not_pass(self):
        self.assertEqual(m.source_metadata({"kind":"manual","reason":"needs device"})["status"],"MANUAL_REQUIRED")
    def test_pypi_exact_release(self):
        p={"name":"Pillow","version":"13.0.0","ecosystem":"PyPI"}
        data={"info":{"name":"pillow","version":"13.0.0"},"vulnerabilities":[{"id":"CVE-2026-111497","withdrawn":None}]}
        self.assertEqual(m.pypi_release_advisory(p,lambda u:data)["status"],"ADVISORY_FOUND")
        data["vulnerabilities"][0]["withdrawn"]="2026-12-01"
        self.assertEqual(m.pypi_release_advisory(p,lambda u:data)["advisories"],[])
        del data["vulnerabilities"]
        with self.assertRaises(KeyError):m.pypi_release_advisory(p,lambda u:data)
    def test_pypi_malformed_withdrawal_never_clean(self):
        p={"name":"Pillow","version":"13.0.0","ecosystem":"PyPI"}
        for invalid in (False, True, 0, {}, "", "not-a-date"):
            data={"info":{"name":"Pillow","version":"13.0.0"},"vulnerabilities":[{"id":"CVE-fixture","withdrawn":invalid}]}
            with self.assertRaises(ValueError):m.pypi_release_advisory(p,lambda _:data)
    def test_pypi_identity(self):
        p={"name":"Pillow","version":"13.0.0","ecosystem":"PyPI"}
        with self.assertRaises(ValueError):m.pypi_release_advisory(p,lambda u:{"info":{"name":"pillow","version":"12.0.0"},"vulnerabilities":[]})
    def test_native_blocker_never_clean(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)
            result=m.scan({"project":"fixture","packages":[],"sources":[]},p)
            self.assertTrue(result["attention_required"])
            self.assertEqual(result["native_review"]["status"],"INCOMPLETE")
    def test_review_reasons_preserve_independent_blockers(self):
        data = {"native_review":{"status":"COMPLETE", "known_blockers":[]},
                "wheel_security":{"status":"COMPLETE", "errors":[], "wheels":[]},
                "packages":[], "advisories":[], "pypi_advisories":[], "sources":[], "errors":[]}
        self.assertEqual(m.review_reasons(data), {})
        for group, status in (("packages","UNRESOLVED_PIN"), ("packages","REVIEW_VERSION_DIFFERENCE"),
                              ("advisories","INCOMPLETE"), ("pypi_advisories","ADVISORY_FOUND"),
                              ("sources","MANUAL_REQUIRED"), ("sources","METADATA_ONLY_REVIEW"),
                              ("sources","ERROR")):
            data[group] = [{"status":status}]
            self.assertEqual(m.review_reasons(data), {group+"."+status:1})
            data[group] = []
        data["wheel_security"].update(errors=[{}], wheels=[{"findings":["fixture"]}])
        data["errors"].append({"task":"OSV"})
        self.assertEqual(m.review_reasons(data), {"wheel_errors":1,"wheel_findings":1,"collection_errors":1})

    def test_affected_pin_diagnostics(self):
        import io
        stream = io.StringIO()
        row = {"status":"ADVISORY_FOUND", "name":"fixture", "version":"1",
               "advisories":["ID-" + str(i) for i in range(12)]}
        report = {"advisories":[row], "pypi_advisories":[row], "packages":[]}
        m.log_review_details(report, stream)
        self.assertEqual(stream.getvalue().count("fixture 1 12"), 2)
        self.assertNotIn("ID-10", stream.getvalue())
        row["advisories"] = ["invalid\nmessage"]
        with self.assertRaises(ValueError):
            m.log_review_details(report, stream)

    def test_historical_wheel_requires_exact_match(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            root = pathlib.Path(d)
            (root / "maintenance").mkdir()
            (root / "maintenance/rev-d-findings.json").write_text(json.dumps({
                "pillow":{"sha256":"a"*64, "known_remaining_native_advisory":"fixture"}}))
            for digit, errors, expected in (("a", [], "PRESENT"), ("b", [], "NOT_IN_SCANNED_WHEELS"),
                                             ("b", [{}], "UNKNOWN")):
                wheels = {"wheels":[{"sha256":digit*64, "findings":[]}], "errors":errors}
                with patch("wheel_security.scan", return_value=wheels):
                    result = m.scan({"project":"fixture", "packages":[], "sources":[]}, root)
                self.assertEqual(result["native_review"]["known_blockers"][0]["artifact_match"], expected)
                self.assertTrue(result["attention_required"])

    def test_dnr_condition_restrictions(self):
        import domain_audit as da
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d);raw=b"example.test\n";(p/"domains").write_bytes(raw)
            row={"id":40000,"priority":1,"action":{"type":"block"},"condition":{"requestDomains":["example.test"],"resourceTypes":["main_frame"]}}
            # Complete group count but malformed first rule; fail before flattening.
            (p/"rules").write_text(json.dumps([row]*434))
            with patch.object(da,"EXPECTED",hashlib.sha256(raw).hexdigest()),patch.object(da,"COUNT",1):
                with self.assertRaisesRegex(ValueError,"coverage contract"):
                    da.audit(p/"domains",p/"rules")
    def test_duplicate_remote_json_and_nonstandard_number(self):
        from unittest.mock import patch
        for raw in (b'{"results":[],"results":[{}]}', b'{"value":NaN}', b'{"nested":{"id":"a","id":"b"}}'):
            with patch.object(m,"request",return_value=raw):
                with self.assertRaises(ValueError):m.api("https://api.osv.dev/v1/querybatch")
        with patch.object(m,"request",return_value=b'{"results":[{}]}'):
            self.assertEqual(m.api("https://api.osv.dev/v1/querybatch"),{"results":[{}]})
    def test_osv_bad_continuation_never_clean(self):
        packages=[{"name":"fixture","version":"1","ecosystem":"PyPI"}]
        for token in (None,False,0,{},[],"","a"*4097):
            with self.assertRaises(ValueError):
                m.advisories(packages,lambda *a:{"results":[{"next_page_token":token}]})
        with self.assertRaises(ValueError):
            m.advisories(packages,lambda *a:{"results":[{"vulns":[None]}]})
    def test_duplicate_model_inventory_never_match(self):
        source={"kind":"hf","repo":"example/model","assets":[{"name":"a","sha256":"0"*64}]}
        duplicate={"sha":"abc","siblings":[{"rfilename":"a"},{"rfilename":"a","lfs":{"sha256":"0"*64}}]}
        with self.assertRaises(ValueError):m.source_metadata(source,lambda u:duplicate)
        for siblings in (None,{},[None],[{"rfilename":False}]):
            with self.assertRaises(ValueError):m.source_metadata(source,lambda u:{"sha":"abc","siblings":siblings})
if __name__=="__main__": unittest.main()
