"""Regression checks for the reviewed crypto wheel and offline installer."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cryptography
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parents[1]


class CryptoUpgradeTests(unittest.TestCase):
    def test_version_and_aes_gcm_known_answer(self):
        self.assertEqual(cryptography.__version__, '51.0.1')
        cipher = AESGCM(bytes(16))
        nonce = bytes(12)
        expected = bytes.fromhex('0388dace60b6a392f328c2b971b2fe78ab6e47d42cec13bdf53a67b21257bddf')
        self.assertEqual(cipher.encrypt(nonce, bytes(16), None), expected)
        self.assertEqual(cipher.decrypt(nonce, expected, None), bytes(16))
        with self.assertRaises(InvalidTag):
            cipher.decrypt(nonce, expected[:-1] + bytes([expected[-1] ^ 1]), None)

    def test_legacy_lock_refused_before_install(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock = root / 'old.lock'
            lock.write_text('cryptography==46.0.4 --hash=sha256:' + '0' * 64 + '\n')
            home = root / 'not-created'
            result = subprocess.run(
                [sys.executable, str(ROOT / 'tools/install_local.py'), '--approved-lock', str(lock), '--home', str(home)],
                capture_output=True, text=True, timeout=10,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('V24 requires reviewed cryptography 51.0.1', result.stderr)
            self.assertFalse(home.exists())
