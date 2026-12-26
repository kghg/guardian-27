import unittest
from check_paths import check


class Coverage(unittest.TestCase):
    def test_changes_require_review(self):
        entry = "100644 abc 0\tengine.py"
        line = "critical\tengine.py"
        self.assertEqual(check([entry], [line]), 1)
        for entries, rows in [
            ([], [line]), ([entry], []), ([entry], [line, line]),
            ([entry, "100644 def 0\tnew.py"], [line]),
            ([entry.replace("100644", "120000")], [line]),
            ([entry], ["unknown\tengine.py"]),
            ([entry], ["critical\tmoved.py"]),
        ]:
            with self.assertRaises(ValueError):
                check(entries, rows)


if __name__ == "__main__":
    unittest.main()
