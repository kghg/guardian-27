# Claude for Open Source — maintainer review draft

**Hold for evidence and owner review.** This public worksheet contains no account email or private pilot data. It has not been submitted. Review the [current program page](https://claude.com/contact-sales/claude-for-oss) before using the text. If the form has only two narrative fields, use the first two answers and include the relevant evidence links there.

GitHub handle: `kghg` · Repository: https://github.com/kghg/guardian-27

## Tell us about your work

I maintain Guardian, a Chromium extension and Python engine for filtering adult content locally. I want Arabic speakers to be able to check why a search was blocked and help correct a mistake without handing over their browsing history.

For example, a contributor can test whether adding a vowel mark to the harmless phrase “علامة تجريبية” changes the decision. Our [Arabic and English fixture](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/tools/bench_rule_fixture.py) uses temporary rules so anyone can inspect the expected behavior. The [results](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/docs/evaluation/README.md) include 18 synthetic text cases and neutral media checks. They show how to reproduce specific decisions. Real-world accuracy is still unmeasured.

Rules-only mode checks text and URLs. Hybrid mode adds local visual analysis. The [privacy review](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/docs/privacy.md) describes what the browser can read, how it talks to the local service and what still needs platform testing.

Guardian is early in development. Through [PR #37](https://github.com/kghg/guardian-27/pull/37), all merged pull requests came from my account. I have no verified active-user, installation, pilot or downstream adoption numbers. The [asset release](https://github.com/kghg/guardian-27/releases/tag/v27-rev-n) supplies files for engineering checks. Redistribution rights, dependency review and integrity discrepancies still [block distribution](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/docs/release-process.md). I want a first-time contributor to be able to report a false block and submit a regression test without disclosing a real search.

## How will you use Claude to contribute to open source?

I will use Claude to turn a public, synthetic bug report into a small regression test, trace the decision through the extension and Python rules, and explain the proposed fix in Arabic and English. I will ask it to look for legitimate phrases the fix might accidentally block. I will run the tests, inspect the diff and make the merge decision myself.

I will also use Claude to review changes to local messaging, check translations and accessibility, and guide first-time contributors through review. I will keep private vulnerability reports, browsing data, personal configurations and unredacted logs out of prompts. Security, licensing and release sign-off stay with me.

Over six months I plan to deliver a triage guide, bilingual regression cases, a security boundary review, a tested setup walkthrough, a dependency and rollback report, and a public summary of verified progress and unresolved issues.

## Other information

My first-party code is [AGPL-3.0-only](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/README.md). [External components](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/sbom/THIRD_PARTY_NOTICES.md) retain their own terms. Review the [license](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/LICENSE), [SBOM](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/sbom/sbom.cdx.json), [private reporting policy](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/SECURITY.md) and [contribution guide](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/CONTRIBUTING.md). The [CI run](https://github.com/kghg/guardian-27/actions/runs/52051860417) covers portable fixtures and a Linux rules installation. Installed browser behavior and cross-platform media isolation need further testing.

## Six-month work plan

| Month | Proposed deliverable | How I will check it |
|---|---|---|
| 1 | Triage public issues, group duplicates and write a starter task with a synthetic reproduction. | Follow the steps in a clean checkout and check the report for sensitive data. |
| 2 | Pair Arabic normalization cases with legitimate phrases and English controls. | Record expected and observed outcomes for false blocks, misses and unknown decisions separately. |
| 3 | Review local IPC, sandbox and logging changes. | Add negative tests for verified defects and document boundaries the tests cannot exercise. |
| 4 | Produce a bilingual installation walkthrough and keyboard navigation checklist. | Repeat on a clean test system and label untested platforms. |
| 5 | Review dependency diffs, notices, component hashes and recovery. | Reconcile the SBOM with the candidate files and demonstrate rollback without weakening signature checks. |
| 6 | Draft release notes, acknowledge actual contributions and report progress. | Link each outcome to a test or merged change. Publish remaining blockers even if no release is possible. |

## Maintainer evidence check — exclude from form text

Snapshot on 27 December 2026 at [d06bd67](https://github.com/kghg/guardian-27/commit/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4). Refresh before applying.

- [Merged PR history](https://github.com/kghg/guardian-27/pulls?q=is%3Apr+is%3Amerged+sort%3Acreated-asc) through #37 shows 34 merges into main, all from the owner account. That gives zero distinct external PR authors in this snapshot. It does not measure informal help. Cross-check the [contributor graph](https://github.com/kghg/guardian-27/graphs/contributors) separately.
- To reproduce, paginate the [pull request API](https://api.github.com/repos/kghg/guardian-27/pulls?state=closed&per_page=100). Retain numbers up to 37 with a merge timestamp and base main. Compare author IDs with the [repository owner ID](https://api.github.com/repos/kghg/guardian-27). Count distinct non-owner human authors. For a future application, recalculate over the program's current window.
- The [release list](https://github.com/kghg/guardian-27/releases) contained one Rev N asset collection with [five restoration inputs](https://github.com/kghg/guardian-27/blob/d06bd67fb6fca85e9c95544df1e9b8a50d2750d4/tools/fetch_large_files.sh). Automated restoration can fetch them. Do not use asset counts as user or install counts.
- No verified pilot results or dependency counts are supplied. This snapshot does not establish a published eligibility route. Check any applicant-level contributions separately with the maintainer. Avoid claims of ecosystem reliance without independent evidence.
