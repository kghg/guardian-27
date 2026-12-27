# Development integrity review at 7711cc0

**Release blocked.** ما زال فحص الحماية يفشل. لا تعتمد الملفات المتبقية لمجرد تطابقها مع جرد الصيانة.

Scope: [baseline](https://github.com/kghg/guardian-27/commit/7711cc08257dd53b87f664d2e6e7caf1fa62d5e9) through PR #38. This follows the [earlier investigation](integrity-review.md) and [review protocol](integrity-design.md). The [transition ledger](integrity-transition.tsv) records both SHA-256 values and the path-specific Git evidence. Revision abbreviations identify commits in this history. Inspect intermediate edits with `git log -p OLD..NEW -- PATH`. Review by Codex under the maintainer's conditional authorization. No independent human sign-off or signature is implied.

| Map | Starting differences | Decision | Remaining |
|---|---:|---|---:|
| Protected, 239 entries | 43 | Update 14 proven paths and replace one obsolete platform path | 28 |
| Maintenance, 539 entries | 54 | Update 54 paths and separately bind the changed policy file | 0 |

Maps overlap. Maintenance records the observed package revision. It does not authorize the earlier protected changes. A maintenance pass cannot substitute for the failing policy command. Neither map covers every tracked file. [Path classification](../maintenance/path-classes.tsv) detects changes in membership separately.

## Review notes

- For each update, the prior digest was reproduced from the indicated Git revision and the new digest from the last path change and baseline tree. Documentation includes licensing in #8 and later setup corrections. The #9 change overrides inherited telemetry settings before imports and in child environments. For the smoke tool, the earlier Rev O change added a stage-two CLI choice. Platform isolation is still unverified outside the tested environment.
- Rev O adds Hebrew and Arabizi vocabulary and explicit stage-two setup. The cascade validates scores and can escalate an ambiguous result without lowering the primary score. These checks concern implementation identity, not effectiveness. See [evaluation limits](evaluation/README.md).
- Reapplying [the redactor](../tools/redact_history.py) to the 12 pre-redaction blobs reproduced the current bytes. Review #11 and #12 against the final nonzero workflow gates, #22 against decoder metadata tests and #30 against server cleanup. Keep outstanding [dependency](dependency-review.md) and [rights](domain-source-review.md) findings open.
- The replaced row records the **old** path and names the new one in the review column. Git already contained the replacement at 740a6f4. Check the existing [runtime pin](../manifests/runtime-downloads.json), [rules lock](../manifests/linux-cp313-x86_64.candidate.lock), maintenance digest and [SBOM](../sbom/sbom.cdx.json) together. Both wheels target cryptography 51.0.1. The replacement requires glibc 2.28 on x86-64. No equivalence with the absent 2.17 build or support for older Linux is claimed. No wheel was installed into a user environment or changed in Git.
- Every hold matched the Rev B inventory at 740a6f4, but a scan of all objects reachable from 7711cc0 did not recover the old bytes. The observed revision identifies the latest bytes only. Even the five local script references and loopback placeholder in extension/options.html cannot explain its complete historical diff. Preserve all 28 old pins. Obtain matching Rev B sources and review each patch, or explicitly commission a fresh independent baseline review. Do not copy later inventory values into these slots.

## Reproduce the map transition

Run from the repository root in a full checkout of this transition with the five [assets restored](../LARGE_FILES.md). The following read-only comparison reconstructs both maps in memory. Keep the baseline and reviewed ledger independently trusted. Do not run under Python optimization.

```python
import csv, hashlib, json, subprocess
from pathlib import Path

base = "7711cc08257dd53b87f664d2e6e7caf1fa62d5e9"
policy = "policy/integrity.json"
inventory = "maintenance/rev-n-integrity.json"

def blob(rev, path):
    return subprocess.check_output(["git", "show", rev + ":" + path])

def digest(data):
    return hashlib.sha256(data).hexdigest()

def encode(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()

p = json.loads(blob(base, policy))
m = json.loads(blob(base, inventory))
b = json.loads(blob("740a6f4", "REV_B_FULL_SHA256.json"))
p["version"] = 6
seen = set()
with open("docs/integrity-transition.tsv", encoding="utf-8") as stream:
    for row in csv.DictReader(stream, delimiter="\t"):
        kind, action, path = row["map"], row["action"], row["path"]
        records = {"P": p["sha256"], "M": m}[kind]
        assert (kind, path) not in seen and records[path] == row["old_sha256"]
        seen.add((kind, path))
        rev = row["old_revision"]
        old = b[path] if rev == "Rev-B-hash-only" else digest(blob(rev, path))
        assert old == records[path]
        target = path
        if action == "replace":
            target = row["review"].split()[-1]
            assert target not in records and m[target] == row["observed_sha256"]
            del records[path]
        if action == "bind":
            assert kind == "M" and path == policy
            data = encode(p)
        else:
            data = blob(row["observed_revision"], target)
            assert data == blob(base, target)
        assert digest(data) == row["observed_sha256"]
        if action == "hold":
            assert kind == "P" and rev == "Rev-B-hash-only"
        else:
            assert action in {"update", "replace", "bind"}
            records[target] = digest(data)
assert len(seen) == 98
assert encode(p) == Path(policy).read_bytes()
assert encode(m) == Path(inventory).read_bytes()
```

Run `python3 -BS maintenance/monitor.py --mode integrity` and `python3 -BS tools/check_locked_policy.py` independently. The latter must still exit 1 for the held paths. On regression revert the transition commits together and rerun both checks. Do not change runtime files to match historical pins.
