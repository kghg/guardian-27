import os
import unittest
from unittest.mock import patch
from decoder_sandbox import decoder_command

class DecoderSandboxTests(unittest.TestCase):
    def test_baseline_does_not_claim_sandbox(self):
        with patch.dict(os.environ, {'GUARDIAN_DECODER_SANDBOX':'baseline'}):
            self.assertEqual(decoder_command(['ffprobe','fixture.mp4'],'fixture.mp4'),['ffprobe','fixture.mp4'])
    def test_required_missing_is_error(self):
        with patch.dict(os.environ, {'GUARDIAN_DECODER_SANDBOX':'required'}), patch('decoder_sandbox.BWRAP') as bwrap:
            bwrap.is_file.return_value=False
            with self.assertRaises(RuntimeError): decoder_command(['ffprobe','fixture.mp4'],'fixture.mp4')
    def test_unknown_mode_rejected(self):
        with patch.dict(os.environ, {'GUARDIAN_DECODER_SANDBOX':'invalid'}):
            with self.assertRaises(ValueError): decoder_command(['ffprobe','fixture.mp4'],'fixture.mp4')
