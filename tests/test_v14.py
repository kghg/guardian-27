import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from visual_regions import regions
from provider_contract import Evidence,decide_bound
class V14(unittest.TestCase):
 def test_regions_cover_axis(self):
  for w,h in [(320,160),(160,320),(1000,100),(99,32768),(193,96)]:
   rects=regions(w,h);self.assertLessEqual(len(rects),3);self.assertGreater(len(rects),0)
   axis=0 if w>h else 1;size=2 if w>h else 3
   self.assertEqual(rects[0][axis],0);self.assertEqual(rects[-1][axis]+rects[-1][size],max(w,h))
   for a,b in zip(rects,rects[1:]):self.assertGreaterEqual(a[axis]+a[size],b[axis])
  self.assertEqual(regions(320,320),[]);self.assertRaises(ValueError,regions,0,100)
 def test_regions_preserve_risk_and_failure(self):
  import numpy as np
  from media_scan import NudeNetDetector
  class Fake(NudeNetDetector):
   def __init__(self):self.shapes=[]
   def score(self,arr):self.shapes.append(arr.shape);return (.91,'test') if arr.shape[1]<400 else (0.,'')
  f=Fake();self.assertEqual(f.score_array(np.zeros((100,400,3),dtype=np.uint8)),(.91,'test'));self.assertEqual(len(f.shapes),4)
  f=Fake();self.assertEqual(f.score_array(np.zeros((160,160,3),dtype=np.uint8)),(.91,'test'));self.assertEqual(len(f.shapes),1)
  class Broken(Fake):
   def score(self,arr):
    if arr.shape[1]<400:raise RuntimeError('crop failed')
    return (0.,'')
  self.assertRaises(RuntimeError,Broken().score_array,np.zeros((100,400,3),dtype=np.uint8))
 def test_provider_binding(self):
  e=Evidence('image','allow','content-a','policy-a','local-visual')
  def decide(ev,**kw):return decide_bound(['image'],ev,content_revision=kw.get('rev','content-a'),policy_revision='policy-a',trusted_providers={'local-visual'})
  self.assertEqual(decide([e]),'allow');self.assertEqual(decide([e],rev='content-b'),'unknown');self.assertEqual(decide([e,Evidence('image','block','content-a','policy-a','local-visual')]),'block');self.assertEqual(decide([Evidence('image','allow','content-a','policy-a','untrusted')]),'unknown')
if __name__=='__main__':unittest.main(verbosity=2)
