# Current local verification
From project root (approved environment):
- `python tools/check_locked_policy.py`
- `python -m unittest discover -s tests`
- `for f in tests/test_*.js; do node "$f" || exit; done`
- `python tests/browser_v25_shadow.py` (Python Playwright/Chromium fixture)
- `python tools/compare_v25.py /path/to/trusted/v24/adult_filter.py`
- `node tools/compare_search_v25.js /path/to/trusted/v24/locked_search.js /path/to/trusted/v24/locked_search_data.js`
- `python tools/real_isolated_smoke.py --visual-mode 320n` and `--visual-mode dual`
These are not release certification. See V25 acceptance.
