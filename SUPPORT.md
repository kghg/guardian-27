# Getting help · طلب المساعدة

ابدأ [بدليل حل المشكلات](docs/troubleshooting.md). إذا حُجب محتوى سليم، اختر **False positive**. إذا مرّ محتوى كان يجب حجبه، اختر **False negative**. استخدم مثالًا مصطنعًا ولا ترسل سجل التصفح أو إعداداتك. للثغرات اتبع [سياسة الأمن](SECURITY.md).

1. Start with [troubleshooting](docs/troubleshooting.md) or [filtering reports](docs/false-positives.md). Check the [developer guide](docs/README.md), [limitations](docs/KNOWN_LIMITATIONS.md) and [large assets](LARGE_FILES.md). Identify the revision, browser, OS and rules-only or hybrid mode. The Rev N asset collection alone does not install Guardian.
2. For connection trouble check that the selected service is running, the installed extension ID is enrolled and Options uses the matching local token. Keep the token and configuration private. Report only success or the error category.
3. Search [existing issues](https://github.com/kghg/guardian-27/issues). For a new public issue choose a bug, false positive (safe content blocked), false negative (expected block missed), feature, documentation or translation. Include minimal synthetic steps and expected versus observed behavior. For example use weather.example and an invented query.
4. Omit real browsing URLs, private lists, personal paths, media, logs and credentials. For a security concern use [private reporting guidance](SECURITY.md). For participation concerns see [community conduct](CODE_OF_CONDUCT.md).

الدعم متاح لنسخة التطوير الحالية فقط، ولا يوجد وقت مضمون للرد.

Support covers only the current development revision on `main` and is asynchronous. There is no guaranteed response time. Please update the original issue with new synthetic evidence instead of opening duplicates.

## التجربة الاختيارية · Voluntary evaluation

يمكنك تقييم تعليمات التثبيت دون تشغيل البرنامج. اقرأ [خطة التجربة](docs/pilot.md) قبل مشاركة أي نتيجة. بلاغات GitHub العامة مرتبطة بحسابك.

Use the [pilot worksheet](docs/pilot.md) to report one synthetic session. For a reproducible setup problem choose [Bug report](https://github.com/kghg/guardian-27/issues/new?template=bug.yml). For unclear instructions choose [Documentation](https://github.com/kghg/guardian-27/issues/new?template=documentation.yml). See the [platform evidence](docs/project-review.md) before interpreting a result.
