# Linux wheel target

The rules-only [candidate lock](../manifests/linux-cp313-x86_64.candidate.lock) targets Linux x86-64 CPython 3.13. Cryptography 51.0.1 uses cp311-abi3 and manylinux_2_28. The glibc floor for this wheel is 2.28. ONNX Runtime and the restored OpenCV wheel also require that platform tag. The older manylinux2014 cryptography path in the historical integrity list is absent. No replacement digest was approved.

The local Pillow wheel uses system libraries. A successful resolver run on glibc 2.41 does not certify a complete installation on 2.28. No older platform is verified. Check the [media blockers](media-dependencies.md) before any installation.

After verified asset restoration, use a clean CPython 3.13 environment for a resolver check only.

```sh
python -m pip install --dry-run --ignore-installed --no-index --find-links=wheelhouse --only-binary=:all: --require-hashes -r manifests/linux-cp313-x86_64.candidate.lock
```

The [full wheelhouse candidate](../manifests/bundled-wheels.candidate.lock) includes optional media packages. Regenerate a full comparison file with `python tools/wheel_lock.py wheelhouse comparison.lock`. Compare non-comment lines against the full candidate and the three rules pins against the rules-only subset. Changes require review of the [SBOM](../sbom/sbom.cdx.json), provenance, native closure and advisories. Never use this candidate as an approved lock.
