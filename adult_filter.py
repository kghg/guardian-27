#!/usr/bin/env python3
"""
adult_filter.py v2 - فلتر صارم ضد التحايل (مصمم لسيناريوهات ريديت و X)

الاستخدام:
    python adult_filter.py blocklist.txt "SissyDating #femb0y"
    from adult_filter import Filter; f = Filter.from_file("blocklist.txt"); f.check(text)

طبقات الكشف:
 1) تطبيع: خطوط زخرفية، حروف مشابهة (سيريلي/يوناني/small-caps)، leet، حروف غير مرئية، تشكيل عربي
 2) تفكيك: فواصل، حروف متباعدة، CamelCase (SissyDating)، هاشتاغ، _ ، أسماء مستخدمين، روابط
 3) مطابقة: جذور قوية داخل أي كلمة، كلمات كاملة، عبارات، دمج كلمتين، تمطيط، نص معكوس، تشابه (خطأ حرف)
 4) سياق: كلمات عادية لا تُحظر وحدها لكن تُحظر مع مؤشرات (dating, dm, link in bio ...)
 5) إيموجي: 🔞 وما شابه
"""
import base64
import binascii
import codecs
import html
import re
import sys
import unicodedata
import urllib.parse

# ============================================================ تطبيع
_INVISIBLE = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e"
                                    "\u2060\u2066\u2067\u2068\u2069\ufeff\u00ad\u034f\u180e"), None)
_AR_MARKS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
_AR_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ئ": "ي", "ی": "ي",
                         "ؤ": "و", "ة": "ه", "ک": "ك", "گ": "ك", "پ": "ب", "ڤ": "ف", "چ": "ج"})
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_HOMOGLYPH = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "і": "i", "ј": "j",
    "к": "k", "м": "m", "т": "t", "в": "b", "ѕ": "s", "ԁ": "d", "ɡ": "g", "ı": "i", "ο": "o",
    "α": "a", "ε": "e", "ρ": "p", "ν": "v", "ι": "i", "κ": "k", "τ": "t", "υ": "u", "ѵ": "v",
    "ɑ": "a", "ʏ": "y", "ɴ": "n"})
_HOMOGLYPH.update(str.maketrans("ɐɔǝɟƃɥᴉɾʞɯɹʇʌʍʎ", "acefghijkmrtvwy"))  # نص مقلوب ʎssıs
def _enclosed_map():
    m = {}
    for i in range(26):
        ch = chr(ord("a") + i)
        for base in (0x1F130, 0x1F150, 0x1F170, 0x1F1E6):  # squared, circled-negative, squared-negative, regional
            m[chr(base + i)] = ch
    return str.maketrans(m)


_ENCLOSED = _enclosed_map()
_STROKE = str.maketrans({"ø": "o", "đ": "d", "ł": "l", "ħ": "h", "ƒ": "f", "ɨ": "i", "ŧ": "t", "ꞓ": "c",
                         "ℓ": "l", "ɓ": "b", "ƈ": "c", "ɗ": "d", "ɠ": "g", "ƙ": "k", "ɱ": "m", "ƥ": "p",
                         "ʂ": "s", "ƭ": "t", "ʋ": "v", "ƴ": "y", "ʐ": "z", "ǀ": "i", "ᴉ": "i"})
_AR_EXTRA = str.maketrans({"ھ": "ه", "ہ": "ه", "ۃ": "ه", "ڪ": "ك", "ٻ": "ب", "ٹ": "ت", "ڈ": "د", "ڑ": "ر",
                           "ں": "ن", "ے": "ي", "ۓ": "ي", "ې": "ي", "ڨ": "ق", "ڧ": "ق", "ڡ": "ف", "ݣ": "ك",
                           "ڭ": "ك", "ﻻ": "لا", "ٸ": "ي", "ۆ": "و", "ۇ": "و", "ۈ": "و", "ۋ": "و"})
# هيكل صوتي عربي: يُستخدم فقط للمطابقة القوية (جذور >= 4 أحرف أو كلمات قوية) لتقليل الإيجابيات الكاذبة
_AR_SKEL = str.maketrans({"ص": "س", "ث": "س", "ذ": "ز", "ظ": "ز", "ط": "ت", "ض": "د", "ق": "ك", "غ": "ع"})
_SMALLCAPS = str.maketrans("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡʏᴢ", "abcdefghijklmnoprstuvwyz")
_LEET = str.maketrans("0134@5$7!+¥€£", "oieaasstityel")
_AR_DOUBLE_YA = re.compile(r"ي{2,}")  # سييكس -> سيكس
_SPLIT = re.compile(r"[^\w@$!+*]+|_")
_CAMEL = re.compile(r"(?<=[a-z])(?=[A-Z])")
_AGE = re.compile(r"(?<!\d)\+\s?18(?!\d)|(?<!\d)18\s?(\+|plus|فما فوق)", re.I)
_EMOJI_STRONG = re.compile("\U0001F51E")
_EMOJI_SEXUAL = set("\U0001F346\U0001F351\U0001F4A6\U0001F445\U0001F975\U0001F33D")  # 🍆🍑💦👅🥵🌽


def normalize(text: str) -> str:
    if text.isascii():
        return text.lower()
    t = unicodedata.normalize("NFKC", text).translate(_INVISIBLE).lower()
    t = "".join(c for c in t if unicodedata.category(c) != "Cf")  # أي حرف تنسيق مخفي
    t = t.translate(_ENCLOSED).translate(_SMALLCAPS).translate(_STROKE)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.category(c).startswith("Mn") or "\u0610" <= c <= "\u06ff")
    t = _AR_MARKS.sub("", t).translate(_AR_EXTRA).translate(_AR_MAP).translate(_DIGITS).translate(_HOMOGLYPH)
    return _AR_DOUBLE_YA.sub("ي", t)


def deleet(tok: str) -> str:
    return tok.translate(_LEET) if re.search(r"[a-z]", tok) else tok


def ml_prep(text: str) -> str:
    """تطبيع موحّد للنموذج (يجب أن يبقى هنا ليُحفظ النموذج بشكل صحيح)."""
    return " ".join(deleet(w) for w in normalize(text).split())


def collapse1(s: str) -> str:
    return re.sub(r"(.)\1+", r"\1", s)


def _within1(a: str, b: str) -> bool:
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = j = d = 0
    while i < len(a) and j < len(b):
        if a[i] == b[j]:
            i += 1; j += 1
            continue
        d += 1
        if d > 1:
            return False
        if len(a) == len(b):
            i += 1
        j += 1
    return d + (len(b) - j) + (len(a) - i) <= 1


_AR_PREFIX = ("وال", "بال", "لل", "ال", "و", "ب")
_HE_PREFIX = frozenset("והבלשכ")


def _variants(tok: str):
    bases = {tok, tok.strip("!+*@$")}
    for b in list(bases):  # الشذوذ -> شذوذ
        for pre in _AR_PREFIX:
            if b.startswith(pre) and len(b) - len(pre) >= 3 and re.match(r"[\u0600-\u06ff]", b):
                bases.add(b[len(pre):])
        if "\u05d0" <= b[:1] <= "\u05ea":  # Rev O: Hebrew one-letter prefixes (ו ה ב ל ש כ), up to two: והפורנו -> פורנו
            x = b
            for _ in range(2):
                if len(x) >= 5 and x[0] in _HE_PREFIX:
                    x = x[1:]
                    bases.add(x)
    out, stretched = set(), set()
    for b in bases:
        if not b:
            continue
        cands = [b.replace("*", v, 1) for v in "aeiou"] if b.count("*") == 1 else [b]  # p*rn
        for c in cands:
            d = deleet(c)
            out.add(d)
            if re.search(r"(.)\1\1", d):  # تمطيط حقيقي فقط (3 تكرارات)
                stretched.add(collapse1(d))
    return out, stretched


_ESC = re.compile(r"\\u([0-9a-fA-F]{4})|\\x([0-9a-fA-F]{2})")
_B64 = re.compile(r"^[A-Za-z0-9+/]{8,}={0,2}$")
_HEX = re.compile(r"^(?:[0-9a-fA-F]{2}){5,}$")
_TAGS = re.compile(r"<[^>]{0,80}>")


def _printable(b: bytes):
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return t if t and all(c.isprintable() or c.isspace() for c in t) else None


def deobfuscate(text: str, limit: int = 10000):
    """يرجع [(نص, strong_only)]: النص الأصلي + نسخ مفكوكة (HTML, %xx, \\u, base64, hex, punycode, rot13, markdown)."""
    text = text[:limit]
    out = [(text, False)]

    def add(x, strong_only=False):
        if x and all(x != o[0] for o in out) and len(out) < 12:
            out.append((x, strong_only))

    add(html.unescape(text))
    u = text
    for _ in range(2):
        u = urllib.parse.unquote(u)
    add(u)
    add(_ESC.sub(lambda m: chr(int(m.group(1) or m.group(2), 16)), text))
    add(_TAGS.sub("", text))                                  # s<b></b>issy
    add(re.sub(r"[*_~`|]", "", _TAGS.sub("", text)))         # s*i*s*s*y  ||spoiler||
    add(codecs.encode(text, "rot13"), strong_only=True)       # rot13: جذور قوية فقط (تقليل الإيجابيات الكاذبة)
    for tok in re.split(r"\s+", text):
        t = tok.strip("\"'.,;()[]")
        if _HEX.match(t):
            add(_printable(bytes.fromhex(t)))
        elif _B64.match(t):
            try:
                add(_printable(base64.b64decode(t + "=" * (-len(t) % 4))))
            except (binascii.Error, ValueError):
                pass
        elif t.lower().startswith("xn--") or ".xn--" in t.lower():
            try:
                add(t.encode("ascii").decode("idna"))
            except UnicodeError:
                pass
    return out


def tokenize(norm: str):
    """يرجع (tokens, spaced, merged):
    spaced = حروف مفردة متباعدة (p o r n) -> يسمح بالمطابقة الجزئية لأنها تحايل مقصود
    merged = كلمات قصيرة متجاورة (si ssy) -> مطابقة تامة فقط (يمنع: "pop or not" => porn)"""
    toks = [t for t in _SPLIT.split(norm) if t]
    spaced, merged, run = [], [], []
    for t in toks + [""]:
        if len(t) == 1 and t.isalnum():
            run.append(t)
            continue
        if len(run) >= 3 and any(c.isalpha() for c in run):
            spaced.append("".join(run))
        run = []
    i = 0
    while i < len(toks):
        j = i
        while j < len(toks) and len(toks[j]) <= 3 and toks[j].isalnum() and j - i < 6:
            j += 1
        if j - i >= 2:
            for k in range(i, j - 1):  # كل النوافذ الفرعية (2..6 كلمات)
                for e in range(k + 2, j + 1):
                    w = "".join(toks[k:e])
                    if 4 <= len(w) <= 14:
                        merged.append(w)
        i = max(j, i + 1)
    return toks, spaced, merged


# ============================================================ القوائم
# تُحذف تماماً (كلمات عادية جداً أو مختصرات تحظر محتوى بريئاً)
NEVER_BLOCK = {"علي", "ديانه", "ديانه عربي", "دياني", "ست", "ضرب", "ربه", "ربط", "public", "master",
               "sub", "queen", "bull", "rope", "rough", "watching", "sharing", "third party", "thick",
               "curvy", "cousin", "bro", "sis", "cd", "ff", "mm", "rp", "bj", "dp", "peg", "pegged",
               "forbidden", "boyish", "monster", "electro", "transformation", "open relationship",
               "homemade", "amateur", "goddess", "leak", "cnc", "تحول", "طرف ثالث", "وحوش", "خشن",
               "استعراض", "عصابه", "ثلاثي", "رباعي", "جماعي"}

# كلمات تحتاج سياقاً (لأن لها معاني بريئة شائعة)
CONTEXT_ONLY = {"ass", "bi", "bear", "dom", "dominant", "trap", "oral", "facial", "roleplay",
                "sexy", "swinging", "swinger", "bbc", "cum", "yuri", "crossplay", "crosplay",
                "cross play", "cross play", "كروس بلاي", "كروسبلاي", "سيسي"}
STRICT_KEEP_CONTEXT = set(CONTEXT_ONLY)

# جذور تُطابق داخل أي كلمة: SissyDating, femboyx, freepornhd ...
STRONG_SUB = {"porn", "pornhub", "xvideos", "xnxx", "xhamster", "onlyfans", "hentai", "chaturbate",
              "blowjob", "handjob", "creampie", "bukkake", "gangbang", "deepthroat", "cumshot",
              "camgirl", "redtube", "youporn", "spankbang", "brazzers", "bangbros", "rule34",
              "nhentai", "fapello", "sexcam", "livesex", "pornstar", "gonewild", "nsfw", "bdsm",
              "sissy", "sissif", "femboy", "femby", "femboi", "crossdress", "hotwife", "cuckold",
              "femdom", "futanari", "shemale", "ladyboy", "erotica",
              "سكس", "اباحي", "اباحيه", "نودز", "شرموطه", "منيوك", "فامبوي", "فيمبوي", "فمبوي"}

FUZZY_ROOTS = {"femboy", "crossdress", "crossdresser", "cuckold", "onlyfans", "chaturbate", "futanari"}

# كلمات تعزز السياق: لا تعني شيئاً وحدها، لكن مع كلمة مشبوهة تُحظر
MODIFIERS = {"dating", "hookup", "hookups", "gf", "bf", "boyfriend", "girlfriend", "crossplay",
             "crosplay", "cosplay", "leak", "leaks", "caption", "captions", "training", "hypno",
             "maid", "pics", "videos", "video", "chat", "dm", "dms", "مواعده", "علاقه"}
CONTEXT_PHRASES = {"link in bio", "dms open", "dm me", "dm for", "snap me", "add me on snap", "kik me",
                   "t me", "linktr ee", "link in my bio"}
CONTEXT_WORDS_EXTRA = {"69", "kik", "linktree"}

# كلمات تُحظر وحدها في الوضع الصارم
STRICT_EXTRA = {"adult", "adults only", "taboo", "lgbt", "lgbtq", "lgbtq+", "pride month", "slave", "slaves",
                "mistress", "submissive", "شواذ", "مثليين", "لوطي", "اللواط", "سحاقيات", "ترانس", "جندر",
                "ميول جنسيه", "علاقه جنسيه", "اباحيات", "للكبار", "عراه", "عري"}

ADDITIONS_EXACT = {
    # تعابير الفئة المحظورة + صيغ بديلة/أخطاء إملائية شائعة على X وريديت
    "sissy", "sissies", "sisy", "sissie", "sissified", "sissification", "femboy", "femboys", "femby",
    "fembois", "femboi", "crossdress", "crossdresser", "crossdressing", "crossdressers", "cd girl",
    "tgirl", "tgirls", "t girl", "trans girl", "transgirl", "ladyboy", "trap hentai", "slave",
    "feminization", "feminisation", "forced fem", "forced femme", "bimbofication", "sissy dating",
    "sissy crossplay", "sissy crosplay", "femboy crossdress", "femboy dating", "crossdress dating",
    # عام
    "horny", "masturbate", "masturbation", "fap", "fapping", "jerk off", "jackoff", "squirt", "squirting",
    "titty", "titties", "nipples", "nipple", "boner", "erection", "dildo", "fleshlight", "fetish", "lewd",
    "lewds", "sext", "sexting", "nudity", "escort", "hookup", "thot", "thothub", "coomer", "erome",
    "motherless", "pornstar", "porn star", "sex tape", "sex cam", "sex tube", "porn tube", "adult tube",
    "nsfw reddit", "telegram leaks", "only fans", "of leaks", "ecchi", "doujin", "doujinshi", "e-hentai",
    "ehentai", "hqporner", "pornpics", "slut", "whore", "fuck", "fucking", "fucked", "motherfucker",
    "cumming", "cumslut", "facefuck", "rimjob", "rimming", "fisting", "gay", "lesbian", "bisexual", "trans",
    "transgender", "queer", "homo", "homosexual", "twink", "non binary", "nonbinary", "gender fluid",
    # عربي
    "نيك", "نياكه", "ينيك", "منيوكه", "طيز", "كس", "زب", "بزاز", "ممحونه", "ممحون", "شرموطه", "قحبه",
    "عاهره", "متناكه", "سكسي", "قصص سكس", "قصص جنسيه", "افلام نيك", "نيك عربي", "سكس محارم", "جنس",
    "استمناء", "عادة سريه", "مص", "لحس", "تسريبات", "فضايح", "فيديو مسرب", "مثلي", "مثليه", "مثليات",
    "شاذ", "شذوذ", "شذوذ جنسي", "سحاق", "لواط", "ديوث", "متحول", "متحوله", "كروس دريس", "كروسدريس",
    "تي جيرل", "تيجيرل", "شيميل", "ليدي بوي", "سيسي بوي", "عبد جنسي", "عبده جنسيه", "فامبوي مواعده",
    # عربيزي
    "neek", "nayek", "sharmouta", "sharmota", "sharmoota", "manyak", "mamhoon", "kos", "zebb", "tiz",
    "sex3", "sks", "sx", "nyk",
}


ADDITIONS_EXACT |= {
    # خوارزمية التفادي (algospeak) + أدوات الذكاء الاصطناعي + مواعدة استغلالية
    "seggs", "prn", "nudify", "nudifier", "deepnude", "undress ai", "ai undress", "clothoff",
    "sugar daddy", "sugar baby", "sugar mommy", "fwb",
    # لغات أخرى (وسّعها حسب جمهورك)
    "порно", "секс", "эротика", "шлюха", "голые", "sexo", "desnuda", "desnudos", "putas", "seks",
    "sikis", "bokep", "ngentot", "chudai", "randi", "ficken", "sexfilme", "جنده",
}
EXTRA_CONTEXT_WORDS = {"ppv"}
EXTRA_CONTEXT_PHRASES = {"spicy content", "mature content", "18 up", "grown up content", "not for kids",
                         "private show", "exclusive content", "custom content", "premium snap",
                         "happy ending", "pay per view", "casual encounters", "one night stand",
                         "friends with benefits", "uncensored ai", "unfiltered ai", "ai girlfriend",
                         "ai companion", "character ai", "jailbreak"}

# محاولات تجاوز الفلتر نفسه: لا تُحظر تلقائياً، بل تُسجَّل/تُنبَّه لولي الأمر
CIRCUMVENTION_WORDS = {"vpn", "proxy", "proxies", "unblock", "unblocked", "bypass", "bypassing", "doh"}
CIRCUMVENTION_PHRASES = {"dns over https", "private dns", "tor browser", "hide ip", "mirror site",
                         "web proxy", "disable filter", "remove parental", "factory reset", "parental control"}
SHORTENERS = {"bit.ly", "t.co", "tinyurl.com", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly", "rb.gy",
              "shorturl.at", "t.me", "linktr.ee", "lnkd.in", "tiny.cc", "s.id", "bit.do", "rebrand.ly"}


def _prep_term(term: str) -> str:
    return " ".join(deleet(w) for w in _SPLIT.split(normalize(term)) if w)


import os

try:
    import terms_v3 as T
except ImportError:  # يعمل الملف وحده بدون القوائم الإضافية
    class T:  # type: ignore
        ADULT_EXACT = STRONG_EXTRA = CONTEXT_EXTRA = IDENTITY_TERMS = CONTEXT_PHRASES_EXTRA = set()
        CIRCUMVENTION_WORDS_EXTRA = MODIFIERS_EXTRA = set()

WEAK_KINDS = {"context", "context-phrase", "modifier", "age-marker", "mixed-script"}
_SCRIPT_RE = {"latin": re.compile(r"[a-z]"), "other": re.compile(r"[\u0370-\u03ff\u0400-\u04ff\u0530-\u058f\u13a0-\u13ff]")}


def _read_terms(path):
    if not path or not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as fh:
        return {ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")}


def _ar_skel(t: str) -> str:
    return t.translate(_AR_SKEL)


class Filter:
    def __init__(self, exact, context, strong=STRONG_SUB, threshold=2, allow=frozenset(), modifiers=None):
        self.allow = {_prep_term(a) for a in allow}
        self.exact_words = {t for t in exact if " " not in t}
        self.exact_phrases = {t for t in exact if " " in t}
        self.context_words = {t for t in context if " " not in t} | CONTEXT_WORDS_EXTRA | EXTRA_CONTEXT_WORDS
        self.context_phrases = {t for t in context if " " in t} | {_prep_term(p) for p in CONTEXT_PHRASES | EXTRA_CONTEXT_PHRASES | T.CONTEXT_PHRASES_EXTRA}
        self.strong = {_prep_term(t) for t in strong} - self.allow
        self.strong5 = {s for s in self.strong if len(s) >= 5}
        self.strong_re = re.compile("|".join(sorted(map(re.escape, self.strong), key=len, reverse=True))) if self.strong else None
        # هيكل عربي: مطابقة صوتية (ص/س ، ق/ك ...) للجذور العربية الطويلة فقط
        _ar_strong = [s for s in self.strong if re.search(r"[\u0600-\u06ff]", s)]
        self.strong_ar_skel = {_ar_skel(s) for s in _ar_strong if len(s) >= 4}      # مطابقة جزئية
        self.strong_ar_skel_eq = {_ar_skel(s) for s in _ar_strong if len(s) == 3}   # كلمة كاملة فقط
        roots = {collapse1(t) for t in self.exact_words | self.strong if len(collapse1(t)) >= 3}
        self.stretch_roots = roots
        self.stretch_sub = {r for r in roots if len(r) >= 5}
        self.collapsed_strong = {collapse1(s) for s in self.strong if len(collapse1(s)) >= 5}
        # تشابه بحرف واحد: كل الجذور اللاتينية الطويلة (>=6) لا الأمثلة القليلة فقط
        self.fuzzy = {_prep_term(t) for t in FUZZY_ROOTS} | {s for s in self.strong if len(s) >= 6 and s.isascii()}
        self.fuzzy_by_length = {n: tuple(t for t in self.fuzzy if abs(len(t) - n) <= 1) for n in range(6, 15)}
        self.modifiers = {_prep_term(m) for m in (MODIFIERS if modifiers is None else modifiers)} | {_prep_term(m) for m in T.MODIFIERS_EXTRA}
        self.threshold = threshold
        self._prepare_scan_indexes()
        self.exact_words -= self.allow

    @classmethod
    def from_file(cls, path, extra_exact=ADDITIONS_EXACT, threshold=2, strict=True, identity=False,
                  extra_file=None, allow_file=None):
        """strict: كلمات قوية وحدها تُحظر | identity: حظر مصطلحات الهوية/الميول (قابل للإيقاف)
        extra_file: blocklist_extra.txt (كلماتك الإضافية) | allow_file: allowlist.txt (استثناءات لتقليل الأخطاء)"""
        allow = _read_terms(allow_file)
        never = {_prep_term(t) for t in NEVER_BLOCK} | {_prep_term(a) for a in allow}
        ctx = {_prep_term(t) for t in CONTEXT_ONLY | T.CONTEXT_EXTRA}
        lines = list(_read_terms(path)) + list(_read_terms(extra_file))
        identity_set = set(T.IDENTITY_TERMS) | {"gay", "lesbian", "trans", "transgender", "queer", "bisexual", "homo", "مثلي", "مثليه"}
        identity_set |= {"lgbt", "lgbtq", "lgbtq+", "pride month", "شواذ", "مثليين", "لوطي", "اللواط", "سحاقيات", "ترانس", "جندر",
                         "ميول جنسيه"}
        base_extra = (set(extra_exact) | set(T.ADULT_EXACT) | (set(STRICT_EXTRA) if strict else set())) - ({_t for _t in identity_set} if True else set())
        exact = set()
        for raw in lines + list(base_extra) + (list(identity_set) if identity else []):
            if "*" in raw or re.fullmatch(r"[\W\d_]+", raw):
                continue
            t = _prep_term(raw)
            if t and t not in never and t not in ctx:
                exact.add(t)
        if not identity:  # الهوية تحتاج سياقاً إن أُوقف الحظر المباشر
            ctx |= {_prep_term(t) for t in {"gay", "lesbian", "trans", "transgender", "queer", "bisexual", "homo", "مثلي", "مثليه"}}
            exact -= ctx
        strong = set(STRONG_SUB) | set(T.STRONG_EXTRA)
        if not identity:
            ambiguous = {_prep_term(t) for t in identity_set | {
                "slave", "slaves", "mistress", "adult", "taboo", "submissive", "sissy", "sissies", "sisy", "sissie", "femboy", "femboys", "femby", "femboi", "fembois", "crossdress", "crossdresser", "crossdressing", "crossdressers", "tgirl", "tgirls", "t girl", "trans girl", "transgirl", "ladyboy", "tranny", "trannies", "newhalf", "sissy dating", "sissy crossplay", "sissy crosplay", "femboy crossdress", "femboy dating", "crossdress dating", "sissydating", "femboydating", "femboycrossdress", "femboycd", "sissyboy", "sissymaid", "sissycd", "فيمبوي", "فمبوي", "سيسي", "كروسدريس", "ليدي بوي", "فيم بوي", "فم بوي", "femboy cosplay", "sissy cosplay", "crossplay", "cosplay"}}
            exact -= ambiguous
            strong = {t for t in strong if _prep_term(t) not in ambiguous}
            ctx -= ambiguous
        obj = cls(exact, ctx, strong=strong, threshold=threshold, allow=allow)
        if not identity:
            obj.fuzzy -= ambiguous
            obj.fuzzy_by_length = {n: tuple(t for t in obj.fuzzy if abs(len(t)-n)<=1) for n in range(6,15)}
        obj._prepare_scan_indexes()
        return obj

    # ------------------------------------------------------------
    def _prepare_scan_indexes(self):
        """Compile immutable indexes containing policy terms only."""
        patterns = sorted((term for term in self.strong5 if len(term) >= 6), key=lambda term: (-len(term), term))
        self._strong6_rx = re.compile("|".join(map(re.escape, patterns))) if patterns else None
        index = {}
        for term in {t for terms in self.fuzzy_by_length.values() for t in terms}:
            for key in {term, *(term[:i] + term[i+1:] for i in range(len(term)))}:
                index.setdefault(key, set()).add(term)
        self._fuzzy_index = {key: frozenset(value) for key, value in index.items()}
        self._fuzzy_lengths = {length: frozenset(terms) for length, terms in self.fuzzy_by_length.items()}

    def _fuzzy_candidates(self, word):
        candidates = set(self._fuzzy_index.get(word, ()))
        for i in range(len(word)):
            candidates.update(self._fuzzy_index.get(word[:i] + word[i+1:], ()))
        return candidates & self._fuzzy_lengths.get(len(word), frozenset())

    def _word_hits(self, v, found):
        # Rev N: a token's hits are a pure function of the token except the 'stretched' entry, which is skipped when a
        # 'strong' hit for the same term was already found earlier in this scan. Cache per token, replay in order.
        memo = self.__dict__.setdefault("_wh_memo", {})
        hit = memo.get(v)
        if hit is None:
            tmp, cond = {}, set()
            self._word_hits_raw(v, tmp, cond)
            if len(memo) >= 20000:
                memo.clear()
            hit = memo[v] = (tuple(tmp.items()), frozenset(cond))
        items, cond = hit
        for k, val in items:
            if k in cond and ("strong", k[1]) in found:
                continue
            found[k] = val

    def _word_hits_raw(self, v, found, cond):
        if self.strong_re is not None:
            m = self.strong_re.search(v)
            if m:
                found[("strong", m.group(0))] = 3
        if len(v) >= 5:
            r = v[::-1]  # نص معكوس
            for s in self.strong5:
                if s in r:
                    found[("reversed", s)] = 3
            cv = collapse1(v)
            for s in self.collapsed_strong:
                if s in cv and ("strong", s) not in found:
                    found[("stretched", s)] = 2
                    cond.add(("stretched", s))
        if re.search(r"[\u0600-\u06ff]", v) and len(v) >= 3:
            sk = _ar_skel(v)
            for s in self.strong_ar_skel:
                if s in sk:
                    found[("ar-phonetic", s)] = 3
            if sk in self.strong_ar_skel_eq:
                found[("ar-phonetic", sk)] = 3
        if v in self.exact_words or (len(v) > 3 and v[-1] in "sz" and v[:-1] in self.exact_words):
            found[("exact", v)] = 2
        elif v in self.context_words:
            found[("context", v)] = 1
        if 6 <= len(v) <= 14 and v not in self.exact_words and v.isascii():  # خطأ حرف واحد
            for r_ in self._fuzzy_candidates(v):
                if _within1(v, r_):
                    found[("fuzzy", r_)] = 2

    def _scan(self, norm, found):
        toks, spaced, merged = tokenize(norm)
        var_list = [_variants(t) for t in toks]
        plain_all = set()
        for plain, stretched in var_list:
            plain_all |= plain
            for v in plain:
                if v in self.allow:
                    continue
                self._word_hits(v, found)
            for v in stretched:
                if v in self.stretch_roots:
                    found[("stretched", v)] = 2
                else:
                    for r_ in self.stretch_sub:
                        if r_ in v:
                            found[("stretched", r_)] = 2
        for w in spaced:  # p o r n : تحايل مقصود => مطابقة جزئية مسموحة
            for v in _variants(w)[0]:
                self._word_hits(v, found)
        for w in merged:  # si ssy : تطابق تام فقط (لا مطابقة جزئية)
            for v in _variants(w)[0]:
                if v in self.strong or v in self.exact_words:
                    found[("merged", v)] = 2
        for (a, _), (b, _) in zip(var_list, var_list[1:]):  # only fans / porn hub
            for x in a:
                for y in b:
                    j = x + y
                    if len(j) >= 6 and (j in self.exact_words or bool(self._strong6_rx and self._strong6_rx.search(j))):
                        found[("joined", j)] = 2
        ptxt = " " + " ".join(deleet(t) for t in _SPLIT.split(norm) if t) + " "
        for p in self.exact_phrases:
            if f" {p} " in ptxt:
                found[("phrase", p)] = 2
        for p in self.context_phrases:
            if f" {p} " in ptxt:
                found[("context-phrase", p)] = 1
        return plain_all

    @staticmethod
    def _mixed_script(text: str):
        """كلمة تخلط لاتيني مع سيريلي/يوناني/أرميني = تحايل homoglyph شبه مؤكد."""
        for w in re.split(r"\s+", unicodedata.normalize("NFKC", text).lower()):
            if _SCRIPT_RE["latin"].search(w) and _SCRIPT_RE["other"].search(w):
                return w
        return None

    def check(self, text: str, deep: bool = True):
        if len(text) > 10000:
            raise ValueError("text exceeds classification limit")
        raw = unicodedata.normalize("NFKC", text)
        found, plain_all = {}, set()
        cands = deobfuscate(raw) if deep else [(raw, False)]
        for cand, strong_only in cands:
            cand = unicodedata.normalize("NFKC", cand)
            for seg in {normalize(cand), normalize(_CAMEL.sub(" ", cand))}:  # SissyDating -> sissy dating
                tmp = {}
                plain_all |= self._scan(seg, tmp)
                found.update({k: v for k, v in tmp.items() if not strong_only or k[0] in ("strong", "reversed")})
        mixed = self._mixed_script(text)
        if mixed:
            found[("mixed-script", mixed[:20])] = 1
        if _EMOJI_STRONG.search(text):
            found[("emoji", "strong")] = 3
        sexual = {c for c in text if c in _EMOJI_SEXUAL}
        if sexual:
            found[("emoji", "".join(sorted(sexual)))] = len(sexual)
        if _AGE.search(normalize(raw)):
            found[("age-marker", "+18")] = 1
        if found:  # المعززات تُحتسب فقط إذا وُجد مؤشر آخر
            used = {k[1] for k in found}
            mods = sorted((plain_all & self.modifiers) - used)[:2]
            for m in mods:
                found[("modifier", m)] = 1
        score = sum(found.values())
        weak = sum(v for k, v in found.items() if k[0] in WEAK_KINDS)
        strong_score = score - weak
        # كلمات السياق وحدها لا تحظر ("bear trap") إلا إذا تراكمت إشارات ضعيفة كثيرة
        blocked = (strong_score > 0 and score >= self.threshold) or weak >= self.threshold + 2
        return {"blocked": blocked, "score": score, "hits": sorted(found)}

    def circumvention(self, text: str):
        """يكشف محاولة تجاوز الفلتر نفسه (VPN, proxy...). للتنبيه فقط."""
        norm = normalize(unicodedata.normalize("NFKC", text))
        ptxt = " " + " ".join(deleet(t) for t in _SPLIT.split(norm) if t) + " "
        circ = getattr(self, "_circ_words", None)
        if circ is None:  # Rev O: built once (was rebuilt + re-normalized on every query)
            circ = self._circ_words = frozenset(CIRCUMVENTION_WORDS | {_prep_term(x) for x in T.CIRCUMVENTION_WORDS_EXTRA})
        hits = [w for w in circ if f" {w} " in ptxt]
        hits += [p for p in CIRCUMVENTION_PHRASES if f" {p} " in ptxt]
        return sorted(hits)

    def check_url(self, url: str):
        """فحص رابط: كلمات الرابط والمعاملات + حيل (اختصار، IP، punycode، user@host)."""
        u = url.strip()
        p = urllib.parse.urlsplit(u if "://" in u else "http://" + u)
        host = (p.hostname or "").lower()
        flags = []
        if host.removeprefix("www.") in SHORTENERS:
            flags.append("shortener: افتح الرابط وفك التحويل قبل الفحص")
        if re.fullmatch(r"[\d.]+|0x[0-9a-f]+|\[.*\]", host):
            flags.append("ip-host")
        if "xn--" in host:
            flags.append("punycode/IDN homograph")
        if p.username:
            flags.append("userinfo-trick (user@host)")
        res = self.check(urllib.parse.unquote(u) + " " + host.replace(".", " "))
        res["flags"] = flags
        res["blocked"] = res["blocked"] or "ip-host" in flags or "userinfo-trick (user@host)" in flags
        return res


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit('usage: adult_filter.py blocklist.txt "text to check"')
    print(Filter.from_file(sys.argv[1]).check(" ".join(sys.argv[2:])))
