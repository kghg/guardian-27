# Reading historical verification records

[Archive index](../README.md) · [Redaction policy](../redaction-policy.md) · [Current project guide](../../../README.md)

Each link opens an original record. Match the revision, environment and checks before comparing runs. Keep failures, skips and interruptions visible. A later pass does not change an earlier result. Follow the [security testing guidance](../../../SECURITY_TESTING.md) when handling run logs.

## Release verification

| Series | Original records |
| --- | --- |
| V5 | [Verification](../../../reports/V5_VERIFICATION.json) |
| V6 | [Verification](../../../reports/V6_VERIFICATION.json) |
| V7 | [Baseline](../../../reports/V7_BASELINE.json) · [Failed run](../../../reports/V7_VERIFICATION_FAILED_RUN.json) · [Verification](../../../reports/V7_VERIFICATION.json) |
| V9 | [Verification](../../../reports/V9_VERIFICATION.json) |
| V10 | [Verification](../../../reports/V10_VERIFICATION.json) |
| V11 | [Verification](../../../reports/V11_VERIFICATION.json) |

## Hardening and compatibility

- Rev A — [Python](../../../reports/hardening_rev_a/guardian-python-full.txt), [JavaScript](../../../reports/hardening_rev_a/guardian-js-full.txt), [audio diagnostics](../../../reports/hardening_rev_a/guardian-audio-diagnostics.txt), [mutation](../../../reports/hardening_rev_a/guardian-mutation.txt) and [replay](../../../reports/hardening_rev_a/guardian-replay.txt).
- Rev B — [Python](../../../reports/REV_B_EVIDENCE/guardian-python.txt), [JavaScript](../../../reports/REV_B_EVIDENCE/guardian-js.txt) and [first paired preflight](../../../reports/REV_B_EVIDENCE/pair-preflight-first.txt).
- Basar — [first record](../../../reports/REV_B_EVIDENCE/basar-node.txt) and [Rev B record](../../../reports/REV_B_EVIDENCE/basar-node-rev-b.txt). Keep companion results separate from Guardian test totals.

## Installation and dependencies

- [Rev L installation gate](../../../maintenance/rev-l-install-gate-test.txt)
- [V23 dependency log](../../../reports/V23_evidence/dependency.log)
- [V25 offline wheel installation](../../../reports/V25_evidence/offline-wheel-install.txt)
- [V27 LiteRT download attempt](../../../reports/V27_evidence/litert-download-attempt.txt)

Some records contain machine-specific paths. Review excerpts before quoting them in issues or pull requests.
