# Development policy v7 — current source review

**هذه بصمات مرجعية للتطوير فقط.** لا تثبت استعادة تاريخ Rev B ولا سلامة إصدار عام. تبقى عوائق النشر الواردة في [مراجعة الإصدار](release-process.md) مفتوحة.

The maintainer requested a fresh review of the current sources after the [historical comparison](integrity-transition.md). The review target is [0b01866](https://github.com/kghg/guardian-27/commit/0b0186676670c39d7b12f01185f3926c080014bd). The 28 P/hold rows of the [previous ledger](integrity-transition.tsv) identify both the unrecovered Rev B hashes and the exact candidate hashes observed before this review. The table below accepts only those observed identities for future change detection. No Rev B equivalence, external audit, author authentication or production approval is implied. The earlier nonzero result applies to v6.

## Decisions and evidence

Test names refer to files under [tests](../tests/). Run Python discovery, each JavaScript suite and the separate checks below. Review by Codex under the owner's fresh-baseline decision.

| Protected path | Reviewed behavior and evidence |
|---|---|
| CHANGELOG.md | Retain as dated Rev N history. Its measurements and dependency statements are historical claims. Use current checks for decisions. |
| adult_filter.py | Normalization, script variants and fuzzy candidates feed text and URL decisions. test_rev_o_text.py and test_v25_engineering.py cover Hebrew, Arabizi, benign terms and index equivalence. |
| audio_signals.py | Bounded PCM, checked asset digests, finite classifier output and diagnostic gating. test_rev_e.py and test_v27_audio_domains.py exercise refusal and non-authorizing behavior. No acoustic approval. |
| decoder_sandbox.py | Examined command selection, link rejection, environment clearing and required-mode failure. test_rev_d_sandbox.py and test_v26_decoder.py distinguish baseline from required isolation. |
| domain_expansion.py | Bounded local corpus, digest, sorted labels and count. test_v27_audio_domains.py checks corpus and tampering. Rights are separate. |
| evidence.py | Policy-scoped cache keys, access-time expiry and byte accounting. test_rev_b_cache.py and test_v5.py check bounds and isolation. |
| extension/background.js | Broker sender and media restrictions, heartbeat and invalidation. test_admin_broker.js and test_privacy_broker.js exercise admin and refetch boundaries. |
| extension/locked_search.js | Bounded variants and decoding depth. test_locked_search.js and test_locked_spaced_leet.js cover matching and spacing regressions. |
| extension/manifest.json | Reviewed worker, packaged resources, DNR, broad frame matches and optional HTTP(S) access. test_baseline_contracts.py checks declared permissions and resource presence. See [permission limits](privacy.md). |
| extension/options.html | Reviewed token input, loopback placeholder, local player link and five local scripts. test_baseline_contracts.py checks ordering, duplicate IDs, inline script bodies and event attributes. No assertion about live browser rendering. |
| extension/personal_topic.js | Reviewed DOM exclusions including editable controls. test_personal_topic.js and test_personal_topic_residuals.js exercise topic filtering. |
| extension/secure_ipc.js | Loopback endpoint restriction, bounded responses, session and request binding. test_ipc_v23.js and test_rev_i_ipc.js exercise transport behavior. |
| guardian.py | Reviewed profile selection, disabled legacy loading and feedback, and unknown results. test_legacy_text_boundary.py, test_v4.py and rules install smoke exercise these boundaries. |
| manifests/bundled-wheels.candidate.lock | Reproduced normalized lock from all 16 restored wheelhouse entries. Candidate only. Check the separate SBOM wheel set with maintenance/check_wheel_evidence.py. |
| media_scan.py | Frame contracts, detector availability, finite scores and deadlines. test_v4.py and test_rev_o_near_dup.py plus isolated media smoke. |
| requirements-rules.txt | test_baseline_contracts.py compares all three pins with the Linux rules lock. Temporary rules installation checks resolution. |
| requirements-visual.txt | Compared all pins to the bundled lock. Historical build comments do not establish native dependency safety. Keep [media findings](media-dependencies.md) open. |
| segmented_video.py | Local containers, bounded chunks and output budgets. test_v12.py exercises long input, late block and missing detector. |
| server.py | Reviewed local host and origin checks, message admission and body limits. test_v13_security.py, test_server_body_deadline.py and test_ipc_v20.py cover local service boundaries. |
| signed_updates.py | File set, signature and increasing sequence checks. test_v4.py rejects wrong keys, tampering and rollback. |
| singleflight.py | Concurrent work sharing, waiter bounds and timeout behavior. test_v7.py exercises contention, timeout and integration. |
| stream_guard.py | Sequence, revision and session limits. test_stream_v17.py and test_v26_stream.py exercise refusal and closure. |
| temporal.py | Reviewed container, frame rate, PCM and duration checks. test_v4.py and isolated image, animation and video fixtures exercise decoding. |
| tests/browser_v26_installed.py | Test-only harness with temporary profile and cleanup. Mocked worker results in test_baseline_contracts.py exercise success, stale version and missing rules. The harness uses a no-sandbox flag. Never use with real browsing or as isolation evidence. |
| tests/test_stream_v17.py | Reviewed mocked clip output, invalid frame length, unknown decision and sequence assertions. Both cases ran in discovery. |
| tests/test_supply_chain.py | Reviewed wheel identity and ephemeral receipt verification including changed archive and wrong public key. Both tests ran. |
| tools/install_local.py | Private installation directory, explicit lock, offline hash-required wheels and hybrid license gate. test_crypto_v24.py covers legacy lock rejection. Full installer certification remains open. |
| whisper_local.py | Reviewed pinned snapshots, bounded worker environment, deadline and thread selection. Verified both local weight snapshots and wrong-hash rejection. test_whisper_threads.py covers affinity fallback. No accuracy claim. |

## Recheck independently

Run at the v7 transition with a full Git history and verified [restored assets](../LARGE_FILES.md). The read-only comparison below binds the transition to an earlier commit. It never takes replacement hashes from a failed check. Use Python without optimization.

```python
import csv, hashlib, json, subprocess
from pathlib import Path

base = "0b0186676670c39d7b12f01185f3926c080014bd"
def prior(path):
    return subprocess.check_output(["git", "show", base + ":" + path])

def sha(data):
    return hashlib.sha256(data).hexdigest()

policy = "policy/integrity.json"
inventory = "maintenance/rev-n-integrity.json"
p = json.loads(prior(policy))
m = json.loads(prior(inventory))
assert p["version"] == 6 and m[policy] == sha(prior(policy))
rows = csv.DictReader(prior("docs/integrity-transition.tsv").decode().splitlines(), delimiter="\t")
seen = set()
for row in rows:
    if row["action"] != "hold":
        continue
    path = row["path"]
    assert row["map"] == "P" and path not in seen
    seen.add(path)
    assert p["sha256"][path] == row["old_sha256"]
    assert sha(prior(path)) == m[path] == row["observed_sha256"]
    assert Path(path).read_bytes() == prior(path)
    p["sha256"][path] = row["observed_sha256"]
assert len(seen) == 28 and len(p["sha256"]) == 239
p["version"] = 7
assert p == json.loads(Path(policy).read_bytes())
m[policy] = sha(Path(policy).read_bytes())
assert m == json.loads(Path(inventory).read_bytes())
```

Use [verification commands](README.md#verification) and [synthetic checks](evaluation/README.md) separately. No live Chromium result is claimed. The local launcher lacked its executable. Windows, macOS and production Bubblewrap media behavior still require validation. Keep release signing, external rights, dependency review and actual platform installation as separate gates. Revert both review and pin commits together on regression. Never regenerate the policy automatically.
