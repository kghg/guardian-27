# Guardian 27 · Developer guide

[Overview بالعربية](../.github/README.md) · [Rev O changes](../CHANGELOG_REV_O.md) · [Measurements](../REPORT_REV_O.md)

Guardian combines a Chromium extension with a local Python service. Start with the symptom you want to investigate. Versioned reports describe the revision that produced them.

## Where to start

| Symptom or task | Read first | Follow the decision |
| --- | --- | --- |
| A search is blocked unexpectedly | [Search routes](../extension/search_routes.js) | [Query checks](../extension/search_guard.js) and [locked search](../extension/locked_search.js) |
| A post disappears or a control stops responding | [Page integration](../extension/content.js) | [Site adapters](../extension/adapters.js) and [styles](../extension/content.css) |
| Browser and local service disagree | [Extension transport](../extension/secure_ipc.js) | [Python transport](../secure_ipc.py) and [profiles](../profiles.py) |
| Video decisions vary across frames | [Media scan](../media_scan.py) | [Temporal logic](../temporal.py) and [segmented video](../segmented_video.py) |
| A model fails to load | [Local models](../local_models.py) | [Trust checks](../model_trust.py) and [asset locations](../LARGE_FILES.md) |

For a reproducible bug report, use a synthetic example. Record the profile, browser version, expected decision and actual result. Keep private configuration, browsing history, cookies and user media out of reports.

## Verification

Run these independent checks from the repository root with Python 3. They need no network access.

```sh
python3 -S maintenance/monitor.py --mode integrity --source-only
python3 -S maintenance/monitor.py --mode integrity
python3 -S tools/check_locked_policy.py
```

| Check | What the result means |
| --- | --- |
| Source inventory | Compares the entries in [the maintenance inventory](../maintenance/rev-n-integrity.json) outside `models/` and `wheelhouse/`. |
| Full inventory | Also checks packaged binaries. A fresh clone lacks five [release assets](../LARGE_FILES.md). Verify their individual hashes when restoring them. |
| Locked policy | Independently compares protected files with [the policy manifest](../policy/integrity.json). Read the [current-source review](development-baseline.md) for the 28 historical holds resolved in policy v7. Stop on any mismatch. Compare against a separately trusted revision before accepting a change. |

A passing source check alone cannot establish release readiness. The maintenance inventory tracks packaging changes. Previous packaging inventories remain available in Git history.

## Desktop setup

1. Review [the installer](../tools/install_local.py) and [setup requirements](../START_HERE.md). Prepare a complete, approved offline dependency lock for the target platform. A clone alone does not provide a complete installation.
2. Choose [rules only](../LOCAL_ONLY_SETUP.md) or [hybrid](../HYBRID_SETUP.md). Review model licensing before enabling visual analysis.
3. Once the review and setup are complete, `python3 start_guardian.py` selects a local configuration and runtime. The launcher's legacy “Guardian 20” label predates Rev O.

| Choice | Private configuration | Local environment | Entry point |
| --- | --- | --- | --- |
| 1 · Rules | `~/.guardian/rules.json` | `rules-venv` | [run_rules.py](../run_rules.py) |
| 2 · Hybrid | `~/.guardian/hybrid.json` | `visual-venv` | [server.py](../server.py) |

For browser integration, review the [manifest](../extension/manifest.json) and [extension guide](../extension/README.md). For mobile porting, check the [platform coverage notes](../platform/README.md). Confirm current behavior against the implementation and [tests](../tests/).
