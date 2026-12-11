"""Rev O / O6: near-duplicate frame reuse never skips a changed frame. Neutral synthetic frames only."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from media_scan import near_duplicate, MediaScanner
from adult_filter import Filter

class Det:
    def __init__(self): self.calls = 0
    def score_array(self, a):
        self.calls += 1
        return (0.9, 'marker') if (a[..., 2] > 200).sum() > 50 else (0.0, '')   # "red patch" = risky marker

def base(seed=0):
    r = np.random.RandomState(seed); f = np.full((360, 640, 3), 120, np.uint8); f[:, :320] = (40, 160, 90); return f, r

class NearDup(unittest.TestCase):
    def test_noise_is_duplicate_and_change_is_not(self):
        f, r = base(); n = np.clip(f.astype(int) + r.randint(-2, 3, f.shape), 0, 255).astype(np.uint8)
        self.assertTrue(near_duplicate(f, n))
        g = f.copy(); g[300:316, 600:616] = (0, 0, 255); self.assertFalse(near_duplicate(f, g))   # 16x16 patch
        self.assertFalse(near_duplicate(f, f[:, :-1]))

    def test_scanner_checks_changed_frame(self):
        f, _ = base(); frames = [f.copy() for _ in range(10)]
        for k in range(10): frames[k][0, 0, 0] = k          # distinct bytes, visually identical
        frames[7] = frames[7].copy(); frames[7][100:140, 100:140] = (0, 0, 255)
        d = Det(); s = MediaScanner(Filter(set(), set()), d, use_ocr=False)
        r = s.scan_frames(frames, "video"); self.assertEqual(r["decision"], "block"); self.assertEqual(d.calls, 2)
        d2 = Det(); r2 = MediaScanner(Filter(set(), set()), d2, use_ocr=False, near_dup=False).scan_frames(frames, "video")
        self.assertEqual(r2["decision"], "block"); self.assertEqual(d2.calls, 8)

    def test_all_frames_counted(self):
        f, _ = base(); frames = [f.copy() for _ in range(6)]
        for k in range(6): frames[k][0, 0, 0] = k
        d = Det(); r = MediaScanner(Filter(set(), set()), d, use_ocr=False).scan_frames(frames, "video")
        self.assertEqual((r["decision"], r["frames"], r["near_dup_frames"], d.calls), ("allow", 6, 5, 1))

if __name__ == "__main__":
    unittest.main()
