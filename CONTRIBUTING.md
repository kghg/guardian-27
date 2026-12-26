# Contributing to Guardian

يمكنك البدء باختبارات القواعد أدناه دون تنزيل النماذج. استخدم أمثلة مصطنعة فقط. إذا اكتشفت ثغرة، اتبع [سياسة الأمن](SECURITY.md) ولا تنشر تفاصيلها في بلاغ عام.

Read the [code of conduct](CODE_OF_CONDUCT.md). For setup questions use [support](SUPPORT.md). Discuss a large change in an issue before implementation.

## Contribution license

By submitting an original contribution for inclusion in Guardian, you license it under [AGPL-3.0-only](LICENSE), the same terms as Guardian’s first-party code. You retain your copyright. No copyright assignment or separate contributor license agreement (CLA) is required.

بتقديم مساهمة أصلية لإدراجها في Guardian، تمنحها بموجب **AGPL-3.0-only**، الإصدار الثالث فقط. تحتفظ بحقوقك ولا يُطلب منك نقل الملكية أو توقيع اتفاقية ترخيص مساهم منفصلة.

Submit only material you have authority to contribute. Identify third-party inputs separately, including adapted rules, model exports and translations. Give their source, revision, license, attribution, modifications and any distribution restrictions. Preserve their original notices. Hold imports with unresolved rights for review. See [third-party terms](THIRD_PARTY_LICENSES) and [NOTICE](NOTICE).

## First check without models

Fork and clone your fork, open the repository root and create a topic branch. Use Python 3.12 or 3.13 and Node.js (tested with 24). These commands need neither a browser profile nor a model download.

```sh
git switch -c fix/synthetic-example
python -B tests/test_filter.py
python -BS maintenance/test_monitor.py
node tests/test_adapters.js
python -BS maintenance/monitor.py --mode integrity --source-only
```

At the audit baseline expect zero legacy filter problems, 20 monitor tests, six adapter contracts and a source inventory pass. The legacy filter covers only a subset. Record the first failing command and the tool versions. Keep machine paths private.

## Find the code

* [Page integration](extension/content.js) and [search](extension/search_guard.js) send decisions through the [worker](extension/background.js). Check the [manifest](extension/manifest.json) for every affected frame, permission and rule resource.
* [Browser transport](extension/secure_ipc.js) pairs with [Python IPC](secure_ipc.py) and the [loopback service](server.py). [Rules](run_rules.py) and [hybrid](guardian.py) share policy but differ in model use.
* Start from [the developer map](docs/README.md), [policy](docs/CONTENT_POLICY.md) and [privacy notes](docs/PRIVACY_SECURITY.md). Verify old revision notes against current code.

## Wider checks

Run each Node script and syntax check from the root in Bash.

```sh
for f in tests/test_*.js; do node "$f" || exit 1; done
for f in extension/*.js; do node --check "$f" || exit 1; done
for f in maintenance/test_*.py; do python -BS "$f" || exit 1; done
```

For isolated Linux x86-64 diagnostics use CPython 3.13, uv, FFmpeg and Tesseract. Review the [asset list](LARGE_FILES.md), [notices](sbom/THIRD_PARTY_NOTICES.md) and [candidate lock](manifests/bundled-wheels.candidate.lock) before downloading or executing third-party code. In a disposable checkout, restore the five assets with `bash tools/fetch_large_files.sh` using GitHub CLI and check the full inventory. Keep credentials out of the checkout. Run the following independently and record any failure.

```sh
python -BS maintenance/monitor.py --mode integrity
uv venv --offline --python /usr/bin/python3.13 ../guardian-check
. ../guardian-check/bin/activate
uv pip install --offline --no-index --find-links wheelhouse --require-hashes -r manifests/bundled-wheels.candidate.lock
uv pip check
python -m unittest discover -s tests
python tools/real_isolated_smoke.py --visual-mode 320n
python tools/real_isolated_smoke.py --visual-mode dual
python tools/real_isolated_smoke.py --visual-mode 320n-s2
python -BS tools/check_locked_policy.py
```

Use discovery from the root because some standalone test files cannot import project modules. Run latency tests without competing workloads. Record retries. The locked-policy check has known discrepancies. Preserve its output and investigate new differences. Never reset expected digests to make a check green. The candidate lock is for diagnostics only. Installation needs a separately approved platform lock. For browser changes, use a disposable profile and [browser instructions](extension/README.md), enroll the ID with [the installer](tools/install_local.py), and test synthetic pages. Report skipped checks and why.

## Changes and review

Follow surrounding Python and JavaScript conventions, keep diffs focused and avoid unrelated reformatting. Preserve strict parsing and explicit error handling. Explain non-obvious security invariants. Add a regression test before changing behavior.

* **Translations** — identify file, screen, language and current meaning. Preserve placeholders, markup and keyboard access. Check RTL/LTR mixing, Arabic punctuation and English parity in context. Use synthetic screenshots only.
* **Rules** — document source, license, category, locale and intended scope. Include a synthetic match and a benign near miss using reserved .example names. Cover Arabic normalization and mixed scripts where relevant. Change the source of generated rules, document the generator command and compare browser and Python decisions. Do not attach browsing history or private lists.
* **Sensitive changes** — request maintainer review for permission, origin, IPC, model, decoder, sandbox, storage, update and network changes. Explain trust boundaries, failure behavior and rollback. Use synthetic negative tests. Route suspected vulnerabilities through [security reporting](SECURITY.md).

Open one PR per concern. List files, baseline commit, test commands and outcomes, privacy and compatibility effects, rollback and deferred work. Include safe UI evidence when relevant. Never commit personal configuration, tokens, captured traffic or private media.
