import base64,csv,hashlib,io,pathlib,tempfile,unittest,zipfile
from unittest.mock import patch
import wheel_security as w
class WheelSecurityTests(unittest.TestCase):
    def fixture(self,root,extra=None,tamper=False,omit=False,duplicate=False,name="fixture",version="1"):
        p=root/"fixture-1-py3-none-any.whl"
        meta="fixture-1.dist-info/METADATA";record="fixture-1.dist-info/RECORD"
        data={meta:f"Name: {name}\nVersion: {version}\n".encode(),"fixture.py":b"pass\n"}
        if extra:data.update(extra)
        out=io.StringIO();cw=csv.writer(out)
        for k,v in data.items():
            if omit and k=="fixture.py":continue
            cw.writerow([k,"sha256="+base64.urlsafe_b64encode(hashlib.sha256(v).digest()).decode().rstrip("="),len(v)])
        cw.writerow([record,"",""])
        with zipfile.ZipFile(p,"w") as z:
            for k,v in data.items():z.writestr(k,b"evil" if tamper and k=="fixture.py" else v)
            z.writestr(record,out.getvalue())
            if duplicate:z.writestr("FIXTURE.py",b"pass\n")
        return p
    def test_decoder_metadata_without_library_label(self):
        for name, bad, fixed in [("Brotli", "1.2.0", "1.2.1"),
                                 ("brotlicffi", "1.2.0.0", "1.2.1.0")]:
            self.assertTrue(w.decoder_findings(name, bad))
            self.assertTrue(w.decoder_findings(name, fixed + "rc1"))
            self.assertFalse(w.decoder_findings(name, fixed))
        with tempfile.TemporaryDirectory() as d:
            p = self.fixture(pathlib.Path(d), name="Brotli", version="1.2.0")
            with self.assertRaisesRegex(ValueError, "Brotli"):
                w.reject_known_affected("brotli==1.2.0 --hash=sha256:" + w.sha(p), p.parent)

    def test_valid_fixture(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.fixture(pathlib.Path(d))
            self.assertEqual(w.wheel(p)["record_files"],2)
            w.reject_known_affected("fixture==1 --hash=sha256:"+w.sha(p),p.parent)
    def test_known_hash_refuses_even_without_wheel(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"quarantined"):
                w.reject_known_affected("pillow==13.0.0 --hash=sha256:"+w.BROKEN_HASH,d)
    def test_known_native_label_refuses_selected_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.fixture(pathlib.Path(d),{"fixture.libs/libbrotlidec-deadbeef.so.1.2.0":b"native fixture"})
            self.assertTrue(w.wheel(p)["findings"])
            with self.assertRaisesRegex(ValueError,"Brotli"):
                w.reject_known_affected("fixture==1 --hash=sha256:"+w.sha(p),p.parent)
            w.reject_known_affected("other==1 --hash=sha256:"+"a"*64,p.parent)
    def test_fixed_label_not_approval(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.fixture(pathlib.Path(d),{"fixture.libs/libbrotlidec.so.1.2.1":b"native fixture"})
            self.assertFalse(w.wheel(p)["findings"])
            self.assertEqual(w.scan(p.parent)["status"],"INCOMPLETE_SECURITY_REVIEW")
    def test_corrupt_record(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.fixture(pathlib.Path(d),tamper=True)
            with self.assertRaises(ValueError):w.wheel(p)
    def test_missing_record(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.fixture(pathlib.Path(d),omit=True)
            with self.assertRaisesRegex(ValueError,"coverage"):w.wheel(p)
    def test_path_and_case_collision(self):
        for kw in ({"extra":{"../escape":b"x"}},{"duplicate":True}):
            with tempfile.TemporaryDirectory() as d:
                p=self.fixture(pathlib.Path(d),**kw)
                with self.assertRaisesRegex(ValueError,"unsafe or duplicate"):w.wheel(p)
    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            p=self.fixture(pathlib.Path(d))
            with patch.object(w,"MAX_TOTAL",1):
                with self.assertRaisesRegex(ValueError,"budget"):w.wheel(p)
if __name__=="__main__":unittest.main()
