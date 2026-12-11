# Large files (stored as GitHub Release assets)

Guardian 27 Rev N: GitHub rejects files over 100 MB and warns above 50 MB, so every file of 50 MB or more is **not** committed to git.
They are attached to the release [`v27-rev-n`](https://github.com/kghg/guardian-27/releases/tag/v27-rev-n) of the private repository `kghg/guardian-27`.

> **Rev O (2026-12-11):** no file of 50 MB or more changed between Rev N and Rev O (SHA-256 checked), so Rev O reuses the `v27-rev-n` release assets unchanged and `tools/fetch_large_files.sh` keeps pointing at `v27-rev-n`. New Rev O model files are under 50 MB and are committed in git (e.g. `models/visual-s2/nano-s2.onnx`, 16 MB).

After cloning, restore them with:

```bash
gh auth login        # once, if not already logged in (private repo)
bash tools/fetch_large_files.sh
```

On Windows (PowerShell): `powershell -ExecutionPolicy Bypass -File tools\fetch_large_files.ps1`

The script downloads each asset with `gh release download`, puts it at its original path and verifies SHA-256.
Each file's SHA-256 is also listed in the project's own integrity manifests, so `maintenance/monitor.py --mode integrity` checks them too.

| path | bytes | sha256 | release asset name |
|---|---:|---|---|
| `models/audio-candidate/ggml-base-q5_1.bin` | 59707625 | `422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898` | `ggml-base-q5_1.bin` |
| `models/audio-candidate/ggml-base.bin` | 147951465 | `60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe` | `ggml-base.bin` |
| `models/audio-candidate/ggml-tiny.bin` | 77691713 | `be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21` | `ggml-tiny.bin` |
| `models/visual-dual/640m.onnx` | 103538690 | `04fe3d77980780c1f8297dc6d7f942fd5b3abe6942a188f742a85241e4f634eb` | `640m.onnx` |
| `wheelhouse/opencv_python_headless-5.1.0.95-cp37-abi3-manylinux_2_28_x86_64.whl` | 63704594 | `7d387d4a64abe0c737440d38b5a90822f9bbcc10c8ce06a35904d6ecf7a2fb30` | `opencv_python_headless-5.1.0.95-cp37-abi3-manylinux_2_28_x86_64.whl` |

Release: https://github.com/kghg/guardian-27/releases/tag/v27-rev-n
