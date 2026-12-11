import json,os,subprocess,sys,tempfile,unittest,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));os.chdir(ROOT)
from guardian import Guardian,DEFAULT_CONFIG
from media_scan import MediaScanner
from segmented_video import export,checked_clip
from temporal import probe,video_frames
class Marker:
 def __init__(self):self.calls=0
 def score_array(self,fr):
  self.calls+=1;return (.99,'fixture') if fr[:,:,2].mean()>180 else (0.,'')
class V12(unittest.TestCase):
 def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name);g=Guardian(dict(DEFAULT_CONFIG,protection_profile='rules-only'));self.sc=MediaScanner(g.rules,Marker(),use_ocr=False)
 def tearDown(self):self.tmp.cleanup()
 def source(self,blocked=False):
  p=self.p/'source.mp4';args=['ffmpeg','-v','error','-f','lavfi','-i','color=blue:s=32x32:r=5:d=12']
  if blocked:args+=['-f','lavfi','-i','color=red:s=32x32:r=5:d=1','-filter_complex','[0:v][1:v]concat=n=2:v=1:a=0[v]','-map','[v]']
  subprocess.run(args+['-c:v','libx264','-threads','1',str(p)],check=True,timeout=15);return p
 def test_long_complete(self):
  out=self.p/'out';r=export(self.source(),out,self.sc);self.assertEqual(r['status'],'complete',r);m=json.loads((out/'manifest.json').read_text());self.assertEqual(sum(x['frames'] for x in m['clips']),60);self.assertGreater(len(m['clips']),1);self.assertEqual(self.sc.detector.calls,1);self.assertTrue((out/'player.html').is_file());self.assertIn('crypto.subtle.digest',(out/'player.js').read_text())
  for x in m['clips']:
   p=out/x['name'];self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),x['sha256']);_,s=probe(p);self.assertEqual(len(s),1);self.assertEqual(len(video_frames(p,s[0])),x['frames'])
 def test_late_block(self):
  out=self.p/'out';r=export(self.source(True),out,self.sc);self.assertEqual(r['status'],'incomplete',r);self.assertEqual(r['reason'],'segment block');m=json.loads((out/'manifest.json').read_text());self.assertEqual(sum(x['frames'] for x in m['clips']),60);self.assertEqual(len(list(out.glob('*.webm'))),len(m['clips']))
 def test_bad_input(self):
  p=self.p/'bad';p.write_bytes(b'not video');r=export(p,self.p/'out',self.sc);self.assertEqual(r['segments'],0);self.assertEqual(r['status'],'incomplete')
 def test_no_detector(self):
  self.sc.detector=None;r=export(self.source(),self.p/'out',self.sc);self.assertEqual(r['segments'],0);self.assertEqual(r['status'],'incomplete')
if __name__=='__main__':unittest.main(verbosity=2)
