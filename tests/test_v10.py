"""Real source wheel/signatures/decoders, mock detector for behavioral tests only."""
import base64,hashlib,io,json,os,sys,tempfile,unittest,subprocess,shutil
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools'));os.chdir(ROOT)
from tools.setup_hybrid import configure
from guardian import Guardian,DEFAULT_CONFIG
from media_scan import MediaScanner
from PIL import Image
class Marker:
    def score_array(self,frame):return (.99,'fixture') if frame[:,:,2].mean()>180 else (0.,'')
class V10(unittest.TestCase):
    def test_actual_wheel_and_weight(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cfg=configure(p/'config.json',p/'trust',silent_video=True);c=json.loads(cfg.read_text());self.assertEqual(c['protection_profile'],'local-ai');self.assertFalse(c['semantic_required']);self.assertTrue(c['require_signed_models']);self.assertTrue(c['silent_video']);self.assertTrue((p/'trust/visual.signature.json').is_file())
            with self.assertRaises(FileExistsError):configure(cfg,p/'trust')
            from model_trust import verify_signature
            self.assertEqual(verify_signature(c['visual_manifest'],c['visual_signature'],c['model_manifest_public_key'],'visual')['sequence'],1)
    def make(self,silent=False):
        g=Guardian(dict(DEFAULT_CONFIG,semantic_required=False,blocklist='blocklist.example.txt',silent_video=silent));g.has_detector=True;g.media=MediaScanner(g.rules,Marker(),use_ocr=False);return g
    def test_animated_last_frame(self):
        b=io.BytesIO();Image.new('RGB',(32,32),'blue').save(b,format='GIF',save_all=True,append_images=[Image.new('RGB',(32,32),'red')],duration=100,loop=0);r=self.make().check_image_bytes(b.getvalue());self.assertEqual(r['decision'],'block');self.assertNotIn('render_data',r)
    def test_animated_safe(self):
        b=io.BytesIO();Image.new('RGB',(32,32),'blue').save(b,format='WEBP',save_all=True,append_images=[Image.new('RGB',(32,32),'green')],duration=100,loop=0,lossless=True);r=self.make().check_image_bytes(b.getvalue());self.assertEqual(r['decision'],'allow',r);self.assertEqual(Image.open(io.BytesIO(base64.b64decode(r['render_data'].split(',')[1]))).n_frames,2)
    def test_silent_video(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.mp4';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=32x32:r=5:d=1','-f','lavfi','-i','sine=frequency=400:sample_rate=16000:duration=1','-c:v','libx264','-threads','1','-c:a','aac','-shortest',str(p)],check=True,timeout=10)
            data=p.read_bytes();self.assertEqual(self.make().check_browser_video(data)['decision'],'unknown');r=self.make(True).check_browser_video(data);self.assertEqual(r['decision'],'allow',r);self.assertEqual(r['audio_policy'],'stripped');q=Path(d)/'result.webm';q.write_bytes(base64.b64decode(r['render_data'].split(',')[1]));from temporal import probe;self.assertEqual([s['codec_type'] for s in probe(q)[1]],['video'])
    def test_policy_data_unchanged(self):
        # Historical PDF and extraction verified against release v9 trusted digest.
        for path,digest in {'policy/source.pdf':'f80dfbe04a4fbba71c39806021d9dbc98e9fdfdbf3702421ed8016d50895211d','policy/source_records.json':'23927691143d399eb92217874c6aa16b4f339a2b372797bec18610677308c3d7'}.items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest)
    def test_rules_independent(self):
        g=Guardian(dict(DEFAULT_CONFIG,protection_profile='rules-only'));self.assertFalse(g.has_detector);self.assertEqual(g.check_image_bytes(b'anything')['decision'],'unknown')
if __name__=='__main__':unittest.main(verbosity=2)
