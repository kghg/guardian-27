import sys,unittest
from pathlib import Path
from fractions import Fraction
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from stream_guard import StreamGate
class TestStream(unittest.TestCase):
 def test_sequence_revision_and_failure(self):
  with patch('stream_guard.checked_clip',return_value=({'decision':'allow','frames':1,'coverage':'all-decoded-frames'},b'canonical')) as f:
   s=StreamGate(None,'v1');a=s.submit(0,'v1',2,2,Fraction(5),[bytes(12)]);self.assertEqual(a.data,b'canonical');self.assertIsNone(s.submit(2,'v1',2,2,Fraction(5),[bytes(12)]));self.assertIsNone(s.submit(1,'v1',2,2,Fraction(5),[bytes(12)]));self.assertEqual(f.call_count,1)
   s=StreamGate(None,'v1');self.assertIsNone(s.submit(0,'v2',2,2,Fraction(5),[bytes(12)]));self.assertTrue(s.closed)
 def test_reject_invalid_and_unknown(self):
  with patch('stream_guard.checked_clip',return_value=({'decision':'unknown'},None)) as f:
   s=StreamGate(None,'v1');self.assertIsNone(s.submit(0,'v1',2,2,Fraction(5),[bytes(12)]));self.assertTrue(s.closed)
   s=StreamGate(None,'v1');self.assertIsNone(s.submit(0,'v1',2,2,Fraction(5),[bytes(11)]));self.assertEqual(f.call_count,1)
if __name__=='__main__':unittest.main(verbosity=2)
