# Guardian 27.0 — security candidate

Start with [START_HERE.md](START_HERE.md), [developer guide](docs/README.md) and [acceptance evidence](reports/V27_ACCEPTANCE.md). See [setup](LOCAL_ONLY_SETUP.md) and [hybrid configuration](HYBRID_SETUP.md). Verify the installed cryptography version is 51.0.1 and use a separately reviewed complete platform lock; the bundled candidate inventory is incomplete.

Run `python tools/check_locked_policy.py`, `python -m unittest discover -s tests`, each `tests/test_*.js` with Node, and both isolated model smoke modes. Real installed browser and remaining security gates are separate. See [Rev O results](REPORT_REV_O.md) for the recorded measurements.
