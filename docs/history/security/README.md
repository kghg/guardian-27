# Reading the Rev A and Rev B security logs

[Historical records](../verification/README.md) · [Sharing excerpts](../redaction-policy.md)

The eight logs below include a spreadsheet runtime warmup failure during Python startup. The traceback reports an element ordering error in the external tool. Count this separately from test results. It appears twice in each Python log and once in each other log.

| Run | Original records |
| --- | --- |
| Rev A | [Python](../../../reports/hardening_rev_a/guardian-python-full.txt), [JavaScript](../../../reports/hardening_rev_a/guardian-js-full.txt), [audio](../../../reports/hardening_rev_a/guardian-audio-diagnostics.txt), [mutation](../../../reports/hardening_rev_a/guardian-mutation.txt), [replay](../../../reports/hardening_rev_a/guardian-replay.txt) |
| Rev B | [Python](../../../reports/REV_B_EVIDENCE/guardian-python.txt), [JavaScript](../../../reports/REV_B_EVIDENCE/guardian-js.txt), [first paired preflight](../../../reports/REV_B_EVIDENCE/pair-preflight-first.txt) |

Read the runner summary, exceptions and resource warnings independently. The Python logs also report a running subprocess and unclosed files. The warmup traceback cannot explain away those warnings or turn a failure into a pass. If a run lacks a final result, retain that uncertainty. Record any rerun separately.
