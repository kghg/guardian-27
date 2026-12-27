# Dependency decisions, 26 December 2026

See the [27 December isolated trials](../maintenance/optional-trials.md) for subsequent resolver and compatibility results.

[Monitor run](https://github.com/kghg/guardian-27/actions/runs/51923880254) · [Registry](../maintenance/registry.json) · [Media review](media-dependencies.md)

## Unresolved pins

The optional [model requirements](../requirements-models.txt) still use ranges. Offline resolution against the wheelhouse returned no distribution for each proposed change. No model compatibility result can be inferred from core engine tests.

| Proposal | Existing declaration | Retry gate |
| --- | --- | --- |
| [1](https://github.com/kghg/guardian-27/pull/1) | faster-whisper >=1.1,<2 | Resolve 1.2.1 with CTranslate2 and PyAV. Test local-only CPU int8 synthetic transcription. |
| [2](https://github.com/kghg/guardian-27/pull/2) | transformers >=4.48,<5 | Compare tokenization, pipeline labels, feature extraction and audio logits for v5 using reviewed local weights. Keep remote code off. |
| [3](https://github.com/kghg/guardian-27/pull/3) | safetensors >=0.4,<1 | Exercise 0.8.0 tensor round trips, invalid files and both model loaders. |

Torch and sentencepiece need a platform-specific closure with those adapters. Preserve the Torch size limit. The LiteRT wheel metadata declares backports.strenum, tqdm, typing-extensions and ml_dtypes without exact versions. Keep all nine unresolved until hashes, compatibility and provenance can be reviewed together. Never substitute an index latest version for an installed version.

## Version differences

| Observed → upstream in that run | Disposition |
| --- | --- |
| LiteRT 2.4.1 → 2.5.0 | Diagnostic only. Resolve the four unpinned requirements before activation. |
| Brotli 1.2.0 → 1.2.1 | Monitor historical exposure. Reject affected selected wheels. |
| flatbuffers 25.12.19 → 26.12.11 | Check LiteRT and ONNX serialization on both candidates. |
| mpmath 1.3.0 → 1.4.1 | Rebuild and test the SymPy dependency set. |
| protobuf 7.37.0 → 7.37.1 | Test model parsing and rerun offline validation against the new wheel. |

## Manual reviews

Keep specialized acoustic models inactive without licensed weights and class evaluation. Native transitive SBOM needs OS codec dependencies beyond Python metadata. Protection code requires source review against previous approvals. License and provenance review remains open for [third-party notices](../sbom/THIRD_PARTY_NOTICES.md). Metadata alone cannot close any of these gates.

Run `python -BS maintenance/check_wheel_evidence.py` after restoring large files. It checks shipped bytes, package versions, internal records and known wheel findings. This does not authenticate publishers or approve a lock.
