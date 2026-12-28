# Guardian 27 · تقرير الأقسام التسعة

**28 December 2026 · Hold public distribution.** اكتملت أعمال التجهيز الداخلي الموثقة، وما زالت حقوق التوزيع والأمان والعزل والتوقيع والاستعادة تتطلب أدلة مستقلة. لا توجد هنا نتيجة اعتماد لمنصة أو تقدير لعدد المستخدمين.

Guardian combines a Chromium extension and a local Python service for Arabic and English adult-content filtering. It can miss content and block benign pages. Start with [isolated setup](installation.md), [limitations](KNOWN_LIMITATIONS.md) and [support](../SUPPORT.md). The Rev N large-file collection is insufficient to install the product.

## Scope and evidence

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

## Next decisions in order

1. **P0 Rights and dependencies.** Resolve [aggregate and derived list rights](domain-source-review.md), preserve attributions and review Pillow, Brotli, optional runtime compatibility, native components and model terms. Reconcile final bytes with source, notices and a package-specific SBOM.
2. **P0 Trust and privacy.** Resolve prior quarantine approval and size failures and supply-chain metadata and native review failures. Rerun both gates on the target. Review the baseline independently. Decide how to handle the 14 historical workspace references in four records documented by #52. Inspect nested logs and binary metadata without publishing private values.
3. **P1 Platform evidence.** Verify installed Chromium behavior, Linux Bubblewrap enforcement, Windows TraceLogging, macOS isolation, blocked egress, credential storage and removal. Test clean install, updates, interrupted upgrades, rollback and uninstall. Narrow platform claims to evidence.
4. **P2 Owner decision.** Verify signatures and checksums independently, rehearse key recovery and confirm private reporting. Review the exact version, supported targets, source, binaries, notes and destination against the [full checklist](release-process.md). Keep distribution frozen until explicit approval. Any outreach or application is a separate future decision.
