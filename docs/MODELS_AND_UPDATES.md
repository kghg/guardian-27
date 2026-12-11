> تحديث 6.0: لتجهيز NudeNet وتفعيل وزن 320n الموقّع، اتبع `../LOCAL_ONLY_SETUP.md`؛ التعليمات الأقدم الخاصة بتثبيت NudeNet وحده لا تكفي.

# تجهيز النماذج والتحديثات

## المصادر المراجعة (2026-12-05)
- NudeNet 3.4.2: https://pypi.org/project/nudenet/3.4.2/ — بيانات PyPI: MIT ووزن 320n داخل الحزمة. سجل wheel URL وSHA-256 المنشور في `manifests/nudenet-wheel.json`. تنزيله لم ينجح هنا. تحقق من حقوق الأوزان ومدى ملاءمتها. استخدم `python -m pip download --no-deps --only-binary=:all: nudenet==3.4.2 -d wheels` ثم `python tools/verify_wheel.py wheels/nudenet-3.4.2-py3-none-any.whl` قبل التثبيت. المطابقة لا تثبت دقة النموذج أو تدقيق سلسلة التوريد بالكامل.
- NLI مرشح متعدد اللغات، MIT: https://huggingface.co/MoritzLaurer/mDeBERTa-v3-base-mnli-xnli/tree/704310ca0bb8eb15bca150fc1e11083cd423dd02. ملف safetensors موجود وفق صفحة المصدر. ليس مصنف محتوى جنسي متخصصًا؛ عتبات 0.65/0.85 للتصعيد و0.8/0.2 لعدم التصعيد تجريبية، غير معايرة. مقارنة بديل أخف مثل multilingual-MiniLMv2-L6-mnli-xnli مطلوبة قبل قبول الأداء. لا تدّعِ دعم لغة من بطاقة النموذج وحدها.
- STT مرشح Whisper tiny، MIT: https://huggingface.co/Systran/faster-whisper-tiny/tree/518d6e0b5a068b278f66842b17377f9523de5cd1. ليس تصنيفًا صوتيًا غير لفظي. 
- مصنف الصوت المتخصص: واجهة `LocalAcoustic` تعمل مع نموذج Transformers محلي single-label يدعم 16kHz وملفات safetensors وملف `guardian_audio_policy.json` داخل مجلد النموذج الموثق؛ يلزم نموذج مناسب مدرب وبيانات تحقق مستقلة لم تتوفر. لا تستبدله بمصنف أصوات عام وتعلن أن كل ما لم يصنف خطرًا آمن.

## تجهيز الأوزان (اتصال صريح من بيئة مخولة)
بعد مراجعة الرخص والمصادر وتثبيت التبعيات:
```
python tools/prepare_models.py semantic /absolute/path/models/semantic --allow-network --reviewed-license
python tools/prepare_models.py speech /absolute/path/models/speech --allow-network --reviewed-license
```
الأداة تطلب الملف المحدد بإصدار ثابت ولا تنزل كودًا تنفيذيًا من النموذج، وتحصر الملفات في قائمة. تتطلب مساحة تنزيل إضافية وذاكرة ووقتًا يتبع الجهاز. لم تنفذ هنا بسبب قيود الشبكة. لا تنشئ تفعيلًا تلقائيًا. ملف manifest الناتج جرد محلي؛ راجع البصمات والملفات مستقلًا قبل توقيعه. لأي نموذج آخر: `python tools/model_manifest.py DIRECTORY MANIFEST --name NAME --version REV --source URL --license LICENSE`.

## الثقة والتفعيل
في جهاز إدارة مخول:
```
python signed_updates.py keygen /secure/guardian.private /secure/guardian.public
python model_trust.py semantic /path/semantic.manifest.json 1 /secure/guardian.private /path/semantic.signature.json
python model_trust.py speech /path/speech.manifest.json 1 /secure/guardian.private /path/speech.signature.json
```
احتفظ بالمفتاح الخاص منفصلًا ولا تشاركه. اضبط المفاتيح `semantic_model_dir`, `semantic_manifest`, `semantic_signature`, `speech_model_dir`, `speech_manifest`, `speech_signature`, `model_manifest_public_key`, `model_state_dir` في `guardian_config.json` بمسارات مطلقة. `require_signed_models` و`semantic_required` افتراضيًا true. تحقق من أن /health يعرض semantic وspeech عند توفرهما. مسار acoustic مماثل (`acoustic_model_dir`,`acoustic_manifest`,`acoustic_signature`). ملف سياسة acoustic يلزم schema=1، model_version مطابقًا name@revision، validation_reference حقيقيًا، قوائم safe_labels/risk_labels/unknown_labels منفصلة تغطي كل أصناف النموذج، allow_threshold/block_threshold من تحقق مستقل. لا توجد أرقام افتراضية أو نموذج مدعى له. نجاح توقيع ملف لا يثبت دقة محتواه.

توقيع القواعد: جهز مجلدًا يحوي فقط blocklist.txt, blocklist_extra.txt, allowlist.txt, domains.txt, domains.seed.txt. `python signed_updates.py sign RELEASE 1 PRIVATE`; ثم `python signed_updates.py verify RELEASE PUBLIC`; ثم `python signed_updates.py activate RELEASE RULE_STATE PUBLIC`. اضبط `signed_rules_root` و`signed_rules_public_key`، وأعد تشغيل الخادم وإعادة تحميل التبويبات. ارفع sequence لكل إصدار. للرجوع إلى نسخة مراجعة أعد توقيعها برقم أعلى. الحالة المحلية والمفتاح العام جزء من جذر الثقة؛ لا حماية ضد مالك النظام. تفعيل inventory النموذج يحفظ أعلى sequence قبل إنشاء المصنف، فإذا فشل التحميل يحتاج إصدارًا مصححًا أو إعادة توقيع النسخة السابقة برقم أعلى. لا توجد آلية تبديل حزمة تطبيق+نموذج+قواعد ذرية كاملة ولا اختبار انقطاع كهرباء.
