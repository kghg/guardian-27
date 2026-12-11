# Guardian 17 — current development candidate
Read `START_HERE.md`, `V17_MASTER_PROMPT.md`, `reports/V17_ACCEPTANCE.md`. All older headings/results below are historical.

# Guardian 16 — shared search candidate
Read `reports/V16_SHARED_SEARCH_SECURITY.md` and `policy/search_contract_v2.json` first. All previous V15 protection and acceptance gates remain. No production approval.

# Guardian 15.0 — security/performance candidate

Read `reports/V15_SECURITY_AND_ACCEPTANCE.md` first. Source candidate; not production-approved. Earlier documentation is historical where superseded.

# Guardian 14 — current release candidate (not production certified)

Read [V14 porting and security notes](docs/V14_PORTING.md), [platform contracts](platform/README.md), and `reports/V14_ACCEPTANCE.md` before installation. Previous version sections below are historical.

# Guardian 13 security candidate — READ FIRST

V13 supersedes historical installation and privacy notes below. Read [START_HERE.md](START_HERE.md) and [SECURITY_TESTING.md](SECURITY_TESTING.md). Local-only classification, strict Linux network isolation, encrypted IPC and offline reviewed dependency setup. Not production-certified.

---

# Guardian 12.0 — source release candidate

Start with `START_HERE.md`; latest acceptance and known blockers: `reports/V12_RELEASE_ACCEPTANCE.md`. Local long-video export: `docs/V12_LONG_VIDEO.md`. Prior sections below are historical unless updated.

# Guardian 11 — read [START_HERE.md](START_HERE.md) first

Local rules / actual NudeNet and voluntary protected settings. See [V11 self-control](docs/V11_SELF_CONTROL.md) for the new security boundary and owner recovery. The sections below are historical; setup and credential instructions are superseded by START_HERE.md.

# Guardian 9.0 — locked search policy — Rules-Only / Local / Performance-First

الإصدار الحالي هو تطبيق فلترة قواعد نصية وروابط لـ Chrome/Chromium Desktop مع خادم Python محلي. لا يتطلب AI أو Node.js أو FFmpeg أو Tesseract أو تنزيل أوزان أثناء الاستخدام العادي. النواة ومصادر النماذج والتكاملات السابقة محفوظة لتطوير AI محلي مستقبلًا. **حزمة مصدر كاملة لهذه المرحلة؛ ليست حماية إنتاجية مثبتة، وليست تطبيقات iOS/Android/TV جاهزة.** لا تعتمد على أداة تطوير محددة.

## التثبيت والتشغيل (اختبار محلي)
1. استخرج الأرشيف في مجلد مستقل. افتح الطرفية داخل مجلد `guardian`. يتطلب Python 3 حديثًا (اختبر 3.13.5)، ومتصفح Chrome/Chromium مكتبي. لا تحتاج إلى `pip install` في التشغيل العادي بالقواعد وحدها. لا تشغّل تثبيت تبعيات AI.
2. شغّل `python run_rules.py` (أو `python3 run_rules.py`؛ على Windows قد تستخدم `py run_rules.py`). يُنشأ `guardian_config.json` محليًا مع token عند أول تشغيل. يفرض هذا المدخل وضع القواعد حتى عند استخدام إعداد قديم لـ AI دون الكتابة فوقه. يمكن تحديد ملف إعداد مستقل: `python run_rules.py path/to/config.json`. لا تشارك ملف الإعداد أو token. احتفظ بنسخة من إعداداتك وقوائمك الأصلية قبل الترحيل. اترك الخادم يعمل أثناء التصفح.
3. Chrome: افتح `chrome://extensions` → Developer mode → Load unpacked → اختر مجلد `extension`. افتح Details → Extension options. أدخل عنوان `http://127.0.0.1:8765` والـ token من ملف الإعداد. اضغط حفظ ثم اختبار الاتصال. أعد تحميل التبويبات. لا يُطلب حساب خارجي أو Node.js.
4. اختر سياسة الوسائط الواعية بمخاطرها. **صارم** افتراضيًا: إخفاء الوسائط غير المفحوصة (قد يشمل الصور الآمنة وفيديو YouTube المقصود). **خفيف / metadata**: يعرض الوسائط دون تصنيف البكسلات أو الصوت إذا لم تمنعها قواعد النص/الحاوية/النطاق. قد يظهر محتوى صريح غير موسوم. لا تعتبر هذا الوضع حماية كاملة، خصوصًا للقاصرين.
5. اختبر أولًا بمواد محايدة. لا تستخدم هذه النسخة وسيلة حماية وحيدة، ولا تدّع أن Chrome يدير كل التطبيقات أو الأنظمة.

## تحويل البحث إلى فيديو ثابت
راجع `docs/SEARCH_REDIRECT.md`. سياسة إلزامية ثابتة: 2,348 سجلًا و919 عبارة مختلفة مستوردة من PDF المالك، وتحويل إلى `https://www.youtube.com/shorts/HLHFiUS-UGM`. تعمل محليًا في JavaScript دون Python أو AI لهذا المسار، مستقلة عن الإعدادات العامة. الاعتراض المبكر للنماذج المعروفة، 400 قاعدة DNR أصلية للمطابقة الحرفية، ومسار احتياطي بعد التنقل. لا ضمان تغطية كل موقع/تطبيق أو تشغيل الفيديو في الوضع الصارم.

## الأداء والخصوصية
- الحارس المرئي ومرسل الرسائل يتوقفان عن تحليل/تنزيل/إرسال الوسائط في Rules-Only؛ لا تحميل نماذج ولا تحويل فيديو ولا OCR. نصوص وحدات Reddit/X تُفحص محليًا، مع Cache وSingleflight موروثين، وتبقى حدود الطوابير وميزانيات الخيط الرئيسي. الوضع الخفيف على الصفحات العامة لا يستمر بمراقبة DOM بعد تهيئة الإعداد.
- لا خدمة تصنيف سحابية، ولا إرسال لمحتوى المستخدم بواسطة الخادم إلى الإنترنت؛ طبقة حارس Python تمنع اتصالاته غير المحلية. طلبات المتصفح العادية للمواقع ومنها YouTube لا تزال قائمة. لا ادعاء عزل OS شامل أو عدم إرسال referrer في كل متصفح.
- `reports/V8_BENCHMARK.json` قياس 400 عينة لكل سيناريو في العملية نفسها، لا قياس شامل لمتصفح مثبت أو للبطارية. `reports/V8_VERIFICATION.json` النتائج الفعلية، و`reports/V8_RELEASE_ACCEPTANCE.md` الحالة والقيود.

## الاختبارات
اختبارات القواعد والخادم والتحويل دون AI أو حزم خارجية:
```
python tests/test_filter.py
python tests/test_v8.py
```
Node.js مجاني واختياري لتشغيل اختبارات JavaScript: `node tests/test_search_routes.js`, `node tests/test_search_broker.js`. للاختبارات التاريخية الشاملة (تتضمن اختبارات codec وOCR وMock AI) راجع `VALIDATION.md` وملفات التبعيات، ثم `python tools/verify.py --browser`. اختبارات Chromium المحلية تستخدم broker اختباري؛ ليست اختبار إضافة مثبتة أو منصات حية. `python tools/bench_rules_v8.py` يعيد القياس المصغر. لا تُثبت دقة أو سرعة المتصفح من هذه الأرقام وحدها.

## تطوير AI مستقبلًا وتعدد الأنظمة
بنية AI الأصلية محفوظة، ولا تنشطها واجهة V8. راجع `docs/history/README-v7.md` و`LOCAL_ONLY_SETUP.md` و`docs/MODELS_AND_UPDATES.md` للمسار المستقبلي. `server.py` يقبل ملف إعداد صريح لـ `local-ai`، و`runtimeMode` في الإضافة محفوظ لعقد التكامل المستقبلي ولا يوجد له مفتاح تفعيل عادي في واجهة الإصدار الحالي. لا أوزان مرفقة؛ لا تبديل صامت إلى AI. يتطلب التفعيل المستقبلي إصدارًا منفصلًا واختبارات توافق وحماية ودقة. قواعد البيانات والملفات الأصلية، ومحرك التطبيع، وعقود السياسة والتحديثات محفوظة. وثيقة `docs/CROSS_PLATFORM.md` تشرح نقل العقود إلى Android/iOS/macOS/Windows/Linux والتلفاز؛ لا يعني ذلك وجود التطبيقات الأصلية الآن.

المستندات والتقارير السابقة تاريخية ولا تتغلب على عقد V8 الحالي. انظر أيضًا `docs/KNOWN_LIMITATIONS.md` و`docs/CONTENT_POLICY.md`.

## Guardian 9.0
- `node tests/test_locked_search.js`
- `python tests/test_locked_dnr.py`
- `python tests/browser_locked_search.py` (Chromium + Playwright اختياريان)
- `python tools/check_locked_policy.py` للتحقق من سلامة ملفات السياسة.
- لا تعدّل القائمة الأصلية أو رابط الوجهة؛ عند نشر إصدار جديد استخدم إدارة جهاز مخولة وتوقيع حزمة رسمي.

## Guardian 10: optional local NudeNet
See [HYBRID_SETUP.md](HYBRID_SETUP.md) first for new hybrid setup, bundled actual wheel/model, required native runtime, video/animation/audio coverage, and known limitations. The prior Rules-Only launcher remains supported. Earlier historical setup files describe their original release and should not be treated as current status.
