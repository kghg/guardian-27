import unittest,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from secure_ipc import Channel
class ClockReplay(unittest.TestCase):
 def test_rollback_after_nonce_expiry(self):
  with patch('secure_ipc.time.time',return_value=1000) as wall, patch('secure_ipc.time.monotonic',return_value=0) as mono:
   c=Channel('fixture-only-secret-0123456789abcd');wire=c.pack('/health');c.unpack(wire)
   wall.return_value=1200;mono.return_value=200;c.unpack(c.pack('/health'));self.assertNotIn(wire[:12],c.seen)
   wall.return_value=1000;mono.return_value=201
   with self.assertRaisesRegex(ValueError,'clock rollback'):c.unpack(wire)
   wall.return_value=1201;c.unpack(c.pack('/health'))
 def test_future_stamp_retention(self):
  with patch('secure_ipc.time.time',return_value=1000) as wall,patch('secure_ipc.time.monotonic',return_value=0) as mono:
   c=Channel('fixture-only-secret-0123456789abcd');wall.return_value=1060;wire=c.pack('/health');wall.return_value=1000;c.unpack(wire)
   wall.return_value=1119;mono.return_value=130;c.unpack(c.pack('/health'));self.assertIn(wire[:12],c.seen)
   with self.assertRaises(ValueError):c.unpack(wire)
if __name__=='__main__':unittest.main(verbosity=2)
