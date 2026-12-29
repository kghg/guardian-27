# خطة الصيانة · Maintenance plan

المسؤول عن الصيانة يراجع البلاغات والأدلة. أوقف التوزيع عند وجود خطر أو فشل تحقق. المواعيد التالية أهداف للمراجعة ولا تضمن وقت الرد.

The maintainer owns triage and records the reviewer, commit, outcome, open risk and next check in the relevant issue or PR. Keep sensitive records in the private advisory. These are proposed review intervals, with no service guarantee or new scheduled jobs.

| Trigger | Action | Completion evidence |
| --- | --- | --- |
| On a suspected vulnerability, leak or integrity failure | Pause distribution and affected trials. Use [private reporting](../SECURITY.md), assess affected versions and exposure, coordinate containment and disclosure privately. Never quote exposed data. | Independent verification of remediation, regression coverage and recovery. Obtain owner review before resuming. |
| Weekly support review | Check [issues](https://github.com/kghg/guardian-27/issues) on current main. Prioritize unsafe behavior, broken setup and regressions before enhancements. Separate misses from incorrect blocks. | Link duplicates, request minimal synthetic steps, mark unreproduced cases and state the next action. Close fixes with a commit and retest instructions. Reopen on recurrence. |
| Every PR | Review scope, provenance, tests, rollback, local storage, permissions, origins, network access and failure behavior. Follow [rule review](MAINTENANCE.md) and [integrity review](integrity-design.md). | Inspect the diff and CI at the exact head. Classify new paths. Require independent review for sensitive changes. Stop on mismatches. Never refresh hashes just to pass. |
| Each scheduled run and dependency alert | Inspect quarantine and supply-chain results separately. Distinguish failed evidence collection from a rejected candidate. Evaluate affected imports, optional wheels, models and native libraries. | Record source, affected versions, reachability and unresolved risk. Test replacements in isolation including rollback. Require fresh passing gates without exceptions. |
| Monthly and on each import | Reconcile [SBOM](../sbom/sbom.cdx.json), [notices](../sbom/THIRD_PARTY_NOTICES.md), derived data, conversion rights and actual bytes. Review [privacy flows](privacy.md), retention and platform claims. | Document changes and missing permissions. Keep unresolved material out of distribution. Check support links and private reporting availability. |
| Each pilot round | Apply [consent and reporting rules](pilot.md). Check synthetic cases for bias and missing outcomes. | Record the scope and limitations, prioritize repeat failures and update the [roadmap](roadmap.md). |
| Before any release and after a failed rollout | Follow the [release checklist](release-process.md). Freeze on a failed gate. Rehearse rollback with a trusted package and preserve policy sequence. | Require clean platform records, independent signature checks, source and notices, recovery results and explicit owner approval for exact assets. If recovery fails, keep publication frozen. |

For handoff, record the last reviewed revision, pending private review by reference only in the private channel, public blockers, next reviewer and next review date. If a review is overdue, mark evidence stale. Never infer a pass from silence. Keep routine CI on standard runners and require a separate decision for any paid service.

Keep [experimental builds](../review/README.md) out of user releases. For each new layer verify its pinned bytes, notices, source and terms, repeat the mutation and overlap checks, review missed protections and update the inventory. Compare effective browser and engine decisions before any promotion. Track CI cancellations separately from failed tests.
