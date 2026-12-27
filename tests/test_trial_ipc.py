import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import trial_ipc


@unittest.skipUnless(sys.platform == "linux", "Linux trial")
class TrialTests(unittest.TestCase):
    def test_preserve_existing_config(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "trial.json"
            path.write_bytes(b"fixture")
            with self.assertRaises(FileExistsError):
                trial_ipc.trial(path.parent)
            self.assertEqual(path.read_bytes(), b"fixture")

    def test_private_directory_required(self):
        with tempfile.TemporaryDirectory() as folder:
            os.chmod(folder, 0o755)
            with self.assertRaises(PermissionError):
                trial_ipc.trial(Path(folder))
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_failed_exchange_stops_service(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(
                trial_ipc.subprocess, "Popen") as launch, patch.object(
                trial_ipc, "exchange", side_effect=ValueError("fixture")):
            proc = launch.return_value
            proc.poll.return_value = None
            with self.assertRaisesRegex(ValueError, "fixture"):
                trial_ipc.trial(Path(folder))
            proc.terminate.assert_called_once()
            proc.wait.assert_called_once_with(timeout=5)
            self.assertEqual((Path(folder) / "trial.json").stat().st_mode & 0o077, 0)


if __name__ == "__main__":
    unittest.main()
