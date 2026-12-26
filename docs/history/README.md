# Guardian historical archive | الأرشيف التاريخي

These records describe earlier builds and test environments. For current setup, use the [project README](../../README.md) and [developer guide](../README.md). Historical results do not establish current release readiness.

هذه السجلات تخص إصدارات وبيئات اختبار سابقة. راجع [دليل المشروع](../../README.md) للتعليمات الحالية. لا تثبت النتائج القديمة جاهزية الإصدار الحالي.

## Find the original evidence

- [Verification records](verification/README.md) indexes baseline, failed and subsequent runs in their original locations.
- [Rev D package security review in Arabic](packages/REV_D_SECURITY_REVIEW_AR.md) records an earlier package assessment.
- [Redaction policy](redaction-policy.md) explains how to prepare public excerpts without changing the source.

### Release records

| Series | Acceptance | Requirements |
| --- | --- | --- |
| V5 | [Decision](../../reports/V5_RELEASE_ACCEPTANCE.md) | [Matrix](../../reports/V5_REQUIREMENTS_MATRIX.md) |
| V6 | [Decision](../../reports/V6_RELEASE_ACCEPTANCE.md) | [Matrix](../../reports/V6_REQUIREMENTS_MATRIX.md) |
| V7 | [Decision](../../reports/V7_RELEASE_ACCEPTANCE.md) | [Matrix](../../reports/V7_REQUIREMENTS_MATRIX.md) and [audit](../../reports/V7_AUDIT.md) |

The V7 matrix retains the Specification 6.0 heading. Its introduction describes the 7.0 supplement. Read both when interpreting the original requirements.

### Other historical context

- Compare [search contract V2](../../policy/search_contract_v2.json) and [V3](../../policy/search_contract_v3.json) when reviewing compatibility. Their inclusion here does not retire either contract.
- The [V12 review](../../reports/V12_INDEPENDENT_REVIEW.md) provides context for [the text model tool](../../text_ml.py). Check the [engine](../../guardian.py) for current loading restrictions.
- Read the [LiteRT request](../../models/audio-candidate/litert-download-needed.json) alongside the [later status note](../../models/audio-candidate/LITERT_STATUS.md) before interpreting the download record.

Links follow the checked-out revision. For a reproducible citation, record the commit, path and SHA-256 of the source you read.
