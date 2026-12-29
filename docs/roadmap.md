# خطة العمل · Roadmap

**النشر معلّق.** ابدأ [بتجربة لينكس المعزولة](installation.md). لا توجد حزمة تثبيت معتمدة. لا تعتمد على هذه النسخة لحماية جهازك اليومي. نتائج الاختبارات على ويندوز وماك تخص أمثلة محدودة فقط.

**Distribution is on hold.** For a first check, use the [temporary Linux rules test](installation.md) on x86-64 with CPython 3.13. A pass does not qualify an installed browser. [Report a bug](../SUPPORT.md), [report a vulnerability privately](../SECURITY.md) or [pick a contribution](../CONTRIBUTING.md#starter-tasks).

[Evidence and draft notes](project-review.md) · [Independent policy experiment](../review/README.md) · [Release gates](release-process.md)

## Priorities · الأولويات

Work from P0 down. Reviews may overlap. Any unresolved release condition keeps distribution frozen. No dates or platform commitments are implied.

| Status | Priority and scope | Evidence to move forward |
| --- | --- | --- |
| Completed internally · مكتمل داخلياً | Development baseline, setup guidance, portable fixtures, synthetic measurements and trial rebuild | [Nine-section review](project-review.md) records scope and revision. Repeat on a candidate. |
| In review · قيد المراجعة | P0 Derived rules and external components | Trace each shipped transformation to grants and notices. Resolve [list rights](domain-source-review.md), [media exposure](media-dependencies.md), optional and native dependencies. Document exclusions and measure changed coverage. |
| In review · قيد المراجعة | P0 Integrity and privacy | Independently review the development baseline. Resolve quarantine and supply-chain failures on the same target. Inspect archives, including historical paths and embedded metadata. |
| In progress · قيد العمل | P0 Distribution contents | Exclusion authorized. Keep all unresolved inputs out. The integrated source experiment still loses 759 term matches. Review short-page false positives, residual rights, system dependencies and browser coverage before promotion. |
| Experimental · تجريبي | P1 Platform qualification | Isolated Linux IPC and temporary side-by-side service recovery passed. Bubblewrap enforcement remains unverified. Demonstrate enforced isolation, offline enrollment, failure handling, upgrade, recovery and removal on each claimed platform. Record unsupported combinations. |
| Planned · مخطط | P1 Evaluation | Run [voluntary sessions](pilot.md) within verified limits. Reproduce failures and retest fixes. Keep [synthetic measurements](evaluation/README.md) separate. |
| Awaiting owner · ينتظر القرار | P2 Public release | After [every gate](release-process.md) passes, review the exact version, platforms, signed bytes, source, inventory, notes and destination. Publication requires a separate decision. |

Follow the [maintenance plan](maintainer-guide.md) to update a row. Link evidence when marking work complete and reopen it if a regression invalidates that evidence.
