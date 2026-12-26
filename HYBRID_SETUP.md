# Guardian 10 — optional local visual AI

## Status
The actual user-supplied NudeNet 3.4.2 wheel and extracted 320n.onnx are bundled. Wheel SHA-256 matches PyPI. ONNX Runtime and the three supplied helper wheels are bundled as of V11. All five user-supplied wheels were installed in the reference environment; **real neutral-image/GIF/video inference passed. Accuracy is NOT RUN.** See START_HERE.md for the current installer. OpenCV DNN import of the same model failed (Concat shape error), so it is not used as a fallback. Rule-only remains the default. Extension settings now permit explicit local AI selection. The original search policy and PDF remain byte-identical to V9.

## Install on a desktop
Use Python 3.12 or 3.13 with native wheels matching the OS and CPU. In a clean virtual environment, prepare packages on a machine with network access using `python -m pip download --only-binary=:all: --dest wheelhouse -r requirements-visual.txt`. This is explicit provisioning, not a runtime connection. Review licenses and file hashes (reference Linux wheels are in `manifests/runtime-downloads.json`; `python tools/verify_runtime_wheels.py wheelhouse` checks only those four files). Copy the wheelhouse to the target. Install offline with `python -m pip install --no-index --find-links wheelhouse -r requirements-visual.txt` and `python -m pip check`. Install FFmpeg/ffprobe and Tesseract with eng/ara/heb language packs separately from trusted OS sources. Optional speech/NLP models still use requirements-models.txt and separate signed manifests. They are not required for the visual-only hybrid.

Create a NEW local administrator configuration, with keys in a separate, administrator-owned directory outside any published package:
```
python tools/setup_hybrid.py --config hybrid_config.json --trust-dir /secure/new-guardian-trust --reviewed-license
python tools/check_hybrid.py --config hybrid_config.json
python server.py hybrid_config.json
```
Replace `/secure/new-guardian-trust` with a new directory in an existing private parent on your OS. Do not publish the private key or config token. On Windows enforce ACLs; chmod alone is not a security boundary. Setup never overwrites existing config or keys. If you already have an administrator trust root, sign and configure the model with that root using LOCAL_ONLY_SETUP.md instead. Select Rules + NudeNet in extension settings, paste local config token, test connection and reload tabs. Select Rules-only plus `python run_rules.py` to use no model. No automatic AI fallback. Switching server and extension mode is explicit; mismatches hold media if AI is requested and server is rules-only. The [media broker](extension/background.js) rejects external refetch even with stale settings.

`--silent-video` is an optional setup flag: all source audio is discarded during canonical conversion, and only the re-encoded video is scanned and eligible for display. It never authorizes source audio. Without this option, non-silent audio requires both speech and acoustic models or remains held. Local file diagnostics are not a playback authorization mechanism.

## Coverage and performance
- Single image: decode, canonical RGB PNG, local NudeNet, OCR/rules, release canonical bytes only after allow. GIF/animated WebP/APNG: re-encode to APNG, scan every decoded output frame, exact duplicates reused within a scan. Video: bounded constant frame rate supported containers, canonical WebM, every decoded output frame scanned. Capped inference threads, bounded queues, no model inference in rules-only. No sample-only allow. This is not real-time streaming.
- Current limits: video 4 MiB, 10 seconds, 90 decoded frames, 640x480 pixel count; animation 40 frames, 10 seconds, 4 MiB output. Unsupported/oversized/unavailable/busy/uncertain media remains held. OCR is required and can be expensive. Long videos, adaptive streams, full sound classification, live sites, installed extension pre-render protection and actual performance not solved. Model is a detector, not proof of safety. No actual full-network isolation verification. Native processes require OS egress controls.
- Check `reports/V10_VERIFICATION.json`, `reports/V10_REAL_INFERENCE.json` and prior reports. Mock visual tests exercise decisions, not model quality. Native platform ports remain future work; no tool-specific dependency.
