# Historical digest differences at 8679be5

P denotes protected and M maintenance. Snapshot after the historical redactions, wheel gate and SBOM change. 42 P differences including the missing wheel and 48 M differences. Rows can overlap. The reason describes the last recorded change or import boundary. It cannot reconstruct a missing earlier patch. All rows are held pending independent approval.

Reproduce with a full checkout of 8679be5 and the five verified assets. Compare each file SHA-256 against both maps. Use git log -1 for each path and git show for the listed change. Compare older inventory entries using REV_B_FULL_SHA256.json and the Rev C through M inventories at 740a6f4. N refers to the later maintenance inventory. A dash means no matching record in that sequence.

| Path | Map | Last commit | Protected digest first seen | Current digest first seen | Change evidence |
| --- | --- | --- | --- | --- | --- |
| `.github/README.md` | M | 0c32932 | — | — | First-party license and third-party attribution |
| `.github/workflows/candidate-quarantine.yml` | M | 6344e42 | — | — | Candidate size and approval reporting |
| `.github/workflows/supply-chain-monitor.yml` | M | 2350433 | — | — | Restore assets before review |
| `.gitignore` | M | e487f9a | — | — | Local configuration exclusions |
| `CHANGELOG.md` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `README.md` | PM | 0c32932 | N | — | First-party license and third-party attribution |
| `adult_filter.py` | P | 08cdf2d | B | N | Rev O text classification |
| `audio_signals.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `decoder_sandbox.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `deploy/guardian.service` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `domain_expansion.py` | P | 740a6f4 | B | K | Initial Rev N import. Earlier source diff absent |
| `evidence.py` | P | 740a6f4 | B | I | Initial Rev N import. Earlier source diff absent |
| `extension/background.js` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `extension/locked_search.js` | P | 08cdf2d | B | N | Rev O typo and prefix changes |
| `extension/manifest.json` | P | 08cdf2d | B | N | Rev O extension resources and active DNR lists |
| `extension/options.html` | P | 740a6f4 | B | N | Options page. Five local script tags and loopback placeholder inspected. Original patch unavailable |
| `extension/personal_topic.js` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `extension/secure_ipc.js` | P | 740a6f4 | B | I | Initial Rev N import. Earlier source diff absent |
| `filesystem_sandbox.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `guardian.py` | P | 08cdf2d | B | N | Rev O engine integration |
| `local_models.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `maintenance/candidate_quarantine.py` | M | 6344e42 | — | — | Candidate size and approval reporting |
| `maintenance/monitor.py` | M | 12f0627 | — | — | Supply review diagnostics |
| `maintenance/rev-l-install-gate-test.txt` | M | c94601a | — | — | Mask machine fields, preserve results |
| `maintenance/test_candidate_quarantine.py` | M | 6344e42 | — | — | Candidate size and approval reporting |
| `maintenance/test_monitor.py` | M | 12f0627 | — | — | Supply review diagnostics |
| `maintenance/test_wheel_security.py` | M | 6cff696 | — | — | Reject decoder package metadata |
| `maintenance/wheel_security.py` | M | 6cff696 | — | — | Reject decoder package metadata |
| `manifests/bundled-wheels.candidate.lock` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `media_process.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `media_scan.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `reports/V10_VERIFICATION.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V11_VERIFICATION.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V23_evidence/dependency.log` | PM | c94601a | B | — | Mask machine fields, preserve results |
| `reports/V25_evidence/offline-wheel-install.txt` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V27_evidence/litert-download-attempt.txt` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V5_VERIFICATION.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V6_VERIFICATION.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V7_BASELINE.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V7_VERIFICATION.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V7_VERIFICATION_FAILED_RUN.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `reports/V9_VERIFICATION.json` | M | c94601a | — | — | Mask machine fields, preserve results |
| `requirements-rules.txt` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `requirements-visual.txt` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `runtime_privacy.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `sbom/THIRD_PARTY_NOTICES.md` | M | d2bad5b | — | — | Rights blocker disclosure |
| `sbom/sbom.cdx.json` | M | 7db7831 | — | — | Record Linux wheel platform |
| `segmented_video.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `server.py` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `signed_updates.py` | P | 740a6f4 | B | K | Initial Rev N import. Earlier source diff absent |
| `singleflight.py` | P | 740a6f4 | B | I | Initial Rev N import. Earlier source diff absent |
| `start_guardian.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `stream_guard.py` | P | 740a6f4 | B | G | Initial Rev N import. Earlier source diff absent |
| `temporal.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `terms_v3.py` | P | 08cdf2d | B | N | Rev O lexicon |
| `tests/browser_v26_installed.py` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `tests/test_rev_j_filesystem.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `tests/test_stream_v17.py` | P | 740a6f4 | B | F | Initial Rev N import. Earlier source diff absent |
| `tests/test_supply_chain.py` | P | 740a6f4 | B | N | Initial Rev N import. Earlier source diff absent |
| `tests/test_v22_hardening.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `tools/bench_dual_models.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `tools/bench_postprocess_v22.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `tools/check_filesystem_sandbox.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `tools/export_stage2_onnx.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `tools/install_local.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `tools/real_isolated_smoke.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |
| `tools/rev_h_ipc_load.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `tools/setup_hybrid.py` | P | 08cdf2d | B | N | Rev O stage selection |
| `visual_cascade.py` | P | 08cdf2d | B | N | Rev O second stage |
| `visual_stage2.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `warm_media.py` | M | 08ef7b2 | — | — | ONNX pre-import opt-out and child propagation |
| `wheelhouse/cryptography-51.0.1-cp311-abi3-manylinux2014_x86_64.manylinux_2_17_x86_64.whl` | P | absent | B | — | Older cryptography wheel missing, different platform tag |
| `whisper_local.py` | PM | 08ef7b2 | B | — | ONNX pre-import opt-out and child propagation |

## Disposition

The Rev B references predate the initial Git import. Matching their hashes to a ledger explains the baseline but cannot establish source equivalence. Obtain original review diffs or independently re-review imported implementations, including the options page, before replacing those entries. The missing wheel requires platform-specific replacement review. Check privacy initialization across operating systems, replay the redaction transformations, and verify release provenance independently before accepting any new digests.

New sandbox, bounded file, domain, live protocol, visual, privacy and CI files need explicit path coverage even where neither map lists them. Preserve historical paths until old and new references can be verified together. Do not run regeneration on a failed check.
