# Guardian — مسار متعدد الأنظمة (قرار معماري، لا إعلان دعم)

الهدف: إعادة استخدام قواعد السياسة وعقود الأدلة والنماذج الموثقة دون إرسال محتوى المستخدم إلى خادم خارجي. لا يُنقل خادم Python المحلي للهواتف باعتباره حلًا نهائيًا؛ يجب تنفيذ الاستدلال داخل التطبيق/الامتداد المسموح. لا TLS MITM، ولا مراقبة الشاشة أو التطبيقات الخفية.

|المنصة|المسار المقترح|الحدود وحالة 7.0|
|---|---|---|
|Windows / Linux / macOS|Chrome/Chromium + Python محلي أولًا، ثم native service وNative Messaging إذا أثبت فائدة|نواة Python واختبارات Linux؛ تثبيت حقيقي لكل OS لم يُختبر|
|Edge / Firefox|محول WebExtensions ووسيط native مناسب لكل متصفح|لا حزمة أو اختبار خاص حتى الآن|
|iOS / iPadOS / macOS Safari|Swift app + Safari Web Extension؛ Core ML أو ONNX Runtime Mobile؛ تواصل امتداد أصلي|داخل Safari وبالصلاحيات فقط؛ لا بناء Xcode أو اختبار iPhone هنا|
|Android|Kotlin + WebView مُدار/متصفح يدعم إضافة موثقة؛ ORT Mobile؛ VpnService اختياري لقواعد اتصال/نطاق مشروعة|VPN لا يكشف بكسلات المنشورات داخل HTTPS؛ لا تطبيق Android حالي|
|Android TV / tvOS|تطبيق/متصفح يديره المشروع حيث يسمح النظام؛ طبقة DNS/شبكة مستقلة للحجب العام|لا فحص صور وفيديو داخل تطبيقات طرف ثالث؛ لا port حالي|
|أجهزة الشبكة|DNS/قواعد نطاق فقط مع إدارة مخولة|لا تحليل نصوص أو وسائط داخل TLS|

## ما هو مشترك فعلًا في هذه الحزمة
- `portable_policy.py` و`contracts/policy.js` دالة قرار حتمية واختبارات `contracts/policy_cases.json` متطابقة. لا تقبل أدلة من صفحة غير موثوقة. العقد JSON قابل للتنفيذ في Swift/Kotlin/Rust لاحقًا، ويجب اجتياز vectors نفسها قبل الدمج. هذا لا يعني أن كل قواعد النص أو الاستدلال أصبحت محمولة.
- `profiles.py` و`GET /capabilities` حالة القدرات؛ لا يعلن دعم وسيط غير مفحوص. لكل port تطبيق acquisition/gate/revision/decoder/isolated inference/enforcement محلي خاص بالمنصة، لا API سحابية. نتائج السياسة مقيدة بمراجعة المحتوى والسياسة ولا تصلح لإعادة استخدام غير موثوق.
- `model_trust.py` و`manifests/` نموذج الثقة المرجعي؛ التحويل إلى Core ML/ONNX المحمول يحتاج إعادة تحقق preprocessing/postprocessing والتراخيص والدقة والتوقيع؛ لا تستخدم نموذجًا محولًا بغير مراجعة. NudeNet في Python ليس مكتبة Swift أو Kotlin جاهزة.
- اختبارات العقود، تقييم البيانات، سياسة الخصوصية وميزانيات الأداء تنتقل كمتطلبات وليس كنتائج. أضف لكل OS تثبيتًا، صلاحيات، تحكم عرض فعلي، اختبارات packet capture، نموذجًا حقيقيًا، أداء وطاقة وذاكرة وG1–G9/G5+/G5++.

## ترتيب التطوير
1. إكمال التحقق على Desktop Chrome وReddit/X الحقيقيين (نماذج وبيانات وأداء)؛ لا توسيع قاعدة المستخدمين قبل القبول.
2. port لنفس المحرك وسياسة القرار إلى Safari على Mac ثم iPhone/iPad؛ إن كانت نسخة بَصَر مستقلة لا تدمج مستودعاتها دون موافقة. اختبر كل إصدار OS على جهاز حقيقي.
3. Android ثم Edge/Firefox/Windows/Linux/macOS services، حسب الأولوية الفعلية. راجع أذونات المتاجر وحقوق المستخدم؛ لا حماية مطلقة ضد مالك الجهاز.
4. TV/الشبكة: حدد بدقة ما هو ممكن ولا تدع حماية تطبيقات غير مدارة. لا تجمع سجلات التصفح أو معرفات الحسابات أو محتوى خام.

## مراجع رسمية تمت مراجعتها 2026-12-05
- Safari Web Extensions: https://developer.apple.com/documentation/safariservices/safari-web-extensions
- ORT Mobile: https://onnxruntime.ai/docs/get-started/with-mobile.html
- Android VPN: https://developer.android.com/develop/connectivity/vpn
- Chrome DNR: https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest/

## تحديث V8
Rules-Only هو إصدار التشغيل الحالي. `search_redirect.py` و`extension/search_routes.js` يمثلان فصل قواعد المطابقة عن كشف مسارات البحث؛ عند نقل المنصة استخدم محول بحث مشروعًا لنطاقها واختبارات التحويل نفسها. لا يلزم AI أو خدمة سحابية، ولا يجب فرض Python كخادم للهواتف. يمكن نقل قواعد Unicode وعقد القرار إلى مكتبة مشتركة (Rust/Swift/Kotlin حسب قياس الجدوى)، وتطوير adapters مستقلة. لا تطبيقات أصلية تم تنفيذها في هذا الإصدار. على الأجهزة المحمولة والتلفاز لا يَعِد هذا التصميم بتحويل البحث داخل تطبيق طرف ثالث لا يتيح نقطة تحكم رسمية.

## Mandatory V9 search policy
All future ports must consume `policy/source_records.json` and `policy/portable_contract.json`, preserve the fixed target and immutable baseline, run the same exact/variant tests and apply within every supported search surface. A port without this feature cannot declare V9 compatibility. See SEARCH_REDIRECT.md for limits.
