![Guardian 27 · Rev O](../docs/assets/guardian.svg)

# Guardian 27 | تصفية المحتوى محلياً

يساعد Guardian على حجب محتوى البالغين بالعربية والإنجليزية عبر إضافة Chromium ومحرّك Python محلي. **نسخة تطوير للتقييم في بيئة معزولة.** قد يحجب صفحات سليمة أو يفوّت محتوى، ويستطيع مسؤول الجهاز تعطيله.

Guardian helps filter adult content in Arabic and English with a Chromium extension and a local Python engine. **Development build for supervised desktop evaluation.** Expect missed content and incorrect blocks. A device administrator can disable controls.

[ابدأ هنا · Start](../docs/installation.md) · [حل المشكلات · Troubleshooting](../docs/troubleshooting.md) · [الخصوصية · Privacy](../docs/privacy.md) · [الدعم · Support](../SUPPORT.md)

## جرّب القواعد دون متصفح · Try the rules without a browser

على لينكس x86-64، افتح الطرفية في مجلد المشروع. تحتاج إلى Bash وPython 3.13 مع venv ونسخة pip تدعم الخيار `--python`. لا تستخدم ملف تصفحك الشخصي. ملفات Rev N الكبيرة وحدها لا تثبّت البرنامج.

On an isolated Linux x86-64 machine with Bash, CPython 3.13, venv and pip supporting `--python`, run from the checkout root. The Rev N asset collection is not an installer. Windows and macOS installation remain unverified.

```sh
bash tools/smoke_rules_install.sh "$(command -v python3.13)"
```

**النتيجة المتوقعة** ينتهي الأمر برمز خروج صفر بعد السماح بعبارة الطقس الاصطناعية، ثم تُزال بيئة الاختبار. لا يثبّت الاختبار الإضافة ولا يبدأ حماية التصفح.

**Expected result** Exit code zero means the [temporary test](../tools/smoke_rules_install.sh) allowed `weather forecast`, checked private configuration and confirmed ONNX Runtime stayed unloaded. The temporary environment is removed. The test does not install the extension or protect your browser.

## اختيار الوضع · Choose a mode

| الوضع · Mode | ما يُفحص · Scope | الخطوة التالية · Next |
| --- | --- | --- |
| القواعد فقط · Rules-only | البحث والنصوص والروابط والنطاقات، دون تحليل بصري · Searches, text, URLs and domains without visual inference | [توصيل الإضافة · Connect Chromium](../docs/installation.md) |
| الهجين · Hybrid | يضيف فحصاً محلياً للصور ولقطات الفيديو المتاحة · Adds local checks for accessible images and sampled frames | [متطلبات النماذج · Model setup](../HYBRID_SETUP.md) |

```mermaid
flowchart TD
  A[Chromium extension] --> B[Packaged browser rules]
  A --> C[Local service on 127.0.0.1]
  C --> D[Text and domain rules]
  C --> E[Optional media analysis]
```

قد تصل نصوص وصور حساسة إلى الخدمة المحلية. تبقى الإعدادات ورمز الاتصال على الجهاز. التصفح وتنزيل الاعتماديات يستخدمان الشبكة. تعذّر الفحص لا يعني أن المحتوى آمن.

Sensitive text and media may reach the local service. Settings and the connection token persist locally. Browsing and dependency downloads still use the network. An unknown decision is not a safety verdict. Review [data retention and optional site access](../docs/privacy.md), the [threat model](../docs/THREAT_MODEL.md) and [limitations](../docs/KNOWN_LIMITATIONS.md).

## المساعدة والمساهمة · Help and contribute

- [حجب خاطئ أو محتوى فائت · Report a filtering error](../docs/false-positives.md) — أمثلة مصطنعة فقط · Synthetic examples only.
- [بلاغ أمني خاص · Report a vulnerability privately](../SECURITY.md) — لا تنشر تفاصيل الثغرات أو رموز الاتصال · Never post vulnerability details or tokens publicly.
- [دليل المساهم · Contributing](../CONTRIBUTING.md) · [السلوك · Conduct](../CODE_OF_CONDUCT.md) · [المعمارية · Architecture](../docs/ARCHITECTURE.md) · [الاختبارات · Verification](../docs/README.md#verification).

```sh
python3 -B tests/test_filter.py
node tests/test_adapters.js
```

## خريطة المشروع · Code map

[الإضافة · Extension](../extension/) · [البحث · Search](../extension/search_guard.js) · [الأوضاع · Profiles](../profiles.py) · [تحليل الوسائط · Media](../media_scan.py) · [السياسات · Policy](../policy/) · [الاختبارات · Tests](../tests/)

[أمثلة Swift وKotlin](../platform/README.md) توضّح منطق القرار فقط. These examples do not provide mobile filtering apps. For historical context see [Rev O changes](../CHANGELOG_REV_O.md) and [recorded results](../REPORT_REV_O.md).

## حالة المشروع · Project status

[خطة العمل · Roadmap](../docs/roadmap.md) · [التغييرات · Changelog](../CHANGELOG.md) · [الأرشيف · History](../docs/history/README.md) · [شروط الإصدار · Release gates](../docs/release-process.md)

مطابقة البصمات تخص ملفات التطوير. لا تزال مراجعة حقوق التوزيع والأمان مطلوبة. Development integrity checks do not certify a release. Review [distribution rights](../docs/domain-source-review.md), [dependency findings](../docs/media-dependencies.md) and the [integrity process](../docs/integrity-design.md) before packaging.

## License · الترخيص

Guardian's first-party code is free software under the [GNU Affero General Public License, version 3 only](../LICENSE) (**AGPL-3.0-only**). Anyone may use it, including commercially. If you distribute a covered modification, keep it under the same license and meet its source requirements. If your modified version supports remote network interaction, prominently offer everyone interacting with it remotely access to its Corresponding Source at no charge under section 13.

كود Guardian الأصلي مرخّص بموجب **AGPL-3.0-only**، الإصدار الثالث فقط. يحق للجميع استخدامه، بما في ذلك الاستخدام التجاري. عند توزيع نسخة معدّلة مشمولة بالرخصة، حافظ على الرخصة نفسها والتزم بشروط إتاحة المصدر. إذا كانت نسختك المعدّلة تدعم التفاعل عن بُعد عبر الشبكة، اعرض بوضوح على كل من يتفاعل معها عن بُعد الحصول على الكود المصدري المقابل مجانًا وفق المادة 13.

Third-party libraries, models, datasets, lists and assets retain their own terms, including when bundled or converted. تبقى المكوّنات الخارجية خاضعة لشروط مصادرها الأصلية. Review the [NOTICE](../NOTICE), [third-party terms](../THIRD_PARTY_LICENSES), [attributions and open questions](../sbom/THIRD_PARTY_NOTICES.md) and [CycloneDX inventory](../sbom/sbom.cdx.json) before redistributing. See [contribution terms](../CONTRIBUTING.md#contribution-license).
