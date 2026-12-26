# Legacy text model boundaries

[Archive](../README.md) · [Source](../../../text_ml.py) · [Engine](../../../guardian.py) · [Regression tests](../../../tests/test_legacy_text_boundary.py)

The standalone train command can write joblib data and eval uses a training stack. The old check example reaches a disabled loader. Guardian rejects trusted local pickle inference. Do not enable it or load untrusted model files.

The legacy in-memory checker can append review text to CSV when explicitly requested. Logging defaults to off. Tests use synthetic scores and stub optional training imports. They check rules-only operation with the module unavailable, without claiming to exercise model training.

Keep the source for now. Standalone callers are unknown and the filesystem sandbox includes Python modules by pattern.
