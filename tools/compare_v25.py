"""Compare exact Filter results against a trusted V24 adult_filter.py, without logging text."""
import argparse
import importlib.util
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import adult_filter as current


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('--count', type=int, default=5000)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location('baseline_filter', args.baseline)
    baseline = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(baseline)
    def build(module):
        return module.Filter.from_file(ROOT/'blocklist.example.txt', threshold=2, strict=True,
            identity=False, extra_file=ROOT/'blocklist_extra.txt', allow_file=ROOT/'allowlist.txt')
    a,b = build(baseline),build(current)
    rng = random.Random(2501)
    terms = sorted(a.exact_words | a.strong | a.fuzzy | a.context_words)
    neutral = ['weather forecast', 'garden plants', 'learn mathematics', 'train timetable',
               'school library', 'computer science', 'الجنسية الأردنية', 'حالة الطقس']
    texts = []
    for i in range(args.count):
        word = rng.choice(terms)
        mode = i % 7
        if mode == 0: value = rng.choice(neutral)
        elif mode == 1: value = word
        elif mode == 2: value = word[:1] + 'x' + word[2:]
        elif mode == 3: value = word + 'x'
        elif mode == 4: value = word + ' ' + rng.choice(terms) + ' ' + rng.choice(neutral)
        elif mode == 5: value = ' '.join(word)
        else: value = word + ' ' + word + word[-1:]*3
        texts.append(value)
    start=time.perf_counter(); expected=[a.check(t) for t in texts]; old=time.perf_counter()-start
    start=time.perf_counter(); actual=[b.check(t) for t in texts]; new=time.perf_counter()-start
    mismatch=sum(x!=y for x,y in zip(expected,actual))
    print(json.dumps({'seed':2501,'count':len(texts),'full_result_mismatches':mismatch,
                      'v24_seconds':old,'v25_seconds':new,'ratio':old/new,
                      'scope':'generated samples, no real browsing or user content'}))
    return int(bool(mismatch))

if __name__=='__main__': raise SystemExit(main())
