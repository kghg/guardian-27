# Guardian 27.0 — security candidate

Start with [START_HERE.md](START_HERE.md), [developer guide](docs/README.md) and [acceptance evidence](reports/V27_ACCEPTANCE.md). See [setup](LOCAL_ONLY_SETUP.md) and [hybrid configuration](HYBRID_SETUP.md). Verify the installed cryptography version is 51.0.1 and use a separately reviewed complete platform lock; the bundled candidate inventory is incomplete.

Run `python tools/check_locked_policy.py`, `python -m unittest discover -s tests`, each `tests/test_*.js` with Node, and both isolated model smoke modes. Real installed browser and remaining security gates are separate. See [Rev O results](REPORT_REV_O.md) for the recorded measurements.

## تجربة آمنة · Safe evaluation

للأشخاص الذين يختبرون التصفية المحلية على الكمبيوتر. القواعد تفحص النص والروابط، ويضيف الوضع الهجين تحليلًا محليًا للوسائط المتاحة. قد يخطئ الحجب أو يفوت محتوى. يستطيع مسؤول الجهاز تعطيل الحماية. تطابق البصمات يخص نسخة التطوير. ما زالت حقوق التوزيع معلّقة. ابدأ بتجربة معزولة دون سجل تصفح حقيقي.

Guardian combines a Chromium extension with a Python service for Arabic and English content filtering. Rules-only checks text and URLs. Hybrid adds local media analysis. This development candidate is for supervised evaluation. It can miss content and block legitimate pages. It cannot enforce controls against a local administrator. Check the [development baseline](docs/development-baseline.md) before use. Redistribution rights and release verification remain open.

**[اختبار لينكس · Linux trial](docs/installation.md)** · [الخصوصية · Data flows](docs/privacy.md) · [Threat model](docs/THREAT_MODEL.md) · [Architecture](docs/ARCHITECTURE.md)

```mermaid
flowchart LR
  A[Page or search] --> B[Chromium rules]
  B --> C[Local Python service]
  C --> D[Text and domain checks]
  C --> E[Optional local visual analysis]
```

Use the temporary rules test in the Linux trial to verify a weather query. Browser settings and tokens persist locally. Normal browsing and dependency downloads still use the network. Crash files may remain. Report overblocking or missed content through [support](SUPPORT.md) using synthetic examples only. Report vulnerabilities [privately](SECURITY.md).

[Contribute and run tests](CONTRIBUTING.md) · [Change history](CHANGELOG.md) · [Integrity plan](docs/integrity-design.md) · [Redistribution limits](docs/domain-source-review.md)

## License · الترخيص

Guardian's first-party code is free software under the [GNU Affero General Public License, version 3 only](LICENSE) (**AGPL-3.0-only**). Anyone may use it, including commercially. If you distribute a covered modification, keep it under the same license and meet its source requirements. If your modified version supports remote network interaction, prominently offer everyone interacting with it remotely access to its Corresponding Source at no charge under section 13.

كود Guardian الأصلي مرخّص بموجب **AGPL-3.0-only**، الإصدار الثالث فقط. يحق للجميع استخدامه، بما في ذلك الاستخدام التجاري. عند توزيع نسخة معدّلة مشمولة بالرخصة، حافظ على الرخصة نفسها والتزم بشروط إتاحة المصدر. إذا كانت نسختك المعدّلة تدعم التفاعل عن بُعد عبر الشبكة، اعرض بوضوح على كل من يتفاعل معها عن بُعد الحصول على الكود المصدري المقابل مجانًا وفق المادة 13.

Third-party libraries, models, datasets, lists and assets retain their own terms, including when bundled or converted. تبقى المكوّنات الخارجية خاضعة لشروط مصادرها الأصلية. Review the [NOTICE](NOTICE), [third-party terms](THIRD_PARTY_LICENSES), [attributions and open questions](sbom/THIRD_PARTY_NOTICES.md) and [CycloneDX inventory](sbom/sbom.cdx.json) before redistributing. See [contribution terms](CONTRIBUTING.md#contribution-license).
