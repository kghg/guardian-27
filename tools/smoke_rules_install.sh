#!/usr/bin/env bash
# Temporary Linux test environment only. No model activation or browser changes.
set -euo pipefail
root=$(mktemp -d)
trap 'rm -rf -- "$root"' EXIT
"${1:?pass a CPython 3.13 executable}" -m venv --without-pip "$root/env"
py="$root/env/bin/python"
export PIP_NO_INDEX=1 PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1
python3 -m pip --python "$py" install --disable-pip-version-check --no-index --only-binary=:all: --require-hashes --find-links=wheelhouse -r manifests/linux-cp313-x86_64.candidate.lock >/dev/null
python3 -m pip --python "$py" check
"$py" tools/init_config.py --output "$root/rules.json" >/dev/null
"$py" - "$root/rules.json" <<'PY'
from pathlib import Path
import sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from guardian import Guardian, load_config
p = Path(sys.argv[1])
cfg = load_config(p)
if p.stat().st_mode & 0o077 or cfg["protection_profile"] != "rules-only":
    raise SystemExit("unexpected rules configuration")
if Guardian(cfg).check_text("weather forecast")["decision"] != "allow":
    raise SystemExit("neutral smoke check failed")
if "onnxruntime" in sys.modules:
    raise SystemExit("unexpected model runtime")
PY
