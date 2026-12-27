# Offline dependency trials, 27 December 2026

[Previous decisions](../docs/dependency-review.md) · [Adapters](../local_models.py) · [Monitor](monitor.py) · [Quarantine](candidate_quarantine.py)

These Linux x86-64 CPython 3.13 overlays describe disposable experiments. They do not change the shipped wheels, SBOM, optional requirement ranges, model selection, approval gates or registry. Never deploy or auto-fetch them. The monitor must continue reporting unpinned declarations until a production closure exists.

## Reproduction

Restore and verify the repository assets, then stage separately reviewed PyPI wheels outside the tree in a flat directory. Each [overlay](trials/) gives the exact release and SHA-256 for each additional wheel. Use only matching, non-yanked files. Review licenses and advisories again before testing. Start a fresh disposable environment per row, with no external interfaces, no credentials, no writable access to installed Guardian data and pip already provisioned. Run from the repository root. Set WHEELS to the reviewed directory. Set CASE from the table.

| CASE | PROBE | Observed scope |
| --- | --- | --- |
| checklite | audio | Staged LiteRT 2.4.1, existing flatbuffers and protobuf |
| lite25 | audio | LiteRT 2.5.0, flatbuffers 26.12.11 and protobuf 7.37.1 together |
| checkfw | speech | faster-whisper 1.2.1, CTranslate2 4.9.5, PyAV 19.1.0 |
| checkst | tensors | safetensors 0.8.0, SentencePiece 0.2.3 and Brotli 1.2.1 |

```sh
set -eu
export PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
python -BS maintenance/check_wheel_evidence.py
python -m pip install --no-index --only-binary=:all: --find-links wheelhouse \
  --require-hashes -r manifests/bundled-wheels.candidate.lock
python -m pip install --no-index --only-binary=:all: --find-links models/audio-candidate \
  --find-links "$WHEELS" --require-hashes -r "maintenance/trials/$CASE.lock"
python -m pip check
python -I maintenance/probe_optional.py "$CASE"
```

All four environments passed pip check and their [probes](probe_optional.py). Each of the 27 distinct overlay wheels matched the PyPI release digest, passed the repository wheel inspection, and had no vulnerability entry in the queried PyPI release JSON at review. This is limited metadata evidence. It cannot establish native safety, upstream authenticity or redistribution rights.

## Decisions

- LiteRT requires backports.strenum unconditionally. Version 1.3.1 requires Python below 3.11. Version 1.2.8 resolved alongside tqdm 4.70.2, typing-extensions 4.16.0 and ml_dtypes 0.7.0 without overriding Python compatibility. Both interpreters produced one finite 521-value output on silence with the digest-checked diagnostic YAMNet file. No label quality or moderation inference follows. Keep the diagnostic inactive.
- The newer pair passed simple serialization checks and both visual smoke modes alongside LiteRT 2.5.0. Isolate individual changes and test real consumers before shipping. Adding mpmath 1.4.1 failed pip check because SymPy 1.14.0 requires mpmath >=1.1.0,<1.4. Keep 1.3.0.
- [PR 1](https://github.com/kghg/guardian-27/pull/1) remains on hold. Tokenizers 0.23.1 required huggingface-hub below 2. The tested 0.23.3 accepts 2.8.0. CPU int8 capability, adapter signatures and finite features on synthetic silence passed. UCX reported a denied VFS socket during the first import. We disabled that diagnostic in the probe and repeated it without granting access. Verify sandbox behavior and actual transcription with approved weights before raising the lower bound.
- [PR 2](https://github.com/kghg/guardian-27/pull/2) remains on hold. Transformers 5.27.0 still defines the four Auto classes used by Guardian and registers zero-shot classification in the wheel source. The selected PyPI torch 2.16.0 wheel advertised 547190759 bytes above the 268435456 byte cap. No Torch payload was downloaded. Offline resolution failed. Test tokenization, labels and audio logits with a reviewed compatible Torch build and local models before crossing the major boundary.
- [PR 3](https://github.com/kghg/guardian-27/pull/3) remains on hold. NumPy tensor round trip and rejection of a truncated payload passed. Both real Torch loaders still require validation. The separate SentencePiece character model round trip covered synthetic English and Arabic only.
- The separate manual check `python -I -c 'import brotli,sys; sys.exit(brotli.decompress(brotli.compress(b"synthetic")) != b"synthetic")'` in the offline checkst environment exercises the fixed Python candidate in isolation. It cannot repair or clear historical embedded copies. See the [media review](../docs/media-dependencies.md). On the Debian 13 test host, recursive readelf dynamic dependencies from the five installed Pillow extensions resolved through the x86-64 ldconfig cache to nine further files without a named Brotli dependency. Static copies and other hosts remain unknown.

Keep all four manual reviews open in the [registry](registry.json). Native platform inventory, installed-browser equivalence, publisher rights and acoustic calibration cannot be established by these probes. No specialized restricted model was retrieved.
