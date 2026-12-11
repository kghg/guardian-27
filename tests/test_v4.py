"""Actual codec, OCR and signature tests; fake inference only."""
import unittest,tempfile,io,os,json,hashlib,subprocess,shutil,sys,time,base64
from pathlib import Path
from unittest.mock import patch
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from guardian import Guardian,DEFAULT_CONFIG
from media_scan import MediaScanner,ocr_text
from temporal import animation,probe,inspect,Unsupported
from signed_updates import keygen,sign,verify,activate,active,NAMES
from local_models import verify_model
class FakeDetector:
    def score_array(self,fr):return (.99,'fixture-marker') if float(fr[:,:,2].mean())>180 else (0.,'')
class FakeSpeech:
    def transcribe(self,pcm):assert len(pcm)>0;return 'neutral weather report'
class FakeNLI:
    def classify(self,text):return {'decision':'review','reason':'semantic-review'}
class V4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=Guardian(dict(DEFAULT_CONFIG,semantic_required=False,blocklist='blocklist.example.txt'));cls.sc=MediaScanner(cls.g.rules,FakeDetector(),use_ocr=False)
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.d=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def anim(self,colors):
        b=io.BytesIO();frames=[Image.new('RGB',(32,32),c) for c in colors];frames[0].save(b,format='GIF',save_all=True,append_images=frames[1:],duration=100,loop=0);return b.getvalue()
    def video(self,colors,audio=False):
        if not shutil.which('ffmpeg'):self.skipTest('ffmpeg unavailable')
        p=self.d/'v.mp4';raw=b''.join(np.asarray(Image.new('RGB',(32,32),c)).tobytes() for c in colors)
        cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','32x32','-framerate','5','-i','pipe:0']
        if audio:cmd+=['-f','lavfi','-i','sine=frequency=400:sample_rate=16000','-shortest','-c:a','aac']
        cmd+=['-c:v','libx264','-threads','1','-pix_fmt','yuv420p',str(p)];subprocess.run(cmd,input=raw,check=True,timeout=15);return p
    def test_animation_final_frame(self):
        data,frames=animation(self.anim(['blue','red']));self.assertEqual(len(frames),2);r=self.sc.scan_frames(frames,'animation');self.assertEqual((r['decision'],r['frames']),('block',2))
    def test_animation_render_contract(self):
        with patch.object(self.g,'has_detector',True),patch.object(self.g,'media',self.sc):r=self.g.check_image_bytes(self.anim(['blue','green']))
        self.assertEqual((r['decision'],r['frames']),('allow',2))
        with Image.open(io.BytesIO(base64.b64decode(r['render_data'].split(',')[1]))) as im:self.assertEqual(im.n_frames,2)
    def test_video_final_frame(self):
        r=inspect(self.video(['blue','blue','red']),self.sc,self.g.check_text);self.assertEqual((r['decision'],r['frames']),('block',3))
    def test_video_silent_exact_bytes(self):
        data=self.video(['blue','green','blue']).read_bytes()
        with patch.object(self.g,'media',self.sc),patch.object(self.g,'has_detector',True):r=self.g.check_temporal_bytes(data)
        self.assertEqual((r['decision'],r['frames']),('allow',3));self.assertTrue(r['render_data'].startswith('data:video/webm;base64,'));self.assertNotEqual(base64.b64decode(r['render_data'].split(',')[1]),data)
    def test_audio_nonverbal_not_allowed(self):
        r=inspect(self.video(['blue']*5,True),self.sc,self.g.check_text,FakeSpeech());self.assertEqual((r['decision'],r['audio']),('unknown','nonverbal-unverified'))
    def test_audio_missing_model(self):
        r=inspect(self.video(['blue']*5,True),self.sc,self.g.check_text);self.assertEqual((r['decision'],r['audio']),('unknown','speech-model-unavailable'))
    def test_video_duration_budget(self):
        with self.assertRaises(Unsupported):inspect(self.video(['blue']*51),self.sc,self.g.check_text)
    def test_bad_container(self):
        p=self.d/'x.mp4';p.write_text('#EXTM3U\nfile:///etc/passwd');self.assertRaises(Unsupported,probe,p)
    def test_deadline(self):self.assertEqual(self.sc.scan_frames([np.zeros((8,8,3),dtype=np.uint8)],deadline=time.monotonic()-1)['decision'],'unknown')
    def test_real_ocr(self):
        if not shutil.which('tesseract'):self.skipTest('tesseract unavailable')
        try:
            im=Image.new('RGB',(800,180),'white');ImageDraw.Draw(im).text((20,30),'NEUTRAL WEATHER REPORT',fill='black',font=ImageFont.truetype('DejaVuSans.ttf',40))
        except (ImportError,OSError):
            # Rev N: runtime Pillow is built without FreeType (no font parser, no bundled Brotli). Test-only bitmap fallback.
            im=Image.new('RGB',(200,45),'white');ImageDraw.Draw(im).text((5,10),'NEUTRAL WEATHER REPORT',fill='black');im=im.resize((800,180),Image.NEAREST)
        self.assertIn('WEATHER',ocr_text(np.asarray(im)[:,:,::-1].copy()).upper())
    def test_semantic_required_missing(self):
        with patch.dict(self.g.cfg,semantic_required=True):self.assertEqual(self.g.check_text('neutral weather')['decision'],'unknown')
    def test_semantic_escalation_mock(self):
        with patch.object(self.g,'semantic',FakeNLI()):self.assertEqual(self.g.check_text('neutral weather','post')['decision'],'block')
    def test_model_hash(self):
        root=self.d/'model';root.mkdir();f=root/'weights.safetensors';f.write_bytes(b'fixture');m=self.d/'manifest.json';m.write_text(json.dumps(dict(name='fixture',version='1',license='test',source='local-test',files={f.name:hashlib.sha256(b'fixture').hexdigest()})));self.assertTrue(verify_model(root,m));f.write_bytes(b'corrupt');self.assertRaises(ValueError,verify_model,root,m)
    def signed(self):
        k,p=self.d/'private',self.d/'public';keygen(k,p);src=self.d/'payload';src.mkdir();[(src/n).write_text('neutral\n') for n in NAMES];sign(src,1,k);return src,k,p,self.d/'state'
    def test_signed_tamper(self):
        src,k,p,state=self.signed();self.assertTrue(verify(src,p));(src/'blocklist.txt').write_text('changed');self.assertRaises(ValueError,activate,src,state,p)
    def test_signed_wrong_key(self):
        src,k,p,state=self.signed();keygen(self.d/'private2',self.d/'public2');from cryptography.exceptions import InvalidSignature
        self.assertRaises(InvalidSignature,activate,src,state,self.d/'public2')
    def test_signed_replay_and_upgrade(self):
        src,k,p,state=self.signed();self.assertEqual(activate(src,state,p),1);self.assertRaises(ValueError,activate,src,state,p);sign(src,2,k);self.assertEqual(activate(src,state,p),2);self.assertTrue(active(state,p)['blocklist'].endswith('blocklist.txt'));sign(src,1,k);self.assertRaises(ValueError,activate,src,state,p)
    def test_signed_active_tamper(self):
        src,k,p,state=self.signed();activate(src,state,p);Path(active(state,p)['blocklist']).write_text('corrupt');self.assertRaises(ValueError,active,state,p)
    def test_signed_guardian_load(self):
        src,k,p,state=self.signed();activate(src,state,p);g=Guardian(dict(DEFAULT_CONFIG,semantic_required=False,signed_rules_root=str(state),signed_rules_public_key=str(p)));self.assertIn('release-1-',g.cfg['blocklist'])
if __name__=='__main__':unittest.main(verbosity=2)
