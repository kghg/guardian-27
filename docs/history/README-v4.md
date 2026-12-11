# Guardian 4.0-alpha.1 — experimental continuation

**حالة الإصدار: Partial Implementation، لا Production-Ready.** اقرأ [تعليمات الإصدار الحالي](docs/V4_SETUP.md) و[بوابات القبول](reports/V4_RELEASE_ACCEPTANCE.md) و[مصفوفة المتطلبات](reports/V4_REQUIREMENTS_MATRIX.md) أولًا. أضيف فك الفيديو والصوت محليًا، APNG، موصلات NLI/STT الاختيارية، تحديث قواعد موقع، و18 اختبارًا. الفيديو في المتصفح لا يزال مقيدًا. ما يلي README التاريخي للإصدار 3.0؛ تعليمات التثبيت الأساسية صالحة، لكن وصف قدرات الوسائط القديم لا يمثل جميع إضافات API الحالية.

# Guardian 3.0-alpha.1 — partial safety hardening (specification 6.0)

هذه نسخة تطوير تجريبية من v2.1 وليست جاهزة للإنتاج. البيئة المستهدفة الحالية Chrome/Chromium Desktop + Python localhost؛ لا تدعم iOS/Safari أو تطبيقات Reddit وX الأصلية. لا تستخدم كوسيلة حماية وحيدة. لا توجد أوزان نموذج ضمن الأرشيف، ولم يتحقق التصنيف المرئي الحقيقي.

## التشغيل المحلي التجريبي
1. استخرج ZIP في مجلد مستقل. احتفظ بالنسخة الأصلية والإعدادات خارج الأرشيف. أنشئ بيئة Python افتراضية: `python -m venv .venv` ثم فعّلها حسب نظامك.
2. `python -m pip install -r requirements.txt` (التبعيات غير مقيدة بعد؛ توافق NudeNet غير متحقق). ثبّت Tesseract وبيانات `eng` و`ara` من مصدر النظام الرسمي. لا تثبّت نماذج أو ملفات joblib غير موثوقة.
3. من مجلد guardian: انسخ `blocklist.example.txt` إلى `blocklist.txt` إذا لم تكن لديك قائمة محلية مراجعة. القواعد المرفقة ليست قاموسًا كاملًا. راجع القوائم القديمة قبل ترحيلها.
4. `python server.py`؛ يكتب `guardian_config.json` محليًا. اقرأ قيمة token من الملف (لا تشاركها). الخادم يقبل loopback IPv4 فقط.
5. Chrome Desktop: `chrome://extensions` → Developer mode → Load unpacked → مجلد `extension`. افتح Options واضبط `http://127.0.0.1:8765` والرمز، ثم حفظ واختبار الاتصال. الإضافة غير منشورة. PIN حاجز واجهة فقط وليس مصادقة مالك النظام.
6. اختبر صفحات محايدة. إذا لم يتوفر NudeNet/OCR فإن الصور تبقى مقيدة؛ الفيديو والصوت والبث والصور المتحركة والصور داخل picture وخلفيات inline لا تُكشف في المسار الجديد. صور المصادر غير المعتمدة تبقى مخفية. لا تعتبر هذا تجربة استخدام مقبولة للإنتاج.

## التحقق
- `python tests/test_filter.py` — مجموعة قديمة صراحة في وضع identity=True للتوافق التاريخي، ليست سياسة الإنتاج.
- `python tests/test_server.py` و `python tests/test_v3.py` — الخادم والانحدارات؛ الأخير يحتوي Mock واضحًا لعقد الصورة.
- `node --check extension/content.js` (و background.js و options.js).
- `python tools/bench_text.py --root .` — قياس مصغر محايد للمحرك التاريخي، ليس قياس متصفح. للمقارنة استخدم مجلد النسخة الأصلية مع نفس الأداة.
- `python tests/browser_fixture.py` — يتطلب Playwright وChromium، اختبار DOM بوسيط Mock فقط. لا يثبت حقن إضافة حقيقية أو عدم تسرب الإطارات.
- أداة perf_probe.py القديمة محفوظة للمراجعة التاريخية فقط؛ لا تعتمد نتائجها كاختبار قبول لأنها لا تضمن تحميل الإضافة أو الاتصال أو قياس LCP.

## الترحيل والرجوع
لا تنقل ملفات review_queue.csv أو labeled.csv أو سجلات قديمة إلى الحزمة. الإعدادات القديمة identity_terms/log_review/allowDomains/failClosed/blurUnknownImages لا تمنح استثناءً من الفحص؛ تعطيل الحماية صراحة ما زال ممكنًا من الإعدادات. لا تفعّل trusted_local_model إلا إذا كنت تملك مصدر النموذج وتثق به (joblib ينفذ كودًا أثناء التحميل). إعادة تشغيل الخادم مطلوبة لتحديث السياسة؛ لا يوجد بروتوكول تحديث موقع أو إبطال قرارات جميع التبويبات عند إعادة تشغيل الخادم بعد. أعد تحميل التبويبات بعد تغيير إعدادات الخادم. لا ترجع تلقائيًا إلى الإصدار الأقدم غير الآمن؛ احتفظ به فقط للاسترجاع في بيئة اختبار معزولة. راجع reports/RELEASE_ACCEPTANCE.md و docs/KNOWN_LIMITATIONS.md.
