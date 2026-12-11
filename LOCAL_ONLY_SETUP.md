# Guardian 6.0-alpha.1 — التجهيز المحلي والتحقق المستقل

هذه النسخة مصدر كامل للإصدار الحالي، ليست نظامًا مكتفيًا ذاتيًا أو إصدارًا إنتاجيًا. لا تعتمد على أداة تطوير بعينها.

## حدود الشبكة
- كل الاستدلال محلي. الإضافة ترسل البيانات إلى loopback فقط؛ المتصفح نفسه يستمر في الاتصال بمواقع التصفح.
- افتراضيًا لا طلبات CDN إضافية من broker. يمكن استخدام data URL وblob من نفس الأصل وcache-only من نفس الأصل إذا لا يوجد service worker مسيطر، ولا يوجد بديل خارجي تلقائي. هذا قد يحجب كثيرًا من وسائط Reddit/X الآمنة. خيار Publisher refetch في الإعدادات، إن سمح به المسؤول، يعيد تنزيل مورد من CDN الناشر المحدد دون cookies/referrer أو redirects؛ عنوان IP ومسار الطلب ومعلماته مرئية للناشر مثل أي طلب HTTPS. لا ترسل البايتات إلى خدمة ذكاء اصطناعي خارجية. لا يُعد الخيار ضمانًا ضد صفحة خصمة أو إضافة مخترقة.
- طبقة Python تمنع اتصالات Python غير loopback وDNS غير المحلي المشمولة بـaudit hook. `deploy/guardian.service` يقترح تقييد خروج الشبكة على Linux باستخدام systemd؛ يحتاج دعم cgroup/BPF وضبط المسارات، ولم يُختبر في هذه البيئة. الكود الأصلي native/subprocess/IPC ليس معزولًا بخطاف Python. تحقق بواسطة مراقبة الشبكة الفعلية وسياسات النظام. لا تنشر قبل التحقق.

## 1. تجهيز التبعيات منفصلًا
في جهاز تجهيز مخول ذي إنترنت، بنفس OS/معمارية/Python المستهدف، راجع التراخيص، ثم:
```
python -m pip download --only-binary=:all: --dest wheelhouse -r requirements.txt -r requirements-models.txt
python tools/verify_wheel.py wheelhouse/nudenet-3.4.2-py3-none-any.whl
```
PyPI الرسمي يؤكد أن 320n.onnx مرفق في حزمة NudeNet 3.4.2 (10.6 MB). سجل `manifests/nudenet-wheel.json` يطابق SHA-256 المنشورة. لم يُتم تنزيل wheel هنا؛ راجع مصدر وحقوق الأوزان مستقلًا. التبعيات الأخرى تحتاج تدقيقًا وتثبيتًا مقفلًا حسب المنصة؛ لا تعتبر wheelhouse قفلًا لسلسلة التوريد دون جرد بصمات ومراجعة.

انقل wheelhouse المعتمد إلى الجهاز المستهدف، ثبّت Python/FFmpeg/Tesseract وحزم اللغة من مصادر معتمدة، ثم:
```
python -m venv .venv
# activate according to OS, then:
python -m pip install --no-index --find-links wheelhouse -r requirements.txt -r requirements-models.txt
```
هذه الأوامر لتجهيز مرجعي، لم تختبر جميع التبعيات/أنظمة التشغيل هنا. قد تحتاج تخزينًا كبيرًا. لا اتصال تلقائي أثناء تشغيل الخادم.

## 2. تجهيز NudeNet وتوقيع النموذج
```
python tools/prepare_visual.py wheelhouse/nudenet-3.4.2-py3-none-any.whl models/visual --reviewed-license
python signed_updates.py keygen /secure/guardian.private /secure/guardian.public
python model_trust.py visual models/visual.manifest.json 1 /secure/guardian.private models/visual.signature.json
```
أنشئ مسارات آمنة مطلقة قبل التشغيل. استعمل مفاتيح الإدارة القائمة إن كانت موثوقة ولا تستبدلها. راجع ملفات النموذج والترخيص والبصمات قبل توقيع manifest. أداة التجهيز لا تثبت أو تشغل wheel، وتستخرج فقط المسار المتوقع للوزن، وتتحقق من بصمة wheel. لم تُختبر باستخدام wheel حقيقي؛ الاختبار الاصطناعي لا يكفي.

في `guardian_config.json` المحلي، اضبط `visual_model_dir` و`visual_manifest` و`visual_signature` و`model_manifest_public_key` و`model_state_dir` إلى المسارات المطلقة لملفاتك، وأبقِ `require_signed_models: true`. مفتاح التوقيع الخاص ليس جزءًا من الإعدادات أو الحزمة. النماذج الدلالية والصوتية: اتبع `docs/MODELS_AND_UPDATES.md`، بما فيه الحاجة إلى نموذج acoustic مناسب غير متوفر. يمكن نقل الأوزان بعد تجهيزها خارج الجهاز. لا توجد أوزان أو ملفات wheel داخل ZIP.

## 3. التشغيل والتحقق
```
python server.py guardian_config.json
python tools/smoke_models.py --config guardian_config.json --output reports/local-model-smoke.json
python tools/verify.py --browser --output reports/verification-latest.json
```
أداة smoke تستخدم استدلالًا محليًا فعليًا على بيانات محايدة عند توفر الأوزان، وتضع NOT RUN عند غيابها، ولا تدعي دقة النموذج. استخدم `tools/evaluate.py` مع بيانات تقييم محلية مستقلة ومصرح بها. اتبع `VALIDATION.md` لاختبارات المواقع والأجهزة والأداء والخصوصية. لا تخلط اختبارات Mock مع نتائج النموذج الفعلي. أعد تحميل التبويبات بعد تحديث السياسة/الخادم. لا تنقل مفاتيح أو سجل تصفح أو ملفات حساسة ضمن أي حزمة.
