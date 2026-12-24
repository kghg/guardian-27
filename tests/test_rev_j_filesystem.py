import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import filesystem_sandbox as fs
from guardian import DEFAULT_CONFIG, Guardian
from media_process import MediaProcess
from warm_media import WarmMediaProcess
import decoder_sandbox as decoder

class FilesystemSandboxTests(unittest.TestCase):
    def cfg(self, **kwargs):
        return dict(DEFAULT_CONFIG, media_filesystem_required=True,
                    media_process_enabled=True, **kwargs)

    def test_required_flag_cannot_be_ignored(self):
        cfg = self.cfg()
        cfg["media_process_enabled"] = False
        with self.assertRaises(ValueError): Guardian(cfg)
        cfg["media_process_enabled"] = True
        cfg["protection_profile"] = "rules-only"
        with self.assertRaises(ValueError): Guardian(cfg)

    def test_required_does_not_load_parent_media(self):
        cfg = self.cfg()
        with patch("filesystem_sandbox.trusted_bwrap", side_effect=RuntimeError):
            guardian = Guardian(cfg)
            self.assertIsNone(guardian.media)
            self.assertIsNone(guardian.speech)
            self.assertIsNone(guardian.acoustic)
            self.assertFalse(guardian.has_detector)
            self.assertIsInstance(guardian.media_process, MediaProcess)
            for method in (guardian.check_image_bytes, guardian.check_browser_audio, guardian.check_browser_video):
                self.assertEqual(method(b"neutral")["decision"], "unknown")
            self.assertEqual(guardian.check_media_path("sample.png")["decision"], "unknown")

    def test_no_fallback_for_either_worker(self):
        for cls, mod in ((MediaProcess,"media_process"),(WarmMediaProcess,"warm_media")):
            with patch("filesystem_sandbox.trusted_bwrap", side_effect=RuntimeError), patch(mod+".subprocess.Popen") as launch:
                worker=cls(self.cfg())
                self.assertEqual(worker.run("image",b"neutral")["decision"], "unknown")
                launch.assert_not_called()

    def test_nonboolean_rejected(self):
        for cls in (MediaProcess,WarmMediaProcess):
            with self.assertRaises(ValueError): cls(dict(DEFAULT_CONFIG, media_filesystem_required="yes"))

    def test_root_path_and_symlink_rejected(self):
        with self.assertRaises(ValueError): fs.trusted_runtime("/")
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); source=root/"private"; source.write_text("test"); link=root/"link"; link.symlink_to(source)
            with self.assertRaises(ValueError): fs._path(link)
            with self.assertRaises(ValueError): fs._path(root)
            with self.assertRaises(ValueError): fs.trusted_runtime(root)

    def fixture_plan(self, cfg, runtime, worker="warm_media.py"):
        with patch("filesystem_sandbox.trusted_bwrap",return_value=Path("/usr/bin/bwrap")), \
             patch("filesystem_sandbox.trusted_runtime",return_value=runtime):
            return fs.build_plan(cfg,worker)

    def test_plan_only_explicit_read_only_bindings(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); runtime=root/"runtime"; (runtime/"usr/bin").mkdir(parents=True)
            (runtime/"usr/bin/python3").write_text("fixture")
            rule=root/"rules"; rule.write_text("test")
            cfg=self.cfg()
            cfg.update(blocklist=str(rule),token="fixture-secret",allowed_origins=["secret-origin"],
                       unexpected_secret="must-not-forward",media_filesystem_runtime_root=str(runtime))
            for kind in fs.WORKERS:
                args,child=self.fixture_plan(cfg,runtime,kind)
                self.assertNotIn("--bind",args)
                self.assertNotIn("--ro-bind-try",args)
                self.assertNotIn("--share-net",args)
                self.assertIn("--disable-userns",args)
                self.assertIn("--clearenv",args)
                opt = args.index("ORT_DISABLE_TELEMETRY")
                self.assertGreater(opt, args.index("--clearenv"))
                self.assertEqual(args[opt-1:opt+2], ["--setenv", "ORT_DISABLE_TELEMETRY", "1"])
                self.assertIn(str(fs.MAX_TMP),args)
                self.assertEqual(child["blocklist"],"/inputs/blocklist")
                self.assertEqual(child["model_state_dir"],"/tmp/model-state")
                self.assertTrue(child["media_filesystem_inner"])
                self.assertFalse(child["media_filesystem_required"])
                self.assertNotIn("token",child)
                self.assertNotIn("allowed_origins",child)
                self.assertNotIn("unexpected_secret",child)
                self.assertNotIn("media_filesystem_runtime_root",child)
                self.assertIn("-I",args); self.assertIn("-S",args)
                mounts=[(args[i+1],args[i+2]) for i,a in enumerate(args) if a=="--ro-bind"]
                self.assertEqual(mounts[0],(str(runtime),"/"))
                self.assertTrue(all(Path(a).is_file() for a,_ in mounts[1:]))
                self.assertNotIn(str(root),[a for a,_ in mounts])
                self.assertIn((str(rule),"/inputs/blocklist"),mounts)
                self.assertTrue(all(b.startswith(("/app/","/inputs/")) for _,b in mounts[1:]))
                self.assertIn("outer-required",args)

    def test_bad_site_path_and_unknown_worker(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/"usr/bin").mkdir(parents=True);(root/"usr/bin/python3").touch()
            for value in (["/home/private"],["/usr/lib/../tmp"],["relative"],"bad"):
                cfg=self.cfg();cfg["media_filesystem_site_dirs"]=value
                with self.assertRaises(ValueError): self.fixture_plan(cfg,root)
            with self.assertRaises(ValueError): self.fixture_plan(self.cfg(),root,"other.py")

    def test_actual_signed_model_plan_and_tamper(self):
        from model_trust import sign_manifest
        from signed_updates import keygen
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); runtime=root/"runtime"; (runtime/"usr/bin").mkdir(parents=True)
            (runtime/"usr/bin/python3").touch()
            weights=root/"weights";weights.mkdir()
            file=weights/"fixture.onnx";file.write_bytes(b"synthetic-not-a-model")
            manifest=root/"manifest.json";manifest.write_text(json.dumps({
                "name":"fixture","version":"1","source":"synthetic","license":"test",
                "files":{"fixture.onnx":hashlib.sha256(file.read_bytes()).hexdigest()}}))
            private=root/"private.key";public=root/"public.key";signature=root/"signature.json"
            keygen(private,public);sign_manifest(manifest,1,"visual",private,signature)
            cfg=self.cfg();cfg.update(visual_model_dir=str(weights),visual_manifest=str(manifest),
                visual_signature=str(signature),model_manifest_public_key=str(public),
                model_state_dir=str(root/"persistent-state"))
            args,child=self.fixture_plan(cfg,runtime)
            self.assertEqual(child["visual_model_dir"],"/inputs/models/visual")
            self.assertIn("/inputs/models/visual/fixture.onnx",args)
            self.assertNotIn(str(private),args)
            self.assertNotIn(str(root/"persistent-state"),args)
            self.assertTrue((root/"persistent-state/visual.json").is_file())
            file.write_bytes(b"tampered")
            with self.assertRaises(ValueError): self.fixture_plan(cfg,runtime)

    def test_outer_mode_cannot_be_faked_by_environment(self):
        with patch.dict(os.environ,{"GUARDIAN_DECODER_SANDBOX":"outer-required"}), \
             patch("native_egress._installed",False):
            with self.assertRaises(RuntimeError): decoder.decoder_command(["ffmpeg","input"],"input")
            with self.assertRaises(RuntimeError): decoder.encoder_command(["ffmpeg","out"],"out")
        with patch.dict(os.environ,{"GUARDIAN_DECODER_SANDBOX":"outer-required"}), \
             patch("native_egress._installed",True), patch("filesystem_sandbox.assert_inner",side_effect=RuntimeError):
            with self.assertRaises(RuntimeError): decoder.decoder_command(["ffmpeg","input"],"input")
        with patch.dict(os.environ,{"GUARDIAN_DECODER_SANDBOX":"outer-required"}), \
             patch("native_egress._installed",True), patch("filesystem_sandbox.assert_inner"):
            self.assertEqual(decoder.decoder_command(["ffmpeg","input"],"input"),["ffmpeg","input"])

    def test_inner_check_rejects_current_unsandboxed_process(self):
        # Actual local test, not an assertion that a real namespace was installed.
        with self.assertRaises((RuntimeError, OSError)): fs.assert_inner()
