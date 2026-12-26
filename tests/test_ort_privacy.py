"""Observe import and launch boundaries without enabling real telemetry."""
import builtins
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import runtime_privacy
from audio_signals import SileroDiagnostic
from filesystem_sandbox import LAUNCH_ENV
from guardian import DEFAULT_CONFIG
from media_process import MediaProcess
from media_scan import NudeNetDetector, postprocess_candidates
from visual_stage2 import ExplicitClassifier
from warm_media import WarmMediaProcess

KEY = "ORT_DISABLE_TELEMETRY"


class BoundaryReached(Exception):
    pass


class OrtPrivacy(unittest.TestCase):
    def test_first_import(self):
        original = builtins.__import__
        for invoke in (lambda: SileroDiagnostic(None), lambda: ExplicitClassifier(b""),
                       lambda: NudeNetDetector(), lambda: postprocess_candidates(None)):
            for initial in ({}, {KEY: "0"}):
                # Replace the Python mapping only. Never unset the native opt-out.
                def intercept(name, *args, **kwargs):
                    if name.split(".")[0] in ("onnxruntime", "nudenet"):
                        self.assertEqual(os.environ.get(KEY), "1", name)
                        raise BoundaryReached
                    return original(name, *args, **kwargs)

                with self.subTest(path=invoke, initial=initial.copy()), \
                     patch.object(os, "environ", initial.copy()), \
                     patch("runtime_privacy.install"), patch("importlib.metadata.version", return_value="3.4.2"), \
                     patch("builtins.__import__", intercept), self.assertRaises(BoundaryReached):
                    invoke()

    def test_api_failure_propagates(self):
        fake = Mock()
        fake.disable_telemetry_events.side_effect = RuntimeError("disable failed")
        with patch.dict(sys.modules, onnxruntime=fake), self.assertRaisesRegex(RuntimeError, "disable failed"):
            runtime_privacy.private_ort()
        fake.disable_telemetry_events.assert_called_once_with()

    def test_repeated_install(self):
        with patch.object(os, "environ", {KEY: "0"}), patch.object(runtime_privacy, "_installed", True):
            runtime_privacy.install()
            self.assertEqual(os.environ[KEY], "1")

    @unittest.skipUnless(sys.platform == "linux", "Linux media workers")
    def test_worker_launch(self):
        self.assertEqual(LAUNCH_ENV[KEY], "1")
        for worker in (MediaProcess, WarmMediaProcess):
            for sandbox in (False, True):
                cfg = dict(DEFAULT_CONFIG, media_filesystem_required=sandbox)
                with self.subTest(worker=worker, sandbox=sandbox), \
                     patch.object(os, "environ", {KEY: "0", "SECRET": "fixture"}), \
                     patch("filesystem_sandbox.build_plan", return_value=(["bwrap"], {})), \
                     patch("subprocess.Popen", side_effect=OSError) as launch:
                    instance = worker(cfg)
                    instance.policy_inputs = Mock()
                    instance.run("image", b"neutral")
                    launch.assert_called_once()
                    env = launch.call_args.kwargs["env"]
                    self.assertEqual(env[KEY], "1")
                    self.assertNotIn("SECRET", env)


if __name__ == "__main__":
    unittest.main()
