"""Detect stale worker policy inputs (owner-controlled paths, not adversarial FS).
A worker cannot silently reload changed rules/model manifests while the parent
still uses its previous revision. Metadata is checked before and after a job.
This is not an atomic filesystem snapshot or proof against privileged mutation.
"""
import os
import stat
from pathlib import Path

_KEYS = ("blocklist","blocklist_extra","allowlist","domains","domains_seed",
         "visual_manifest","visual_signature","semantic_manifest","semantic_signature",
         "speech_manifest","speech_signature","acoustic_manifest","acoustic_signature",
         "model_manifest_public_key","signed_rules_public_key")

class WorkerPolicy:
    def __init__(self,cfg):
        self.cwd = os.getcwd()
        paths = [Path(cfg[k]) for k in _KEYS if cfg.get(k)]
        paths.append(Path(__file__).resolve().parent/"policy/source_records.json")
        if cfg.get("domain_expansion_enabled"):
            paths.append(Path(__file__).resolve().parent/"policy/domain_candidate/domains.txt")
        if cfg.get("signed_rules_root"):
            paths.append(Path(cfg["signed_rules_root"])/"active.json")
        self.paths = tuple(dict.fromkeys(os.path.abspath(p) for p in paths))
        self.baseline = self._capture()

    def _capture(self):
        states=[]
        for path in self.paths:
            try:
                st=os.lstat(path)
            except FileNotFoundError:
                states.append(None)
                continue
            if not stat.S_ISREG(st.st_mode):
                raise ValueError("worker policy not a regular file")
            states.append((st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns))
        return tuple(states)

    def current(self):
        try:
            return os.getcwd()==self.cwd and self._capture()==self.baseline
        except (OSError,ValueError):
            return False
