# Integrity review protocol

## Trust and scope

The review unit is a committed Git tree plus a named platform asset set. Inventory classification does not authorize bytes. Treat the existing [protected map](../policy/integrity.json) and [maintenance map](../maintenance/rev-n-integrity.json) as separate read-only baselines until their unresolved entries have independent evidence.

| Class | Review boundary |
| --- | --- |
| Critical policy | Owner vocabulary, normalization, rules, exceptions, contracts and decision data. Compare source and derived behavior across supported languages. |
| Critical runtime | Engine, local IPC, extension, sandbox, services, installers and privacy initialization. Require boundary tests and review of new entry points. |
| Build and maintenance | Workflows, dependency locks, tests, review tools and CI policy. Pin the reviewer to a trusted base when checking a proposed replacement. |
| Generated | Review generator, pinned inputs, deterministic rebuild, semantic diff and consumers. Generated runtime files retain critical status. |
| External | Review provenance, license, exact bytes, platform and restoration location. Missing assets fail release verification even when intentionally absent from Git. |
| Historical | Preserve original outcome and source revision. A move needs a path map, inbound link audit, outcome comparison and documented redactions. |
| Release | Verify packaged bytes independently for each platform, including notices and SBOM. Compare file sets, modes, lengths and hashes. |

## Review sequence

1. Enumerate tracked paths including hidden files. Reject unknown additions, removals, duplicates, traversal, symlinks, type changes and incompatible platforms. Assign a class to each new path. A rename needs both old and new identities. Treat executable content in reports as code.
2. For each digest change record old and new hash, introducing revision, reason, reviewer, evidence, compatibility and rollback. A matching newer inventory alone cannot prove an earlier edit was safe. Hold unexplained entries. Never refresh a baseline from failed tests.
3. Use a separate approval commit. Generate candidate manifests offline from a clean checkout using sorted relative POSIX paths, UTF-8, LF, SHA-256 and no host timestamps. Compare two independent builds. Verify every difference against the approved ledger. No automatic write mode in CI.
4. Bind manifests and verification tools to an externally authenticated release index. Exclude self-digests to avoid cycles. Sign the index offline with a dedicated key and independently distribute the public fingerprint. Pin platform, version, minimum permitted version and digest. Reject unsigned, stale, extra or missing content before execution.
5. On key compromise freeze updates, revoke through an independent channel, rotate using a separately held recovery key, reverify the last known good build and require explicit rollback approval. On lost signing access use the recovery path. Without a trusted recovery anchor keep updates blocked.

This is a design. Independent trust anchors, complete build reproduction and signing remain release gates. The [current checker](../tools/check_locked_policy.py) only compares listed local bytes. Run `python -B tools/check_locked_policy.py` from a checkout with restored assets. Investigate every nonzero result.
