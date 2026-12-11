import threading, unittest
from fractions import Fraction
from unittest.mock import patch
from stream_guard import StreamGate, AudioWindowGate, AVWindowGate
from media_process import MediaProcess
from guardian import DEFAULT_CONFIG
class RevF(unittest.TestCase):
    def test_video_cancel_pending(self):
        entered=threading.Event();release=threading.Event();out=[]
        def check(*args):
            entered.set();release.wait(3);return {"decision":"allow","frames":1,"coverage":"all-decoded-frames"},b"canonical"
        gate=StreamGate(None,"r")
        with patch("stream_guard.checked_clip",side_effect=check):
            t=threading.Thread(target=lambda:out.append(gate.submit(0,"r",2,2,Fraction(5),[bytes(12)])))
            t.start()
            try:
                self.assertTrue(entered.wait(2));gate.close();self.assertTrue(t.is_alive())
            finally:release.set();t.join(3)
        self.assertEqual(out,[None]);self.assertEqual(gate.next,0)
    def test_audio_cancel_pending(self):
        entered=threading.Event();release=threading.Event();out=[]
        def check(*a,**k):
            entered.set();release.wait(3);return {"decision":"allow"}
        gate=AudioWindowGate("r",None)
        with patch("stream_guard.assess_audio",side_effect=check):
            t=threading.Thread(target=lambda:out.append(gate.submit(0,"r",bytes(3200))))
            t.start()
            try:
                self.assertTrue(entered.wait(2));gate.close();self.assertTrue(t.is_alive())
            finally:release.set();t.join(3)
        self.assertEqual(out,[None]);self.assertEqual(gate.next,0)
    def test_paired_gate(self):
        with patch("stream_guard.checked_clip",return_value=({"decision":"allow","frames":1,"coverage":"all-decoded-frames"},b"canonical")):
            gate=AVWindowGate(None,"r",None)
            out=gate.submit(0,"r",2,2,Fraction(5),[bytes(12)],bytes(6400))
            self.assertIsNotNone(out);self.assertEqual(out.audio.samples,3200)
            self.assertIsNone(gate.submit(1,"r",2,2,Fraction(5),[bytes(12)],b"\\x01\\x00"*3200))
            self.assertTrue(gate.closed)
    def test_unaligned(self):
        with patch("stream_guard.checked_clip") as check:
            gate=AVWindowGate(None,"r",None)
            self.assertIsNone(gate.submit(0,"r",2,2,Fraction(5),[bytes(12)],bytes(3200)))
            check.assert_not_called()
    def test_process_bounds(self):
        worker=MediaProcess(DEFAULT_CONFIG)
        self.assertEqual(worker.run("invalid",b"a")["decision"],"unknown")
        self.assertEqual(worker.run("image",b"")["decision"],"unknown")
        with worker.lock:self.assertEqual(worker.run("image",b"a")["reasons"],["media-process-busy"])
        self.assertNotIn("token",worker.cfg)
    def test_process_failure_no_fallback(self):
        with patch("media_process.subprocess.Popen",side_effect=OSError):
            self.assertEqual(MediaProcess(DEFAULT_CONFIG).run("image",b"a")["decision"],"unknown")
    def test_missing_coverage_is_not_approval(self):
        with patch("stream_guard.checked_clip",return_value=({"decision":"allow","frames":1},b"canonical")):
            gate=StreamGate(None,"r")
            self.assertIsNone(gate.submit(0,"r",2,2,Fraction(5),[bytes(12)]))
            self.assertTrue(gate.closed)
