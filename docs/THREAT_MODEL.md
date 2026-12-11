# Threat model — STRIDE موجز

الأصول: سلامة قرار العرض، إعدادات وقواعد ونماذج الحماية، الخصوصية، قابلية استخدام الموقع. الحدود: صفحة/DOM وCDN غير موثوقين؛ وسيط الإضافة؛ خادم loopback؛ المسؤول المحلي وجذر التوقيع. لا يفترض أن مالك النظام خصم يمكن منعه من إلغاء التثبيت.

|الخطر|الشدة|الضابط|الدليل/المتبقي|
|---|---|---|---|
|Spoofing — طلب موقع/Host مزيف|High|token وOrigin وHost وloopback|HTTP tests؛ صلاحيات مالك الجهاز خارج النطاق|
|Tampering — قاعدة/نموذج أو نتيجة قديمة|High|Ed25519، sequence، revision وpolicy_id|اختبارات تلاعب ورجوع؛ ثقة التخزين المحلي، نافذة heartbeat|
|Repudiation — ادعاء تحقق دون دليل|Medium|مصفوفة وقوائم نتائج وتحقق مستقل|لا سجل تدقيق غير قابل للإنكار|
|Information disclosure — محتوى خام|High|لا سجل خام؛ HMAC وcache محدود؛ لا استدلال خارجي|اختبارات سجل؛ ملفات مؤقتة قد تبقى عند crash|
|Denial of service — طابور/فك وسيط|High|حدود حجم/إطارات/وقت/تزامن|اختبارات budget؛ لا عزل عملية فك شامل أو اختبار ضغط كامل|
|Elevation — رسائل/إعدادات|High|sender/token؛ منع remote model code|PIN ضعيف أمام المالك، لا RBAC كامل|
|DOM reuse/hostile page|High|مراجعة واحتجاز CSS مبكر، canonical bytes|fixture Mock؛ علامات DOM قابلة للتلاعب، تسرب حقيقي غير مقاس|
|نموذج غائب/مضلل|High|unknown/HOLD، دمج أدلة إلزامية|اختبارات Mock؛ دقة العالم الحقيقي غير متحققة|
|Platform drift|High|adapter منفصل، article fallback على X|6 عقود واختبار DOM؛ تغطية live غير متحققة|
