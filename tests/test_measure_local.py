"""Check scoring, archived evidence and reviewed domain boundaries offline."""
import json
from pathlib import Path
import unittest

import domain_public
from tools.measure_local import summarize, TEXT, MODES

ROOT = Path(__file__).resolve().parents[1]


class MeasurementTests(unittest.TestCase):
    def test_counts_and_abstentions(self):
        rows = [[0, "allow", "allow", 0, 1], [1, "block", "allow", 0, 2],
                [2, "block", "block", 2, 3], [3, "allow", "block", 2, 4],
                [4, "block", "unknown", None, 5], [5, "allow", "review", 1, 6]]
        self.assertEqual(summarize(rows), dict(tp=1, tn=1, fp=1, fn=1, unknown=2, median_us=3.5))

    def test_balanced_languages(self):
        self.assertEqual(set(TEXT), {"ar", "en", "arabizi", "he"})
        for rows in TEXT.values():
            self.assertEqual(len(rows), 8)
            self.assertEqual(len(set(rows)), 8)

    def test_public_list_exclusions(self):
        base = ROOT / "policy/domain_public"
        reviewed = [line.partition("#")[0].strip() for line in (base / "allow.txt").read_text().splitlines()]
        reviewed = [name for name in reviewed if name]
        self.assertEqual(reviewed, json.loads((base / "provenance.json").read_text())["allowlist"])
        rules = json.loads((ROOT / "extension/domain_exceptions.json").read_text())
        exceptions = [d for rule in rules for d in rule["condition"]["requestDomains"]]
        self.assertEqual(sorted(exceptions), sorted(domain_public.load("exceptions.txt")))
        self.assertTrue(all(rule["action"]["type"] == "allow" for rule in rules))
        for file in ("adult_public.txt", "bypass.txt"):
            domains = domain_public.load(file)
            self.assertEqual(len(domains), domain_public.PINS[file][1])
            suffixes = set()
            for domain in domains:
                parts = domain.split(".")
                suffixes.update(".".join(parts[i:]) for i in range(len(parts)))
            for name in reviewed:
                self.assertNotIn(name, suffixes)
                labels = name.split(".")
                self.assertFalse(any(".".join(labels[i:]) in domains for i in range(len(labels))))

    def test_saved_measurements(self):
        for mode in MODES:
            record = json.loads((ROOT / "docs/evaluation/ipc" / (mode + ".json")).read_text())
            self.assertEqual(record["mode"], mode)
            data = record["results"]
            for lang, phrases in TEXT.items():
                for kind in ("query", "page"):
                    group = data[kind + "_" + lang]
                    rows = group["rows"]
                    self.assertEqual([r[0] for r in rows], list(range(len(phrases))))
                    self.assertEqual([r[1] for r in rows], ["block"] * 3 + ["allow"] * 5)
                    self.assertEqual(group, dict(rows=rows, **summarize(rows)))
            if mode != "rules-only":
                clips = [data[f"clip{i}"] for i in range(6)]
                self.assertEqual(len({c["sha256"] for c in clips}), 6)
                self.assertTrue(all(c["frames"] == 10 and c["render"] for c in clips))
                self.assertEqual(data["60s"]["decision"], "unknown")
                self.assertFalse(data["60s"]["render"])
