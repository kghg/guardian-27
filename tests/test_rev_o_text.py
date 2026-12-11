"""Rev O / O7: Hebrew + extra Arabizi lexicon, Hebrew prefixes, niqqud, circumvention cache."""
import contextlib, io, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from guardian import Guardian, DEFAULT_CONFIG
import adult_filter, terms_v3 as T

with contextlib.redirect_stdout(io.StringIO()):
    G = Guardian(dict(DEFAULT_CONFIG, protection_profile="rules-only"))

def d(t, k="query"):
    return G.check_text(t, k)["decision"]

class HebrewArabizi(unittest.TestCase):
    def test_hebrew_blocks(self):
        for t in ["פורנו", "והפורנו", "סרטי סקס", "תמונות עירום", "נערות ליווי", "בית בושת", "סרט כחול", "פּוֹרְנוֹ", "ס ק ס"]:
            self.assertEqual(d(t), "block", t)

    def test_hebrew_innocent(self):
        for t in ["כוס קפה", "כלי זין", "סרטן השד", "חזה עוף בתנור", "ליווי עסקי", "האנגלו-סקסית במאה העשירית",
                  "סקסופון", "מזונות ילדים", "חמש זונות נרצחו בפרשה", "בן זונה אמר השכן"]:
            self.assertNotEqual(d(t), "block", t)

    def test_arabizi(self):
        for t in ["3arya", "aflam sex", "sharmuta", "kusomak", "nekni"]:
            self.assertEqual(d(t), "block", t)
        for t in ["nikah", "zebra", "kahwa", "habibi"]:
            self.assertNotEqual(d(t), "block", t)

    def test_circumvention_cache_equivalent(self):
        f = G.rules
        ref = adult_filter.CIRCUMVENTION_WORDS | {adult_filter._prep_term(x) for x in T.CIRCUMVENTION_WORDS_EXTRA}
        f.circumvention("vpn")
        self.assertEqual(set(f._circ_words), ref)
        self.assertIn("vpn", f.circumvention("free vpn now"))
        self.assertTrue(f.circumvention("איך לעקוף חסימה"))

if __name__ == "__main__":
    unittest.main()
