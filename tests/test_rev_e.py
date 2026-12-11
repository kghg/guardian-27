import hashlib, pathlib, tempfile, unittest
from unittest.mock import patch, Mock
import numpy as np
from fractions import Fraction
from domain_expansion import valid_domain, load_domains
from audio_signals import AudioSignalGate
from temporal import assess_audio, Unsupported
from segmented_video import checked_clip
from media_scan import MediaScanner
import decoder_sandbox

class RevE(unittest.TestCase):
    def test_domains(self):
        for x in ("x", "a..b", "-a.b", "a.b-", "a.B", "a.b/", "a.b\r"):
            self.assertFalse(valid_domain(x))
        self.assertTrue(valid_domain("a.xn--abc"))
        self.assertEqual(len(load_domains()),216853)

    def test_signal_gate_lazy_and_non_authorizing(self):
        pcm=bytes((1,0))*512
        with patch("audio_signals.SileroDiagnostic") as v, patch("audio_signals.YamnetDiagnostic") as y:
            v.return_value.scores.return_value=(0.1,)
            y.return_value.scores.return_value=((0.1,)*521,)
            gate=AudioSignalGate(".")
            v.assert_not_called()
            speech=Mock();speech.transcribe.return_value="neutral synthetic"
            check=lambda *a,**k:{"decision":"allow"}
            self.assertEqual(assess_audio(pcm,check,speech,signals=gate)["decision"],"unknown")
            v.assert_called_once();y.assert_called_once()
            acoustic=Mock();acoustic.classify.return_value="allow"
            self.assertEqual(assess_audio(pcm,check,speech,acoustic,signals=gate)["decision"],"allow")
            y.return_value.scores.return_value=()
            acoustic.reset_mock()
            self.assertEqual(assess_audio(pcm,check,speech,acoustic,signals=gate)["decision"],"unknown")
            acoustic.assert_not_called()

    def test_speech_block_not_weakened(self):
        speech=Mock();speech.transcribe.return_value="neutral"
        gate=Mock();gate.check.return_value=False
        result=assess_audio(bytes((1,0)),lambda *a,**k:{"decision":"block"},speech,signals=gate)
        self.assertEqual(result["decision"],"block");gate.check.assert_not_called()
        with self.assertRaises(Unsupported):assess_audio(bytearray(2),None)

    def test_decoder_symlink(self):
        with tempfile.TemporaryDirectory() as d, patch.object(decoder_sandbox,"_base",return_value=(["bwrap"],pathlib.Path("/usr/bin/ffmpeg"))):
            root=pathlib.Path(d);source=root/"file";source.write_bytes(b"a");link=root/"link";link.symlink_to(source)
            with self.assertRaises(ValueError):decoder_sandbox.sandbox_command(["ffmpeg",str(link)],link)

    def test_clip_pre_admission(self):
        scanner=Mock()
        with patch("segmented_video.subprocess.run") as run:
            for frames in ([bytes(13)], [bytearray(12)], [bytes(12)]*5):
                out,data=checked_clip(scanner,2,2,Fraction(1),frames)
                self.assertEqual(out["decision"],"unknown");self.assertIsNone(data)
            run.assert_not_called()

    def test_hash_equivalence_and_frame_bounds(self):
        detector=Mock();detector.score_array.return_value=(0.0,"")
        scanner=MediaScanner(Mock(),detector,use_ocr=False)
        a=np.arange(48,dtype=np.uint8).reshape(4,4,3)
        for frame in (a,a[:,::-1,:]):
            cache=Mock();cache.get.return_value=None
            r=scanner.scan_frames([frame,frame],session_cache=cache)
            old=hashlib.sha256(str((frame.shape,str(frame.dtype))).encode()+frame.tobytes()).digest()
            self.assertEqual(r["decision"],"allow");self.assertEqual(r["unique_frames"],1)
            cache.get.assert_called_once_with(old)
        self.assertEqual(scanner.scan_frames([a.astype(np.float32)])["decision"],"unknown")
