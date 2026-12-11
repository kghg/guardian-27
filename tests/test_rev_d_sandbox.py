import os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import decoder_sandbox as d

class SandboxEncoderTests(unittest.TestCase):
    def test_baseline_unchanged(self):
        with patch.dict(os.environ, {"GUARDIAN_DECODER_SANDBOX":"baseline"}):
            self.assertEqual(d.encoder_command(["ffmpeg","out"],"out"),["ffmpeg","out"])
    def test_required_no_fallback(self):
        with patch.dict(os.environ, {"GUARDIAN_DECODER_SANDBOX":"required"}), patch.object(d,"BWRAP",Path("/nonexistent-bwrap")):
            with self.assertRaises(RuntimeError): d.encoder_command(["ffmpeg","out"],"out")
    def test_required_only_binds_files(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"GUARDIAN_DECODER_SANDBOX":"required"}), patch.object(d,"_base",return_value=(["bwrap"],Path("/usr/bin/ffmpeg"))):
            out=Path(temp)/"out.webm"; audio=Path(temp)/"audio.pcm"; audio.write_bytes(b"test")
            cmd=d.encoder_command(["ffmpeg","-i",str(audio),str(out)],out,audio)
            self.assertEqual(out.stat().st_mode & 0o777,0o600)
            self.assertIn("/media/audio.pcm",cmd)
            self.assertEqual(cmd[-1],"/media/output.webm")
            self.assertNotIn(temp,cmd)
            with self.assertRaises(ValueError): d.encoder_command(["ffmpeg",str(out)],out)
    def test_refuses_symlink(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"GUARDIAN_DECODER_SANDBOX":"required"}), patch.object(d,"_base",return_value=(["bwrap"],Path("/usr/bin/ffmpeg"))):
            out=Path(temp)/"out"; out.symlink_to("/etc/passwd")
            with self.assertRaises(ValueError): d.encoder_command(["ffmpeg",str(out)],out)
