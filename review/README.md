# Mandatory Search · البحث الإلزامي

**للفحص الداخلي فقط.** استخدم البناء المتكامل أدناه. تُحمّل الكلمات تلقائياً مع الإضافة والمحرك. تبقى حقوق إعادة التوزيع معلقة. لا تنشر الحزمة أو ملف المصدر.

The [integrated build](integrate.py) uses Mandatory Search by default. The [rights ledger](WORD-RIGHTS.md) records the unresolved compilation and original license evidence. The smaller historical lab described first is only a comparison fixture and intermediate source for the eight domain layers. Never install or distribute that fixture as Guardian.

## Supplement-only historical control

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

## Integrated source experiment · نسخة متكاملة للفحص فقط

يقرأ المحرك وChromium ملفات النطاقات الثمانية نفسها. تظل النسخة للتقييم المعزول فقط. لا تخلط ملفاتها مع ملفات التطوير أو تستخدمها لترقية تثبيت قائم.

From a trusted repository root with the same eleven pinned inputs, run the following offline.

```bash
set -eu
umask 077
out=$(mktemp -d)
python3.13 -IB review/test_integration.py "$INPUTS"
python3.13 -IB review/integrate.py "$INPUTS" "$out/source"
python3.13 -IB review/test_integration.py "$INPUTS" "$out/source"
(cd "$out/source" && sha256sum --check --quiet SHA256SUMS)
```

The output is a private source tree with its own file inventory and checksums. Compare the SHA256SUMS digest against a trusted reproduction. A failed or incomplete tree must stay unused. The verifier loads only the trusted checkout's generator. Its two-argument mode compares a tree without executing its files. Keep the development tree separate. Never package test configurations, local dependencies or the old source TAR.

The Python service and extension consume the same eight pinned layers. The builder checks the original PDF, extraction, records, compiled data, matcher, exceptions, Unicode notices and four native search sets. It restores all mandatory terms and applies independent rules in addition. The historical personal-topic list remains distinct from Mandatory Search. It keeps separate upstream notices and raw sources. The browser runs the locked matcher first. Python checks the pinned original index for whole-query matches with NFKC, case folding and whitespace normalization alongside scoring. Optional media, exception lists and thresholds cannot suppress a mandatory hit. They can disagree. Short pages up to 120 characters now block on a positive exact, phrase or strong match even below the page score threshold. This may block benign short messages. Native URL filters cover selected query encodings, including subframes. Other requests can reach the provider first. Matched searches use a local block page. No additional permissions are requested.

No model, third-party wheel, system runtime, installer, signer or user state is bundled. The hybrid setup helper requires separately verified development assets for testing. The source inventory cannot certify externally supplied components or adaptation rights. The new [submission guard](submission.js) replaces the historical Basar-adapted script in this output. It handles explicit trusted events and skips sensitive or ambiguous field groups. Review any remaining code of uncertain origin before distribution. Preserve the original development checks and the separate distribution hold.

### Integrated delivery rehearsal

Only the source-only ZIP built below has the integrated profile. Never distribute these bytes. Never load the archive as an upgrade. Archive generation runs twice and compares the result without extracting untrusted files. Neither digest supplies publisher authentication.

```bash
python3.13 -IB review/bundle.py build "$INPUTS" "$out/internal.zip"
python3.13 -IB review/bundle.py verify "$INPUTS" "$out/internal.zip"
python3.13 -IB review/rules_evidence.py | cmp - review/rules-external.json
node review/test_submission.js
```

Expected size is 19,698,594 bytes. SHA-256 is `54e0866371961ba1f755088fb32a5d66aadf1e14d7e3c8f980274fdd70055481`. The inner SHA256SUMS digest is `88099093b6fbb58c4c13d8ba0162bf537b1d3e123dc82a59224064cf8c1a1ade`. The 109 entries include editable runtime sources, eight rule layers, source inputs, notices, checksums and 107 CycloneDX component records. Reproduction requires this trusted checkout. The [external inventory](rules-external.json) describes the separate Linux rules trial including two native objects and five license files. These wheels are excluded from the ZIP. No hybrid runtime or operating system dependency closure is certified.

In an isolated, unprivileged, loopback-only Linux environment with CPython 3.13, Git history including f1949e3, the local wheelhouse and pip with --python support, run `python3.13 -IB review/exercise.py "$INPUTS"`. A private previous development runtime is reconstructed temporarily. The exercise starts each service separately and uses fresh settings. It covers previous-service restart after an interrupted replacement, token replacement, rejection of the old token, reinstall and fallback. Never import old policy paths, credentials or trust state into the new tree. This does not migrate a real profile, validate model downgrade protection or recover lost signing keys.

With verified cryptography available, `python3.13 -IB review/test_receipt.py "$INPUTS" "$out/internal.zip"` uses an ephemeral Ed25519 key for negative and positive tests. It produces no trusted signature. To check the three exact test wheels against PyPI and OSV on a separate online review runner, use `python3.13 -IB review/rules_evidence.py --online`. This sends public package names and versions only. Keep the full weekly gates in place.

إذا فشل التحقق، لا تشغّل الحزمة. احتفظ بالنسخة السابقة الموثوقة دون اتصال. عند فقد رمز الاتصال أنشئ إعدادات خاصة جديدة وأعد ربط الإضافة وتأكد من رفض الرمز القديم. لا تشارك ملفات الإعدادات أو المفاتيح.
