"""Required, opt-in Linux mount-namespace boundary for media workers.

Only a separately reviewed minimal runtime root and explicitly selected read-only
inputs are mounted. No host home, host /tmp, host /proc or writable model state.
Requires a supported non-setuid Bubblewrap installation and user namespaces.
Owner-controlled immutable deployment inputs are a trust assumption, not protection
against local administrators. Namespace enforcement must be tested on target Linux.
"""
import json
import os
import re
import stat
import sys
from pathlib import Path, PurePosixPath

BWRAP = Path("/usr/bin/bwrap")
APP = Path(__file__).resolve().parent
MAX_TMP = 512 * 1024**2
FILE_KEYS = ("blocklist", "blocklist_extra", "allowlist", "domains", "domains_seed",
             "model_manifest_public_key", "signed_rules_public_key")
ROLES = ("visual", "semantic", "speech", "acoustic")
WORKERS = ("media_process.py", "warm_media.py")
# No dynamic host import path, user site, LD_PRELOAD or host temporary directory.
LAUNCH_ENV = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C", "ORT_DISABLE_TELEMETRY": "1"}
RUNTIME_ENV = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
               "ORT_DISABLE_TELEMETRY": "1",
               "HOME": "/tmp", "TMPDIR": "/tmp", "XDG_CACHE_HOME": "/tmp/cache",
               "HF_HOME": "/tmp/hf", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
               "PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS": "1",
               "OMP_NUM_THREADS": "1", "GUARDIAN_DECODER_SANDBOX": "outer-required"}
ROOT_MOUNTS = ("app", "inputs", "tmp", "proc", "dev", "home", "root", "run", "sys", "var/tmp")

def _mount_path(field):
    return re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), field)

def _path(value, *, directory=False):
    if not isinstance(value, (str, Path)) or not str(value) or "\0" in str(value):
        raise ValueError("invalid sandbox path")
    path = Path(os.path.abspath(value))
    # All components must be canonical, not just the terminal inode.
    if path.resolve(strict=True) != path:
        raise ValueError("sandbox path contains symlink")
    st = path.lstat()
    if not (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode)):
        raise ValueError("sandbox path type")
    return path

def trusted_runtime(value):
    """Require an administrator-prepared, separately reviewed rootfs."""
    if sys.platform != "linux":
        raise RuntimeError("filesystem namespace requires Linux")
    path = _path(value, directory=True)
    if path == Path("/") or path in APP.parents or APP in path.parents:
        raise ValueError("runtime root must not contain or be inside project")
    # Rootfs and ancestors must be admin-controlled; don't use /tmp or user home.
    for ancestor in (path, *path.parents):
        st = ancestor.stat()
        if st.st_uid != 0 or st.st_mode & 0o022:
            raise ValueError("runtime root must have administrator-controlled ancestors")
    for name in ROOT_MOUNTS:
        target = path / name
        if _path(target, directory=True) != target:
            raise ValueError("invalid runtime mountpoint")
        if any(target.iterdir()):
            raise ValueError("runtime mountpoints must be empty")
    # Recursively bound mounts must not expose a separately mounted host tree.
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        mount = Path(_mount_path(line.split()[4]))
        if path in mount.parents:
            raise ValueError("runtime root contains nested mount")
    return path

def trusted_bwrap():
    if sys.platform != "linux":
        raise RuntimeError("filesystem namespace requires Linux")
    p = _path(BWRAP)
    s = p.stat()
    if s.st_uid != 0 or s.st_mode & 0o6022 or not os.access(p, os.X_OK):
        raise ValueError("trusted non-setuid Bubblewrap required")
    return p

def _destination(path):
    d = PurePosixPath(path)
    if not d.is_absolute() or ".." in d.parts or str(d) != path:
        raise ValueError("invalid sandbox destination")
    return d

def build_plan(cfg, worker):
    """Build one launch plan; do not create an unsandboxed fallback.
    Returns argv and an independently remapped child config. All mounts are read-only
    except private tmpfs and namespace-local pseudo-filesystems.
    """
    if worker not in WORKERS or cfg.get("media_filesystem_required") is not True:
        raise ValueError("required filesystem mode expected")
    bwrap = trusted_bwrap()
    runtime = trusted_runtime(cfg.get("media_filesystem_runtime_root"))
    site_dirs = cfg.get("media_filesystem_site_dirs", [])
    if type(site_dirs) is not list or len(site_dirs) > 16:
        raise ValueError("runtime site directories")
    for d in site_dirs:
        path = _destination(d)
        if not (str(path).startswith("/usr/lib/") or str(path).startswith("/opt/")):
            raise ValueError("site directory outside reviewed runtime")
        _path(runtime / str(path).lstrip("/"), directory=True)
    if not (runtime / "usr/bin/python3").is_file():
        raise ValueError("runtime python3 missing")
    # No source of host configuration, private keys or paths from raw media.
    from guardian import DEFAULT_CONFIG
    allowed = set(DEFAULT_CONFIG) | {role+"_signature" for role in ROLES}
    child = {k:v for k,v in cfg.items() if k in allowed and not k.startswith("media_filesystem_")}
    for key in ("token", "allowed_origins", "model", "labeled_csv", "review_csv", "events_log"):
        child.pop(key, None)
    child.update(media_process_enabled=False, media_process_warm=False,
                 media_filesystem_required=False, media_filesystem_inner=True,
                 model_state_dir="/tmp/model-state")
    if cfg.get("require_signed_models") is not True:
        raise ValueError("required filesystem mode requires signed models")
    # The real server already has a kernel socket deny filter. Bubblewrap's
    # network-namespace setup can require socket syscalls; do not weaken that
    # filter. Existing native_egress also installs in the child before any media
    # import or processing. This is a mount/PID/IPC namespace, not a claim of
    # network namespace separation.
    args = [str(bwrap), "--unshare-user", "--unshare-pid",
            "--unshare-ipc", "--unshare-uts", "--disable-userns", "--cap-drop", "ALL",
            "--die-with-parent", "--clearenv", "--ro-bind", str(runtime), "/",
            "--size", str(8*1024**2), "--tmpfs", "/app",
            "--size", str(8*1024**2), "--tmpfs", "/inputs",
            "--size", str(MAX_TMP), "--perms", "0700", "--tmpfs", "/tmp",
            "--proc", "/proc", "--remount-ro", "/proc", "--dev", "/dev"]
    destinations = set()
    def bind_file(source, destination, *, optional=False):
        d = _destination(destination)
        if not (str(d).startswith("/app/") or str(d).startswith("/inputs/")) or d in destinations:
            raise ValueError("duplicate or unexpected sandbox mount")
        destinations.add(d)
        try:
            file = _path(source)
        except FileNotFoundError:
            if optional and not os.path.lexists(source):
                return str(d)
            raise
        args.extend(["--ro-bind", str(file), str(d)])
        return str(d)
    # Project code is approved by the owner, not an entire mount of the checkout.
    # Exclude hidden files, environment, reports, wheels and signing material.
    for code in sorted(APP.glob("*.py")):
        bind_file(code, "/app/" + code.name)
    bind_file(APP/"policy/source_records.json", "/app/policy/source_records.json")
    for key in FILE_KEYS:
        if cfg.get(key):
            child[key] = bind_file(cfg[key], "/inputs/" + key, optional=key in FILE_KEYS[:5])
        elif key in child:
            child[key] = None
    if cfg.get("signed_rules_root") or cfg.get("signed_rules_public_key"):
        if not cfg.get("signed_rules_root") or not cfg.get("signed_rules_public_key"):
            raise ValueError("incomplete signed rules")
        from signed_updates import active, NAMES
        resolved = active(cfg["signed_rules_root"], cfg["signed_rules_public_key"])
        # The already verified release and active pointer, not the full trust directory.
        release = Path(next(iter(resolved.values()))).parent
        dest = "/inputs/signed/" + release.name
        bind_file(Path(cfg["signed_rules_root"])/"active.json", "/inputs/signed/active.json")
        for name in sorted(set(NAMES) | {"manifest.json", "manifest.sig"}):
            bind_file(release/name, dest + "/" + name)
        child["signed_rules_root"] = "/inputs/signed"
    if cfg.get("domain_expansion_enabled"):
        bind_file(APP/"policy/domain_candidate/domains.txt", "/app/policy/domain_candidate/domains.txt")
    if cfg.get("public_adult_lists_enabled") or cfg.get("bypass_block_enabled"):
        for name in ("adult_public.txt", "bypass.txt", "exceptions.txt"):
            bind_file(APP/"policy/domain_public"/name, "/app/policy/domain_public/"+name)
    if cfg.get("audio_signals_enabled"):
        for name in ("silero_vad.onnx", "yamnet.tflite"):
            bind_file(APP/"models/audio-candidate"/name, "/app/models/audio-candidate/"+name)
    # Validate/authorize on the trusted parent using persistent anti-rollback state.
    # The untrusted worker only gets a fresh private state directory and verified
    # read-only files; it must repeat signature and digest checks on startup.
    for role in ROLES:
        root, manifest, sig = (cfg.get(role+"_"+suffix) for suffix in ("model_dir", "manifest", "signature"))
        if not any((root, manifest, sig)):
            continue
        if not all((root, manifest, sig, cfg.get("model_manifest_public_key"), cfg.get("model_state_dir"))):
            raise ValueError("incomplete model authorization")
        from local_models import verify_model
        from model_trust import authorize
        root = _path(root, directory=True)
        manifest = _path(manifest)
        sig = _path(sig)
        verify_model(root, manifest)
        authorize(manifest, sig, cfg["model_manifest_public_key"], role, cfg["model_state_dir"])
        from signed_updates import read
        files = json.loads(read(manifest))["files"]
        model_dest = "/inputs/models/" + role
        for rel in sorted(files):
            r = PurePosixPath(rel)
            if r.is_absolute() or ".." in r.parts or not r.parts or r.as_posix()!=rel:
                raise ValueError("model file path")
            bind_file(root/rel, model_dest+"/"+rel)
        child[role+"_model_dir"] = model_dest
        child[role+"_manifest"] = bind_file(manifest, "/inputs/"+role+".manifest")
        child[role+"_signature"] = bind_file(sig, "/inputs/"+role+".signature")
    if cfg.get("speech_backend") == "whisper-cpp" and cfg.get("speech_model_dir"):
        child["speech_cli_path"] = bind_file(cfg["speech_cli_path"], "/inputs/whisper-cli")
    else:
        child["speech_cli_path"] = None
    args.extend(["--remount-ro", "/app", "--remount-ro", "/inputs", "--chdir", "/app"])
    for k,v in RUNTIME_ENV.items():
        args.extend(["--setenv", k, v])
    # -I -S prevents site/.pth hooks before sandbox assertion. The approved runtime
    # site directories are explicit, inside the isolated root, never host sys.path.
    bootstrap = ("import sys,runpy;sys.path[:0]=" + repr(["/app", *site_dirs]) +
                 ";sys.argv=['/app/" + worker + "','--worker'];"
                 "runpy.run_path(sys.argv[0],run_name='__main__')")
    args.extend(["--", "/usr/bin/python3", "-I", "-S", "-B", "-c", bootstrap])
    if len(args) > 20000 or sum(len(os.fsencode(a))+1 for a in args) > 512*1024:
        raise ValueError("sandbox mount argument budget")
    return args, child

def assert_inner():
    """Defense-in-depth startup check, not a cryptographic attestation.
    Fail if the intended mount layout or privilege drop is absent.
    """
    mounts = {}
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        lhs, rhs = line.split(" - ", 1)
        fields = lhs.split()
        mounts[_mount_path(fields[4])] = (set(fields[5].split(",")), rhs.split()[0])
    for key in ("/", "/app", "/inputs", "/proc"):
        if key not in mounts or "ro" not in mounts[key][0]:
            raise RuntimeError("required read-only mount missing")
    for key, (opts, _) in mounts.items():
        if (key.startswith("/app/") or key.startswith("/inputs/")) and "ro" not in opts:
            raise RuntimeError("writable input mount")
    if mounts.get("/tmp", (set(), ""))[1] != "tmpfs" or "rw" not in mounts["/tmp"][0]:
        raise RuntimeError("private scratch mount missing")
    st = os.statvfs("/tmp")
    if st.f_blocks * st.f_frsize > MAX_TMP:
        raise RuntimeError("scratch limit")
    status = dict(x.split(":",1) for x in Path("/proc/self/status").read_text().splitlines() if ":" in x)
    if (int(status["CapEff"].strip(),16) or int(status["CapPrm"].strip(),16)
            or status["NoNewPrivs"].strip() != "1"):
        raise RuntimeError("sandbox privileges retained")
    for path in ("/home", "/root", "/run", "/sys", "/var/tmp"):
        if any(Path(path).iterdir()):
            raise RuntimeError("nonempty private mountpoint")
    if Path("/tmp").stat().st_mode & 0o077:
        raise RuntimeError("scratch permissions")
    for path in mounts:
        if path not in ("/", "/app", "/inputs", "/proc", "/dev", "/tmp") and not any(
                path.startswith(prefix) for prefix in ("/app/", "/inputs/", "/proc/", "/dev/")):
            raise RuntimeError("unexpected mount in sandbox")
