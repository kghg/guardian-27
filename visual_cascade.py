"""Explicit opt-in dual-model inference. No model downloads or silent degradation."""
from pathlib import Path
import hashlib
import math

WEIGHTS = {
    320: (12150158, 'c15d8273adad2d0a92f014cc69ab2d6c311a06777a55545f2c4eb46f51911f0f'),
    640: (103538690, '04fe3d77980780c1f8297dc6d7f942fd5b3abe6942a188f742a85241e4f634eb'),
}


def validate_weight_bytes(data: bytes, resolution: int) -> bytes:
    """Return the exact immutable bytes approved by the pinned inventory."""
    size, expected = WEIGHTS[resolution]
    if not isinstance(data, bytes) or len(data) != size:
        raise ValueError("visual weight size or type")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("visual weight digest")
    return data


def load_verified_weight(path, resolution: int) -> bytes:
    from signed_updates import read
    size, _ = WEIGHTS[resolution]
    return validate_weight_bytes(read(path, size), resolution)


def verify_weight(path, resolution: int) -> None:
    load_verified_weight(path, resolution)


class VisualCascade:
    def __init__(self, primary, secondary, mode):
        if mode not in ('dual', 'cascade'):
            raise ValueError('visual mode')
        self.primary, self.secondary, self.mode = primary, secondary, mode

    @staticmethod
    def _validated(result):
        score, label = result
        if not math.isfinite(score) or not 0 <= score <= 1 or not isinstance(label, str):
            raise ValueError('invalid visual result')
        return score, label

    def score_array(self, array):
        first = self._validated(self.primary.score_array(array))
        # 0.55 is the existing blocking threshold. Strong blocks cannot be vetoed.
        if first[0] >= 0.55:
            return first
        # Experimental heuristic only. A zero primary risk is not proof of safety.
        # Always retain the more conservative result; failures propagate as unknown.
        if self.mode == 'cascade' and first[0] == 0 and max(array.shape[:2]) < 640:
            return first
        second = self._validated(self.secondary.score_array(array))
        return max((first, second), key=lambda result: result[0])


class Stage2Cascade:
    """Rev O: NudeNet 320n first; the small explicit classifier is consulted only in the ambiguous band
    [BAND_LOW, 0.55). It may escalate to a block (score >= ESCALATE_AT), never lower a stage-1 score.
    Failures propagate (unknown), as in VisualCascade."""
    def __init__(self, primary, stage2, low=None, escalate=None):
        from visual_stage2 import BAND_LOW, ESCALATE_AT
        self.primary, self.stage2 = primary, stage2
        self.low = BAND_LOW if low is None else low
        self.escalate = ESCALATE_AT if escalate is None else escalate

    def score_array(self, array):
        first = VisualCascade._validated(self.primary.score_array(array))
        if first[0] >= 0.55 or first[0] < self.low:
            return first
        second = VisualCascade._validated(self.stage2.score_array(array))
        if second[0] >= self.escalate:
            return max(second[0], 0.55), 'stage2:' + second[1]
        return first


MODES = ('320n', '320n-s2', 'dual', 'cascade')


def build_detector(root, mode, detector):
    if mode not in MODES:
        raise ValueError('visual mode')
    root = Path(root)
    primary = detector(load_verified_weight(root / "320n.onnx", 320), resolution=320)
    if mode == "320n":
        return primary
    if mode == "320n-s2":
        from visual_stage2 import ExplicitClassifier, load_stage2
        return Stage2Cascade(primary, ExplicitClassifier(load_stage2(root / "nano-s2.onnx")))
    secondary = detector(load_verified_weight(root / "640m.onnx", 640), resolution=640)
    return VisualCascade(primary, secondary, mode)
