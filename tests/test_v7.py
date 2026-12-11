import sys,os,unittest,threading,time,json,tempfile,concurrent.futures,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from guardian import Guardian,DEFAULT_CONFIG
from profiles import describe,apply_profile
from portable_policy import decide
from singleflight import SingleFlight
from tools.cost import estimate
from tools.init_config import create
class V7(unittest.TestCase):
    def test_profile_explicit(self):
        g=Guardian(dict(DEFAULT_CONFIG,protection_profile='rules-only',visual_model_dir='/missing',blocklist='blocklist.example.txt'))
        self.assertEqual(g.check_api_text('neutral forecast','post')['decision'],'allow');self.assertFalse(g.has_detector)
        self.assertEqual(g.check_image_bytes(b'neutral')['decision'],'unknown');self.assertEqual(g.check_browser_audio(b'neutral')['decision'],'unknown');self.assertEqual(g.check_browser_video(b'neutral')['decision'],'unknown');self.assertEqual(describe(g)['coverage'],'limited-rules-only')
    def test_rules_without_site_packages(self):
        code='from guardian import Guardian,DEFAULT_CONFIG;g=Guardian(dict(DEFAULT_CONFIG,protection_profile="rules-only"));assert g.check_api_text("neutral weather forecast","post")["decision"]=="allow";assert g.check_browser_video(b"neutral")["decision"]=="unknown"'
        r=subprocess.run([sys.executable,"-S","-c",code],cwd=ROOT,capture_output=True,text=True,timeout=10);self.assertEqual(r.returncode,0,r.stderr)
    def test_ai_no_downgrade(self):
        g=Guardian(dict(DEFAULT_CONFIG,blocklist='blocklist.example.txt'));self.assertEqual(g.check_api_text('neutral forecast','post')['decision'],'unknown');self.assertEqual(describe(g)['profile'],'local-ai')
    def test_bad_profile(self):
        with self.assertRaises(ValueError):apply_profile({'protection_profile':'automatic'})
    def test_policy_vectors(self):
        for x in json.loads((ROOT/'contracts/policy_cases.json').read_text()):self.assertEqual(decide(x['required'],x['evidence']),x['expected'])
    def test_singleflight_concurrent(self):
        f=SingleFlight(wait=2);started=threading.Event();release=threading.Event();count=[]
        def work():count.append(1);started.set();release.wait(1);return {'decision':'allow','reasons':[]}
        with concurrent.futures.ThreadPoolExecutor(2) as ex:
            a=ex.submit(f.run,b'key',work);self.assertTrue(started.wait(1));b=ex.submit(f.run,b'key',work);time.sleep(.05);release.set();r=a.result();s=b.result()
        self.assertEqual(count,[1]);r['reasons'].append('changed');self.assertEqual(s['reasons'],[]);self.assertFalse(f.pending)
    def test_singleflight_limit_timeout(self):
        f=SingleFlight(limit=1,wait=.01);start=threading.Event();release=threading.Event()
        def work():start.set();release.wait(1);return {'decision':'allow'}
        with concurrent.futures.ThreadPoolExecutor(1) as ex:
            a=ex.submit(f.run,b'a',work);self.assertTrue(start.wait(1));self.assertEqual(f.run(b'b',work)['reasons'],['flight-budget']);self.assertEqual(f.run(b'a',work)['reasons'],['flight-timeout']);release.set();a.result()
        self.assertFalse(f.pending)
    def test_failure_and_recovery(self):
        f=SingleFlight();self.assertEqual(f.run(b'a',lambda:1/0)['decision'],'unknown');self.assertEqual(f.run(b'a',lambda:{'decision':'allow'})['decision'],'allow')
    def test_api_flight_integrated(self):
        g=Guardian(dict(DEFAULT_CONFIG,semantic_required=False));g.decisions.clear()
        with patch.object(g.flights,'run',wraps=g.flights.run) as r:g.check_api_text('neutral','post');self.assertEqual(r.call_count,1)
    def test_domain_rules(self):
        from tools.build_domain_rules import compile_rules
        self.assertEqual(compile_rules("# neutral\nexample.test\nexample.test")[0]["condition"]["urlFilter"],"||example.test^")
        self.assertEqual(compile_rules((ROOT/"domains.seed.txt").read_text()),json.loads((ROOT/"extension/domain_rules.json").read_text()))
        for bad in ("https://example.test/","example.test/path","*.example.test","127.0.0.1"):
            self.assertRaises(ValueError,compile_rules,bad)
    def test_cost(self):self.assertEqual(estimate(10,4,.2)['electricity_cost'],.24);self.assertEqual(estimate(10,4,.2,1000)['electricity_cost'],240)
    def test_init_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'config.json';create(p,'rules-only');old=p.read_bytes();self.assertEqual(json.loads(old)['protection_profile'],'rules-only');self.assertRaises(FileExistsError,create,p,'local-ai');self.assertEqual(p.read_bytes(),old)
if __name__=='__main__':unittest.main(verbosity=2)
