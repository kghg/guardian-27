# Guardian 27 · تقرير الأقسام التسعة

**29 December 2026 · Hold public distribution.** اكتملت أعمال التجهيز الداخلي الموثقة، وما زالت حقوق التوزيع والأمان والعزل والتوقيع والاستعادة تتطلب أدلة مستقلة. لا توجد هنا نتيجة اعتماد لمنصة أو تقدير لعدد المستخدمين.

Guardian combines a Chromium extension and a local Python service for Arabic and English adult-content filtering. It can miss content and block benign pages. Start with [isolated setup](installation.md), [limitations](KNOWN_LIMITATIONS.md) and [support](../SUPPORT.md). The Rev N large-file collection is insufficient to install the product.

## Mandatory Search restored · 29 December 2026

**البحث بالكلمات إلزامي.** تشمل النسخة المتكاملة جميع السجلات والمصطلحات. القوائم الإضافية تكمّل الحماية. النشر معلّق إلى حين إثبات حقوق التوزيع وإغلاق بقية البوابات.

At fed16fc the checkout extension retained the locked scripts. The private integrated generator had replaced their imports, content scripts and rulesets. Its Python filter used independent vocabulary. The current [integrated source build](../review/README.md) preserves the PDF as evidence, reads the verified JSON in both Python profiles and loads the generated data and complete matcher in Chromium. The PDF is never parsed during browsing. All 919 terms, including terms from sections named as exceptions, are mandatory search inputs. This scope does not turn every search word into an unconditional page or chat block.

| Measured scope | Development extension | Integrated at fed16fc | Integrated now |
|---|---:|---:|---:|
| Source records represented | 2,348 | 0 | 2,348 |
| Distinct mandatory entries | 919 | 0 | 919 |
| Original queries matched | 919 | 160 | 919 |
| Mandatory native search rules | 11,288 | 0 | 11,288 |
| Supplemental search filters | 0 | 120 | 120 |
| Other native rules | 667 | 807 | 807 |
| Total native rules | 11,955 | 927 | 12,215 |

The four protected sets contain 400 main-frame regex, 400 subframe regex and 5,244 compatibility rules for each frame type. The integrated generator keeps the conditions, priorities and IDs while redirecting main-frame matches to a local page. The 120 filters and eight independent domain layers remain enabled. These are compiled rule counts, not distinct terms or a guarantee that every request is intercepted.

On the same 32 visible synthetic examples the combined browser matcher blocked 16 of 16 positives and 7 of 16 benign queries. The supplement alone blocked 16 and 4. Three more benign examples were caught by the mandatory policy. The original checkout matcher blocked 13 and 7. Python blocked 16 positives and 4 benign inputs for both query and page scoring. No real-world accuracy estimate follows. Coverage of every historical input does not guarantee parity on obfuscated phrases.

[Word provenance](../review/WORD-RIGHTS.md) remains unresolved. Do not publish. The v11 integrity transition adds the Python loader, two compatibility files and fuzzy exceptions to the existing 239 entries. The previous 539-entry maintenance inventory adds the loader. Reviewed changes cover guardian.py, the read-only record mount in filesystem_sandbox.py, worker_policy.py change tracking and the policy manifest. The PDF, records, generated JS and original native rule files retain their old digests. Review the runtime changes at [4b0a4d3](https://github.com/kghg/guardian-27/commit/4b0a4d3a39f2edc63789721104b7f57a7df51096) and the separate [manifest transition](https://github.com/kghg/guardian-27/commit/1f82484a80ee6410f7cef9df0446f9051f42a6cd).

The [isolated browser run](https://github.com/kghg/guardian-27/actions/runs/52487022302/job/162375475687) on [the protected transition](https://github.com/kghg/guardian-27/commit/1f82484a80ee6410f7cef9df0446f9051f42a6cd) rebuilt the ZIP to its pinned hash. In each of rules-only and hybrid 320n-s2, Chromium matched 919/919 and encrypted requests in batches of at most 16 returned 919/919 Python blocks tagged mandatory-search. All 13 enabled sets were observed. Four local navigation controls and trusted Enter passed. This exercises the local matcher and transport, not live searches against providers. The separate Bubblewrap step failed with RTM_NEWADDR denied, keeping isolation approval open.

The ZIP grew from 15,227,584 to 19,698,594 bytes. Uncompressed extension files grew from 7,643,302 to 11,218,183 bytes. In a local Node VM comparison of the two integrated search matchers, 31 alternating batches of 32 visible queries after five warmups gave medians of 3.23 and 68.69 microseconds per query. This excludes browser navigation, DNR and IPC. The [integrated tests](../review/integration_test.js) also report standalone batch timing. Variability is expected.

## Historical integrated source review before mandatory restoration

**غير جاهز للإصدار.** توجد الآن نسخة فحص مستقلة تدمج القوائم البديلة مع الإضافة والمحرك. تحسن حجب علامات الصفحات الاصطناعية، وبقي انخفاض التغطية التاريخية وعوائق التوريد والعزل. لا توزّع الملفات أو تستخدمها لترقية جهاز فعلي.

[Integrated rehearsal](../review/README.md) at [c313460](https://github.com/kghg/guardian-27/commit/c3134600454930e786de3add76577eaac4d7801d) supersedes the standalone lab for integration testing only. The ordinary development checkout still contains disputed materials. The allowlisted output does not include the old search data, personal topic list, embedded vocabularies, merged hosts, policy extractions or precompiled historical navigation rules. It preserves the eight separate layers and adds 120 native navigation filters. Python reads the same layer bytes as Chromium. A modified layer invalidated worker state and prevented engine startup. The new [submission guard](../review/submission.js) uses only trusted explicit events. The synthetic unit test recorded zero value reads for an untrusted event and six sensitive or ambiguous control groups.

### Chromium and external packages

The [isolated Ubuntu runner](https://github.com/kghg/guardian-27/actions/runs/52445242623/job/162237824784) rebuilt the same ZIP and loaded the integrated extension in Chromium 156 with the network namespace restricted to loopback. Rules and hybrid workers passed encrypted text decisions, invalid-media handling and the hybrid neutral PNG check. Nine layers were enabled. Two synthetic navigation requests were blocked before local server receipt and two controls arrived. A trusted Enter event on a synthetic form reached the local block page. The new submission guard was tested on limited fixtures only. Manual profile enrollment and other sites are unverified.

All three external test wheels matched exact PyPI sizes and hashes. Neither OSV nor PyPI returned an advisory for these three versions during this run. Pillow and Brotli reviews remain open for the wider environment. The job **failed** at the separate Bubblewrap step. The runner denied loopback address setup. No isolation or distribution approval follows.

### Local integrated results

- The 94-entry internal source ZIP rebuilt identically. The [build instructions](../review/README.md) pin its size and digest. Its 92-component CycloneDX 1.5 inventory passed local schema validation. A one-use Ed25519 receipt passed. Changing the key, signature, digest or archive failed verification. No signing identity or release was created.
- Among 919 historical queries, 160 still matched and 759 were lost. On the 32 visible development examples, both the integrated search matcher and Python query and page decisions blocked 16/16 positives and 4/16 benign inputs. The original search matcher blocked 13/16 and 7/16 respectively. These examples cannot establish comparable real-world protection. Extension files total 7,643,302 bytes uncompressed, versus 9,492,175 in development. Browser policy and Python scoring are still distinct.
- Linux CPython 3.13.5 IPC used the same temporary markers as the earlier study. All three profiles blocked 12/12 query and 12/12 short page markers and allowed both sets of 20 neutral controls. On f1949e3 the page count was 0/12. The new logic can overblock benign short pages. Both hybrid trials used separate verified development assets outside the source inventory. Each allowed neutral PNG, GIF and six short color clips. The one-minute clip remained unknown. There was no positive media accuracy corpus.
- [The lifecycle exercise](../review/exercise.py) ran the previous f1949e3 development service, clean integrated rules staging and return in temporary directories. Five recovery runs passed. This exercises fresh configurations, interrupted setup, collision refusal and old-token rejection. It does not transfer a user profile, recover a signing key or validate an installed platform upgrade.

| Integrated IPC | Arabic query median µs | English query median µs | Child peak KiB |
| --- | ---: | ---: | ---: |
| Rules | 2987.5 | 2901 | 83436 |
| 320n-s2 | 2747 | 2716.5 | 240760 |
| Dual | 2237 | 2268 | 687536 |

The rules process used more peak memory than the f1949e3 measurement of 65,248 KiB. It now parses eight JSON rule layers. Host scheduling and cache state were uncontrolled. No performance guarantee follows. The experiment is unsigned, unapproved and unsuitable for user protection. The full [release checklist](release-process.md) remains binding.

## Previous standalone source review

**غير جاهز للنشر.** تجربة القوائم منفصلة عن إضافة التطوير ولا توفّر الحماية نفسها. لا توزّع ملفات التطوير أو الأرشيف التجريبي. لم تُجمع نتائج من مستخدمين حقيقيين في هذه المراجعة.

**Hold distribution.** The owner confirmed the policy compilation came from external sources. Permission to remove disputed data does not license it. [The experimental builder](../review/README.md) excludes every section of that compilation and the entire merged domain input, including generated artifacts. The working development extension and source TAR still contain unapproved data. Do not attach them to a release. [Source dispositions](../review/sources.md) and the [per-component ledger](../review/inventory.tsv) supplement the earlier nine-section record.

### Evidence by revision

- [The baseline](https://github.com/kghg/guardian-27/commit/1a56d4840eb288ce294e3fa704aa78e86ad3459e) passed [five jobs after retry](https://github.com/kghg/guardian-27/actions/runs/52315467499). Earlier macOS cancellations had no step logs. Runner capacity was not established as the cause.
- On a local Debian 13 x86-64 development checkout with the six log redactions and no changes to the engine or extension, CPython 3.13.5 passed 236 unit tests and 70 maintenance tests. Node 24 passed all 30 JavaScript suites. Five restored assets matched. The full maps matched 239 protected and 539 maintenance hashes. These scopes overlap. Verify redactions against [the six-record ledger](history/redaction-policy.md) on the proposed revision. No review here rewrites history or certifies all historical data.
- On [4fa0d1f](https://github.com/kghg/guardian-27/commit/4fa0d1f3beb80edb32a14ebc5b9351cf9e2aad78), the [isolated Linux browser job](https://github.com/kghg/guardian-27/actions/runs/52367987976/job/161976509680) launched sandboxed Chromium 156 in a new loopback-only network namespace. With disposable settings and a temporary marker, both rules-only and 320n-s2 workers loaded the expected rulesets and performed encrypted allow and block checks. Invalid media could fail or return a non-allow result. The harness called the worker transport directly. Manual Options enrollment and everyday navigation remain unverified.
- The same job independently rebuilt the private policy ZIP to its pinned hash. Eight rule layers were enabled and four local English and Arabic test navigations passed. This confirms admission and the simple query guard on this runner. It does not test every domain or make the experiment suitable for distribution. The separate [weekly gates job](https://github.com/kghg/guardian-27/actions/runs/52367987976/job/161976509942) failed.

### Replacing disputed inputs

The two scopes have different feature sets. Compare [the same development terms and synthetic cases](../review/compare.js) using Node from the root. All numbers below are development measurements. No traffic, live user labels or general accuracy estimates were used.

| Measure | Development | Separate experiment |
| --- | ---: | ---: |
| Historical terms matching | 919 of 919 | 160 of 919 |
| Positive synthetic queries blocked | 13 of 16 | 16 of 16 |
| Benign synthetic queries blocked | 7 of 16 | 4 of 16 |
| Correct synthetic decisions | 22 of 32 | 28 of 32 |
| Median batch time per query in one local run | 63.22 µs | 1.31 µs |
| Uncompressed extension files in bytes | 9,492,175 | 7,517,447 |

Short bilingual examples were visible during design. They cannot outweigh the loss of 759 historical matches. Timings exclude browser startup, networking and DNR execution. The experiment omits pre-navigation enforcement, the engine, models and several matching paths. A smaller extension and lower time do not establish equivalent behavior.

There were 320,473 unique hosts across separate layers. The raw suffix union lost 1,661 names and gained no coverage against the measured development sets. The losses include two exceptions, 1,640 public adult suffixes and 19 bypass suffixes. All 65 seed names were covered by upstream layers without copying the seed file. None of the 20 allowlist or two exception controls were blocked by this set comparison. This is a membership comparison before engine decisions. The [archive checks](../review/verify.py) reproduce it without printing names.

### Engine, privacy and lifecycle

The [IPC method](evaluation/ipc/README.md) was rerun locally in three development modes. Each mode blocked all 12 query markers and allowed all 20 neutral queries. Each missed all 12 corresponding short page markers and allowed all 20 neutral page examples. The two visual modes allowed neutral PNG and GIF and six short color clips per mode. Each one-minute video returned unknown without render data. Treat that boundary as uninspected. No labeled positive media was tested.

| Profile | Earlier child peak KiB | Local rerun KiB | Earlier Arabic query median µs | Rerun µs |
| --- | ---: | ---: | ---: | ---: |
| Rules | 65,240 | 66,776 | 4,006 | 2,027 |
| 320n-s2 | 231,288 | 283,868 | 7,708 | 2,380 |
| Dual | 680,700 | 724,060 | 8,442.5 | 3,615.5 |

The same fixtures reproduced the decision boundary in the [previous runs](evaluation/ipc/README.md). Memory peaks were higher in all three runs, especially 320n-s2. Host, allocator, cache and scheduling effects were not controlled. Repeat matched trials before attributing changes to code. These observations predate the documentation update.

The native socket denial check passed. Five fresh probes covering native controls, rules, Silero, visual inference and workers recorded zero selected Python resolution, connect or datagram events. See [privacy scope](privacy.md). This does not trace every native call. Linux Bubblewrap acceptance requires a separately reviewed root filesystem. Local namespace initialization was denied, so this gate remains open. Browser isolation on a runner cannot certify the media sandbox.

The temporary install and [recovery rehearsal](../review/recovery.py) exercised real bilingual loopback calls, private settings, no-overwrite behavior, interrupted configuration staging, restart, fresh credentials and rejection of the retired token. No signed previous desktop installer is available for an installed upgrade test. Test actual removal, interrupted upgrade, reinstall, recovery with preserved policy counters, lost keys and bilingual recovery UI on each target. Do not copy configuration or tokens into issues.

### P0 supply chain

[Weekly evidence](https://github.com/kghg/guardian-27/actions/runs/52367203057/job/161973835823) separated successful collection from approval. Torch at 547,190,759 bytes exceeded the 268,435,456-byte per-file limit. Twelve files remained quarantined and 17 were deferred under existing budgets. Eight approval gates remained. No staged bytes were activated.

The two feeds both flagged Pillow 13.0.0 and the monitored historical Brotli 1.2.0. Do not count duplicate feed results as separate vulnerabilities. [The media guard](media-dependencies.md) and five local image round trips found no direct restricted import. The published Pillow advisory still listed no patch at review. The Brotli advisory lists 1.2.1 as fixed. There is no standalone Brotli wheel in the trial set. Static linkage and indirect codec exposure are unresolved. The native inventory found 67 native file entries across 17 wheels, without a complete operating-system inventory.

Six version differences involved LiteRT, Brotli, flatbuffers, mpmath, numpy and protobuf. The nine unresolved declarations were backports.strenum, faster-whisper, ml_dtypes, safetensors, sentencepiece, torch, tqdm, transformers and typing-extensions. The separate lab uses none. Keep [optional upgrades](dependency-review.md) pending until a hash-locked compatible closure, native provenance, fresh advisory checks and offline runtime tests are available. No alert was dismissed.

### Proposed release notes for review only

Reserve **Guardian 27 v0.28.0-rc.1** as a proposal after the development manifest's 0.27.0. No tag, manifest change or release is authorized here. The policy lab has its own 0.1.0-dev.1 identity. No production platform is qualified.

| Target | Status | Boundary |
| --- | --- | --- |
| Linux x86-64, CPython 3.13 | Experimental | Temporary service and isolated Chromium tests only. Complete sandbox, installer and recovery outstanding. |
| Windows and macOS | Unsupported for deployment | Portable CI fixtures only. Require native installation, TraceLogging on Windows and platform isolation on macOS. |
| Mobile and other architectures | Unsupported | No installed filtering or recovery evidence. |

For supervised evaluation use [isolated setup](installation.md). A future package needs cleared source for the complete product, a final SBOM including native closure, tested recovery and independent authentication. The lab has [hashes](../review/SHA256SUMS), source and [notices](../review/NOTICES.txt) only for its own contents. Use the existing offline [Ed25519 receipt verifier](../tools/verify_release.py) with a separately authenticated owner public key. No signing fee is needed for this method. No production signature or trusted recovery key exists in this review. Require explicit owner approval of exact verified assets, notes and target platforms before publishing.

No participant outcomes, external contribution counts or adoption claims are established here. Follow the [pilot protocol](pilot.md) only within its safety limits.

## Historical scope and evidence at 266c9d2

The starting point was [main at 266c9d2](https://github.com/kghg/guardian-27/commit/266c9d26b20b348e0b132b2e01ca2bd440854376). GitHub recorded [#51](https://github.com/kghg/guardian-27/pull/51) and [#52](https://github.com/kghg/guardian-27/pull/52) as merged. The [five passing jobs](https://github.com/kghg/guardian-27/actions/runs/52249657155) belong to the head of #52. The [push run on 266c9d2](https://github.com/kghg/guardian-27/actions/runs/52262146950) also passed all five jobs. Check [Actions](https://github.com/kghg/guardian-27/actions) for each subsequent revision.

The table groups merged work by purpose. Internal completion refers to the deliverables shown. Release approval remains separate.

| Section | Deliverable and evidence | Remaining boundary |
| --- | --- | --- |
| 1 Repository review | [Readiness audit](history/oss-readiness-2026-12-24.md), [history index](history/README.md) and [path classification](../maintenance/path-classes.tsv) | Preserve evidence and review historical paths before packaging. |
| 2 Licensing and participation | [License](../LICENSE), [contribution terms](../CONTRIBUTING.md), conduct and private reporting | First-party code remains AGPL-3.0-only, with no CLA. Third-party terms and notices remain separate. |
| 3 User documentation | [Bilingual setup and reporting](https://github.com/kghg/guardian-27/pull/47), troubleshooting and architecture | Manual browser setup still needs clean-machine testing. |
| 4 Regression and CI | [Offline checks](../.github/workflows/pr-checks.yml) and [privacy tests](https://github.com/kghg/guardian-27/pull/46) | Portable tests cover selected contracts only. |
| 5 Integrity | [Current-source baseline](development-baseline.md) and [Linux wheel review](linux-wheel-target.md) | Independently review changes and missing historical Rev B source. |
| 6 Installation and packaging | [Temporary service](https://github.com/kghg/guardian-27/pull/48) and [trial builds](packaging.md) | No signed installer or demonstrated installed recovery. |
| 7 Evaluation | [Synthetic IPC study](evaluation/ipc/README.md) and [media smoke](evaluation/README.md) | No population accuracy or adoption estimate. |
| 8 Delivery verification | [Rebuild and release review](release-process.md) | Trial outputs remain internal. |
| 9 Public participation | [Priorities](roadmap.md), [tasks](../CONTRIBUTING.md#starter-tasks), [maintenance](maintainer-guide.md), [pilot](pilot.md) and this review | Protocol only. No recruitment, submission or external endorsement is claimed. |

## What the numbers establish

At 266c9d2 the [policy](../policy/integrity.json) listed 239 hashes and the [maintenance inventory](../maintenance/rev-n-integrity.json) listed 539. The classification file had 652 entries before the three new guides in this change. Counts describe overlapping scopes. Counting entries cannot authenticate bytes.

The actual [results recorded by #52](https://github.com/kghg/guardian-27/blob/266c9d26b20b348e0b132b2e01ca2bd440854376/docs/release-process.md) cover Linux x86-64 with CPython 3.13.5 at 803685b.

- Recorded passes included 236 Python tests, 70 maintenance tests and 30 JavaScript suites. These units differ and must not be added.
- The review reported 239/239 protected entries, 495 source maintenance entries and 539/539 after restoration, five of five external assets, 41 tracked identities, 12 model records and 17 wheel records.
- It reported matching rebuilt source TAR, 51-entry Chromium ZIP, notice and checksum file. A documentation change can change archive bytes. Repeat [verification](README.md#verification) and the [delivery check](release-process.md) on the selected commit.

These are previous local findings. The five GitHub jobs run regression checks, a Linux rules install and portable fixtures on Ubuntu 24.04, Windows 2025 and macOS 26 runners. They do not establish installed Windows or macOS support, Linux sandbox enforcement, browser coverage or mobile support. No user, download, impact or cost projection follows from these tests.

## Historical priorities at 266c9d2

1. **P0 Rights and dependencies.** Resolve [aggregate and derived list rights](domain-source-review.md), preserve attributions and review Pillow, Brotli, optional runtime compatibility, native components and model terms. Reconcile final bytes with source, notices and a package-specific SBOM.
2. **P0 Trust and privacy.** Resolve prior quarantine approval and size failures and supply-chain metadata and native review failures. Rerun both gates on the target. Review the baseline independently. Decide how to handle the 14 historical workspace references in four records documented by #52. Inspect nested logs and binary metadata without publishing private values.
3. **P1 Platform evidence.** Verify installed Chromium behavior, Linux Bubblewrap enforcement, Windows TraceLogging, macOS isolation, blocked egress, credential storage and removal. Test clean install, updates, interrupted upgrades, rollback and uninstall. Narrow platform claims to evidence.
4. **P2 Owner decision.** Verify signatures and checksums independently, rehearse key recovery and confirm private reporting. Review the exact version, supported targets, source, binaries, notes and destination against the [full checklist](release-process.md). Keep distribution frozen until explicit approval. Any outreach or application is a separate future decision.
