<img src="../docs/assets/guardian.svg" width="100%" alt="Guardian 27 · Rev O — Local content filtering" />

# Guardian | الحماية المحلية أثناء التصفّح

يجمع Guardian بين إضافة لمتصفّحات Chromium ومحرّك Python على الكمبيوتر. يفحص عبارات البحث والروابط للمساعدة في حجب المحتوى الإباحي، ويتيح فحص الصور ولقطات الفيديو محليًا في الوضع الهجين.

**[دليل المطوّر · Developer guide](../docs/README.md)**　·　[تغييرات Rev O](../CHANGELOG_REV_O.md)　·　[تقرير الأداء](../REPORT_REV_O.md)　·　[الملفات الكبيرة](../LARGE_FILES.md)

> [!IMPORTANT]
> **نسخة قيد التطوير.** تحقّق من البصمات قبل التشغيل. لا تعني مطابقتها أن النسخة صالحة للنشر. راجع [فحوص السلامة](../docs/README.md#verification) قبل إعداد بيئة التشغيل.

## كيف تختار وضع الحماية؟

| الوضع | ما الذي يفحصه؟ | الإعداد |
| ---: | ---: | ---: |
| القواعد فقط | الروابط والنطاقات والنصوص من دون تحميل نموذج الرؤية | [دليل القواعد](../LOCAL_ONLY_SETUP.md) |
| الهجين | يضيف تحليلًا بصريًا باستخدام NudeNet للوسائط التي يستطيع المحرّك قراءتها | [دليل الوضع الهجين](../HYBRID_SETUP.md) |

على سبيل المثال، يمكن للقواعد تقييم عبارة بحث قبل ظهور النتائج. إذا كان المحتوى داخل صورة من دون نص يصفه، يحتاج تقييم الصورة نفسها إلى الوضع الهجين وإمكانية قراءة بياناتها.

## خريطة المشروع

| المجال | نقطة البداية |
| ---: | ---: |
| واجهة المتصفّح والبحث والتعامل مع الصفحات | [الإضافة](../extension/) · [قواعد البحث](../extension/search_guard.js) |
| اختيار الوضع وتشغيل المحرّك | [المشغّل](../start_guardian.py) · [ملفات الحماية](../profiles.py) |
| تحليل الوسائط والفيديو | [فحص الوسائط](../media_scan.py) · [تتبّع اللقطات](../temporal.py) |
| مراجعة تغييرات الحماية | [السياسات](../policy/) · [الاختبارات](../tests/) · [التقارير](../reports/) |
| نقل منطق القرار إلى منصّات أخرى | [أمثلة Swift وKotlin](../platform/README.md) |

أمثلة Apple وAndroid توضّح منطق اتخاذ القرار فقط. يتطلّب تشغيله على الهاتف تطبيقًا يتولّى قراءة المحتوى وتنفيذ الحجب.

---

**Guardian 27 · Rev O** is a desktop development candidate for local adult-content filtering. Start with the [developer guide](../docs/README.md) for architecture, offline prerequisites and integrity checks.

## تجربة آمنة · Safe evaluation

للأشخاص الذين يختبرون التصفية المحلية على الكمبيوتر. القواعد تفحص النص والروابط، ويضيف الوضع الهجين تحليلًا محليًا للوسائط المتاحة. قد يخطئ الحجب أو يفوت محتوى. يستطيع مسؤول الجهاز تعطيل الحماية. تطابق البصمات يخص نسخة التطوير. ما زالت حقوق التوزيع معلّقة. ابدأ بتجربة معزولة دون سجل تصفح حقيقي.

Guardian combines a Chromium extension with a Python service for Arabic and English content filtering. Rules-only checks text and URLs. Hybrid adds local media analysis. This development candidate is for supervised evaluation. It can miss content and block legitimate pages. It cannot enforce controls against a local administrator. Check the [development baseline](../docs/development-baseline.md) before use. Redistribution rights and release verification remain open.

**[اختبار لينكس · Linux trial](../docs/installation.md)** · [الخصوصية · Data flows](../docs/privacy.md) · [Threat model](../docs/THREAT_MODEL.md) · [Architecture](../docs/ARCHITECTURE.md)

```mermaid
flowchart LR
  A[Page or search] --> B[Chromium rules]
  B --> C[Local Python service]
  C --> D[Text and domain checks]
  C --> E[Optional local visual analysis]
```

Use the temporary rules test in the Linux trial to verify a weather query. Browser settings and tokens persist locally. Normal browsing and dependency downloads still use the network. Crash files may remain. Report overblocking or missed content through [support](../SUPPORT.md) using synthetic examples only. Report vulnerabilities [privately](../SECURITY.md).

[Contribute and run tests](../CONTRIBUTING.md) · [Change history](../CHANGELOG.md) · [Integrity plan](../docs/integrity-design.md) · [Redistribution limits](../docs/domain-source-review.md)

## License · الترخيص

Guardian's first-party code is free software under the [GNU Affero General Public License, version 3 only](../LICENSE) (**AGPL-3.0-only**). Anyone may use it, including commercially. If you distribute a covered modification, keep it under the same license and meet its source requirements. If your modified version supports remote network interaction, prominently offer everyone interacting with it remotely access to its Corresponding Source at no charge under section 13.

كود Guardian الأصلي مرخّص بموجب **AGPL-3.0-only**، الإصدار الثالث فقط. يحق للجميع استخدامه، بما في ذلك الاستخدام التجاري. عند توزيع نسخة معدّلة مشمولة بالرخصة، حافظ على الرخصة نفسها والتزم بشروط إتاحة المصدر. إذا كانت نسختك المعدّلة تدعم التفاعل عن بُعد عبر الشبكة، اعرض بوضوح على كل من يتفاعل معها عن بُعد الحصول على الكود المصدري المقابل مجانًا وفق المادة 13.

Third-party libraries, models, datasets, lists and assets retain their own terms, including when bundled or converted. تبقى المكوّنات الخارجية خاضعة لشروط مصادرها الأصلية. Review the [NOTICE](../NOTICE), [third-party terms](../THIRD_PARTY_LICENSES), [attributions and open questions](../sbom/THIRD_PARTY_NOTICES.md) and [CycloneDX inventory](../sbom/sbom.cdx.json) before redistributing. See [contribution terms](../CONTRIBUTING.md#contribution-license).
