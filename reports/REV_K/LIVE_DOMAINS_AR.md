# Guardian Rev K / بَصَر Rev K — البث المحلي وتفعيل النطاقات
7 ديسمبر 2026. مرشح تطوير؛ ليس اعتماد إنتاج نهائي.

## المرجع
Guardian Rev J (672 ملفاً) وبَصَر Rev I (397 ملفاً). تحقق SHA-256 لكل ملف قبل التغيير، ولم نعدل المرجع. لم نرفع إلى GitHub.

## البث
Guardian: صفحة extension/live.html مستقلة عن صفحة الموقع، live_protocol.js وlive.js، وبوابة رسائل مقيدة بعنوان صفحة الإضافة في background.js، تستعمل checkMedia ومسار /check/video المشفر الموجود. مصدر loopback صريح فقط http://127.0.0.1:PORT/live.json. manifest محدود 16 KiB، 16 مقطعاً، معرف جلسة 32 hex، تسلسل متصل، SHA256 لكل مقطع، MP4/WebM مستقل <=4 MiB. رفض تبديل المصدر/الفجوة/تغيير المقطع السابق/الرد غير المعتمد، لا عرض المصدر الخام؛ إخراج WebM canonical من قرار allow، جميع الإطارات، الصوت verified/absent/canonical-silence، policy_id مطابق. يستخدم إعدادات الفحص الموجودة بما فيها silent_video إن اختاره المالك. لا استثناء من تصنيف الصوت. توقف عند تغيّر الإعدادات، فقد الخادم، فشل القراءة أو المهلة. فحص health قبل العرض ودورياً أثناءه؛ ليس منعاً ذرياً لكل تغيير.
tools/live_publisher.py يقدم ملفات منتج محلي موثوق من مجلد خاص؛ لا يجلب مواقع ولا يحول HLS/DASH. لا يثبت PTS من demuxer أو استمرارية التوقيت الأصلية؛ BoundAVSession لم يُدمج مباشرة. لا يدعم بث Reddit/X/YouTube الأصلي أو DRM أو WebRTC أو MediaSource غير القابل للفحص، ولا يضمن بثاً دون فجوات أو زمن تأخير معين. بَصَر يبقي الفيديو/الصوت غير المفحوص محجوباً؛ لا native iOS/AVFoundation bridge مكتمل.

## النطاقات
طلب المالك التفعيل: Guardian manifest يعلن adult_expansion_candidate enabled=true ويطلب تفعيله عند startup/install، DEFAULT_CONFIG domain_expansion_enabled=True للتهيئة الجديدة؛ ملف إعداد قديم يحتوي false يبقى بحاجة لتعديل مصرح به. بَصَر policy.js domainExpansion=true. لا تغيير لقائمة الكلمات أو قواعد البحث أو مدد الإيقاف أو النماذج أو قائمة البذور. 216853 نطاقاً، 434 قاعدة main_frame/sub_frame متطابقة. SHA256 7f860e63970a49e7e38f3814d681da3bb4906e2fb541276004e48daf49d46927. فحص libpsl صفر suffix عام؛ صفر تعارض مع 21 نطاقاً محمياً (بما في ذلك آباء وأبناء النطاق)، و57 اسماً مشتركاً حرفياً مع بذور Guardian. ليس تقييم تصنيف مستقل. مصدر ShadowWhisperer العام يصف قائمة Adult وترخيص Unlicense، ولم نستطع جلب RAW بسبب DNS أو تثبيت commit التاريخي للملف الأصلي؛ StevenBlack يذكر مصادر porn متعددة، لم تتوفر بيانات قابلة للمقارنة بالكامل هنا. لم نزر نطاقات القائمة. التفعيل هنا تجريبي بطلب المالك وليس شهادة تصنيف؛ قد يحجب خدمات سليمة. لا نشر/تثبيت فعلي، لا اعتماد DNR installed/Safari. يمكن للمالك المخول العودة إلى النسخة المرجعية عند مشكلة مع مراعاة أن ملف الإعداد والإضافة يحتاجان تحديثاً متسقاً.
تم فصل bounded_file.py عن signed_updates ليعمل الوضع rules-only دون site packages، واحتفظنا بمجموعة النطاقات الموسعة immutable مشتركة داخل العملية بعد فحص hash لكل تحميل، مع مجموعة بذور منفصلة. WorkerPolicy يراقب هوية ملف النطاقات عند تفعيله.

## الاختبارات الفعلية
Guardian Python 187/187 (49.474s)، 23 مجموعة JavaScript في الجولة الكاملة ثم اختبار broker إضافي ناجح (24 إجمالاً). بَصَر Node 55/55. تدقيق بنية النطاقات نجح في المشروعين. اختبار broker يستخدم API وهمية، وليس تثبيت الإضافة. اختبار Chromium المحلي تعذر بسبب ERR_BLOCKED_BY_ADMINISTRATOR، لم نتجاوز القيود. خطأ أولي في fixture (متغير http) صحح؛ بعد ذلك ظهر منع المتصفح. جولة Python أولى تضررت من startup hook خارج المشروع وأوقفت، جولة نظيفة 185/187 بسبب import cryptography في rules-only عند التفعيل، أصلحناه ثم نجحت 187/187. لم نعد اختبار النموذج الحقيقي أو عزل النواة في هذه الجولة. لا تصنيف مستقل أو نجاح playback مثبت. ملفات السجلات محفوظة.

## تشغيل مصدر البث التجريبي
المنتج المحلي الموثوق يكتب ملفات مستقلة segments/0.webm أو segments/0.mp4 ...، ويكتب live.json ذرياً بعد اكتمال الملفات. بنية manifest: {"version":1,"session":"32 lowercase hex digits","ended":false,"segments":[{"sequence":0,"mime":"video/webm","sha256":"64 lowercase hex digits"}]}. لا مسارات أو URL داخل manifest. يجب أن تكون الملفات ثابتة بعد نشرها، والنافذة متصلة لا تتجاوز 16 مقطعاً. لا يقرأ المشغل بيانات كاميرا أو ميكروفون أو ملفات المستخدم تلقائياً.
على Linux: python3 tools/live_publisher.py /path/to/producer-dir --origin chrome-extension://EXACT_EXTENSION_ID --port 8766
فعّل local-ai وخادم Guardian المحلي الموثوق، افتح خيارات الإضافة ثم مشغل البث المحلي؛ أدخل http://127.0.0.1:8766/live.json. هذا مرشح يحتاج اختبار installed browser؛ لا تستخدمه كحماية معتمدة حتى ذلك الحين.

المصادر العامة:
https://github.com/ShadowWhisperer/BlockLists
https://github.com/StevenBlack/hosts/blob/master/alternates/porn-only/readme.md
https://developer.chrome.com/docs/extensions/reference/api/declarativeNetRequest
