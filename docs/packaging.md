# حزم اختبار محلية · Private test packages

هذه الحزم للتجربة المعزولة فقط. لا تنشرها أو ترفعها إلى المتجر. لا تزال [حقوق القوائم](domain-source-review.md) و[سلامة الاعتماديات](dependency-review.md) ضمن [شروط الإصدار](release-process.md). لا تمنح البصمات المحلية موافقة توزيع.

Use a clean, trusted Linux checkout at a reviewed commit. Keep the output private. The source archive contains tracked wheels, model data and historical reports. The ZIP contains filtering rules. Both carry the repository license, notices and repository SBOM, which includes separately restored assets and is not a per-archive bill of materials. Neither archive is a signed release.

## البناء والتحقق · Build and verify

استخدم Git وPython 3.13 وأدوات GNU على لينكس. اختر مجلداً جديداً خارج المشروع لكل بناء. أوقف التجربة إذا فشل أي أمر. ملف التحقق يُكتب أخيراً، ولا يجوز استخدام نتائج بناء فاشل.

Run in Bash from the repository root. Allow about 270 MiB per output directory at this revision plus space for extraction and the trial. No download or privileged installation is needed for these commands.

```bash
set -eu
umask 077
work=$(mktemp -d)
for build in first second; do
    python3.13 -IB tools/build_trial_kit.py "$work/$build"
    (cd "$work/$build" && sha256sum -c SHA256SUMS)
done
cmp "$work/first/SHA256SUMS" "$work/second/SHA256SUMS"
cat "$work/first/INTERNAL-ONLY.txt"
```

Compare against an independent rebuild from the same reviewed commit and toolchain before extraction. A checksum supplied alongside an archive cannot authenticate its origin. Git archive uses commit metadata. Different commits may differ even with identical files. The builder compares every regular file with its Git blob, checks executable bits, and rejects missing files. It checks the current extension manifest's referenced resources and parses its rule files. It does not validate Chromium quotas or browser behavior. Discard incomplete output after failure.

## تشغيل مؤقت · Trial

اقطع الاتصال الخارجي وأبقِ الاتصال المحلي. يتطلب اختبار القواعد حساباً عادياً وبيئة لينكس متوافقة مع [دليل التثبيت](installation.md). لا يثبّت هذا الأمر إضافة أو خدمة دائمة.

```bash
mkdir "$work/test"
tar -xf "$work/first/guardian-source-trial.tar" -C "$work/test"
(cd "$work/test/guardian" && bash tools/try_rules.sh)
```

For a separate manual browser test, unpack `guardian-extension-trial.zip` into an empty private directory. Load that directory in a disposable Chromium profile following [manual setup](installation.md). Use the ID assigned to that exact directory. Stop the service, remove the extension and discard the test profile and private working directory after review. Keep existing installs untouched. If an upgrade fails, return to the isolated previous environment following [rollback guidance](MIGRATION_ROLLBACK.md).

لا تفعّل التحليل المرئي تلقائياً. تتطلب تجربة الوسائط استعادة الأصول وفحصها ومراجعة العزل أولاً.

The five assets in [the restoration script](../tools/fetch_large_files.sh) are excluded even if locally restored. Use the [full checks](README.md#verification) in a separate checkout before any hybrid evaluation. The three identical 320n files stay separate. The [visual](../models/visual.manifest.json), [stage two](../models/visual-s2.manifest.json) and [dual](../models/visual-dual.manifest.json) layouts have separate paths. Sharing a file would require testing the integrity checks, sandbox mounts and upgrades together.
