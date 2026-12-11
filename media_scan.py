#!/usr/bin/env python3
"""
media_scan.py - فحص الصور / GIF / الفيديو (كشف عري + OCR للنص داخل الصورة)

المتطلبات:
    pip install nudenet opencv-python pillow pytesseract
    + برنامج tesseract (و language pack العربية:  tesseract-ocr-ara)

كيف يعمل:
  صورة  -> كاشف العري + OCR (نسخة عادية ومعكوسة الألوان) -> النص يمر على adult_filter
  GIF   -> عدة إطارات
  فيديو -> المسار المعتمد temporal.py يفحص كل الإطارات المفكوكة ضمن الميزانية؛ لا يسمح من عينة فقط.
القرار: block / review / allow / error.  أي فشل فحص => "error" (والأفضل التعامل معه كمحظور: fail_closed)

الاستخدام:
    python media_scan.py blocklist.txt file1.jpg clip.mp4 ...
"""
import os
import sys
import tempfile
import time, math

import cv2
import numpy as np
from PIL import Image

from adult_filter import Filter

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".heic", ".tiff"}
GIF_EXT = {".gif", ".apng"}
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".m4v", ".3gp", ".flv"}

# أصناف NudeNet v3 الصريحة (تحقق من أسماء الأصناف في النسخة المثبّتة عندك)
EXPLICIT_CLASSES = {"FEMALE_GENITALIA_EXPOSED", "MALE_GENITALIA_EXPOSED", "FEMALE_BREAST_EXPOSED",
                    "ANUS_EXPOSED", "BUTTOCKS_EXPOSED"}
SUGGESTIVE_CLASSES = {"FEMALE_BREAST_COVERED", "FEMALE_GENITALIA_COVERED", "BUTTOCKS_COVERED", "ANUS_COVERED"}


def postprocess_candidates(output, *geometry):
    """Vectorize the upstream 0.2 candidate gate; preserve its order and NMS.

    Upstream squeezes singleton dimensions, so pad exactly one survivor with
    a zero-score column. No candidate at or above the original gate is removed.
    Input is already checked for shape, finite values and score bounds.
    """
    from nudenet.nudenet import _postprocess

    keep = np.max(output[0, 4:, :], axis=0) >= 0.2
    candidates = output[:, :, keep]
    count = candidates.shape[2]
    if count == 0:
        return []
    if count == 1:
        candidates = np.concatenate((candidates, np.zeros_like(candidates)), axis=2)
    return _postprocess([candidates], *geometry)


class NudeNetDetector:
    """كاشف عري محلي (لا يرسل الصور لأي خادم). يأخذ مسار صورة ويرجع (أعلى_درجة, الصنف)."""

    def __init__(self, model_path=None, resolution=320):
        from runtime_privacy import install
        install()
        from importlib.metadata import version
        if version("nudenet") != "3.4.2":raise ValueError("unsupported NudeNet version")
        from nudenet import NudeDetector
        import onnxruntime as ort
        # Keep inference local and avoid an unconstrained native thread pool.
        ort.disable_telemetry_events()
        if model_path is None:
            from pathlib import Path
            import nudenet
            model_path=str(Path(nudenet.__file__).resolve().parent/'320n.onnx')
        if type(resolution) is not int or resolution not in (320, 640):
            raise ValueError("visual resolution")
        from visual_cascade import load_verified_weight, validate_weight_bytes
        model_bytes = (validate_weight_bytes(model_path, resolution)
                       if isinstance(model_path, bytes)
                       else load_verified_weight(model_path, resolution))
        options=ort.SessionOptions()
        options.intra_op_num_threads=2
        options.inter_op_num_threads=1
        options.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
        # NudeNet 3.4.2 detect() uses these attributes. Reuse official preprocessing/postprocessing.
        class LocalDetector(NudeDetector):
            def __init__(self, verified_model):
                self.onnx_session=ort.InferenceSession(verified_model,sess_options=options,providers=['CPUExecutionProvider'])
                self.input_width=self.input_height=resolution
                inputs = self.onnx_session.get_inputs()
                outputs = self.onnx_session.get_outputs()
                if len(inputs) != 1 or inputs[0].name != "images" or inputs[0].type != "tensor(float)" or len(inputs[0].shape) != 4 or inputs[0].shape[1] != 3 or len(outputs) != 1 or outputs[0].name != "output0" or outputs[0].type != "tensor(float)" or len(outputs[0].shape) != 3 or outputs[0].shape[1] != 22:
                    raise ValueError("visual model contract")
                self.input_name=inputs[0].name

            def detect(self, image_path):
                from nudenet.nudenet import _read_image
                blob, xr, yr, xp, yp, w, h = _read_image(image_path, resolution)
                raw = self.onnx_session.run(["output0"], {self.input_name: blob})
                out = raw[0]
                if out.shape != (1, 22, 2100 if resolution == 320 else 8400) or not np.isfinite(out).all() or np.any(out[:, 4:, :] < 0) or np.any(out[:, 4:, :] > 1):
                    raise ValueError("invalid raw model output")
                return postprocess_candidates(out, xp, yp, xr, yr, w, h, resolution, resolution)
        self.det=LocalDetector(model_bytes)

    def score_array(self, array):
        from visual_regions import regions
        if array.ndim != 3 or array.shape[2] != 3:raise ValueError('image shape')
        h,w=array.shape[:2]
        best=self.score(array)
        # Additional bounded evidence for panoramas, inspired by Basar. Full image is always inspected.
        # Never replace a risk score with a lower regional score or allow on partial inference.
        for x,y,cw,ch in regions(w,h):
            result=self.score(np.ascontiguousarray(array[y:y+ch,x:x+cw]))
            if result[0]>best[0]:best=result
        return best

    def score(self, path):
        best, label, soft = 0.0, "", 0.0
        for d in self.det.detect(path):
            c, s = d.get("class", ""), float(d.get("score", 0))
            if not math.isfinite(s) or not 0 <= s <= 1 or not isinstance(c,str) or not c:
                raise ValueError("invalid detector output")
            if c in EXPLICIT_CLASSES and s > best:
                best, label = s, c
            elif c in SUGGESTIVE_CLASSES:
                soft = max(soft, s * 0.5)  # الأصناف المغطاة تُحتسب بنصف الوزن => مراجعة لا حظر
        return (best, label) if best >= soft else (soft, "suggestive")


# ------------------------------------------------------------------ OCR
def _ocr_langs():
    try:
        import pytesseract
        have = set(pytesseract.get_languages(config=""))
    except Exception:
        return None
    wanted = [l for l in ("eng", "ara", "heb") if l in have]
    return "+".join(wanted) or None


_LANGS = None


def ocr_text(bgr: np.ndarray) -> str:
    """OCR على نسختين (عادية + معكوسة) لأن النص الأبيض على خلفية داكنة شائع."""
    global _LANGS
    try:
        import pytesseract
    except ImportError as exc:
        raise RuntimeError("ocr unavailable") from exc
    if _LANGS is None:
        _LANGS = _ocr_langs() or "eng"
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape
    if max(h, w) < 1000:  # تكبير الصور الصغيرة يحسّن القراءة
        gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    parts = []
    for img in (gray, 255 - gray):
        try:
            parts.append(pytesseract.image_to_string(img, lang=_LANGS, config="--psm 11", timeout=3))
        except Exception as exc:
            raise RuntimeError("ocr unavailable") from exc
    return "\n".join(parts)


# ------------------------------------------------------------------ أخذ الإطارات
def frames_from_image(path):
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        im = Image.open(path).convert("RGB")
        img = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    return [img]


# Timed media must use temporal.py / segmented_video.py (all decoded frames).

# ------------------------------------------------------------------ الفاحص
NEAR_DUP_BLOCK, NEAR_DUP_BLOCK_TOL, NEAR_DUP_MEAN_TOL = 8, 6.0, 1.5


def near_duplicate(a, b):
    """Rev O / O6: True only when b is visually the same frame as a (codec noise level everywhere).
    Every 8x8 block's mean absolute difference must stay <= 6/255 and the global mean <= 1.5/255, so any
    changed region of a block or more (overlay, cut, insert) is re-scanned. Shapes must match exactly."""
    if a.shape != b.shape:
        return False
    d = cv2.absdiff(a, b)
    if float(d.mean()) > NEAR_DUP_MEAN_TOL:
        return False
    h, w = d.shape[:2]
    m = cv2.resize(d, (max(1, w // NEAR_DUP_BLOCK), max(1, h // NEAR_DUP_BLOCK)), interpolation=cv2.INTER_AREA)
    return float(m.max()) <= NEAR_DUP_BLOCK_TOL


class MediaScanner:
    def __init__(self, rules: Filter, detector=None, block_score=0.55, review_score=0.30,
                 use_ocr=True, fail_closed=True, text_check=None, near_dup=True):
        self.near_dup = bool(near_dup)
        self.rules, self.detector = rules, detector
        self.block_score, self.review_score = block_score, review_score
        self.use_ocr, self.fail_closed = use_ocr, fail_closed
        self.text_check=text_check

    def _frames(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext in VIDEO_EXT:
            raise ValueError("temporal coverage unsupported")
        if ext in GIF_EXT or ext in IMAGE_EXT or not ext:
            with Image.open(path) as im:
                if getattr(im, "n_frames", 1) != 1 or im.width * im.height > 12000000:
                    raise ValueError("animated or oversized image")
            return "image", frames_from_image(path)
        
        raise ValueError(f"unsupported type: {ext}")

    def scan_frames(self, frames, kind="image", deadline=None, session_cache=None):
        deadline=deadline if deadline is not None else time.monotonic()+20
        r={"decision":"unknown","frames":0,"max_score":0.,"label":"","ocr_hits":[],"coverage":"partial"}
        try:
            if self.detector is None:raise RuntimeError("detector unavailable")
            import hashlib
            seen=set();anchor=None
            r["unique_frames"]=0;r["near_dup_frames"]=0
            for fr in frames:
                if time.monotonic()>=deadline:raise TimeoutError()
                # Exact duplicate reuse only inside the same scan; never perceptual similarity.
                if not isinstance(fr,np.ndarray) or fr.dtype!=np.uint8 or fr.ndim!=3 or fr.shape[2]!=3 or not 0<fr.shape[0]*fr.shape[1]<=12000000:
                    raise ValueError("frame contract")
                hasher=hashlib.sha256(str((fr.shape,str(fr.dtype))).encode())
                # Immutable-for-this-call C-order snapshot; no copy for contiguous frames.
                hasher.update(memoryview(fr).cast("B") if fr.flags.c_contiguous else fr.tobytes())
                digest=hasher.digest()
                if digest in seen:r["frames"]+=1;continue
                seen.add(digest);r["unique_frames"]+=1
                # Rev O / O6: reuse the last fully checked frame's result for a visually identical frame.
                if self.near_dup and anchor is not None and near_duplicate(anchor[0],fr):
                    score,label=anchor[1];r["frames"]+=1;r["near_dup_frames"]+=1
                    if score>r["max_score"]:r["max_score"],r["label"]=score,label
                    continue
                cached=session_cache.get(digest) if session_cache is not None else None
                if cached is not None:
                    score,label=cached;r["frames"]+=1;anchor=(fr,cached)
                    if score>r["max_score"]:r["max_score"],r["label"]=score,label
                    continue
                if hasattr(self.detector,"score_array"):score,label=self.detector.score_array(fr)
                else:
                    with tempfile.TemporaryDirectory() as tmp:
                        p=os.path.join(tmp,"frame.png")
                        if not cv2.imwrite(p,fr):raise IOError()
                        score,label=self.detector.score(p)
                if not math.isfinite(score) or not 0<=score<=1:raise ValueError()
                r["frames"]+=1
                if score>r["max_score"]:r["max_score"],r["label"]=score,label
                if score>=self.block_score:r["decision"]="block";return r
                if self.use_ocr:
                    text=ocr_text(fr)
                    if self.rules.check(text)["blocked"]:r["decision"]="block";r["ocr_hits"]=["ocr-rule"];return r
                    if self.text_check and text.strip():
                        tr=self.text_check(text,kind="post")
                        if tr.get("decision")!="allow":r["decision"]=tr.get("decision","unknown");r["ocr_hits"]=["ocr-context"];return r
                if time.monotonic()>=deadline:raise TimeoutError()
                if session_cache is not None and score<self.review_score:session_cache.put(digest,(score,label))
                anchor=(fr,(score,label))
            if time.monotonic()>=deadline:raise TimeoutError()
            if not r["frames"]:raise ValueError()
            r["coverage"]="all-decoded-frames";r["decision"]="review" if r["max_score"]>=self.review_score else "allow"
        except Exception as exc:r["decision"]="unknown";r["error"]=type(exc).__name__
        return r

    def scan(self,path):
        try:
            kind,frames=self._frames(path);return self.scan_frames(frames,kind)
        except Exception as exc:return {"decision":"unknown","frames":0,"error":type(exc).__name__}


def default_scanner(blocklist):
    rules = Filter.from_file(blocklist)
    try:
        det = NudeNetDetector()
    except Exception as e:
        print(f"[تحذير] كاشف العري غير متاح ({e}). فحص الوسائط غير متاح.", file=sys.stderr)
        det = None
    return MediaScanner(rules, det)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sc = default_scanner(sys.argv[1])
    for f in sys.argv[2:]:
        print(sc.scan(f))
