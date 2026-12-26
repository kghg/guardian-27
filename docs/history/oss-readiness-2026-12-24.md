# Guardian OSS readiness audit · 24 December 2026

> Historical snapshot of 664edb9. Later changes include licensing, security reporting and CI. Use the [archive index](README.md) for context and the [current guide](../../README.md) for setup. Relative links track the selected revision. Historical findings and plans below do not describe current release status.

**Decision for review.** Keep release approval on hold. Source inventory, locked policy and installability answer different questions. No license, corrected fingerprint, security guarantee, audience size or model performance is inferred here.

## Evidence boundary

Baseline [664edb9](https://github.com/kghg/guardian-27/tree/664edb9543f545233e1fbf1a72649ff1cdb7816a), before these PRs. GitHub REST GET [repository](https://api.github.com/repos/kghg/guardian-27), [commits](https://api.github.com/repos/kghg/guardian-27/commits) and [releases](https://api.github.com/repos/kghg/guardian-27/releases) returned public, created 2026-12-11, description “Guardian 27 Rev N (private)”, five main commits, zero stars and forks, one release. These are dated observations. Installations, pilots, contributors outside the project and retention are unknown. The [Rev N release](https://github.com/kghg/guardian-27/releases/tag/v27-rev-n) supplies 640m, three GGML weights and OpenCV, no desktop installer. See [paths and hashes](../../LARGE_FILES.md).

`git ls-tree -rl HEAD` counted 555 blobs, 271,917,880 bytes including duplicates. The recursive API tree was complete. Reviewing the tree, selected sources, manifests and tests does not establish the origin or safety of every binary.

## Community and documentation

At baseline, `git ls-files .github` returned exactly [landing page](../../.github/README.md), [Dependabot](../../.github/dependabot.yml), [quarantine](../../.github/workflows/candidate-quarantine.yml) and [monitor](../../.github/workflows/supply-chain-monitor.yml). Both workflows specify schedule and manual dispatch. No push or PR CI. Online checks and quarantine downloads deserve separate permissions from tests. Full inventory on an unrestored Actions checkout has the same missing-asset risk described below. Workflow run history and branch protections were not verified.

A case-insensitive tracked-path scan across all directories found no project LICENSE, COPYING, CONTRIBUTING, CODE_OF_CONDUCT, SECURITY.md, SUPPORT, issue forms or PR template. Existing [security tests](../../SECURITY_TESTING.md), [privacy notes](../PRIVACY_SECURITY.md), [threat model](../THREAT_MODEL.md), [migration guide](../MIGRATION_ROLLBACK.md), [architecture](../ARCHITECTURE.md), [developer guide](../README.md), [changelog](../../CHANGELOG.md), [notices](../../sbom/THIRD_PARTY_NOTICES.md) and third-party license files serve different purposes.

* The landing page warns about Rev O fingerprints. The [root README](../../README.md) uses 27.0, [extension guide](../../extension/README.md) 0.8.0, [MV3 manifest](../../extension/manifest.json) 0.27.0 and [launcher](../../start_guardian.py) legacy naming. Both [shell](../../tools/fetch_large_files.sh) and [PowerShell](../../tools/fetch_large_files.ps1) restore comments refer to a private repository.
* [Start here](../../START_HERE.md) and [candidate notes](../../policy/domain_candidate/README.md) suggest optional domains. The manifest enables adult_expansion_candidate and [background.js](../../extension/background.js) explicitly enables it in reconcileDomainGate. Review rights and intended defaults before changing behavior or claims.
* [Local setup](../../LOCAL_ONLY_SETUP.md) references [historical defaults](../../requirements.txt). The extension guide omits origin enrollment. The privacy notes describe an optional publisher refetch while background.cfg forces it off. Relative Markdown inline path scan found zero missing targets. Anchors, raw HTML and external link liveness remain unverified.

## Runtime and boundaries

| Surface | Observed flow and review needs |
|---|---|
| Browser | MV3 content scripts run on HTTP(S) in all frames. [Content](../../extension/content.js), [adapters](../../extension/adapters.js) and [search](../../extension/search_guard.js) handle page text, terms and media. [Background](../../extension/background.js) brokers local checks. Manifest requests storage, tabs, webNavigation, alarms, declarativeNetRequest and scripting, named sites plus loopback, optional broad HTTP(S). Review each grant, frame isolation and site breakage in an installed browser. |
| IPC | [Extension IPC](../../extension/secure_ipc.js) uses /health then /ipc/v2 with [Python channel](../../secure_ipc.py). [Server](../../server.py) restricts binding to 127.0.0.1, default port 8765 per [config](../../guardian.py). Inspect host checks, allowed origins, absent Origin for non-browser clients, session authentication, replay budget and request limits together. No nativeMessaging permission or native host registration found. [Enrollment](../../tools/enroll_origin.py) replaces the origin list. |
| Rules and models | [Rules entry](../../run_rules.py), [filter](../../adult_filter.py), [terms](../../terms_v3.py), [catalog](../../rule_catalog.py), [public domains](../../domain_public.py) and [locked search](../../extension/locked_search.js) operate alongside static DNR. [Hybrid](../../guardian.py) adds [local models](../../local_models.py), [cascade](../../visual_cascade.py), [media](../../media_scan.py) and [temporal checks](../../temporal.py). Verify trust before loading any weights or local serialized artifacts. [Audio](../../models/audio-candidate/README.md) has separate gates. |
| Storage | [Options](../../extension/options.js), chrome.storage.local in background, [vault](../../extension/device_vault.js), private JSON credentials, trust keys and model state persist locally. [Evidence cache](../../evidence.py), temporary media in guardian.py and [JSONL runs](../../tools/security_verify.py) require separate retention review. Server suppresses default request logs. No crash uploader identified in inspected paths. Crash leftovers, browser diagnostics, native dependencies and retention on uninstall remain unknown. |
| Network | Page visits still reach publishers. Content reads constrained same-origin cache/blob data, background accepts typed data URLs for checkMedia, [live transport](../../extension/live_protocol.js) constrains the manifest to loopback. [Python hooks](../../runtime_privacy.py), [native egress](../../native_egress.py) and [service example](../../deploy/guardian.service) have different coverage. No cloud classifier identified. No packet capture or proof of universal offline operation. Review redirects, URL validation, SSRF boundaries and native subprocess egress before expanding access. |
| Maintenance | [Registry](../../maintenance/registry.json), [monitor](../../maintenance/monitor.py), [update checker](../../maintenance/update_check.py) and [schedules](../../maintenance/schedule/README_AR.md) describe outbound dependency/version, digest and advisory traffic. Hosts include pypi.org, files.pythonhosted.org, registry.npmjs.org, nodejs.org, api.github.com, github.com, raw.githubusercontent.com, api.osv.dev, huggingface.co and www.unicode.org. Downloads can redirect to asset hosts. Separate these requests from filtering. [Signed rules](../../signed_updates.py) use offline Ed25519 verification and atomic activation. [Model trust](../../model_trust.py) and [archive receipts](../../tools/verify_release.py) need independent trust roots. Verify rollback and key custody before distribution. |
| Files and processes | Inspect [bounded reads](../../bounded_file.py), [filesystem isolation](../../filesystem_sandbox.py), [decoder](../../decoder_sandbox.py), [workers](../../media_process.py), [wheel checks](../../maintenance/wheel_security.py) and [Whisper](../../whisper_local.py) for path confinement, symlinks, archive extraction, command arguments, timeouts and resource ceilings. Native media, OCR and model parsers process untrusted data. OS enforcement and local administrator resistance are unproven. |

## Installation friction

Based on [installer](../../tools/install_local.py), [hybrid guide](../../HYBRID_SETUP.md), [setup](../../LOCAL_ONLY_SETUP.md) and [platform coverage](../PLATFORM_COVERAGE.md). No clean-machine OS install was certified.

1. Obtain source, Chromium and matching Python. Prepare an independently reviewed platform hash lock and wheel directory on a connected machine. Transfer them offline. The installer requires cryptography 51.0.1, verifies wheels, creates a venv and runs pip check. The candidate lock is test input only. Restore needed [large assets](../../LARGE_FILES.md) with GitHub CLI and the relevant fetch script. Check SHA-256 before use.
2. Linux reference wheels target CPython 3.13 x86-64. Use a private 0700 home, check native sandbox support and review optional systemd restrictions. Windows needs matching wheels, private ACLs, PowerShell restore and Scripts/python.exe. macOS needs matching Intel or Apple Silicon wheels, native tools, private permissions and shell restore. No verified signed Windows or notarized macOS installer found. Review FFmpeg, Tesseract and language data for enabled media features.
3. Load extension/ unpacked under chrome://extensions in developer mode. Copy its ID. With approved inputs run `python tools/install_local.py --mode rules --approved-lock LOCK --wheel-dir WHEELS --extension-id ID --start` replacing capitals. Hybrid requires reviewed model terms, --mode hybrid and --reviewed-license, trust setup and check_hybrid. Keep keys and config outside source. See [trust setup](../../tools/setup_hybrid.py).
4. Save the local token privately in Options, test the connection and verify a neutral page and synthetic rule. Restart with [launcher](../../start_guardian.py). Health alone cannot establish filtering. Review migration before reusing an existing profile. Five-minute setup and cross-platform parity remain unmeasured.

## Rights ledger

Read the [draft notices](../../sbom/THIRD_PARTY_NOTICES.md) with the [CycloneDX inventory](../../sbom/sbom.cdx.json). The draft's AGPL plan is not a license grant. Restrict any future grant to confirmed first-party contributions. The following is a triage inventory. No upstream legal clearance, exhaustive transitive closure or binary attribution review has occurred.

| Evidence | Terms recorded locally and unresolved items |
|---|---|
| [Rules](../../requirements-rules.txt), [visual](../../requirements-visual.txt), [candidate pins](../../manifests/bundled-wheels.candidate.lock) | Read License-Expression or License from each restored wheel's dist-info/METADATA. cffi MIT-0, coloredlogs/humanfriendly/nudenet/onnxruntime MIT, cryptography Apache-2.0 OR BSD-3-Clause, packaging Apache-2.0 OR BSD-2-Clause, flatbuffers/opencv-python-headless/pytesseract Apache 2.0, mpmath/sympy BSD unspecified, protobuf/pycparser BSD-3-Clause, Pillow MIT-CMU, NumPy BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0. Audit bundled native libraries separately, especially [local Pillow build](../../manifests/pillow-local-build.json). |
| [Optional dependencies](../../requirements-models.txt), [model sources](../../manifests/MODEL_SOURCES.md), [native inventory](../../maintenance/rev-d-native-inventory.json) | transformers, torch, sentencepiece, safetensors and faster-whisper are ranges. Resolved versions, checkpoints, tokenizers, transitive and build-specific licenses unknown. Inventory exact Python, Node, browser/Playwright, FFmpeg codecs, Tesseract language data, libpsl, ICU, test fonts and toolchains per target before bundling. |
| [Dual provenance](../../models/DUAL_MODEL_PROVENANCE.md), [stage 2](../../models/STAGE2_PROVENANCE.md) | MIT Python packaging does not settle 320n or 640m weights. Notices flag AGPL-3.0 metadata. Check all copies including embedded ones. nano-s2 export records Apache-2.0. Verify redistribution, attribution, source and training-data provenance separately. |
| [Audio inventory](../../models/audio-candidate/asset-manifest.json), [Whisper license](../../models/audio-candidate/WHISPER-LICENSE.txt), [LiteRT](../../models/audio-candidate/LITERT_PROVENANCE.json) | Whisper MIT recorded. Check four GGML variants, both Core ML archives and whisper.cpp source ZIP including embedded dependencies individually. Silero GGML and ONNX, YAMNet TFLite and LiteRT wheel unresolved. LiteRT returned neither inspected license field. Candidate README cautions against redistribution even though artifacts are publicly accessible. Escalate existing exposure for owner review. |
| [Domain sources](../../policy/domain_public/provenance.json), [candidate](../../policy/domain_candidate/provenance.json), [supplied text](../../policy/domain_candidate/LICENSE.user-supplied.txt) | StevenBlack MIT and HaGeZi GPL-3.0 recorded. Tranco used for review per draft. Check underlying source lists, generated DNR, allow/exception lists and associated obligations. Candidate Unlicense text lacks independent upstream confirmation. Verify PDF, extracted records, seed lists, custom rules, lexicons and fixtures with owner. |
| [Unicode](../../policy/unicode17/LICENSE.txt), [ICU](../../policy/ICU-LICENSE.txt), [derivation](../../policy/UNICODE_PROVENANCE.md) | Keep these terms with tables, derived JSON and generated extension data. Check attribution coverage in each package. |
| [Banner](../assets/guardian.svg), [reports](../../reports/), [tests](../../tests/) | Verify SVG authorship, embedded DOCX/PDF materials, historical benchmark inputs, synthetic fixtures and any contributed text. No separate tracked .ttf, .woff, .jpg or .png paths found. Embedded objects and system fonts remain outside that scan. |

## Cleanup decisions

Sizes in bytes from git ls-tree -rl, last touch from git log -1 --format=%h -- PATH. Group rows overlap. Compare the last three [commits](https://github.com/kghg/guardian-27/commits/664edb9543f545233e1fbf1a72649ff1cdb7816a) before interpreting old inventories. M means [maintenance](../../maintenance/rev-n-integrity.json), P means [locked policy](../../policy/integrity.json).

| Path | Bytes | Category | Last | References | Action and reason |
|---|---:|---|---|---|---|
| .gitignore | 129 | prevention | 740a6f4 | M, HYBRID_SETUP.md | keep and extend for local secrets and output |
| maintenance/rev-n-integrity.json | 55,486 | inventory | 664edb9 | maintenance/monitor.py | keep, update only the reviewed ignore digest |
| reports/CLAUDE_GUARDIAN20_ORIGINAL.docx | 250,243 | historical review | 740a6f4 | M, P | keep, document.xml opens with a security audit |
| reports/V23_evidence/*.log | 7,245 | five logs | 740a6f4 | M, P | keep for regression history |
| reports/V27_evidence/*.log | 1,595 | five logs | 740a6f4 | M | keep for audio evidence |
| reports/security-runs/*.jsonl | 545,960 | 16 runs | 740a6f4 | SECURITY_TESTING.md, reports/SECURITY_RESULTS.md, tools/security_verify.py | keep cumulative evidence |
| reports/ | 1,332,200 | 169 evidence paths | 37ecf0a | README.md, M and P subsets | keep, historical results cannot be recreated by current tests |
| HARDENING_REV_A.md and HARDENING_REV_B.md | 13,797 | security | 740a6f4 | M, P | keep historical rationale |
| REPORT_REV_O.md and CHANGELOG_REV_O.md | 11,622 | documentation | 08cdf2d | landing page, developer guide | keep linked reports |
| policy/source* | 874,992 | source evidence | 740a6f4 | M, P | needs owner decision on rights, preserve provenance meanwhile |
| models/ | 177,210,767 | model material | 08cdf2d | M, P subsets, model manifests | needs owner decision on distribution, removal breaks verification |
| models/{visual,visual-dual,visual-s2}/320n.onnx | 12,150,158 each | identical blob | 08cdf2d latest | three visual manifests | keep, separate relative paths, Git already shares blob 68eedc3 |
| wheelhouse/ | 68,011,582 | offline inputs | 740a6f4 | M, lock and installer | keep until portable replacement is proven |

No delete or move proposed. All 555 paths retained, zero bytes removed. No empty tracked file, obvious standalone prompt pack or cache directory identified. Filename and digest inventory plus review of [resource paths](../../extension/manifest.json), [model discovery](../../tools/model_manifest.py), [wheel discovery](../../maintenance/wheel_security.py), [test discovery](../../tools/security_verify.py), [installation](../../tools/install_local.py) and [release verification](../../tools/verify_release.py) established reasons to retain candidates. External references and hidden archive contents remain unknown. A limited git grep over all five commits for common GitHub, AWS, sk- and private-key markers returned no matching paths. This does not exclude secrets. No history changes or credential actions.

## Verification record

Baseline Linux, Python 3.12.16 with cryptography 50.0.0 and missing media dependencies. Python discovery reported 141 including failed imports, 2 failures and 16 errors. Node 24.24.0 ran 28 scripts successfully. Four standalone maintenance suites passed 55 tests. Baseline monitor source-only PASS 495, full FAIL 539 checked with five missing release assets. Locked policy FAIL 37, comprising 32 changed and five absent.

Clean local clone of the cleanup tree, same runtime sources. Downloaded the five named release files to a disposable checkout, compared each SHA-256 to M before use. Full monitor PASS 539 and source PASS 495. Locked policy still FAIL 33. Four absent model paths recovered. P expects a manylinux2014 cryptography wheel while the checkout has manylinux_2_28. OpenCV is the fifth M absence. Comparing those 33 P entries to git show 740a6f4:PATH found 28 already different, one absent and four matching. Rev O alone cannot explain this. Reproduce the complete path list before reviewing each diff. Do not refresh P from the working tree.

Reference commands from repository root, Linux x86-64 only. The two monitor modes and policy check run independently. Restoration requires the assets described above. The candidate lock is for an isolated diagnostic environment after review, never approval for a user installation.

```sh
python3 -S maintenance/monitor.py --mode integrity --source-only
python3 -S maintenance/monitor.py --mode integrity
python3 -S tools/check_locked_policy.py
uv venv --offline --python /usr/bin/python3.13 ../guardian-check
. ../guardian-check/bin/activate
uv pip install --offline --no-index --find-links wheelhouse --require-hashes -r manifests/bundled-wheels.candidate.lock
uv pip check
python -m unittest discover -s tests
for t in maintenance/test_*.py; do python3 -S "$t" || exit 1; done
for t in tests/test_*.js; do node "$t" || exit 1; done
for f in extension/*.js; do node --check "$f" || exit 1; done
for m in 320n dual 320n-s2; do python tools/real_isolated_smoke.py --visual-mode "$m" || exit 1; done
git archive --format=zip -o ../extension-check.zip HEAD:extension
```

* CPython 3.13.5, 16 packages, uv pip check clean. Discovery passed 212 serially. Concurrent run had one OCR timeout and one stage-2 latency failure. Running each Python file directly produced 20 import failures and one latency failure. Use discovery and fix script-mode imports before relying on standalone runners.
* Node and maintenance checks repeated successfully. ZIP contained 34 entries. CRC, declared worker/options/content paths, quoted HTML references and nine DNR arrays parsed. Browser admission and signed packaging unverified.
* Temporary private config from tools/init_config.py, run_rules.py CONFIG and GET http://127.0.0.1:8765/health returned 200 with ok and ipc_session. All three isolated neutral image/GIF/video smoke commands exited zero. These are functional checks, not accuracy measurements.
* Playwright launches failed with exit 127 because /usr/lib/chromium/chromium was missing. With Playwright and Chromium installed run `for f in tests/browser_{offline,rules,locked_search,v12}.py; do python "$f" || exit 1; done` in Bash on an isolated test machine. Then load unpacked in a disposable profile, enroll the ID and verify Options, neutral pages and blocking using safe fixtures. Other browser scripts, native installers, upgrade, rollback and external links remain unverified.

## Review queue

| Order and single PR scope | Impact | Effort | Risk | Dependency |
|---|---|---|---|---|
| 1 Ignore local credentials and generated output | high | S | low | baseline |
| 2 Preserve this audit | high | S | low | baseline |
| 3 Contribution, conduct, security and support | high | S | low | review contact and support scope |
| 4 Six issue forms and PR checklist | medium | S | low | 3 |
| 5 Third-party rights and exclusion decisions | high | L | high | owner and upstream evidence |
| 6 First-party license and attribution | high | M | high | 5 and explicit approval |
| 7 Review locked paths and provenance individually | high | L | high | trusted inputs, independent review |
| 8 Make serial tests and ZIP checks run on PRs | high | M | medium | test lock, asset strategy |
| 9 Browser and negative IPC regression jobs | high | M | medium | 8, working browser |
| 10 Correct bilingual setup and privacy statements | high | M | medium | claims and default behavior decisions |
| 11 Versioned verified build and SBOM | high | L | high | 5–10, version approval |
| 12 Installer per OS | high | L | high | 11, signing and platform tests |
| 13 Synthetic benchmarks then separate consented pilot work | medium | L | high | reviewed data and consent |
| 14 Contributor roadmap and application evidence | medium | M | low | actual participation and measured outcomes |

No publication, settings changes, pilot collection or application is authorized by this audit.
