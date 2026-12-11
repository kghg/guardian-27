"""Rev O / O3: stage-2 cascade (320n + nano). Neutral synthetic inputs only."""
import os, sys, time, unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from visual_cascade import Stage2Cascade, build_detector, MODES
import visual_stage2

ROOT = Path(__file__).resolve().parents[1]

class Stub:
    def __init__(self, r): self.r, self.calls = r, 0
    def score_array(self, a):
        self.calls += 1
        if isinstance(self.r, Exception): raise self.r
        return self.r

class Logic(unittest.TestCase):
    img = SimpleNamespace(shape=(300, 300, 3))
    def test_block_kept_no_stage2(self):
        a, b = Stub((.8, 'x')), Stub((0., 'safe')); self.assertEqual(Stage2Cascade(a, b).score_array(self.img), (.8, 'x')); self.assertEqual(b.calls, 0)
    def test_below_band_skips(self):
        a, b = Stub((.01, 'x')), Stub((.99, 'porn')); self.assertEqual(Stage2Cascade(a, b).score_array(self.img)[0], .01); self.assertEqual(b.calls, 0)
    def test_escalates(self):
        r = Stage2Cascade(Stub((.2, 'x')), Stub((.9, 'porn'))).score_array(self.img); self.assertGreaterEqual(r[0], .55); self.assertTrue(r[1].startswith('stage2:'))
    def test_never_downgrades(self):
        self.assertEqual(Stage2Cascade(Stub((.5, 'x')), Stub((.1, 'safe'))).score_array(self.img), (.5, 'x'))
        self.assertEqual(Stage2Cascade(Stub((.4, 'x')), Stub((.69, 'sexy'))).score_array(self.img), (.4, 'x'))
    def test_failure_propagates(self):
        with self.assertRaises(RuntimeError): Stage2Cascade(Stub((.3, 'x')), Stub(RuntimeError())).score_array(self.img)
        with self.assertRaises(ValueError): Stage2Cascade(Stub((.3, 'x')), Stub((float('nan'), ''))).score_array(self.img)
    def test_modes(self):
        self.assertIn('320n-s2', MODES)
        with self.assertRaises(ValueError): build_detector(ROOT / 'models/visual-s2', 'x', None)

class Weights(unittest.TestCase):
    def test_pinned_bytes(self):
        with self.assertRaises(ValueError): visual_stage2.validate_stage2_bytes(b'0' * 10)
        p = ROOT / 'models/visual-s2/nano-s2.onnx'
        if not p.exists(): self.skipTest('stage-2 weight not present (fetch from release assets)')
        visual_stage2.load_stage2(p)

    def test_real_model_neutral_and_latency(self):
        p = ROOT / 'models/visual-s2/nano-s2.onnx'
        if not p.exists(): self.skipTest('stage-2 weight not present')
        c = visual_stage2.ExplicitClassifier(visual_stage2.load_stage2(p))
        img = np.zeros((480, 640, 3), np.uint8); img[:, :320] = (200, 120, 40); img[100:300, 400:600] = (20, 200, 20)
        s, lab = c.score_array(img); self.assertTrue(0 <= s <= 1); self.assertIn(lab, visual_stage2.LABELS)
        ts = []
        for _ in range(15):
            a = time.perf_counter(); c.score_array(img); ts.append(time.perf_counter() - a)
        self.assertLess(sorted(ts)[7] * 1000, 30.0)  # O3 budget: <= 30 ms per image on this class of box
        with self.assertRaises(ValueError): c.score_array(np.zeros((10, 10), np.uint8))

if __name__ == '__main__':
    unittest.main()
