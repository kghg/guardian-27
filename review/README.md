# Internal policy comparison · مقارنة داخلية

**لا تنشر هذه الحزمة ولا تستخدمها لحماية جهاز فعلي.** تستبعد حزمة المقارنة ملف البحث المجمّع وكل مشتقاته. لا تتضمن المحرك أو التحليل الهجين. لم يُغيّر سلوك النسخة الحالية. تبقى بيانات التطوير في المستودع وتخضع لمراجعة منفصلة قبل أي توزيع.

This is a source-inclusive experiment, separate from Guardian's development extension and Python service. No public RC is built. Keep the whole archive private, including source and notices. Never publish the development checkout, trial kit, lab ZIP or extension directory as a release.

## Reproduce with CPython 3.13 and Node 24

Use a trusted checkout on Linux. On a staging machine review the URLs and SHA-256 values in [build.py](build.py). Place the eleven raw inputs in a private directory outside Git under the exact keys in INPUTS. The five contributor files are each named hosts upstream. Save each under its contributor key. Preserve byte order and line endings. Do not fetch the aggregate. Disconnect the network. From the checkout root, set INPUTS to that directory.

```bash
set -eu
umask 077
out=$(mktemp -d)
python3.13 -B review/build.py "$INPUTS" "$out/policy-lab.zip"
python3.13 -B review/verify.py "$INPUTS" "$out/policy-lab.zip"
python3.13 -B review/test_lab.py "$INPUTS"
node review/compare.js
unzip -p "$out/policy-lab.zip" SHA256SUMS | cmp - review/SHA256SUMS
unzip -p "$out/policy-lab.zip" sbom.cdx.json | cmp - review/sbom.cdx.json
```

Only run the trusted checkout's verifier. It compares the entire archive to a fresh build before reading entries. It never executes candidate contents. Mutation tests reject a changed ZIP and linked, missing and altered inputs. Discard incomplete output. Never bypass a mismatch by refreshing the expected digest.

[SHA256SUMS](SHA256SUMS) covers every other member including the [CycloneDX inventory](sbom.cdx.json). The 31 component records omit the two self-referential metadata files. The complete ZIP has 33 members and 14,846,119 bytes. Expected SHA-256 for this version is `b8e18cc97c3fb0bc884286603371eba53feebdcd90c04bd6b9196e2f6f0d2e04`. A matching digest does not authenticate its publisher. No release key was created.

## Scope and interpretation

- The archive includes all editable lab scripts, exact separate inputs, original licenses and [notices](NOTICES.txt). No installer, network service, optional downloads, wheels, native libraries or models are shipped. System Chromium is an external prerequisite for future evaluation. Never use the ZIP as an upgrade. Remove the unpacked experiment and disposable profile after testing.
- Original bilingual intent rules in [search.js](search.js) operate on selected URL parameters after navigation. A matching query triggers a blank page. The provider may already have received it. This cannot stand in for pre-navigation redirect, subframe search interception, all normalization variants, engine authentication, page or media checks. Unknowns are not blocked by the lab guard. See [source decisions](sources.md).
- The small labeled cases in [compare.js](compare.js) are synthetic and visible during design. Older terms are read only in the development checkout as an unlabeled overlap probe. Never export them. Timings are medians of eleven batches after warmup, in process without browser work.
- [Recovery rehearsal](recovery.py) is for the **development engine only**. Run with the verified Linux environment and loopback isolation using `python -IB review/recovery.py`. It checks private setup, interrupted config staging, collision refusal, restart, fresh provisioning, rejection of the previous token and renewed bilingual IPC. It creates only temporary test files. No installed application upgrade or long-term key recovery is proven.

If verification fails, stop and keep the old trusted installation offline. If a token is lost, stop the service, create fresh private settings, enroll the correct extension again and verify rejection of the old token. Never upload settings, keys or logs. If trust is lost, freeze upgrades and follow [key recovery](../docs/release-process.md).

عند فشل التحقق أوقف التجربة ولا تتجاوز الخطأ. إذا فُقد رمز الاتصال، أوقف الخدمة وأنشئ إعدادات خاصة جديدة، وأعد ربط الإضافة وتأكد من رفض الرمز القديم. عند فقدان مفتاح الثقة أوقف التحديثات. لا ترسل إعداداتك أو مفاتيحك أو سجل التصفح. استخدم [قناة الأمان الخاصة](../SECURITY.md) للثغرات.
