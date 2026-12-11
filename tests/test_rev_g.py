import os,sys,struct,subprocess,unittest,time
from fractions import Fraction
from unittest.mock import Mock,patch
from warm_media import WarmMediaProcess,transfer
from stream_guard import BoundAVSession
from guardian import DEFAULT_CONFIG
class RevG(unittest.TestCase):
    def test_transfer_eof_and_deadline(self):
        r,w=os.pipe()
        try:
            os.set_blocking(r,False)
            with self.assertRaises(TimeoutError):transfer(r,1,time.monotonic()+.02)
            os.close(w);w=None
            with self.assertRaises(EOFError):transfer(r,1,time.monotonic()+.1)
        finally:
            os.close(r)
            if w is not None:os.close(w)
    def test_warm_invalid_and_busy(self):
        worker=WarmMediaProcess(DEFAULT_CONFIG)
        self.assertNotIn("token",worker.cfg)
        self.assertEqual(worker.run("invalid",b"a")["decision"],"unknown")
        with worker.lock:self.assertEqual(worker.run("image",b"x")["reasons"],["warm-media-busy"])
    def test_worker_failure_no_fallback(self):
        worker=WarmMediaProcess(DEFAULT_CONFIG)
        with patch("warm_media.subprocess.Popen",side_effect=OSError):
            self.assertEqual(worker.run("image",b"x")["decision"],"unknown")
        self.assertIsNone(worker.proc)
    def test_oversize_protocol_kills_generation(self):
        worker=WarmMediaProcess(DEFAULT_CONFIG,timeout=2)
        real=subprocess.Popen
        def start(*a,**kw):
            return real([sys.executable,"-S","-c","import os,struct,time;os.write(1,struct.pack('!I',0xffffffff));time.sleep(20)"],**kw)
        with patch("warm_media.subprocess.Popen",side_effect=start):
            self.assertEqual(worker.run("image",b"x")["decision"],"unknown")
        self.assertIsNone(worker.proc)
    def test_timeout_kills_generation(self):
        worker=WarmMediaProcess(DEFAULT_CONFIG,timeout=.1)
        real=subprocess.Popen
        with patch("warm_media.subprocess.Popen",side_effect=lambda *a,**kw:real([sys.executable,"-S","-c","import time;time.sleep(20)"],**kw)):
            self.assertEqual(worker.run("image",b"x")["decision"],"unknown")
        self.assertIsNone(worker.proc)
    def test_source_and_pts(self):
        gate=Mock();gate.submit.return_value=object()
        session=BoundAVSession(gate,b"a"*32)
        def submit(source,pts,seq):return session.submit(source,pts,seq,"r",2,2,Fraction(5),[bytes(12)],bytes(6400))
        self.assertIsNotNone(submit(b"a"*32,Fraction(0),0))
        self.assertIsNotNone(submit(b"a"*32,Fraction(1,5),1))
        self.assertIsNone(submit(b"a"*32,Fraction(1,5),2))
        self.assertTrue(session.closed)
        self.assertEqual(gate.submit.call_count,2)
    def test_source_replacement(self):
        gate=Mock();session=BoundAVSession(gate,b"a"*32)
        self.assertIsNone(session.submit(b"b"*32,Fraction(0),0,"r",2,2,Fraction(5),[bytes(12)],bytes(6400)))
        gate.submit.assert_not_called()
        gate.close.assert_called_once()

    def test_failed_reap_retains_generation(self):
        worker=WarmMediaProcess(DEFAULT_CONFIG)
        fake=Mock(pid=12345)
        fake.wait.side_effect=subprocess.TimeoutExpired("worker",2)
        worker.proc=fake
        with patch("warm_media.os.killpg"):
            with self.assertRaises(subprocess.TimeoutExpired):worker._stop()
        self.assertIs(worker.proc,fake)
        self.assertTrue(worker.poisoned)
