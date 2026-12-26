# Claude for Open Source — maintainer draft

Private review of the wording and a fresh evidence check are required before submitting. Do not submit while release and adoption evidence remains incomplete. Replace moving links with commit permalinks at review time.

## Tell us about your work

I maintain [Guardian](https://github.com/kghg/guardian-27), a Chromium extension and local Python service for filtering adult content. I want Arabic-speaking households to be able to evaluate tools in their own language without sending sensitive browsing material to a remote classifier. Arabic diacritics and mixed scripts make regression testing important. The [search contracts](../../contracts/) and [synthetic fixtures](../evaluation/README.md) give contributors concrete examples to review.

The [extension](../../extension/manifest.json) applies browser rules. The [engine](../../guardian.py) can run text and domain checks without loading a visual model. Hybrid mode adds local media analysis. I document the [privacy boundaries](../privacy.md) because local processing still leaves browser permissions, credentials, native libraries and platform logging to review.

Guardian is a development candidate. I have no verified measurements of active users, pilot organizations, installations, downloads attributable to use or sustained external participation. I do not count an asset download as an installation. The [public assets](https://github.com/kghg/guardian-27/releases) support engineering checks. [Release blockers](../release-process.md) include redistribution rights, dependency review and integrity evidence. The current value I can demonstrate is inspectable Arabic-language filtering work, reproducible fixtures and a path for contributors to challenge decisions. I cannot yet quantify community impact.

## How will you use Claude to contribute to open source?

I will use Claude to group duplicate reports, draft safe reproductions, explain diffs in Arabic and English, generate regression tests and prepare review notes. I will keep private reports, browsing data, personal configurations and unredacted logs out of prompts. I will verify changes manually and retain responsibility for security and release decisions.

| Month | Intended outcome |
|---|---|
| 1 | Triage the backlog into reproducible issues with safe examples and identify starter tasks. |
| 2 | Pair with contributors on Arabic normalization tests and review false blocks and misses separately. |
| 3 | Review IPC, sandbox and local storage changes and add regression coverage for verified fixes. |
| 4 | Improve installation guidance, keyboard accessibility and translations through supervised walkthroughs. |
| 5 | Compare dependency changes, license evidence and SBOM entries. Prepare upgrade and rollback tests. |
| 6 | Summarize verified outcomes, credit contributors and draft release notes with unresolved risks. |

## Other information

My [first-party code](../../LICENSE) is AGPL-3.0-only. [Third-party components](../../sbom/THIRD_PARTY_NOTICES.md) retain their own terms. Review the [SBOM](../../sbom/sbom.cdx.json), [security policy](../../SECURITY.md), [contribution process](../../CONTRIBUTING.md), [workflow history](https://github.com/kghg/guardian-27/actions), [contributor history](https://github.com/kghg/guardian-27/graphs/contributors) and [historical records](../history/README.md). The [portable and installation run](https://github.com/kghg/guardian-27/actions/runs/51971410589) covers selected fixtures. Full cross-platform operation, population-level accuracy and pilot outcomes remain unverified.
