# CHANGELOG — Rev O (2026-12-11)

## Guardian 27 Rev O (branch rev-o, on top of Rev N)
- 3da6313 O2: StevenBlack porn-only + HaGeZi NSFW as pinned DNR/Python layers (67,409 names), plus HaGeZi DoH/VPN/proxy bypass endpoints. Reviewed allowlist/exceptions; pinned loader.
- 053a34b O7: locked search catches two-letter swap typos and the Arabic و/ف/ب/ل+ال prefix gap. Bank bytes unchanged (fc29f010…).
- c2be621 O7: Hebrew lexicon + more Arabizi. Ambiguous Hebrew words (כוס, זין, סקסי=Saxon, זונה) are context-only. Hebrew prefix and niqqud handling. Circumvention set cached, so query p50 drops from 0.57 to 0.25 ms.
- aec8c18 O3: stage-2 explicit classifier (viddexa nsfw-detection-2-nano, Apache-2.0, pinned 16,075,426 B).
  - Runs only on the ambiguous 320n band [0.05, 0.55); escalates at ≥0.70 and never downgrades.
  - New visual_mode `320n-s2`, the setup default. Assets: models/visual-s2/ + manifest + STAGE2_PROVENANCE.md.
- d585c5a O5: `browser_rules.py` root cause. The V26 page-level topic gate was not released in the fixture. Test-only fix.
- 86c66b1 O6: near-duplicate frame reuse in `scan_frames`. 8×8 block tolerance, and changed regions are always re-scanned.
- SBOM (CycloneDX 1.5) + THIRD_PARTY_NOTICES draft under `sbom/`.
- maintenance/rev-n-integrity.json regenerated. policy/integrity.json is NOT changed (relock still needs the owner's decision).

## Basar 1.5.15 Rev O (branch rev-o, on top of Rev N)
- ee16a65 locked_search.js synced from Guardian Rev O (typos + Arabic prefix).
- f6fb103 WebAssembly tfjs backend (pinned 4.22.0 binaries, verified before use, CPU fallback). CSP adds 'wasm-unsafe-eval'. Tests/worker.py now uses an https test origin, because crypto.subtle needs a secure context; this was the Rev N failure.
- 17e8276 / 18a9725 Safari-safe DNR port of locked search: 17,043 block rules with regexFilter only, no alternation and no requestDomains. Added to the manifest, the Xcode Resources phase and check.sh.
- c0d2541 Scripts/device_test_rev_o.sh + START_HERE_REV_O_AR.md + DEVICE_RESULTS_REV_O.md.
- SBOM + THIRD_PARTY_NOTICES draft.
