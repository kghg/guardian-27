#!/usr/bin/env python3
"""
text_ml.py - طبقة تعلّم آلي فوق adult_filter.py

الفكرة: القواعد (adult_filter) سريعة ودقيقة للمعروف. النموذج (char n-grams + Logistic Regression)
يلتقط الأنماط القريبة التي لم تُكتب في القائمة (تهجئات جديدة، لغة مشفّرة، جمل كاملة).
القرار النهائي (HybridFilter): block / review / allow، وما يقع في "review" يُسجَّل لتصنيفه يدوياً
ثم إعادة التدريب (active learning).

الاستخدام:
    python text_ml.py train blocklist.txt [labeled.csv]     # يدرّب ويحفظ model.joblib
    python text_ml.py check blocklist.txt "نص للفحص"
    labeled.csv: أعمدة text,label  (label: 1 = ممنوع، 0 = مسموح) - الأفضل أن تأتي من سجلاتك الحقيقية
"""
import csv
import os
import random
import sys

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.pipeline import make_pipeline

from adult_filter import Filter, ml_prep

MODEL_PATH = "model.joblib"
REVIEW_LOG = "review_queue.csv"


# ------------------------------------------------------------------ توليد بيانات + تشويش
_HOMO = {"a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "y": "у", "i": "і"}
_LEETS = {"a": "4@", "e": "3", "i": "1!", "o": "0", "s": "5$", "t": "7"}
_AR_SUB = {"س": "ص", "ك": "ق", "ز": "ذ", "ت": "ط", "ي": "ى", "ا": "أ", "ه": "ة"}


def obfuscate(text: str, rng: random.Random) -> str:
    """يطبق عشوائياً حيل التحايل المعروفة (لتدريب النموذج عليها)."""
    mode = rng.choice(["leet", "space", "sep", "stretch", "homo", "camel", "zw", "mix", "none",
                       "tatweel", "ar_sub", "enclosed", "double", "zalgo"])
    out = []
    for w in text.split():
        if mode in ("leet", "mix"):
            w = "".join(rng.choice(_LEETS[c]) if c in _LEETS and rng.random() < 0.5 else c for c in w)
        if mode in ("space", "mix") and rng.random() < 0.7:
            w = rng.choice([" ", ".", "-", "_", "*"]).join(w)
        elif mode == "sep":
            w = w[: len(w) // 2] + rng.choice([".", "-", "_", "*", " "]) + w[len(w) // 2:]
        elif mode == "stretch" and w:
            i = rng.randrange(len(w))
            w = w[:i] + w[i] * rng.randint(2, 4) + w[i + 1:]
        elif mode == "homo":
            w = "".join(_HOMO.get(c, c) if rng.random() < 0.6 else c for c in w)
        elif mode == "camel":
            w = w.capitalize()
        elif mode == "zw":
            w = "\u200b".join(w)
        elif mode == "tatweel":      # سكـــس
            w = "\u0640".join(w) if any("\u0600" <= c <= "\u06ff" for c in w) else w
        elif mode == "ar_sub":       # صكس / سيكس / ثكس
            w = "".join(_AR_SUB.get(c, c) if rng.random() < 0.6 else c for c in w)
        elif mode == "enclosed":     # 🅿🅾🆁🅽 / ⓟⓞⓡⓝ
            w = "".join(chr(0x24D0 + ord(c) - 97) if "a" <= c <= "z" and rng.random() < 0.7 else c for c in w)
        elif mode == "double" and w:  # porrn
            i = rng.randrange(len(w)); w = w[:i] + w[i] + w[i:]
        elif mode == "zalgo":
            w = "".join(c + "\u0301" if rng.random() < 0.4 else c for c in w)
        out.append(w)
    sep = "" if mode == "camel" else " "
    return sep.join(out)


POS_TEMPLATES = ["{t}", "free {t} videos", "{t} dating", "watch {t} online", "best {t} pics", "link in bio {t}",
                 "dm me for {t}", "r/{t}", "#{t}", "{t} leaks telegram", "hot {t} 18+", "{t} chat",
                 "افلام {t}", "{t} مجاني", "قصص {t}", "{t} عربي", "مشاهدة {t}"]

BENIGN = """
the weather is lovely today and we are going to the park
my sister's wedding is next month and we need to book the venue
BBC news reported on the election results this morning
the CNC machine in our factory needs maintenance
she graduated magna cum laude from the university
there is a bear in the forest near the campus
please send the quarterly report by friday afternoon
I play crossplay matches with my friends on fortnite
we studied the history of slavery in the nineteenth century in class
the master and slave nodes replicate the database
how do I fix a hotwire connection on my old car
Ali went to school this morning with his brother
السيسي يزور القاهرة اليوم لافتتاح المشروع
علي ذهب إلى المدرسة مع أصدقائه
اجتماع الشركة سيكون يوم الأحد الساعة العاشرة
وصفة الكبسة السعودية سهلة وسريعة التحضير
the doctor explained the symptoms of the flu and recommended rest
oral hygiene is important for children and adults
Sisyphus pushed the boulder up the hill forever
bobs burgers is a funny cartoon show
the address book app crashes when I open contacts
great tutorial on python decorators thanks for sharing
what time does the pharmacy close on saturday
our football team won the match three to one yesterday
هل يمكنك مساعدتي في كتابة رسالة إلى المدير
أفضل مطاعم المدينة للعشاء مع العائلة
the movie was a classic with great acting and a beautiful soundtrack
I need a vpn for my work laptop to access the company network
learning arabic grammar is hard but rewarding
the kids are playing in the garden and building a snowman
تعلم البرمجة بلغة بايثون للمبتدئين
public library opening hours during the holiday season
the queen visited the hospital and met the nurses
school assignment about the human body and healthy eating
he is a dominant player in the league this season
check out my new cooking channel with easy dinner ideas
recipe for chocolate cake with strawberries
a dating app for finding friends who like hiking
how to fix a leaking tap in the kitchen
the trap music festival was cancelled due to rain
a bear trap was found near the old cabin
pop or not pop that is the question for our radio show
Milford and Jerome are visiting the museum this weekend
denial of service attacks and network security basics
the climax of the movie was shocking but beautiful
تكنيك جديد في تدريس الرياضيات
ميكانيك السيارات وصيانة المحركات
الجنسية السعودية وشروط التجنس
زبيب وتمر وقهوة في الصباح
my cousin is visiting from london next week
bro, are you coming to the game tonight
the plant needs water and sunlight twice a week
""".strip().split("\n")


BENIGN_WORDS = """cats dogs python java recipes cooking football soccer travel history math physics chemistry music piano
guitar movies cartoons anime games minecraft roblox fortnite fashion shoes cars bikes fitness yoga running
coffee tea pizza burgers cake photography art painting poetry books novels science space news weather
sports tennis chess hiking camping fishing gardening flowers cooking baking dating-advice jobs resume
university homework exam study coding javascript linux android iphone laptop crypto stocks cricket
hockey basketball maps school kids babies pets horses birds bear queen master public leak thick curvy
تعلم برمجة طبخ سفر رياضة كرة اخبار طقس سيارات موسيقى افلام كرتون العاب وصفات صحة تعليم كتب شعر لغة""".split()


def build_bootstrap(rules: Filter, rng: random.Random, n_pos=6000):
    terms = sorted(rules.exact_words | rules.exact_phrases | rules.strong)
    X, y = [], []
    for _ in range(n_pos):
        t = rng.choice(terms)
        s = rng.choice(POS_TEMPLATES).format(t=t)
        X.append(obfuscate(s, rng) if rng.random() < 0.6 else s)
        y.append(1)
    for _ in range(n_pos):  # سلبيات: جمل عادية + نفس القوالب بكلمات بريئة + تشويش أحياناً (حتى لا يتعلم "التشويش = ممنوع")
        if rng.random() < 0.4:
            s = rng.choice(BENIGN)
        else:
            s = rng.choice(POS_TEMPLATES).format(t=rng.choice(BENIGN_WORDS))
        if rng.random() < 0.35:
            s = obfuscate(s, rng)
        X.append(s)
        y.append(0)
    return X, y


def load_labeled(path):
    X, y = [], []
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            X.append(row["text"])
            y.append(int(row["label"]))
    return X, y


def make_model():
    return make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), preprocessor=ml_prep, sublinear_tf=True, min_df=2),
        LogisticRegression(C=8, class_weight="balanced", max_iter=2000),
    )


def train(blocklist, labeled_csv=None, seed=7, save=MODEL_PATH):
    rng = random.Random(seed)
    rules = Filter.from_file(blocklist)
    X, y = build_bootstrap(rules, rng)
    if labeled_csv:  # بيانات حقيقية: تُكرَّر ليكون لها وزن أكبر من البيانات الاصطناعية
        lx, ly = load_labeled(labeled_csv)
        X += lx * 5
        y += ly * 5
    model = make_model().fit(X, y)
    joblib.dump(model, save)
    return model


# ------------------------------------------------------------------ القرار المدمج
class HybridFilter:
    def __init__(self, rules: Filter, model, block_p=0.85, review_p=0.5):
        self.rules, self.model, self.block_p, self.review_p = rules, model, block_p, review_p

    @classmethod
    def load(cls, blocklist, model_path=MODEL_PATH, **kw):
        raise ValueError("legacy pickle loading disabled; use safe local adapters")

    def check(self, text: str, log_review=False):
        r = self.rules.check(text)
        p = float(self.model.predict_proba([text])[0][1])
        if r["blocked"] or p >= self.block_p:
            decision = "block"
        elif p >= self.review_p or r["score"] > 0:
            decision = "review"
        else:
            decision = "allow"
        if decision == "review" and log_review:
            new = not os.path.exists(REVIEW_LOG)
            with open(REVIEW_LOG, "a", encoding="utf-8", newline="") as fh:
                w = csv.writer(fh)
                if new:
                    w.writerow(["text", "label", "ml_prob", "rule_score"])
                w.writerow([text, "", round(p, 3), r["score"]])  # label تعبئه يدوياً: 1 أو 0
        return {"decision": decision, "ml_prob": round(p, 3), "rules": r}


def evaluate_unseen_terms(blocklist, seed=11):
    """اختبار صارم: نخفي 25% من الكلمات عن النموذج أثناء التدريب ونرى هل يلتقطها بتشويش جديد."""
    rng = random.Random(seed)
    rules = Filter.from_file(blocklist)
    terms = sorted(rules.exact_words | rules.exact_phrases | rules.strong)
    rng.shuffle(terms)
    cut = len(terms) * 3 // 4
    seen, unseen = terms[:cut], terms[cut:]
    X, y = [], []
    for _ in range(5000):
        t = rng.choice(seen)
        s = rng.choice(POS_TEMPLATES).format(t=t)
        X.append(obfuscate(s, rng) if rng.random() < 0.6 else s); y.append(1)
        b = rng.choice(BENIGN) if rng.random() < 0.4 else rng.choice(POS_TEMPLATES).format(t=rng.choice(BENIGN_WORDS))
        X.append(obfuscate(b, rng) if rng.random() < 0.35 else b); y.append(0)
    m = make_model().fit(X, y)
    tx, ty = [], []
    for t in unseen:
        for _ in range(8):
            s = rng.choice(POS_TEMPLATES).format(t=t)
            tx.append(obfuscate(s, rng)); ty.append(1)
    for b in BENIGN:
        tx.append(b); ty.append(0)
    for _ in range(300):  # سلبيات اختبار: كلمات بريئة بنفس القوالب + تشويش
        b = rng.choice(POS_TEMPLATES).format(t=rng.choice(BENIGN_WORDS))
        tx.append(obfuscate(b, rng)); ty.append(0)
    pred = m.predict(tx)
    print(f"كلمات خفية عن النموذج: {len(unseen)} من {len(terms)}")
    print(classification_report(ty, pred, target_names=["مسموح", "ممنوع"], digits=3))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    cmd, bl = sys.argv[1], sys.argv[2]
    if cmd == "train":
        train(bl, sys.argv[3] if len(sys.argv) > 3 else None)
        print("saved", MODEL_PATH)
    elif cmd == "eval":
        evaluate_unseen_terms(bl)
    elif cmd == "check":
        print(HybridFilter.load(bl).check(" ".join(sys.argv[3:])))
