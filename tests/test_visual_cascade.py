import unittest
from types import SimpleNamespace
from visual_cascade import VisualCascade, verify_weight
from pathlib import Path

class Stub:
    def __init__(self, result): self.result, self.calls = result, 0
    def score_array(self, image):
        self.calls += 1
        if isinstance(self.result, Exception): raise self.result
        return self.result

class VisualCascadeTests(unittest.TestCase):
    def setUp(self): self.image = SimpleNamespace(shape=(300,300,3))
    def test_preserves_block(self):
        a,b=Stub((.8,'a')),Stub((0.,''));self.assertEqual(VisualCascade(a,b,'dual').score_array(self.image),(.8,'a'));self.assertEqual(b.calls,0)
    def test_second_can_escalate_but_not_downgrade(self):
        for a,b,want in [(0.,.8,.8),(.35,.1,.35)]:
            self.assertEqual(VisualCascade(Stub((a,'a')),Stub((b,'b')),'dual').score_array(self.image)[0],want)
    def test_missing_required_result(self):
        with self.assertRaises(RuntimeError): VisualCascade(Stub((0.,'')),Stub(RuntimeError()),'dual').score_array(self.image)
    def test_invalid_result(self):
        with self.assertRaises(ValueError): VisualCascade(Stub((0.,'')),Stub((float('nan'),'')),'dual').score_array(self.image)
    def test_cascade_skip_and_large(self):
        a,b=Stub((0.,'')),Stub((.8,'b'));c=VisualCascade(a,b,'cascade');self.assertEqual(c.score_array(self.image)[0],0);self.assertEqual(b.calls,0);self.image.shape=(640,300,3);self.assertEqual(c.score_array(self.image)[0],.8)
    def test_verified_weights(self):
        root=Path(__file__).resolve().parents[1]/'models/visual-dual';verify_weight(root/'320n.onnx',320);verify_weight(root/'640m.onnx',640)
