#!/usr/bin/env bash
# Restore large files (>=50 MB) from the GitHub release assets and verify SHA-256.
# Requires: gh (GitHub CLI), logged in with access to this private repo (or GH_TOKEN set).
# Usage: bash tools/fetch_large_files.sh [--force]   (--force re-downloads even if present)
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="kghg/guardian-27"
TAG="v27-rev-n"
FORCE=0
[[ "${1:-}" == "--force" ]] && FORCE=1
command -v gh >/dev/null || { echo "gh (GitHub CLI) not found: https://cli.github.com/" >&2; exit 1; }
if command -v sha256sum >/dev/null; then SHA() { sha256sum "$1" | cut -d' ' -f1; }
else SHA() { shasum -a 256 "$1" | cut -d' ' -f1; }; fi
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
fail=0
fetch() { # path asset sha256
  local path="$1" asset="$2" want="$3" dest="$ROOT/$1"
  if [[ -f "$dest" && $FORCE -eq 0 && "$(SHA "$dest")" == "$want" ]]; then echo "OK (already present) $path"; return; fi
  gh release download "$TAG" --repo "$REPO" --pattern "$asset" --dir "$TMP" --clobber
  local got; got="$(SHA "$TMP/$asset")"
  if [[ "$got" != "$want" ]]; then echo "SHA256 MISMATCH $path: got $got want $want" >&2; fail=1; return; fi
  mkdir -p "$(dirname "$dest")"; mv -f "$TMP/$asset" "$dest"; echo "OK (restored) $path"
}
fetch "models/audio-candidate/ggml-base-q5_1.bin" "ggml-base-q5_1.bin" "422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898"
fetch "models/audio-candidate/ggml-base.bin" "ggml-base.bin" "60ed5bc3dd14eea856493d334349b405782ddcaf0028d4b5df4088345fba2efe"
fetch "models/audio-candidate/ggml-tiny.bin" "ggml-tiny.bin" "be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21"
fetch "models/visual-dual/640m.onnx" "640m.onnx" "04fe3d77980780c1f8297dc6d7f942fd5b3abe6942a188f742a85241e4f634eb"
fetch "wheelhouse/opencv_python_headless-5.1.0.95-cp37-abi3-manylinux_2_28_x86_64.whl" "opencv_python_headless-5.1.0.95-cp37-abi3-manylinux_2_28_x86_64.whl" "7d387d4a64abe0c737440d38b5a90822f9bbcc10c8ce06a35904d6ecf7a2fb30"
[[ $fail -eq 0 ]] && echo "All large files present and verified." || { echo "Some files failed verification." >&2; exit 2; }
