# مصفوفة نطاق التغطية

|السطح|التنفيذ|حالة الإثبات|
|---|---|---|
|Reddit web desktop — post/comment/search containers|محول selectors وCSS|offline DOM Mock؛ live NOT RUN|
|X web desktop — tweet/user/trend/search/article fallback|محول selectors وCSS، علامة fallback|offline DOM Mock؛ live NOT RUN|
|النص العام خارج الوحدات المعروفة|قواعد URL بعد navigation، ليست كل النصوص|PARTIAL|
|صور img من CDN المصرح أو data|PNG canonical، revision|codec + Mock؛ classifier NOT RUN|
|GIF/WebP/APNG قصيرة|APNG canonical وكل الإطارات ضمن الحد|codec Mock؛ متصفح فعلي partial|
|فيديو MP4/WebM قصير CFR|canonical WebM؛ all decoded frames، صوت إن وجد|codec + offline DOM Mock؛ classifier/live NOT RUN|
|صوت WAV/OGG/FLAC/MP3 المدعوم|canonical WAV؛ speech+acoustic|codec + Mock؛ classifier/live NOT RUN|
|poster/track/تبديل source|احتجاز وإبطال، لا اعتماد track غير مفحوص|poster fixture؛ بقية السلوك partial|
|picture/srcset وخلفيات CSS وSVG وcanvas/object/embed|picture محتجز، inline background محتجز، canvas/object/embed محجوبة؛ CSS backgrounds/SVG قد تتسرب|PARTIAL/UNSUPPORTED|
|HLS/DASH/DRM/live/blob/srcObject|غير مدعوم؛ تقييد حيث يتحكم DOM|NOT RUN؛ لا ادعاء منع كامل|
|iframe/Shadow DOM|حقن frames المسموحة، shadow roots المكتشفة حتى سقف|PARTIAL؛ لا تغطية لكل الجذور والإطارات|
|تطبيقات الهاتف/iOS/Safari/متصفح آخر|خارج النطاق الحالي|N/A؛ ليست حماية جهاز|

7.0: مسار DNR لحجب تنقلات النطاقات المرفقة قبل الطلب، مشروط بتفعيل الإضافة ودعم Chrome؛ التحقق من القواعد فقط، لا اختبار إضافة مثبتة. انظر CROSS_PLATFORM.md للنطاق المستقبلي.
