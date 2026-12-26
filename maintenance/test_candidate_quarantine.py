"""Offline tests: no network, install, or runtime invocation."""
import unittest, tempfile, pathlib, hashlib, io, json, base64
from unittest.mock import patch
import candidate_quarantine as q

class Response(io.BytesIO):
    status=200
    def __init__(self, data, headers=None):
        super().__init__(data)
        self.headers={"Content-Length":str(len(data))} if headers is None else headers

class QuarantineTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.out=pathlib.Path(self.t.name)
        self.data=b"synthetic test artifact"
        self.sha=hashlib.sha256(self.data).hexdigest()
        self.e=q.entry("pypi","pillow","14.0","pillow.tar.gz","https://files.pythonhosted.org/a", "sha256",self.sha,len(self.data))
    def test_stage(self):
        r=q.stage(self.e,self.out,opener=lambda _:Response(self.data))
        self.assertEqual(r["status"],"QUARANTINED_NOT_APPROVED")
        self.assertEqual((self.out/r["file"]).read_bytes(),self.data)
        self.assertEqual(r["pending_gates"],q.GATES)
    def test_wrong_digest_cleanup(self):
        with self.assertRaises(ValueError): q.stage(self.e,self.out,opener=lambda _:Response(b"x"*len(self.data)))
        self.assertEqual(list(self.out.iterdir()),[])
    def test_truncated_cleanup(self):
        with self.assertRaises(ValueError): q.stage(self.e,self.out,opener=lambda _:Response(self.data[:-1],{"Content-Length":str(len(self.data))}))
        self.assertEqual(list(self.out.iterdir()),[])
    def test_budget_rejected_before_open(self):
        with self.assertRaises(ValueError): q.stage(self.e,self.out,remaining=1,opener=lambda _:self.fail("opened"))
    def test_unknown_length_over_budget(self):
        e=dict(self.e,size=None)
        with self.assertRaises(ValueError): q.stage(e,self.out,remaining=3,opener=lambda _:Response(self.data,{}))
        self.assertEqual(list(self.out.iterdir()),[])
    def test_encoding_rejected(self):
        with self.assertRaises(ValueError): q.stage(self.e,self.out,opener=lambda _:Response(self.data,{"Content-Encoding":"gzip"}))
    def test_existing_artifact_not_overwritten(self):
        p=self.out/(self.sha+".quarantine")
        p.write_bytes(b"existing")
        with self.assertRaises(FileExistsError): q.stage(self.e,self.out,opener=lambda _:Response(self.data))
        self.assertEqual(p.read_bytes(),b"existing")
    def test_urls(self):
        for url in ["http://files.pythonhosted.org/a","https://evil.example/a","https://user@files.pythonhosted.org/a","https://files.pythonhosted.org:444/a","https://files.pythonhosted.org/a#x"]:
            with self.subTest(url=url), self.assertRaises(ValueError): q.url_check(url,"pypi")
    def test_name_and_digest(self):
        for name in ["../a","/a","a/b",".."]:
            with self.assertRaises(ValueError): q.name(name)
        with self.assertRaises(ValueError): q.entry("pypi","a","1","a","https://files.pythonhosted.org/a","sha512","a"*128)
    def test_pypi_plan(self):
        row={"filename":"pillow-14.0.tar.gz","packagetype":"sdist","yanked":False,"url":self.e["url"],"size":len(self.data),"digests":{"sha256":self.sha}}
        meta={"info":{"name":"Pillow","version":"14.0"},"urls":[dict(row,yanked=True),row]}
        self.assertEqual(len(q.package_plan({"name":"pillow","ecosystem":"PyPI","version":"13.0"},lambda _:meta)),1)
        self.assertEqual(q.package_plan({"name":"pillow","ecosystem":"PyPI","version":"14.0"},lambda _:meta),[])
        with self.assertRaises(ValueError): q.package_plan({"name":"other","ecosystem":"PyPI"},lambda _:meta)
    def test_oversize_is_blocked_without_transfer(self):
        root = self.out / "repo"
        (root / "maintenance").mkdir(parents=True)
        pkg = {"name": "torch", "ecosystem": "PyPI", "version": None}
        reg = {"project": "fixture", "packages": [pkg], "sources": []}
        (root / "maintenance/registry.json").write_text(json.dumps(reg))
        row = {"filename": "torch-2.16.0-cp313-cp313-manylinux_2_28_x86_64.whl",
               "size": 547190759, "packagetype": "bdist_wheel", "yanked": False,
               "url": self.e["url"], "digests": {"sha256": self.sha}}
        def query(_):
            return {"info": {"name": "torch", "version": "2.16.0"}, "urls": [row]}
        with patch.object(q, "open_artifact") as opener:
            report = q.run(root, self.out / "blocked", download=True, query=query, opener=opener)
            opener.assert_not_called()
        self.assertEqual(report["discovery"], [{
            "component": "torch", "status": "BLOCKED_SIZE", "filename": row["filename"],
            "bytes": row["size"], "limit_bytes": 256 * 1024**2}])
        self.assertFalse(report["activation"])
        self.assertEqual(report["candidate_count"], 0)
        self.assertEqual(report["staged"], [])
        with patch.object(q, "run", return_value=report), patch("sys.argv", ["q", "--online", "--output", "unused"]):
            self.assertEqual(q.main(), 2)
        row["size"] = q.MAX_FILE
        self.assertEqual(q.package_plan(pkg, query)[0]["size"], q.MAX_FILE)
        for bad in (0, -1, True, "large"):
            row["size"] = bad
            with self.assertRaisesRegex(ValueError, "artifact size"):
                q.package_plan(pkg, query)

    def test_npm(self):
        h=hashlib.sha512(self.data).digest()
        meta={"name":"a","version":"2","dist":{"tarball":"https://registry.npmjs.org/a/-/a-2.tgz","integrity":"sha512-"+base64.b64encode(h).decode()}}
        p=q.package_plan({"name":"a","ecosystem":"npm","version":"1"},lambda _:meta)
        self.assertEqual(p[0]["digest"],h.hex())
    def test_git_blob(self):
        h=hashlib.sha1(("blob %d\0"%len(self.data)).encode()+self.data).hexdigest()
        e=q.entry("git","domain-corpus","a"*40,"Adult","https://raw.githubusercontent.com/a/b/"+("a"*40)+"/Adult","git-sha1",h,len(self.data))
        self.assertEqual(q.stage(e,self.out,opener=lambda _:Response(self.data))["sha256"],self.sha)
    def test_hf_pinned(self):
        s={"kind":"hf","id":"model","repo":"owner/model","assets":[{"name":"a.bin","sha256":"0"*64}]}
        meta={"id":"owner/model","sha":"a"*40,"siblings":[{"rfilename":"a.bin","lfs":{"sha256":self.sha,"size":len(self.data)}}]}
        rows=q.source_plan(s,lambda _:meta)
        self.assertIn("a"*40,rows[0]["url"])
        with self.assertRaises(ValueError): q.source_plan(s,lambda _:dict(meta,sha="main"))
    def test_github_asset(self):
        s={"kind":"github_release","id":"x","repo":"owner/repo","version":"v1","stage_assets":["a.zip"]}
        row={"name":"a.zip","state":"uploaded","digest":"sha256:"+self.sha,"browser_download_url":"https://github.com/owner/repo/releases/download/v2/a.zip","size":len(self.data)}
        meta={"draft":False,"prerelease":False,"tag_name":"v2","assets":[row]}
        self.assertEqual(len(q.source_plan(s,lambda _:meta)),1)
        with self.assertRaises(ValueError): q.source_plan(s,lambda _:dict(meta,prerelease=True))
    def test_run_no_activation_and_separate_directory(self):
        root=self.out/"repo"; (root/"maintenance").mkdir(parents=True)
        reg={"project":"test","packages":[{"name":"pillow","ecosystem":"PyPI","version":"13"}],"sources":[]}
        (root/"maintenance/registry.json").write_text(json.dumps(reg))
        row={"filename":"pillow.tar.gz","packagetype":"sdist","yanked":False,"url":self.e["url"],"size":len(self.data),"digests":{"sha256":self.sha}}
        query=lambda _:{"info":{"name":"pillow","version":"14"},"urls":[row]}
        with self.assertRaises(ValueError): q.run(root,root/"bad",query=query)
        dest=self.out/"candidate"
        report=q.run(root,dest,download=True,query=query,opener=lambda _:Response(self.data))
        self.assertFalse(report["activation"])
        self.assertEqual(report["staged"][0]["status"],"QUARANTINED_NOT_APPROVED")
        self.assertTrue((dest/"report.json").is_file())
        with self.assertRaises(FileExistsError): q.run(root,dest,query=query)
    def test_metadata_failure_is_not_clean(self):
        root=self.out/"repo"; (root/"maintenance").mkdir(parents=True)
        (root/"maintenance/registry.json").write_text(json.dumps({"project":"test","packages":[{"name":"pillow","ecosystem":"PyPI","version":"13"}],"sources":[]}))
        def fail(_): raise OSError("network")
        report=q.run(root,self.out/"candidate",query=fail)
        self.assertEqual(report["status"],"REVIEW_REQUIRED")
        self.assertEqual(report["discovery"][0]["status"],"ERROR")
        self.assertFalse(report["activation"])

if __name__=="__main__": unittest.main(verbosity=2)
