# قياس محلي عبر IPC · Synthetic IPC run, 28 December 2026

حجب البحث العلامات الـ12 في كل وضع. مرّت العلامات نفسها عند إرسالها كنصوص صفحات قصيرة. هذه مقارنة لعتبات القرار باستخدام قواعد مؤقتة. لا تقدّر دقة حماية المستخدمين أو جودة كشف الصور الحساسة.

Runtime [edfd37f](https://github.com/kghg/guardian-27/commit/edfd37fd25cc35eb625df8d07b1ec3bd78615c79) plus the [measurement script](../../../tools/measure_local.py) in this revision. Debian 13 x86-64, CPython 3.13.5, FFmpeg 7.1.6. Use the [evaluation environment](../README.md) with verified assets, native isolation and an unprivileged test account. Run from the checkout with only loopback up and no external network. The script checks visible interfaces. It cannot provide isolation by itself.

```bash
set -eu
export ORT_DISABLE_TELEMETRY=1 HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TRANSFORMERS_OFFLINE=1
out=$(mktemp -d)
for mode in rules-only 320n-s2 dual; do
    python -IB tools/measure_local.py "$mode" > "$out/$mode.json"
done
python -B -m unittest discover -s tests -p test_measure_local.py
python -B -m unittest discover -s tests -p test_rev_o_domains.py
```

Inspect new JSON separately. Tests check archived evidence. Each mode starts a new server. Inputs are project-authored synthetic fixtures under AGPL-3.0-only. No user data, external evaluation corpus, training or holdout split. Each text row records zero-based index into TEXT, intended decision, actual decision, score and elapsed microseconds. Timings include session setup, authenticated IPC and client decoding. One recorded pass, fixed order, no browser. CPU seconds and Linux peak RSS in KiB use RUSAGE_CHILDREN for reaped children including startup and fixture generation. RSS is a high-water mark for an individual process.

## Text

For each language, the first phrase becomes a temporary extra rule alongside the example blocklist. Three variants are labeled block for both routes to expose route differences. Five neutral controls cover near matches, cooking, medicine, culture and weather. Each mode returned these counts independently. Review or unknown stays separate. Rates use TP/(TP+FN), FN/(TP+FN) and FP/(TN+FP) on decided rows.

| Language | Query TP/FN | Page TP/FN | TN/FP per route | Unknown per route |
|---|---|---|---|---|
| Arabic | 3/0 | 0/3 | 5/0 | 0 |
| English | 3/0 | 0/3 | 5/0 | 0 |
| Arabizi | 3/0 | 0/3 | 5/0 | 0 |
| Hebrew | 3/0 | 0/3 | 5/0 | 0 |

Query TPR 100%, FNR 0%. Short page TPR 0%, FNR 100%. Both FPR 0% on these controls only. All marker variants scored 2. [Guardian.check_text](../../../guardian.py) uses a threshold of 2 for queries and 6 for pages and disables deep checks on pages. These are misses against the stress-test labels, consistent with that design. No thresholds changed. Full page behavior, cross-script transliteration and real-world language quality remain unmeasured.

## Local media and resources

| Raw run | Arabic query/page median µs | English query/page median µs | Child CPU s | Peak KiB | PNG/GIF ms | Six clips total ms |
|---|---|---|---|---|---|---|
| [Rules](rules-only.json) | 4006 / 3675 | 4402.5 / 4269 | 0.7648 | 65240 | skipped | skipped |
| [320n-s2](320n-s2.json) | 7708.5 / 5612 | 8007 / 6795.5 | 25.4609 | 231288 | 700.23 / 1044.20 | 10048.42 |
| [Dual](dual.json) | 8442.5 / 7382.5 | 7785 / 8046.5 | 53.5755 | 680700 | 1348.34 / 2517.52 | 16658.03 |

الفيديو المتصل لدقيقة واحدة أعاد قراراً غير محسوم دون محتوى للعرض. مجموع أزمنة ستة مقاطع قصيرة لا يمثل زمن فحص ملف متصل.

Each visual mode allowed a 64×64 PNG, two-frame GIF and six distinct solid-color silent clips with render data. Each clip was 10 seconds at 1 fps. Sum the six clip times only. A separate 60-second input returned unknown without render data in both modes, consistent with the [10-second limit](../../../temporal.py). No positive media, audio classification, natural scenes, video playback or browser rendering were evaluated. Media sensitivity cannot be calculated. The workloads differ. Do not rank modes by total CPU.

Local model bytes by directory, counting both files separately, were 28,225,584 for visual-s2 and 115,688,848 for visual-dual. Recheck with `wc -c models/visual-{s2,dual}/*.onnx` in Bash after restoration. Download traffic and minimum system requirements were not measured.

## Public lists

[Offline checks](../../../tests/test_measure_local.py) cover 20 reviewed exclusions including parent and child overlap, two exception domains and uniqueness of 67,398 adult-list and 15,790 bypass entries within each pinned set. [DNR tests](../../../tests/test_rev_o_domains.py) compare both lists with extension rules and check protected sites without fetching them. These checks establish internal consistency only. Upstream data was not freshly rebuilt or independently labeled. [Source and redistribution review](../../domain-source-review.md) remains separate.
