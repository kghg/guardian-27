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

## Starter tasks

اختر مهمة واحدة، وابحث عن بلاغ مماثل قبل البدء. اذكر معرّف المهمة والنسخة وخطوات التحقق. اترك الثغرات للقناة الخاصة.

Search [issues](https://github.com/kghg/guardian-27/issues) for duplicates. Mention the task ID and intended scope in an existing issue or a new relevant report. These are proposed tasks, with no implied assignment. Keep a failing reproduction local until the fix and its regression test pass together.

| ID and experience | One change | Acceptance evidence |
| --- | --- | --- |
| D1 First contribution | Review the Arabic and English cleanup steps in [setup](docs/installation.md) | Identify one ambiguity, align both instructions and walk through them in a disposable environment. Preserve the warning about private settings. |
| D2 First contribution | Improve one [troubleshooting](docs/troubleshooting.md) entry for failed enrollment | Give the symptom, a safe local check and the stop condition. A reader can distinguish an ID mismatch from a stopped service without revealing a token. |
| D3 First contribution | Check an Arabic label in the extension options | Cite the UI location and verify right-to-left display with dummy values. Show that the action and permission remain unchanged. |
| T1 Familiar with Python | Add a neutral Arabic normalization pair to [filter tests](tests/test_filter.py) | Document expected decisions for the variant and a benign neighbor. Run the filter suite and explain any difference. |
| T2 Familiar with JavaScript | Add a reserved-domain case to [search contracts](tests/test_search_contracts.js) | Cover a matching route and an unrelated path. Run the suite with Node and document expected extraction without live traffic. |
| R1 Rules reviewer | Trace one [derived input](docs/domain-source-review.md) | Record revision, transformation, rights evidence, required notice and gaps. Leave unresolved imports on hold. |
| E1 Experienced evaluator | Repeat one [IPC scenario](docs/evaluation/ipc/README.md) | Fix commit, mode and fixture. Separate cold and repeated timings, failures and unknown decisions. Explain language and media limits. |
| E2 Experienced platform tester | Check one [privacy boundary](docs/privacy.md) on a disposable desktop | Record platform, enforcement method, expected boundary and sanitized pass, fail or unavailable result. Stop and report suspected escapes privately. |
| E3 Experienced packager | Rehearse one clean [trial build](docs/packaging.md) | Compare independently rebuilt bytes and report only the revision, check outcomes and discrepancies. Do not attach archives or sign anything. |

For new paths follow [classification and integrity review](docs/integrity-design.md). Link the relevant [roadmap](docs/roadmap.md) row. Maintainers use the [review cycle](docs/maintainer-guide.md).

## Policy review tasks

- **D4 First contribution.** Review one Arabic recovery step in [the lab instructions](review/README.md). Keep English and Arabic outcomes aligned and verify that the report never requests private settings.
- **R2 Data reviewer.** Audit one [individual upstream layer](review/sources.md). Match the SHA-256, revision, original grant and change notice. Report missing evidence without importing data.
- **T3 Experienced developer.** Add an independently authored benign near miss and an invented positive example to the comparison fixture. Report both implementations, failures and historical overlap separately. Never infer a license from a match or copy the old term list into new rules.
