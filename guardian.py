#!/usr/bin/env python3
"""
guardian.py - المحرك الموحّد: قواعد (adult_filter) + نموذج تعلّم (text_ml) + وسائط (media_scan)

نقطة دخول واحدة لأي تطبيق:
    from guardian import Guardian, load_config
    g = Guardian(load_config())
    g.check_text("..", kind="query")      # query | chat | page
    g.check_url("https://...")
    g.check_image_bytes(open("a.jpg","rb").read())
    g.check_media_path("clip.mp4")

كل الردود بنفس الشكل:  {"decision": "block"|"review"|"allow", "reasons": [...], ...}
"""
from collections import OrderedDict, deque
import csv
import io
import json
import os
import secrets
import tempfile
import threading
import time
import urllib.parse

from runtime_privacy import install as install_runtime_privacy
from adult_filter import Filter
from strict_json import loads as strict_loads

DEFAULT_CONFIG = {
    "protection_profile": "local-ai",
    "blocklist": "blocklist.txt",        # ملفك الأساسي
    "domains": "domains.txt",            # اختياري: قائمة نطاقات (واحد في كل سطر)، مثل قوائم StevenBlack
    "model": "model.joblib",             # اختياري: نموذج النص (python text_ml.py train ...)
    "labeled_csv": "labeled.csv",        # تُملأ من /feedback لإعادة التدريب
    "review_csv": "review_queue.csv",
    "events_log": None,
    "strict": True,
    "identity_terms": False,  # legacy option ignored by the runtime
    "blocklist_extra": "blocklist_extra.txt",   # كلماتك الإضافية (اختياري)
    "allowlist": "allowlist.txt",               # استثناءات لتقليل الإيجابيات الكاذبة (اختياري)
    "media_process_enabled": False,  # Linux isolated worker candidate; no automatic fallback
    "media_process_warm": False,  # explicit experimental warm-worker opt-in
    "media_filesystem_required": False,  # separate reviewed mount-namespace candidate
    "media_filesystem_runtime_root": None,  # administrator-prepared minimal rootfs
    "media_filesystem_site_dirs": [],  # exact in-sandbox site package directories
    "audio_signals_enabled": False,  # requires reviewed local candidate assets
    "domain_expansion_enabled": True,  # owner-requested provisional list; classification not certified
    "public_adult_lists_enabled": True,  # Rev O: StevenBlack porn-only + HaGeZi NSFW delta (policy/domain_public)
    "bypass_block_enabled": True,  # Rev O: HaGeZi DoH/VPN/proxy bypass sites (navigation only; dev tools allowlisted)
    "speech_backend": "faster-whisper",
    "speech_cli_path": None, "speech_cli_sha256": None,
    "domains_seed": "domains.seed.txt",         # نطاقات معروفة (مرفقة)
    "post_threshold": 2,                 # منشور/تغريدة/تعليق منفرد: صارم كالبحث
    "review_blocks_images": True,       # (افتراضي الآن) صور مشكوك فيها تُحجب
    "review_blocks_text": True,         # منشور/رابط مشكوك فيه يُحجب أيضاً (أشد)
           # true = صور "مشكوك فيها" تُحجب أيضاً (أشد)
    "heartbeat_gap_sec": 300,            # فجوة صمت المتصفح التي تُسجَّل كمحاولة تعطيل
    "threshold": 2,                      # قصير (بحث/محادثة): نقطتان
    "page_threshold": 6,                 # نص صفحة كاملة: أعلى لتقليل الإيجابيات الكاذبة
    "block_p": 0.85,
    "review_p": 0.50,
    "log_review": False,  # legacy option ignored; no raw logs
    "fail_closed_media": True,
    "host": "127.0.0.1",
    "port": 8765,
    "token": "",
    "allowed_origins": [],  # enroll exact extension origin; empty denies browser origins
    "require_native_isolation": True,
    "allow_local_feedback": False,
    "trusted_local_model": False,
    "max_image_pixels": 12000000,
    "max_image_cache": 256,
    "visual_mode": "320n",
    "visual_model_dir": None, "visual_manifest": None, "visual_signature": None,
    "semantic_model_dir": None, "semantic_manifest": None, "semantic_required": True,
    "speech_model_dir": None, "speech_manifest": None,
    "acoustic_model_dir": None, "acoustic_manifest": None,
    "model_manifest_public_key": None, "model_state_dir": None, "require_signed_models": True,
    "silent_video": False, "temporal_enabled": True, "browser_video_enabled": True, "cache_safe_media": False, "cache_text_decisions": True, "signed_rules_root": None, "signed_rules_public_key": None,
}


def load_config(path="guardian_config.json"):
    cfg = dict(DEFAULT_CONFIG, protection_profile="rules-only")
    import stat
    path = os.fspath(path)
    flags = getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, os.O_RDONLY | flags)
    except FileNotFoundError:
        cfg["token"] = secrets.token_urlsafe(32)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | flags, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, ensure_ascii=False, indent=2)
    else:
        with os.fdopen(fd, "rb") as fh:
            st = os.fstat(fh.fileno())
            if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > 65536:
                raise ValueError("invalid config file")
            if os.name == "posix" and (st.st_mode & 0o077 or st.st_uid != os.getuid()):
                raise PermissionError("config must be owned by runtime user and mode 0600")
            raw = fh.read(65537)
            after = os.fstat(fh.fileno())
            if (len(raw) != st.st_size or len(raw) > 65536
                    or (st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_nlink)
                    != (after.st_size, after.st_mtime_ns, after.st_ctime_ns, after.st_nlink)):
                raise ValueError("config changed during read")
            data = strict_loads(raw)
            if not isinstance(data, dict): raise ValueError("invalid config")
            cfg.update(data)
    if not isinstance(cfg.get("token"), str) or not 32 <= len(cfg["token"]) <= 256 or any(not 33<=ord(x)<=126 for x in cfg["token"]):
        raise ValueError("invalid token; create a fresh private config")
    # A JSON string or integer is not a security flag. Do not silently coerce.
    for key, default in DEFAULT_CONFIG.items():
        if type(default) is bool and type(cfg.get(key)) is not bool:
            raise ValueError("invalid boolean configuration")
    import re
    origins = cfg.get("allowed_origins")
    if not isinstance(origins, list) or len(origins)>8 or any(not isinstance(o,str) or not re.fullmatch(r"chrome-extension://[a-p]{32}",o) for o in origins):
        raise ValueError("invalid allowed origins")
    if cfg.get("speech_backend") not in ("faster-whisper", "whisper-cpp"):
        raise ValueError("invalid speech backend")
    return cfg


class Guardian:
    def __init__(self, cfg):
        install_runtime_privacy()
        from mandatory_search import MandatorySearch
        self.mandatory_search = MandatorySearch()
        self.policy_id=secrets.token_hex(16)
        from profiles import apply_profile
        self.cfg = apply_profile(cfg)
        cfg = self.cfg
        # Required namespace mode must never be ignored or degrade to in-process media.
        fs_required = cfg.get("media_filesystem_required", False)
        if type(fs_required) is not bool or (fs_required and (
                cfg.get("media_process_enabled") is not True or
                cfg["protection_profile"] == "rules-only" or
                cfg.get("require_signed_models") is not True)):
            raise ValueError("invalid required media filesystem configuration")
        if cfg.get("signed_rules_root") or cfg.get("signed_rules_public_key"):
            if not cfg.get("signed_rules_root") or not cfg.get("signed_rules_public_key"):raise ValueError("incomplete signed configuration")
            from signed_updates import active
            cfg.update(active(cfg["signed_rules_root"],cfg["signed_rules_public_key"]))
        if cfg.get("identity_terms"):
            print("[guardian] legacy identity-only blocking disabled in content classification")
        cfg["identity_terms"] = False
        self._events = deque(maxlen=200)
        self.lock = threading.Lock()  # كاشف الصور ليس مضموناً للاستخدام المتوازي
        self.rules = Filter.from_file(cfg["blocklist"], threshold=cfg["threshold"], strict=cfg["strict"],
                                      identity=False,
                                      extra_file=cfg.get("blocklist_extra"), allow_file=cfg.get("allowlist"))
        self.last_beat = time.time()
        self._ev_lock = threading.Lock()
        self._img_cache = OrderedDict()
        self._cache_secret = secrets.token_bytes(32)
        self._cache_lock = threading.Lock()
        self._media_slots = threading.BoundedSemaphore(2)
        from evidence import DecisionCache, Metrics
        from singleflight import SingleFlight
        self.flights=SingleFlight(limit=8,wait=1.0)
        self.metrics=Metrics()
        self.decisions = DecisionCache(self._cache_secret, self.policy_id, max_entries=2048, max_bytes=2*1024*1024, ttl=120)
        self.media_decisions = DecisionCache(self._cache_secret, self.policy_id, max_entries=256, max_bytes=8*1024*1024, ttl=120)
        self.semantic=self.speech=self.acoustic=None
        self.audio_signals=None
        if cfg.get("audio_signals_enabled") and cfg["protection_profile"]!="rules-only" and not fs_required:
            from pathlib import Path
            from audio_signals import AudioSignalGate
            self.audio_signals=AudioSignalGate(Path(__file__).resolve().parent/"models/audio-candidate")
        self.model = None
        if cfg.get("trusted_local_model"):
            raise ValueError("legacy pickle/joblib inference is prohibited; use reviewed safe model adapters")
        if cfg["protection_profile"]!="rules-only":
            from local_models import LocalNLI,LocalSpeech,LocalAcoustic,verify_model
        for attr,cls in ((("semantic",LocalNLI),("speech",LocalSpeech),("acoustic",LocalAcoustic)) if cfg["protection_profile"]!="rules-only" else ()):
            # Parent still serves semantic text checks. Speech/acoustic media models
            # are loaded only by the child when filesystem isolation is required.
            if fs_required and attr in ("speech","acoustic"):
                continue
            if cfg.get(attr+"_model_dir") and cfg.get(attr+"_manifest"):
                try:
                    if cfg.get("require_signed_models"):
                        from model_trust import authorize
                        verify_model(cfg[attr+"_model_dir"],cfg[attr+"_manifest"])
                        authorize(cfg[attr+"_manifest"],cfg[attr+"_signature"],cfg["model_manifest_public_key"],attr,cfg["model_state_dir"])
                    if attr == "speech" and cfg.get("speech_backend") == "whisper-cpp":
                        from whisper_local import WhisperCppSpeech
                        setattr(self, attr, WhisperCppSpeech(cfg["speech_model_dir"], cfg["speech_manifest"], cfg["speech_cli_path"], cfg["speech_cli_sha256"]))
                    else:
                        setattr(self,attr,cls(cfg[attr+"_model_dir"],cfg[attr+"_manifest"]))
                except Exception as exc:print("[guardian]",attr,"unavailable",type(exc).__name__)
        self.domains = set()
        self.expanded_domains = frozenset()
        if cfg.get("domain_expansion_enabled"):
            from domain_expansion import load_domains
            self.expanded_domains = load_domains()
        self.public_domains = frozenset()
        self.domain_exceptions = frozenset()
        if cfg.get("public_adult_lists_enabled") or cfg.get("bypass_block_enabled"):
            from domain_public import load as load_public
            self.domain_exceptions = load_public("exceptions.txt")
            parts = [load_public("adult_public.txt")] if cfg.get("public_adult_lists_enabled") else []
            if cfg.get("bypass_block_enabled"):
                parts.append(load_public("bypass.txt"))
            self.public_domains = frozenset().union(*parts) if len(parts) > 1 else parts[0] if parts else frozenset()
        for dpath in (cfg.get("domains_seed"), cfg["domains"]):
            if dpath and os.path.exists(dpath):
                with open(dpath, encoding="utf-8") as fh:
                    for ln in fh:
                        ln = ln.strip().lower()
                        if ln and not ln.startswith("#"):
                            self.domains.add(ln.split()[-1])  # يدعم صيغة hosts: "0.0.0.0 example.com"
        self.media_process = None
        if cfg.get("media_process_enabled") and cfg["protection_profile"]!="rules-only":
            if cfg.get("media_process_warm"):
                from warm_media import WarmMediaProcess
                self.media_process = WarmMediaProcess(cfg)
            else:
                from media_process import MediaProcess
                self.media_process = MediaProcess(cfg)
        self.media = None
        self.has_detector = False
        if cfg["protection_profile"]=="rules-only" or fs_required:return
        try:
            from media_scan import MediaScanner, NudeNetDetector
            try:
                visual = cfg.get("visual_model_dir")
                manifest = cfg.get("visual_manifest")
                if not visual or not manifest:
                    raise ValueError("reviewed visual model not configured")
                root, self.visual_version = verify_model(visual, manifest)
                from pathlib import Path
                weights = Path(root) / "320n.onnx"
                if not weights.is_file():raise ValueError("visual weight missing")
                if cfg.get("require_signed_models"):
                    from model_trust import authorize
                    authorize(manifest,cfg["visual_signature"],cfg["model_manifest_public_key"],"visual",cfg["model_state_dir"])
                from visual_cascade import build_detector
                det = build_detector(Path(root), cfg.get("visual_mode", "320n"), NudeNetDetector)
            except Exception as e:
                print("[guardian] visual detector unavailable",type(e).__name__)
                det = None
            self.media = MediaScanner(self.rules, det, fail_closed=cfg["fail_closed_media"], text_check=self.check_text)
            self.has_detector = det is not None
        except Exception as e:
            print("[guardian] media unavailable",type(e).__name__)
            self.has_detector = False

    # ---------------------------------------------------------------- سجلات
    def _event(self, kind, decision, reasons):
        with self._ev_lock:
            self._events.append({"ts": int(time.time()), "kind": kind, "decision": decision, "reason_count": min(len(reasons), 6)})
        return  # intentionally bounded in-memory telemetry only
    def _log_review(self, text, ml, score):
        # No raw content persisted by the runtime.
        return

    def add_feedback(self, text, label):
        raise PermissionError("feedback-disabled; use reviewed offline dataset")

    # ---------------------------------------------------------------- مراقبة التعطيل
    def heartbeat(self, enabled=True):
        """المتصفح يتصل كل ~30ث. فجوة طويلة = الإضافة/المتصفح أُغلقت أو عُطّلت (تُسجَّل للتنبيه)."""
        now = time.time()
        gap = now - self.last_beat
        self.last_beat = now
        if enabled is False:
            self._event("extension-disabled", "alert", ["extension-disabled-by-user"])
        if gap > self.cfg.get("heartbeat_gap_sec", 300):
            self._event("heartbeat-gap", "alert", [f"no-browser-signal:{int(gap)}s"])
        return {"ok": True, "gap": int(gap)}

    def recent_events(self, limit=200):
        with self._ev_lock:
            return list(self._events)[-min(200, max(1, limit)):]

    # ---------------------------------------------------------------- النص
    def check_text(self, text, kind="query"):
        if not isinstance(text, str) or len(text) > 10000:
            return {"decision": "unknown", "reasons": ["invalid-or-oversize-text"]}
        if kind not in ("query", "chat", "page", "post"):
            return {"decision": "unknown", "reasons": ["invalid-kind"]}
        if not text.strip():return {"decision":"allow","reasons":[],"coverage":"empty-text"}
        r = self.rules.check(text, deep=(kind != "page"))
        thr = {"page": self.cfg["page_threshold"], "post": self.cfg["post_threshold"]}.get(kind, self.cfg["threshold"])
        circ = self.rules.circumvention(text) if kind in ("query", "chat") else []
        if circ:  # محاولة تجاوز الفلتر نفسه: لا حظر، فقط تنبيه لولي الأمر
            self._event("circumvention", "alert", circ[:5])
        reasons = sorted({k for k, _ in r["hits"]})[:6]
        ml, decision = None, "allow"
        if kind == "query" and self.mandatory_search.matches(text):
            decision = "block"
            reasons = ["mandatory-search", *reasons[:5]]
        elif r["blocked"] and r["score"] >= thr:
            decision = "block"
        elif kind not in ("page",):
            if self.model is not None and len(text) <= 600:
                ml = float(self.model.predict_proba([text])[0][1])
            if ml is not None and ml >= self.cfg["block_p"]:
                decision = "block"
                reasons.append(f"ml:{ml:.2f}")
            elif (ml is not None and ml >= self.cfg["review_p"]) or (r["score"] > 0 and any(k not in {"context", "context-phrase", "modifier", "age-marker", "mixed-script"} for k, _ in r["hits"])):
                decision = "review"
                self._log_review(text, ml, r["score"])
        coverage="rules-only"
        if decision!="block" and self.semantic is not None:
            try:sem=self.semantic.classify(text)
            except Exception:sem={"decision":"unknown","reason":"semantic-error"}
            coverage="partial" if sem["decision"]=="unknown" else "rules+nli"
            if sem["decision"]=="review":decision="review";reasons.append("semantic-review")
            elif sem["decision"]=="unknown" and decision=="allow" and self.cfg.get("semantic_required"):decision="unknown";reasons.append(sem["reason"])
        elif decision=="allow" and self.cfg.get("semantic_required"):decision="unknown";reasons.append("semantic-unavailable")
        if decision == "review" and kind == "post":
            decision = "block"; reasons.append("review-as-block")
        out = {"decision": decision, "score": r["score"], "ml_prob": ml, "reasons": reasons, "circumvention": bool(circ), "coverage": coverage}
        if decision != "allow":
            self._event("text:" + kind, decision, reasons)
        return out

    # ---------------------------------------------------------------- الروابط
    def check_url(self, url):
        if not isinstance(url, str) or len(url) > 8192:
            return {"decision": "unknown", "reasons": ["invalid-url"]}
        try:
            parsed = urllib.parse.urlsplit(url)
            if parsed.scheme not in ("http", "https") or not parsed.hostname:
                raise ValueError()
            host = parsed.hostname.rstrip(".").encode("idna").decode("ascii").lower()
            _ = parsed.port
            # No query/fragment/credentials sent to text matcher.
            clean = urllib.parse.urlunsplit((parsed.scheme, host, parsed.path, "", ""))
            r = self.rules.check_url(clean)
            if parsed.username is not None: r["blocked"] = True
        except (ValueError, UnicodeError):
            return {"decision": "unknown", "reasons": ["invalid-url"]}
        reasons = sorted({k for k, _ in r["hits"]})[:5] + [f.split(":",1)[0] for f in r.get("flags", [])]
        decision = "block" if r["blocked"] else "allow"
        
        labels = host.split(".")
        suffixes = [".".join(labels[i:]) for i in range(len(labels) - 1)]  # النطاق وكل نطاقاته الأب
        if not any(n in self.domain_exceptions for n in suffixes):  # Rev O reviewed false positives
            for name in suffixes:
                if name in self.domains or name in self.expanded_domains or name in self.public_domains:
                    decision = "block"
                    reasons.append("domain-list")
                    break
        if decision == "allow" and r["score"] > 0:
            decision = "block" if self.cfg.get("review_blocks_text", True) else "review"
            if decision == "block": reasons.append("review-as-block")
        if decision != "allow":
            self._event("url", decision, reasons)
        return {"decision": decision, "score": r["score"], "reasons": reasons,
                "expand_first": any(f.startswith("shortener") for f in r.get("flags", []))}

    # ---------------------------------------------------------------- وسائط
    def check_media_path(self, path):
        if getattr(self,"media_process",None) is not None:
            return {"decision":"unknown","reasons":["isolated-worker-bytes-only"]}
        if self.cfg["protection_profile"]=="rules-only":return {"decision":"unknown","reasons":["rules-only-media"]}
        ext=os.path.splitext(path)[1].lower()
        if ext in (".mp4",".webm",".mov",".mkv",".wav",".mp3",".ogg",".flac"):
            if not self.cfg.get("temporal_enabled") or not self._media_slots.acquire(False):return {"decision":"unknown","reasons":["temporal-disabled-or-busy"]}
            try:
                from temporal import inspect
                with self.lock:return inspect(path,self.media,self.check_text,self.speech,self.acoustic,signals=self.audio_signals)
            except Exception:return {"decision":"unknown","reasons":["temporal-error-or-budget"]}
            finally:self._media_slots.release()
        if self.media is None or not self.has_detector:return {"decision":"unknown","reasons":["media-unavailable"]}
        if ext in (".gif",".apng",".webp",".png"):
            try:
                from PIL import Image
                if os.path.getsize(path)>12*1024*1024:return {"decision":"unknown","reasons":["image-size"]}
                with Image.open(path) as im: animated=getattr(im,"n_frames",1)>1
                if animated:
                    with open(path,"rb") as f:out=self.check_image_bytes(f.read())
                    return {k:v for k,v in out.items() if k!="render_data"}
            except Exception:return {"decision":"unknown","reasons":["animation-error"]}
        with self.lock:r=self.media.scan(path)
        return self._media_result(r)

    def _media_result(self, r):
        reasons = []
        if r.get("label"):
            reasons.append(f"{r['label']}:{r['max_score']:.2f}")
        reasons += ["ocr-rule"] if r.get("ocr_hits") else []
        if r.get("error"):
            return {"decision": "unknown", "reasons": ["media-error"]}
        out = {"decision": "allow" if r["decision"] == "allow" else r["decision"] if r["decision"] != "error" else "review",
               "max_score": round(r.get("max_score", 0.0), 3), "reasons": reasons,
               "frames": r.get("frames", 0), "detector": self.has_detector}
        if out["decision"] != "allow":
            self._event("media", out["decision"], reasons)
        return out

    def check_image_bytes(self, data: bytes):
        if getattr(self,"media_process",None) is not None:
            return self.media_process.run("image",data)
        if self.cfg["protection_profile"]=="rules-only":return {"decision":"unknown","reasons":["rules-only-media"]}
        start=time.monotonic()
        result=(self.flights.run(self.media_decisions.key("flight:image",data),lambda:self._check_image_cached(data))
                if isinstance(data,bytes) and 0<len(data)<=12*1024*1024 else self._check_image_cached(data))
        self.metrics.record("image",result.get("decision"),time.monotonic()-start)
        return result

    def _check_image_cached(self, data: bytes):
        import hashlib
        if not isinstance(data, bytes) or not 0 < len(data) <= 12 * 1024 * 1024:
            return {"decision": "unknown", "reasons": ["image-size"]}
        if not self.has_detector:
            return {"decision": "unknown", "reasons": ["detector-unavailable"]}
        import hmac
        key = hmac.digest(self._cache_secret, data, "sha256")  # ephemeral installation-local key
        safe_key=self.media_decisions.key("image",data)
        if self.cfg.get("cache_safe_media"):
            cached=self.media_decisions.get(safe_key)
            if cached is not None:return cached
        with self._cache_lock:
            if key in self._img_cache:
                self._img_cache.move_to_end(key)
                return dict(self._img_cache[key])
        if not self._media_slots.acquire(blocking=False):
            return {"decision": "unknown", "reasons": ["media-busy"], "retryable": True}
        try:
            out = self._check_image_bytes(data)
        except Exception:
            return {"decision": "unknown", "reasons": ["media-error"]}
        finally:
            self._media_slots.release()
        if out.get("decision") == "block":
            with self._cache_lock:
                self._img_cache[key] = dict(out)
                while len(self._img_cache) > min(1024, max(1, int(self.cfg["max_image_cache"]))):
                    self._img_cache.popitem(last=False)
        if self.cfg.get("cache_safe_media") and out.get("decision")=="allow":self.media_decisions.put(safe_key,out)
        return out

    def _check_image_bytes(self, data: bytes):
        from PIL import Image
        try:
            with Image.open(io.BytesIO(data)) as im:
                fmt = im.format
                if fmt not in ("JPEG", "PNG", "WEBP", "GIF", "BMP"):
                    return {"decision": "unknown", "reasons": ["unsupported-or-animated"]}
                if im.width * im.height > self.cfg["max_image_pixels"]:
                    return {"decision": "unknown", "reasons": ["pixel-budget"]}
                animated=getattr(im,"n_frames",1)>1
                im.verify()
            if animated:
                if not self.has_detector or not self.cfg.get("temporal_enabled"):return {"decision":"unknown","reasons":["animation-unavailable"]}
                from temporal import animation
                canonical,frames=animation(data)
                with self.lock:out=self.media.scan_frames(frames,"animation")
                if out.get("decision")=="allow":
                    import base64
                    out["render_data"]="data:image/png;base64,"+base64.b64encode(canonical).decode("ascii")
                return out
            with Image.open(io.BytesIO(data)) as im:
                # Exact canonical image passed to classifier and browser. Strip metadata/animation.
                im = im.convert("RGB")
                buf = io.BytesIO()
                im.save(buf, format="PNG")
                canonical = buf.getvalue()
            if len(canonical) > 4 * 1024 * 1024:
                return {"decision": "unknown", "reasons": ["render-byte-budget"]}
        except Exception:
            return {"decision": "unknown", "reasons": ["undecodable-image"]}
        # Lossless PNG canonicalization: decode the exact bytes that will be rendered,
        # in memory. Avoid a temporary raw image, redundant file IO and duplicate probes.
        out = self._scan_canonical_png(canonical)
        if out.get("decision") == "allow":
            import base64
            out["render_data"] = "data:image/png;base64," + base64.b64encode(canonical).decode("ascii")
        return out

    def _scan_canonical_png(self, canonical):
        import cv2
        import numpy as np
        frame = cv2.imdecode(np.frombuffer(canonical, dtype=np.uint8), cv2.IMREAD_COLOR)
        if frame is None or self.media is None or not self.has_detector:
            return {"decision":"unknown", "reasons":["media-unavailable"]}
        with self.lock:
            result = self.media.scan_frames((frame,), "image")
        return self._media_result(result)

    def check_temporal_bytes(self,data):
        # Legacy endpoint uses the same canonical-output contract as the browser.
        if not self.cfg.get("temporal_enabled"):
            return {"decision":"unknown","reasons":["temporal-disabled"]}
        return self.check_browser_video(data)

    def check_browser_video(self,data):
        if getattr(self,"media_process",None) is not None:
            return self.media_process.run("video",data)
        if self.cfg["protection_profile"]=="rules-only":return {"decision":"unknown","reasons":["rules-only-media"]}
        from temporal import MAX_BYTES,canonical_video,inspect
        import base64
        start=time.monotonic()
        out={"decision":"unknown","reasons":["video-unavailable-or-budget"]}
        if not self.cfg.get("browser_video_enabled") or not self.has_detector or not isinstance(data,bytes) or not 0<len(data)<=MAX_BYTES:return out
        key=self.media_decisions.key("browser-video",data)
        if self.cfg.get("cache_safe_media"):
            found=self.media_decisions.get(key)
            if found is not None:return found
        if not self._media_slots.acquire(False):return {"decision":"unknown","reasons":["busy"],"retryable":True}
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path=os.path.join(tmp,"input.bin")
                with open(path,"wb") as f:f.write(data)
                canonical,count=canonical_video(path,strip_audio=bool(self.cfg.get("silent_video")))
                target=os.path.join(tmp,"canonical.webm")
                with open(target,"wb") as f:f.write(canonical)
                with self.lock:r=inspect(target,self.media,self.check_text,self.speech,self.acoustic,signals=self.audio_signals)
                if r.get("decision")=="block":out=r
                elif r.get("decision")=="allow" and r.get("audio") in ("absent","speech+acoustic","canonical-silence") and r.get("frames")==count:
                    out=dict(r,render_data="data:video/webm;base64,"+base64.b64encode(canonical).decode("ascii"),audio_policy="stripped" if self.cfg.get("silent_video") else "verified-or-absent")
        except Exception:pass
        finally:self._media_slots.release()
        if time.monotonic()-start>25 and out.get("decision")=="allow":out={"decision":"unknown","reasons":["video-deadline"]}
        if self.cfg.get("cache_safe_media"):self.media_decisions.put(key,out)
        self.metrics.record("video",out.get("decision"),time.monotonic()-start)
        return out

    def check_browser_audio(self,data):
        if getattr(self,"media_process",None) is not None:
            return self.media_process.run("audio",data)
        if self.cfg["protection_profile"]=="rules-only":return {"decision":"unknown","reasons":["rules-only-media"]}
        from temporal import MAX_BYTES,canonical_audio,assess_audio
        import base64
        if not self.cfg.get("temporal_enabled") or not isinstance(data,bytes) or not 0<len(data)<=MAX_BYTES or not self._media_slots.acquire(False):return {"decision":"unknown","reasons":["audio-unavailable-or-budget"]}
        start=time.monotonic()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path=os.path.join(tmp,"input.bin")
                with open(path,"wb") as f:f.write(data)
                canonical,pcm=canonical_audio(path)
                with self.lock:r=assess_audio(pcm,self.check_text,self.speech,self.acoustic,signals=self.audio_signals)
                if r["decision"]=="allow" and time.monotonic()-start<=25:r["render_data"]="data:audio/wav;base64,"+base64.b64encode(canonical).decode("ascii")
                elif r["decision"]=="allow":r={"decision":"unknown","reasons":["audio-deadline"]}
                return r
        except Exception:return {"decision":"unknown","reasons":["audio-error-or-budget"]}
        finally:self._media_slots.release()

    def check_api_text(self,text,kind):
        start=time.monotonic()
        if not isinstance(text,str) or not isinstance(kind,str) or len(text)>10000 or kind not in ("post","page","query","chat"):
            return {"decision":"unknown","reasons":["invalid-text"]}
        key=self.decisions.key("text:"+kind,text)
        cached=self.decisions.get(key) if self.cfg.get("cache_text_decisions") else None
        if cached is not None:
            self.metrics.record("text",cached.get("decision"),time.monotonic()-start)
            return cached
        def work():
            found=self.decisions.get(key) if self.cfg.get("cache_text_decisions") else None
            r=found if found is not None else self.check_text(text,kind)
            if found is None and self.cfg.get("cache_text_decisions"):self.decisions.put(key,r)
            return r
        r=self.flights.run(key,work)
        self.metrics.record("text",r.get("decision"),time.monotonic()-start)
        return r


if __name__ == "__main__":
    import sys
    g = Guardian(load_config())
    print(g.check_text(" ".join(sys.argv[1:]) or "hello"))
