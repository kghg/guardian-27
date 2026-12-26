"""Rev O stage-2 explicit-image classifier (viddexa/nsfw-detection-2-nano, EfficientNet-B0, Apache-2.0).

Runs ONLY for ambiguous stage-1 results (NudeNet 320n in [0.05, 0.55)). It can escalate to block, never downgrade.
Pinned bytes; no downloads; local CPU inference with the same thread budget as NudeNet.
Measured on the Rev O eval set (158 adult-art positives / 531 negatives): 320n recall 0.228 -> 0.449 at FP 7 -> 8;
2-fold CV 100/100 folds better (logs/rev-o/o3-cv.json). Mean added cost about 1.3 ms per image (runs on ~16%).
"""
import hashlib
import math

import numpy as np

NANO = (16075426, "6ba5c6182f47174bf089c0d3a7f437d3dd89f61c287245390927afc34437cbf5")
LABELS = ("safe", "hentai", "porn", "sexy", "drawing")
BAND_LOW, ESCALATE_AT = 0.05, 0.70
_MEAN = np.array([0.485, 0.456, 0.406], np.float32)
_STD = np.array([0.47853944, 0.4732864, 0.47434163], np.float32)


def validate_stage2_bytes(data: bytes) -> bytes:
    size, expected = NANO
    if not isinstance(data, bytes) or len(data) != size:
        raise ValueError("stage2 weight size or type")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("stage2 weight digest")
    return data


def load_stage2(path) -> bytes:
    from signed_updates import read
    return validate_stage2_bytes(read(path, NANO[0]))


class ExplicitClassifier:
    """score_array(BGR uint8 HxWx3) -> (p(hentai)+p(porn), label)."""

    def __init__(self, model_bytes: bytes):
        from runtime_privacy import private_ort
        ort = private_ort()
        model_bytes = validate_stage2_bytes(model_bytes)
        o = ort.SessionOptions()
        o.intra_op_num_threads = 2
        o.inter_op_num_threads = 1
        o.execution_mode = ort.ExecutionMode.ORT_SEQUENTIAL
        self.s = ort.InferenceSession(model_bytes, sess_options=o, providers=["CPUExecutionProvider"])
        i, out = self.s.get_inputs(), self.s.get_outputs()
        if (len(i) != 1 or i[0].name != "pixel_values" or i[0].type != "tensor(float)" or list(i[0].shape) != [1, 3, 224, 224]
                or len(out) != 1 or out[0].name != "logits" or list(out[0].shape) != [1, 5]):
            raise ValueError("stage2 model contract")

    def score_array(self, array):
        import cv2
        if array.ndim != 3 or array.shape[2] != 3 or min(array.shape[:2]) < 1:
            raise ValueError("image shape")
        x = cv2.resize(cv2.cvtColor(array, cv2.COLOR_BGR2RGB), (224, 224), interpolation=cv2.INTER_NEAREST).astype(np.float32) / 255.0
        z = self.s.run(["logits"], {"pixel_values": ((x - _MEAN) / _STD).transpose(2, 0, 1)[None]})[0][0].astype(np.float64)
        if z.shape != (5,) or not np.isfinite(z).all():
            raise ValueError("invalid stage2 output")
        e = np.exp(z - z.max()); p = e / e.sum()
        score = float(p[1] + p[2])
        if not math.isfinite(score) or not 0 <= score <= 1.000001:
            raise ValueError("invalid stage2 score")
        return min(score, 1.0), LABELS[int(np.argmax(p))]
