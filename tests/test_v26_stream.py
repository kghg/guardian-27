import io
import unittest
import wave
from fractions import Fraction
from unittest.mock import patch
from stream_guard import AudioWindowGate, StreamGate

class StreamBudgetTests(unittest.TestCase):
    def test_silence_only_without_models(self):
        gate=AudioWindowGate('v1',lambda *_: {'decision':'allow'})
        accepted=gate.submit(0,'v1',bytes(3200))
        self.assertIsNotNone(accepted)
        with wave.open(io.BytesIO(accepted.data),'rb') as wav:
            self.assertEqual(wav.getnframes(),1600)
            self.assertEqual(wav.readframes(1600),bytes(3200))
        self.assertIsNone(gate.submit(1,'v1',b'\x01\x00'*1600))
        self.assertTrue(gate.closed)
    def test_wrong_revision_and_sequence(self):
        for sequence,revision in [(1,'v1'),(0,'v2')]:
            gate=AudioWindowGate('v1',lambda *_: {'decision':'allow'})
            self.assertIsNone(gate.submit(sequence,revision,bytes(3200)))
            self.assertTrue(gate.closed)
    def test_session_limit_and_contention(self):
        gate=StreamGate(None,'v1')
        with gate.lock:
            self.assertIsNone(gate.submit(0,'v1',2,2,Fraction(5),[bytes(12)]))
        with patch('stream_guard.MAX_SESSION_SEGMENTS',0), patch('stream_guard.checked_clip') as check:
            self.assertIsNone(gate.submit(0,'v1',2,2,Fraction(5),[bytes(12)]))
            check.assert_not_called()
