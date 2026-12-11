# Guardian 23.0 — targeted security hardening
Baseline: Guardian 22 source. All 160 listed baseline SHA-256 entries matched before modification.

## Fixed and tested
- `strict_json.py`: reject duplicate object keys, NaN/Infinity/overflowing floats, excessive nesting (32 levels) and malformed UTF-8. Used for configuration and authenticated HTTP request JSON; no wire protocol change. Reject nonboolean heartbeat and security flags. This avoids ambiguous input and implicit coercion; it is not evidence of a remote exploit in V22.
- `guardian.py`: bounded binary config read; validate single-link regular file and stable size/time/link count across read, owner/mode checks preserved. Parent directory remains an owner trust boundary; not an OS sandbox.
- `extension/secure_ipc.js`: replace chunk array accumulation and unbounded spread with bounded growable byte buffer, strict declared length, 65,536 chunk ceiling, 1 KiB health/24 MiB response caps, nonblocking stream cleanup. Very fragmented legitimate responses may fail closed. AES-GCM V2 session and replay protection retained.
- `server.py`: prevent default socketserver traceback from writing request exceptions; no raw diagnostics added. HTTP tests exercise actual authenticated loopback fixture, including rejected duplicate keys and wrong heartbeat type.

## Actual regression evidence
- 114 Python unittest cases PASS; 17 JS scripts PASS. New tests include malformed configuration, hardlinks, real encrypted HTTP invalid payloads, and mocked fragmented/oversize IPC responses. Real JS/Python IPC interop exercised by existing suite. 4,595 regex cases are NOT installed DNR admission.
- Real NudeNet 320n and dual mode in isolated Linux server PASS on synthetic neutral image, GIF and short video (see logs). Not a real accuracy dataset or comparative performance experiment.
- Real Chromium offline synthetic DOM search fixture PASS (mock bridge, not installed extension). No real Chrome extension/site proof.

## Dependency blocker still OPEN
Installed cryptography remains 46.0.4. Attempted pip download of 51.0.1; no matching distribution available in this environment. Do not mark upgraded. Official changelog: https://cryptography.io/en/stable/changelog/ and https://pypi.org/project/cryptography/ . Later security fixes do not by themselves establish exploitability of Guardian AES-GCM calls. Resolve and test a vetted hash-pinned platform-specific dependency set before production. No fallback to plaintext or weakened authentication.

## Remaining release blockers (not resolved here)
- This is a focused hardening pass, not a complete all-line audit, production certification, or independent penetration test. Previous outstanding gates remain in effect.
- Real installed Chrome and Safari, Xcode build, all native platforms, full dependency/SBOM review, publisher signatures, media decoder sandbox, network captures, pre-paint/pre-request guarantees, Shadow DOM, full domain coverage, long video/audio and energy/thermal performance remain unproven. Do not downgrade protection silently. Preserve owner-authorized recovery, privacy, and normal sensitive-input exclusions.
- No change was made to search or personal topic policy, weights, native model activation, or OS permission scope. Do not treat absence of a detector finding as evidence that every type of content is safe. No user data was used.
- Hash manifests are local integrity inventories, not trusted publisher signatures. Keep the evidence and independently trusted release digest. Do not publish private source or weights without license review.
