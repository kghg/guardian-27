# تدقيق v2.1 — عيوب مثبتة من مراجعة الكود (لا إثبات استغلال حي)
| ID | الشدة | الأصل والدليل | المعالجة | التحقق |
|---|---|---|---|---|
| A01 | Critical | background.js: السماح bytes<2500، cache by URL؛ content.js: MIN_SIZE | حذف الاستثناءات، PNG canonical فقط | اختبار عقد Mock؛ متصفح غير متحقق |
| A02 | Critical | media_scan.py: detector=None يسمح عند OCR بلا hits | unknown عند غياب detector/OCR | test_missing_detector |
| A03 | High | content.js: review يسمح، video frame unknown يسمح، interval لكل فيديو | لا عرض إلا allow، تقييد الفيديو والصوت | syntax؛ اختبارات عرض حية غير متحققة |
| A04 | High | content.js: seen URL، نتيجة قديمة بعد تغير src، وحدة واضحة تبقى واضحة | revisions وsignature، gate مبكر، recheck عند التطبيق | مراجعة كود؛ سباقات فعلية غير متحققة |
| A05 | High | guardian.py: raw review CSV، reasons، feedback؛ content.js: جميع inputs ومسح قيمة متأخر | إيقاف حفظ raw وfeedback، عدم مسح المدخلات | regression |
| A06 | High | background.js: fetch URL تعسفي، serverUrl متغير، tab redirect قديم | قائمة CDN، loopback، منع redirect، تحقق tab URL | syntax؛ لا اختبار شبكة CDN حي |
| A07 | High | server.py: threads غير محدودة، Origin prefix، batch validation | 8 slots وsocket timeout وHost/Origin ومخطط batch | test_http_validation |
| A08 | High | adult_filter.py/terms_v3.py: هوية وملابس وكلمات ملتبسة وحساب علم الفخر كصراحة | policy default جديد، استبعاد subset والفهرس | 7 حالات سياق؛ لم تتم مراجعة كل القواعد |
| A09 | Medium | content.js: polling وqueue غير محدودة وinnerText layout | queue محدودة وTreeWalker ودفعات | مراجعة كود؛ الأداء الكلي NOT RUN |
| A10 | High | media_scan.py: أخذ عينات animation/video ثم allow | رفض temporal في المسار الصارم | اختبار GIF؛ باقي الصيغ غير مختبرة |
| A11 | High | guardian.py: joblib.load بدون تحقق | opt-in trusted_local_model؛ لا signature بعد | مراجعة كود |
| A12 | Medium | tools/perf_probe.py: set_content بلا إثبات injection أو LCP | أداة microbenchmark مستقلة، وسم الأداة القديمة غير صالحة للقبول | 400 عينة لكل نسخة |
