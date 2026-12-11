"""New contracts. Mock classifiers only; real codecs, cache and policy logic."""
import os,sys,unittest,tempfile,io,base64,time,json,random,subprocess,shutil
from pathlib import Path
from unittest.mock import patch
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from evidence import DecisionCache,fuse,Metrics
from guardian import Guardian,DEFAULT_CONFIG
from media_scan import MediaScanner
class Marker:
    def score_array(self,frame):return (.99,'fixture') if frame[:,:,2].mean()>180 else (0.,'')
class V5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Guardian(dict(DEFAULT_CONFIG,semantic_required=False,blocklist='blocklist.example.txt'));cls.sc=MediaScanner(cls.g.rules,Marker(),use_ocr=False)
    def test_policy_conjunction(self):
        self.assertEqual(fuse({'text','image'},{'text':'allow'}),'unknown')
        self.assertEqual(fuse({'text','image'},{'text':'allow','image':'block'}),'block')
        self.assertEqual(fuse({'text','image'},{'text':'allow','image':'allow'}),'allow')
    def test_cache_policy_isolation(self):
        a=DecisionCache(b'x'*32,'a');b=DecisionCache(b'x'*32,'b');self.assertNotEqual(a.key('text','neutral'),b.key('text','neutral'));self.assertNotEqual(a.key('post','neutral'),a.key('query','neutral'))
    def test_cache_expiry_and_bounds(self):
        c=DecisionCache(b'x'*32,'a',max_entries=2,max_bytes=1024,ttl=.01)
        for i in range(3):c.put(c.key('text',str(i)),{'decision':'allow'})
        self.assertEqual(c.summary()['entries'],2);self.assertIsNone(c.get(c.key('text','0')));time.sleep(.02);self.assertIsNone(c.get(c.key('text','2')))
    def test_no_unknown_cache(self):
        c=DecisionCache(b'x'*32,'a');k=c.key('text','private sentinel');c.put(k,{'decision':'unknown'});self.assertIsNone(c.get(k));self.assertNotIn('private sentinel',repr(c.items))
    def test_text_api_cache(self):
        self.g.decisions.clear();self.g.check_api_text('neutral forecast','post');self.g.check_api_text('neutral forecast','post');self.assertGreaterEqual(self.g.decisions.summary()['hit'],1)
    def test_metrics_bounded(self):
        m=Metrics()
        for i in range(2000):m.record('text','allow',.001)
        self.assertEqual(m.report()['latency_ms']['text']['n_recent'],1024);self.assertEqual(m.report()['counts']['text:allow'],2000)
    def make_video(self,colors,audio=False):
        if not shutil.which('ffmpeg'):self.skipTest('ffmpeg unavailable')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'v.mp4';raw=b''.join(np.asarray(Image.new('RGB',(32,32),c)).tobytes() for c in colors)
            cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','32x32','-framerate','5','-i','pipe:0']
            if audio:cmd+=['-f','lavfi','-i',f'sine=frequency=400:sample_rate=16000:duration={len(colors)/5:.6f}','-shortest','-c:a','aac']
            subprocess.run(cmd+['-c:v','libx264','-threads','1','-pix_fmt','yuv420p',str(p)],input=raw,check=True,timeout=12);return p.read_bytes()
    def video(self,data):
        with patch.object(self.g,'media',self.sc),patch.object(self.g,'has_detector',True):return self.g.check_browser_video(data)
    def test_browser_canonical_video(self):
        data=self.make_video(['blue','green','blue']);r=self.video(data);self.assertEqual(r['decision'],'allow',r);self.assertEqual(r['frames'],3);self.assertTrue(r['render_data'].startswith('data:video/webm;base64,'));self.assertNotEqual(base64.b64decode(r['render_data'].split(',')[1]),data)
    def test_browser_video_final_frame(self):self.assertEqual(self.video(self.make_video(['blue','blue','red']))['decision'],'block')
    def test_browser_video_audio_unknown(self):self.assertEqual(self.video(self.make_video(['blue']*5,True))['decision'],'unknown')
    def test_video_no_detector(self):
        with patch.object(self.g,'has_detector',False):self.assertEqual(self.g.check_browser_video(b'test')['decision'],'unknown')
    def test_audio_silence_canonical(self):
        import wave
        b=io.BytesIO()
        with wave.open(b,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b'\0'*3200)
        r=self.g.check_browser_audio(b.getvalue());self.assertEqual(r['decision'],'allow');self.assertTrue(r['render_data'].startswith('data:audio/wav;base64,'))
    def test_audio_fusion_mock(self):
        from temporal import assess_audio
        class Speech:
            def transcribe(self,pcm):return 'neutral weather report'
        class Acoustic:
            def classify(self,pcm):return 'allow'
        data=b'\1\0'*1600
        self.assertEqual(assess_audio(data,self.g.check_text,Speech(),None)['decision'],'unknown')
        self.assertEqual(assess_audio(data,self.g.check_text,Speech(),Acoustic())['decision'],'allow')
    def test_video_audio_fusion_mock(self):
        class Speech:
            def transcribe(self,pcm):return 'neutral weather report'
        class Acoustic:
            def classify(self,pcm):return 'allow'
        with patch.object(self.g,'speech',Speech()),patch.object(self.g,'acoustic',Acoustic()):r=self.video(self.make_video(['blue']*5,True))
        self.assertEqual(r['decision'],'allow',r);self.assertEqual(r['audio'],'speech+acoustic')
    def test_signed_model_manifest(self):
        from signed_updates import keygen
        from model_trust import sign_manifest,authorize
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);p=d/'pub';k=d/'priv';keygen(k,p);m=d/'manifest';m.write_text('neutral');sig=d/'sig';sign_manifest(m,2,'semantic',k,sig)
            self.assertEqual(authorize(m,sig,p,'semantic',d/'state')['sequence'],2)
            old=d/'old';sign_manifest(m,1,'semantic',k,old)
            with self.assertRaises(ValueError):authorize(m,old,p,'semantic',d/'state')
            m.write_text('altered')
            with self.assertRaises(ValueError):authorize(m,sig,p,'semantic',d/'state')
    def test_strict_missing_semantic(self):
        g=Guardian(dict(DEFAULT_CONFIG,blocklist='blocklist.example.txt'));self.assertEqual(g.check_text('neutral report','post')['decision'],'unknown')
    def test_duplicate_frame_reuse(self):
        frame=np.zeros((8,8,3),dtype=np.uint8);r=self.sc.scan_frames([frame,frame.copy()]);self.assertEqual((r['frames'],r['unique_frames']),(2,1))
    def test_rule_catalog_review_and_export(self):
        from rule_catalog import connect,propose,review,export
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);db=connect(d/'rules.sqlite');rid=propose(db,'fixturewordabc','en','explicit','synthetic test','test');base=d/'base';base.mkdir()
            self.assertEqual(export(db,base,d/'before')['exported_new'],0)
            review(db,rid,'approved','fixture-reviewer','synthetic contract','test_v5')
            self.assertEqual(export(db,base,d/'after')['exported_new'],1)
            self.assertIn('fixturewordabc',(d/'after'/'blocklist_extra.txt').read_text());db.close()
if __name__=='__main__':unittest.main(verbosity=2)
