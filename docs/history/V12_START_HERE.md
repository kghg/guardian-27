# Guardian 12 — desktop local installation

This is an experimental source release, not a signed production installer. Use Python 3.12/3.13 and Chrome/Chromium desktop. Rules-only is free and does not need native AI libraries. All classification is designed to be local. The four supplied runtime wheels plus NudeNet are included and verified. They do NOT constitute a complete offline environment for arbitrary devices: ONNX wheel is Linux x86_64 CPython 3.13; NumPy, OpenCV, Pillow, pytesseract, cryptography and transitive dependencies must already be present or be installed, and OS tools FFmpeg/ffprobe + Tesseract language packs must be installed for media. No runtime model downloads.

## Simple setup
Run `python start_guardian.py` for an interactive desktop menu (or `start_guardian.cmd` on Windows with Python installed, `sh start_guardian.sh` on macOS/Linux). The first launch provisions the selected mode with explicit consent; subsequent launches use its existing local config. This is not a native signed installer.
From the extracted guardian directory:
```
python tools/install_local.py --mode rules --start
```
For hybrid after reviewing model/package licenses, choose explicitly whether provisioning may download missing dependencies from PyPI (omit --download-missing for offline-only installation; it will stop if any wheels are missing):
```
python tools/install_local.py --mode hybrid --reviewed-license --silent-video --download-missing --start
```
Omit --silent-video if you do not want the audio-stripping mode. The tool never overwrites existing config, does not apply device policies, and does not install system tools. It creates a private config and an isolated visual environment. If preflight fails, fix dependencies first; it will not launch an unverified hybrid. Use Python/py/python3 as appropriate for OS. Windows/macOS require compatible wheels. No root privileges needed for the Python setup.

1. Chrome > chrome://extensions > Developer mode > Load unpacked > select `extension`.
2. Open Extension options. Enroll a long unique admin passphrase; save recovery code offline or with a trusted person you choose.
3. Enter the local token from the configuration path printed by setup; choose matching runtime mode (rules or local AI); provide the admin passphrase and Save. Use Test with local token if desired. Reload tabs. Do not share the config file or trust directory. No AI cloud API.
4. For intentional recovery or removal, see `docs/V11_SELF_CONTROL.md`. No device-level restrictions are installed by this package. The owner can always use normal administrator recovery.

New local silent long-video export: see `docs/V12_LONG_VIDEO.md`. Latest acceptance: `reports/V12_RELEASE_ACCEPTANCE.md`. Historical results: `reports/V11_REAL_INFERENCE.json` (real NudeNet neutral synthetic examples), `reports/V11_VERIFICATION.json` (regressions). Accuracy, live site coverage, real-device energy, long videos within websites, streams, and native OS ports remain open. Previous version docs are historical. Do not use as sole safeguard. See HYBRID_SETUP.md for limitations.
