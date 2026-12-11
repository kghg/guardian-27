# Guardian 21.0 — dual-model evaluation candidate

Read START_HERE.md, V21_MASTER_PROMPT.md and reports/V21_ACCEPTANCE.md. All prior requirements and historical reports retained.

Local-only Chrome extension + loopback Python server. See `START_HERE.md`, `V20_MASTER_PROMPT.md`, `reports/V20_ACCEPTANCE.md`.

1. Review `LOCAL_ONLY_SETUP.md` and `HYBRID_SETUP.md` in light of current report; install only reviewed hash-verified dependencies. Strict native network isolation presently requires Linux.
2. Create private config (`python tools/init_config.py --help`); enroll the installed extension origin. Start `python server.py guardian_config.json` using the matching V20 extension. Do not mix IPC v1/v2 versions.
3. Verify source: `python tools/check_locked_policy.py`. Run `python -m unittest discover -s tests`, all `tests/test_*.js`, and `python tools/security_verify.py --browser --actual-model`; inspect actual exit/results.
4. Follow the current prompt for installed browser/device checks; synthetic tests are not release approval.

Old README: `docs/archive/README_through_V19.md`. No hidden persistence, no external classification, owner-authorized recovery.
