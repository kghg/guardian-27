"""Synthetic Linux rules evaluation. No browser data or network inputs."""
import json
from pathlib import Path
import resource
import statistics
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from guardian import DEFAULT_CONFIG, Guardian

# Expectations concern literal synthetic markers only.
CASES = {
    "ar": (["علامة تجريبية", "عَلامة تجريبية", "هذه علامة تجريبية"],
           ["حالة الطقس", "تعلم الحساب", "وصفة خبز", "موعد القطار", "مكتبة", "درس علوم"]),
    "en": (["violet marker", "VIOLET MARKER", "a violet marker"],
           ["weather forecast", "learn arithmetic", "bread recipe", "train time", "library", "science lesson"]),
}


def measure(engine, groups):
    counts = dict(tp=0, tn=0, fp=0, fn=0, unknown=0)
    rows = []
    for expected, phrases in zip(("block", "allow"), groups):
        for phrase in phrases:
            start = time.perf_counter_ns()
            decision = engine.check_text(phrase, "post")["decision"]
            elapsed = time.perf_counter_ns() - start
            if decision == "block":
                key = "tp" if expected == "block" else "fp"
            elif decision == "allow":
                key = "tn" if expected == "allow" else "fn"
            else:
                key = "unknown"
            counts[key] += 1
            rows.append([phrase, expected, decision, elapsed])
    return dict(counts=counts, median_ns=statistics.median(row[-1] for row in rows), rows=rows)


def main():
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "markers.txt"
        path.write_text("violet marker\nعلامة تجريبية\n", encoding="utf8")
        engine = Guardian(dict(DEFAULT_CONFIG, protection_profile="rules-only",
                               blocklist=str(path), blocklist_extra=None, allowlist=None))
        start = time.process_time_ns()
        result = {lang: measure(engine, groups) for lang, groups in CASES.items()}
        result["cpu_ns"] = time.process_time_ns() - start
        result["peak_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
