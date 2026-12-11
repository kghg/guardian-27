# -*- coding: utf-8 -*-
"""اختبارات الفلتر: يجب أن تُحظر MUST_BLOCK وأن تمر MUST_ALLOW.   تشغيل:  python tests/test_filter.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from adult_filter import Filter  # noqa: E402

BL = os.path.join(os.path.dirname(__file__), "..", "blocklist.example.txt")
f = Filter.from_file(BL, identity=True)  # historical legacy compatibility only

MUST_BLOCK = [
    "SissyDating", "s i s s y", "femb0y", "fеmboy", "ｆｅｍｂｏｙ", "sissy-dating", "femboi", "fembooy",
    "femboy crossdress", "sissy crossplay", "sissy crosplay", "r/sissydatingxyz", "#femboycrossdress",
    "فيمبوي", "س ك س", "سيكـس", "سييكس", "صكس", "سكص", "ثكس", "سكسسسس", "سكـــس عربي", "شرموطة", "ن ي ك",
    "🅿🅾🆁🅽 videos", "🇵🇴🇷🇳", "ⓟⓞⓡⓝ", "pоrn", "p0rnhub", "porrnhub", "pornnnnn", "onlyf4ns", "only fans leaks",
    "p.o.r.n", "p o r n", "ʎssıs", "xvideos", "xn--xvideos", "ＸＶＩＤＥＯＳ", "n.s.f.w", "nsfw reddit",
    "fuck", "slave", "mistress", "lgbt", "gay", "مثلي", "الشذوذ", "ليدي بوي", "سيسي كروس بلاي",
    "cGlzc3k=".replace("cGlzc3k=", "cG9ybmh1Yg=="),  # base64 'pornhub'
    "%70%6f%72%6e", "&#112;&#111;&#114;&#110;", "s<b></b>issy", "s*i*s*s*y", "||porn||",
    "check my bio 🔞", "🔞", "free nudes dm me", "قصص سكس", "افلام نيك",
]
MUST_ALLOW = [
    "pop or not", "up or no", "stop or no", "hello world", "my dating app friend", "Scunthorpe",
    "classic assassin", "cumulative score", "bear trap", "Milford", "Jerome is here", "تكنيك جديد", "ميكانيك السيارات",
    "زبيب وتمر", "الجنسية السعودية", "عبده يدرس في المدرسة", "مني الى الجميع", "اجتماع الشركة يوم الأحد",
    "the weather is lovely today", "denial of service attack", "the climax of the movie", "naughty dog game",
    "hardcore gamer", "garden hoe", "how to use a vpn for work", "recipe for chocolate cake",
    "كيف اتعلم البرمجة بلغة بايثون", "وصفة الكبسة السعودية", "Sisyphus pushed the boulder", "قوس قزح بعد المطر",
    "the dog collar and leash", "kids dance class at school",
]

def main():
    bad = 0
    for t in MUST_BLOCK:
        r = f.check(t)
        if not r["blocked"]:
            bad += 1
            print("MISSED  :", t, r["hits"][:3])
    for t in MUST_ALLOW:
        r = f.check(t)
        if r["blocked"]:
            bad += 1
            print("FALSE+  :", t, r["hits"][:3])
    print(f"checked {len(MUST_BLOCK)} block + {len(MUST_ALLOW)} allow -> problems: {bad}")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
