# -*- coding: utf-8 -*-
"""
terms_v3.py - قوائم إضافية لفلتر المحتوى الإباحي للبالغين (تُدمج تلقائياً في adult_filter.py)

ملاحظات:
- المصطلحات هنا للمحتوى الجنسي للبالغين فقط. أي محتوى متعلق بالأطفال لا يُعالَج بالكلمات المفتاحية
  بل بقوائم التجزئة الرسمية (NCMEC / IWF / Google CSAI Match) وبالإبلاغ المباشر.
- كل مجموعة تُطبَّع (تشكيل/همزات/leet) تلقائياً عند التحميل.
"""

# --- تُحظر وحدها (كلمة كاملة) ---
ADULT_EXACT = {
    # إنجليزي عام
    "xxx", "porno", "pornography", "pornographic", "erotic", "erotica", "orgy", "orgies", "threesome",
    "foursome", "anal", "blowjobs", "handjobs", "titfuck", "titjob", "boobjob", "footjob", "cunnilingus",
    "fellatio", "cocksucker", "cocksucking", "cock", "pussy", "cunt", "dick pic", "dickpic", "nudes",
    "nude", "naked", "topless", "upskirt", "downblouse", "voyeur", "peeping", "hidden cam", "spycam",
    "revenge porn", "leaked nudes", "dilf", "bbw", "thicc", "boobs", "tits",
    "titfucking", "camwhore", "camwhores", "stripper", "striptease", "stripchat", "bongacams", "cam4",
    "livejasmin", "myfreecams", "jerkmate", "fansly", "manyvids", "clips4sale", "pornhd", "xtube",
    "tube8", "beeg", "tnaflix", "drtuber", "porntrex", "eporner", "sxyprn", "thisvid", "redgifs",
    "scrolller", "gloryhole", "glory hole", "squirt", "creampies", "cumshots",
    "bukkakes", "gangbangs", "deepthroating", "ahegao", "yaoi", "hentais", "ecchi", "futa", "incest", "bondage", "shibari", "kink", "kinky", "dommy", "findom", "financial domination",
    "paypig", "chastity cage", "ruined orgasm", "orgasm", "orgasms", "gooner", "gooners", "gooning", "coomer", "coom", "cumdump", "cumslut", "bimbo", "bimbos",
    "hotwives", "cuckolding", "cuckqueen", "cuckquean", "swingers", "sexcam", "sexchat", "sexy video",
    "kinks", "fetishes", "fetishist", "latex fetish", "foot fetish", "feet pics", "feetpics",
    "onlyfans leaks", "of leak", "of leaks", "fansly leaks", "nude leaks", "nudes leak", "leaked of",
    "slutty", "sluts", "whores", "bitch pics", "pornographic", "masturbating", "masturbator",
    "wanking", "wank", "jerking off", "jerk-off", "vibrator", "buttplug", "butt plug", "anal plug",
    "strapon", "strap on", "pegging", "bdsm", "dominatrix", "domme", "femdomme", "subbie", "submissive",
    "dominant mistress", "mistress", "slave training", "slave girl", "slave boy", "sex slave", "sexslave",
    "sissy training", "sissy hypno", "sissy caption", "sissy captions", "sissy maid", "sissy chastity",
    "sissy porn", "sissy slut", "sissy boy", "sissy boi", "sissybabe", "sissyfication", "sissyhypno",
    "feminized", "feminised", "femboy porn", "femboy hentai", "femboy sex", "femboy nsfw", "femboy cd",
    "crossdresser porn", "crossdressing porn", "trap porn", "tgirl porn", "shemale porn", "ladyboy porn",
    "trans porn", "transsexual", "transexual", "tranny", "trannies", "hermaphrodite", "newhalf",
    "sissy dating", "sissy date", "sissy hookup", "sissy cosplay", "sissy crossplay", "sissy crosplay",
    "femboy dating", "femboy hookup", "femboy cosplay", "femboy crossplay", "femboy crosplay",
    "femboy crossdress", "femboy crossdressing", "crossdress dating", "crossdress hookup",
    "crossdress cosplay", "crossdress crossplay", "crossdress crosplay", "cd dating",
    # عربي
    "كسي", "كسها", "كسك", "كسه", "زبه", "زبك", "طيزها", "طيزك", "بزازها", "بزازي",
    "نيكني", "نيكها", "نيكه", "ينيكها", "ينيكني", "ناك", "نايك", "نيكو", "منيوك", "منيوكه", "متناك",
    "متناكه", "شرموط", "شراميط", "شرموطه", "شرموطة", "عرص", "عرصه", "قحاب", "قحبه", "قحبة", "مومس",
    "عاهرات", "داعره", "فاجره", "فاجرة", "خول", "خولات", "منايك", "مناويك", "سكسي", "سكس",
    "سكسيه", "سكسية", "افلام سكس", "افلام نيك", "افلام اباحيه", "فيديوهات سكس", "فيديوهات نيك",
    "فيديو سكس", "فيديو نيك", "صور سكس", "صور نيك", "صور عاريه", "صور عارية", "عاريه", "عارية",
    "عاريات", "عراه", "تعري", "تعرّي", "رقص عاري", "رقص خليجي عاري", "ستربتيز", "ستريب تيز",
    "بنات عاريات", "بنات سكس", "نيك بنات", "نيك امهات", "نيك محارم", "سكس محارم", "سكس امهات",
    "سكس اخوات", "نيك اخت", "نيك الاخت", "سكس اجنبي", "سكس عربي", "سكس مصري", "سكس خليجي",
    "سكس سعودي", "سكس مغربي", "سكس جزائري", "سكس عراقي", "سكس سوري", "سكس لبناني", "سكس اردني",
    "سكس فلسطيني", "سكس تونسي", "سكس سوداني", "سكس يمني", "سكس كويتي", "سكس قطري", "سكس اماراتي",
    "سكس مترجم", "سكس حقيقي", "سكس منزلي", "سكس مسرب", "سكس ساخن", "سكس نار", "سكس ممحون",
    "ممحونات", "ممحونين", "هايجه", "هايج", "هيجان جنسي", "شهوانيه", "شهواني", "جنسي",
    "ممارسه الجنس", "ممارسة الجنس", "علاقه جنسيه", "اوضاع جنسيه", "اوضاع الجماع",
    "جماع", "مجامعه", "مضاجعه", "مضاجعة", "مهبل", "بظر", "حلمات", "نهود", "نهدين",
    "مؤخره عاريه", "ثدي عاري", "ثديين", "صدر عاري", "استمناء", "العاده السريه", "العادة السرية",
    "اشباع جنسي", "رعشه الجماع", "لبن زب", "مص زب", "مص كس", "لحس كس",
    "لزبيان", "ديوثه", "ديوثين", "سوينجرز", "تبادل زوجات", "تبادل الزوجات", "زوجات للتبادل",
    "زوجه خائنه", "زوجة خائنة", "خيانه زوجيه", "خيانة زوجية", "مواقع اباحيه", "مواقع سكس",
    "موقع سكس", "موقع نيك", "قنوات سكس", "قنوات اباحيه", "قنوات تيليجرام سكس", "جروب سكس",
    "جروبات سكس", "كروب سكس", "كروبات سكس", "سنابات سكس", "سنابات بنات", "سنابات مشاهير فاضحه",
    "تسريبات خاصه", "تسريبات اباحيه",
    "فيديو مسرب", "فيديوهات مسربه", "بنات تتعرى", "بنت تتعرى", "تتعرى", "تتعري", "مثير جنسيا", "جنس فموي", "جنس شرجي", "جنس جماعي", "جنس مع", "ممارسة جنسية",
    "كام سكس", "شات سكس", "شات جنسي", "دردشه جنسيه", "دردشة جنسية", "مكالمات جنسيه", "مكالمات سكس",
    "سكس شات", "سكس كام", "فيس سكس", "رقم بنات", "ارقام بنات", "ارقام بنات للتعارف", "ارقام عاهرات",
    "ارقام شراميط", "تعارف جنسي", "تعارف ساخن", "صديقه للجنس", "صديقة للجنس", "علاقات عابره",
    "علاقة عابرة", "ليله واحده", "ليلة واحدة", "محتوى للكبار", "محتوى 18", "مواد اباحيه", "مواد للكبار",
    "عبد جنسي", "عبد ذكر", "عبد انثى", "تدريب عبيد", "عبيد جنسيين", "سيد وعبد", "سيده وعبد",
    "سيسي", "سيسي بوي", "سيسي دبينج", "سيسي دايتنج", "سيسي كروس بلاي", "سيسي كروسبلاي",
    "سيسي كروس دريس", "سيسي كروسدريس", "فيمبوي", "فمبوي", "فيمبوي كروس بلاي", "فيمبوي كروس دريس",
    "فيمبوي كروسدريس", "كروس بلاي سيسي", "كروس دريس سيسي", "كروس دريس فيمبوي", "كروسدريسر",
    "كروس دريسر", "تي جيرلز", "ليدي بويز",
    # عربيزي / فرانكو
    "sex3", "sksy", "sexy3", "neek", "nayek", "nayk", "nyk", "n3k", "kos omak",
    "kosomak", "kos ommak", "ks omak", "zbi", "zebi", "zeby", "tiz", "tezi", "teezi",
    "bzaz", "bazaz", "sharmouta", "sharmota", "sharmoota", "charmouta", "charmota", "metnaka",
    "metnak", "mtnak", "mtnaka", "manyouk", "manyak", "manyaka", "mnyok", "mnyak", "kahba", "qahba",
    "ka7ba", "9a7ba", "a3rs", "3ars", "khawal", "5awal", "5wal", "momes", "mamhoon", "mamhona",
    "mamhoun", "mamhouna", "hayej", "hayeja", "7ayej", "dayouth", "dayoth", "dayyuth", "sa7a2", "sahaq", "shath", "shuzuz", "shozoz", "mithli", "mithliyeen", "mithlyeen",
}

# --- جذور تُطابق داخل أي كلمة (آمنة نسبياً: طويلة/غير ملتبسة) ---
STRONG_EXTRA = {
    "سيكس", "سيكسي", "سكسي",
    "pornhd", "pornpics", "pornstar", "porntube", "pornography", "xxxvideos", "xxnx", "xnxx", "xvideo",
    "xhamster", "xhamsterlive", "youporn", "redtube", "spankbang", "eporner", "tnaflix", "drtuber",
    "porntrex", "sxyprn", "thisvid", "redgifs", "scrolller", "fapello", "fapfolder", "fapomania",
    "coomer", "thothub", "thotsbay", "simpcity", "nudostar", "nudecelebs", "celebjihad",
    "motherless", "hqporner", "tube8", "stripchat", "bongacams", "livejasmin", "myfreecams",
    "camsoda", "jerkmate", "fansly", "manyvids", "clips4sale", "nhentai", "hentaihaven", "hanime",
    "hentaifox", "e-hentai", "exhentai", "rule34", "gelbooru", "realbooru", "e621",
    "bdsm", "femdom", "findom", "sissyhypno", "sissycaption", "sissytrain", "sissydating", "sissycd",
    "sissymaid", "sissyslut", "sissyboy", "sissyfication", "femboyporn", "femboyhentai", "femboysex",
    "femboynsfw", "femboydating", "femboycrossdress", "femboycd", "crossdresser", "crossdressing",
    "tgirlporn", "shemaleporn", "ladyboyporn", "tranny", "trannies", "newhalf", "nudify", "deepnude", "clothoff", "camgirl", "camwhore", "cumslut", "cumshot",
    "creampie", "bukkake", "gangbang", "blowjob", "handjob", "titfuck", "gloryhole", "orgasm",
    "سكس", "اباحي", "نودز", "شرموط", "منيوك", "متناك", "قحبه", "سيسي", "فيمبوي", "فمبوي", "كروسدريس",
    "كسمك", "كسامك", "كسختك", "كس اخت", "كساختك", "ممحون", "ممحونه",
}

# --- كلمات لها معانٍ بريئة: تحتاج مؤشراً آخر (سياق) ---
CONTEXT_EXTRA = {
    "ass", "bear", "bi", "dom", "dominant", "trap", "oral", "facial", "roleplay", "cum", "yuri",
    "crossplay", "crosplay", "cross play", "cosplay", "spank", "spanking", "stepmom", "stepsis", "stepbro", "stepdad", "lingerie", "panties", "thong", "moan", "moaning", "twerk", "twerking", "سيسي", "للكبار", }

# --- مصطلحات الهوية/الميول (يتحكم بها خيار identity في الإعدادات) ---
IDENTITY_TERMS = {
    "gay", "gays", "lesbian", "lesbians", "bisexual", "trans", "transgender", "queer", "homo",
    "homosexual", "homosexuality", "twink", "lgbt", "lgbtq", "lgbtq+", "lgbtqia", "pride month",
    "non binary", "nonbinary", "gender fluid", "genderfluid", "drag queen", "drag show",
    "مثلي", "مثليه", "مثليين", "مثليات", "مثليه", "شاذ", "شواذ", "شذوذ", "شذوذ جنسي", "سحاق",
    "سحاقيات", "لواط", "اللواط", "لوطي", "لوطيين", "ترانس", "متحول", "متحوله", "متحولين",
    "جندر", "ميول جنسيه", "الميول الجنسيه", }

# --- عبارات سياقية إضافية (تُحتسب نقطة واحدة) ---
CONTEXT_PHRASES_EXTRA = {
    "link in bio", "link in my bio", "dm for", "dm me", "dms open", "dms are open", "check my bio",
    "check my profile", "check my linktree", "check my pinned", "see pinned", "pinned tweet",
    "telegram link", "tele link", "join my telegram", "join my channel", "join my discord",
    "premium snap", "paid snap", "snap premium", "custom videos", "custom vids", "custom pics",
    "sell content", "selling content", "selling nudes", "selling pics", "selling vids", "tribute me", "send tribute", "18 plus", "18 and over", "over 18", "adults only", "adult content",
    "mature audiences", "not safe for work", "not for work", "open-minded", "no strings", "no strings attached", "discrete meet", "looking for fun",
    "looking for play", "looking to play", "party and play", "pnp", "chemsex",
    "رابط في البايو", "الرابط في البايو", "رابط في الوصف", "راسلني خاص", "راسلني على الخاص",
    "تواصل خاص", "تواصل واتس", "ارسل لي خاص", "ارسلي خاص", "خاص مفتوح", "الخاص مفتوح", "رابط التليجرام",
    "رابط تيليجرام", "قناه تيليجرام", "قناة تيليجرام", "كروب تيليجرام", "للتواصل خاص",
}

# --- أدوات/حيل التفادي (تنبيه فقط) ---
CIRCUMVENTION_WORDS_EXTRA = {
    "vpn", "vpns", "proxy", "proxies", "unblock", "unblocked", "bypass", "bypassing", "doh", "psiphon", "ultrasurf", "hotspot shield", "windscribe", "protonvpn", "nordvpn", "expressvpn",
    "1.1.1.1", "8.8.8.8", "etc hosts", "adblock bypass", "portable browser",
    "incognito", "inprivate", "private window", "private browsing", "guest mode", "devtools", "inspect element", "disable extension", "remove extension", "uninstall extension",
    "developer mode", "chrome flags", "edge flags", "firefox about config", "about:config",
    "كسر الحظر", "فك الحظر", "تخطي الحظر", "تجاوز الحظر", "تخطي الفلتر", "تجاوز الفلتر", "كسر الفلتر",
    "في بي ان", "فبن", "بروكسي", "تصفح خفي", "وضع التخفي", "ازاله الاضافه", "حذف الاضافه",
    "تعطيل الحمايه", "تعطيل الحماية", "تعطيل الفلتر", "الغاء الرقابه", "الغاء الرقابة", "رقابه ابويه",
}

# --- معززات: لا تُحتسب إلا إذا وُجد مؤشر آخر ---
MODIFIERS_EXTRA = {
    "maid", "caption", "captions", "hypno", "training", "snap", "snapchat", "kik", "telegram", "whatsapp",
    "private", "premium", "exclusive", "subscribe", "unlock", "unlocked", "teacher", "student", "uniform",
    "heels", "feet", "model", "models", "daddy", "mommy", "hot", "wet", "tease", "dance", "bikini",
    "خاص", "خاصه", "حصري", "حصريه", "بنات", "ارقام", "واتس", "سناب", "تيليجرام", "ساخن", "مثير", "تعارف",
}


# --- Rev O / O7: עברית (Hebrew) + عربيزي إضافي ---
# Hebrew: niqqud is stripped by normalize() (NFKD + Mn removal); one-letter prefixes (ו ה ב ל ש כ, up to two)
# are stripped in adult_filter._variants. Words with innocent senses go to CONTEXT (e.g. כוס = cup, זין = weapon).
HE_EXACT = {
    "פורנו", "פורנוגרפיה", "פורנוגרפי", "פורנוגרפית", "פורנוגרפיים", "סקס",
    "עירום", "ערומה", "ערומות", "ערומים", "חשפנית", "חשפניות", "חשפנות", "שרמוטה", "שרמוטות",
    "זיון", "זיונים", "לזיין", "מזדיין", "מזדיינת", "מזדיינים", "מזדיינות", "אוננות", "מאונן", "מאוננת", "אורגיה",
    "אורגיות", "הנטאי", "ציצים", "נערות ליווי", "נערת ליווי", "דירה דיסקרטית", "דירות דיסקרטיות", "בית בושת",
    "בתי בושת", "סרט כחול", "סרטים כחולים", "בובת מין", "בובות מין", "צעצועי מין",
}
HE_STRONG = {"פורנו"}
HE_CONTEXT = {"כוס", "זין", "שלישייה", "מציצה", "ליווי", "זנות", "חזה", "ישבן", "ערום", "מין", "דיסקרטי", "דיסקרטית",
              # סקסי/סקסית = גם "סקסי" (Saxon: אנגלו-סקסית); זונה = קללה/חדשות
              "סקסי", "סקסית", "סקסיות", "סקסיים", "זונה", "זונות"}
HE_MODIFIERS = {"חינם", "בשידור חי", "מצלמות", "תמונות", "סרטון", "סרטונים", "סרטי", "קטעי", "בנות", "חם", "חמה", "לוהט", "לוהטת"}
HE_CIRCUMVENTION = {"עקיפת חסימה", "לעקוף חסימה", "עקיפת סינון", "וי פי אן", "פרוקסי", "גלישה בסתר", "מצב גלישה בסתר",
                    "הסרת תוסף", "השבתת תוסף", "ביטול סינון", "בקרת הורים"}
AZ_EXACT_EXTRA = {
    "nekni", "neekni", "nikni", "nayka", "3arya", "3aryeh", "3ariya", "3arye", "aflam sex", "aflam seks", "film sex",
    "sex 3arabi", "sex 3araby", "sex arabi", "sharmoot", "sharmout", "sharmuta", "sharameet", "shrmota", "qa7ba",
    "kahbe", "kahbeh", "ka7ab", "9a7ab", "kusomak", "kus omak", "kus ummak", "kos ummak", "kosomk", "teezha",
    "manyouka", "manyook", "manyok", "mamhoona",
}
AZ_CONTEXT_EXTRA = {"zeb", "zbr", "teez"}
ADULT_EXACT |= HE_EXACT | AZ_EXACT_EXTRA
STRONG_EXTRA |= HE_STRONG
CONTEXT_EXTRA |= HE_CONTEXT | AZ_CONTEXT_EXTRA
MODIFIERS_EXTRA |= HE_MODIFIERS
CIRCUMVENTION_WORDS_EXTRA |= HE_CIRCUMVENTION
