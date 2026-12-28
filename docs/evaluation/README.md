# Synthetic evaluation, 26 December 2026

هذه نتائج تجريبية لعبارات مصطنعة ووسائط أحادية اللون. لا تقيس دقة حجب محتوى حقيقي ولا تثبت الحماية أثناء التصفح.

Runtime baseline [2f6134a](https://github.com/kghg/guardian-27/commit/2f6134a07744401036d2d54e949e4387587e98a4), Debian 13 x86-64, CPython 3.13.5. Use a disposable Linux environment with only loopback networking during execution, reviewed [bundled wheels](../../manifests/bundled-wheels.candidate.lock), [restored assets](../../LARGE_FILES.md), FFmpeg with libx264 and native isolation. Set ORT_DISABLE_TELEMETRY=1 before imports. No user samples, external dataset, training or train/test split. Run from the checkout after reviewing the scripts.

```sh
python -B tools/bench_rule_fixture.py
python -B tools/real_isolated_smoke.py --visual-mode 320n-s2
python -B tools/real_isolated_smoke.py --visual-mode dual
```

## Synthetic rules

The [fixture](../../tools/bench_rule_fixture.py) installs two harmless markers in a temporary list. Expected positives contain a marker, including case or diacritic variation. Negatives are unrelated neutral phrases. Each [row](rules.json) records text, expected decision, observed decision and elapsed nanoseconds in input order. One cold sequence per process, Arabic first, no browser or IPC. Unknown decisions are counted separately.

| Language | Blocked positives | Allowed negatives | False blocks | Misses | Unknown | Median per post |
|---|---|---|---|---|---|---|
| Arabic | 3/3 | 6/6 | 0 | 0 | 0 | 188135 ns |
| English | 3/3 | 6/6 | 0 | 0 | 0 | 148184 ns |

Combined process CPU during measurement was 4144915 ns. Peak process RSS including initialization was 53452 KiB. Neither language is ranked. Startup order, CPU scheduling and tiny samples can dominate results.

## Media smoke

The [server fixture](../../tools/real_isolated_smoke.py) generates 64×64 solid colors. Each number is one request in milliseconds, including local IPC and response decoding. Each returned allow with render data. Timings vary with warm-up and hardware.

| Mode | PNG | Two-frame GIF | 0.6 s video |
|---|---|---|---|
| [320n-s2](320n-s2.json) | 258.06 | 478.92 | 1082.63 |
| [Dual](dual.json) | 1194.16 | 1819.01 | 1740.13 |

No positive media samples were used. Do not extrapolate a per-minute figure, compare text timing to media timing or report real-world accuracy. Before a performance claim, use independently labeled, authorized samples, repeat runs, report uncertainty, language and category breakdowns and account for unavailable decisions.

See the [later IPC comparison](ipc/README.md) for search versus page decisions, list checks and the video duration boundary.
