#!/usr/bin/env python3
"""Rev N periodic update checker (development/maintenance only; never imported by the runtime).

What it does (all read-only, approved official hosts only — see monitor.HOSTS):
  * PyPI JSON API  -> latest release of every pinned Python dependency + publisher SHA-256 of the
                      matching wheel/sdist, yanked flag, and OSV advisories for the CURRENT pin.
  * GitHub Releases API (official org repos from registry.json) -> latest non-prerelease tag,
                      publish date and per-asset `digest` (sha256) when GitHub publishes one.
  * Hugging Face model API -> current revision + LFS SHA-256 vs the bundled weights.
It classifies each component: UP_TO_DATE / UPDATE_AVAILABLE / SECURITY_UPDATE / LOCAL_NEWER /
REVIEW (unparsable or metadata-only) / ERROR, and writes a content-addressed plan file.

What it never does: install, extract, execute, activate, edit policy or the locked vocabulary.
Staging (download into an isolated folder with digest verification) happens ONLY with
`--approve <plan_sha256>` typed by the owner, and is delegated to candidate_quarantine.py.

Exit codes: 0 everything current, 3 updates available, 4 security update pending, 2 errors.
"""
import argparse, concurrent.futures, datetime, hashlib, json, pathlib, re, sys, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import monitor as m

PRE = re.compile(r"(?i)(?:^|[.\-_+]|\d)(a|b|rc|dev|alpha|beta|pre|preview|nightly)\d*")
NUM = re.compile(r"\d+(?:\.\d+)*")
TARGET_TAGS = ("cp313-cp313-manylinux", "py3-none-any", "py2.py3-none-any", "cp311-abi3-manylinux", "cp313-abi3-manylinux")


def parse_version(value):
    """Return (numeric tuple, is_prerelease) or None. Tolerates 'v1.2.1', 'release-1.2', '4.13.0.92'."""
    if not isinstance(value, str) or not value or len(value) > 80:
        return None
    s = re.sub(r"^(?:v|version|release)[-_ ]?", "", value.strip(), flags=re.I)
    mt = NUM.search(s)
    if not mt:
        return None
    nums = tuple(int(x) for x in mt.group(0).split("."))
    rest = s[mt.end():]
    return nums, bool(PRE.search(rest))


def compare(current, latest):
    """-1 current older, 0 same, 1 current newer, None unknown."""
    a, b = parse_version(current), parse_version(latest)
    if a is None or b is None or abs(len(a[0]) - len(b[0])) >= 2:
        return None  # different version schemes (e.g. OpenCV build tag '95' vs '4.13.0.92') need a human
    n = max(len(a[0]), len(b[0]))
    x, y = a[0] + (0,) * (n - len(a[0])), b[0] + (0,) * (n - len(b[0]))
    if x != y:
        return -1 if x < y else 1
    if a[1] != b[1]:
        return 1 if a[1] is False else -1  # final release is newer than a prerelease of same number
    return 0


def classify(current, latest, advisories):
    lv = parse_version(latest)
    if lv is not None and lv[1]:
        return "REVIEW_PRERELEASE"  # never propose a prerelease as an update
    c = compare(current, latest)
    if c is None:
        return "REVIEW"
    if c < 0:
        return "SECURITY_UPDATE" if advisories else "UPDATE_AVAILABLE"
    if c > 0:
        return "LOCAL_NEWER"
    return "UP_TO_DATE" if not advisories else "ADVISORY_NO_FIX_RELEASED"


def pypi_item(pkg, query):
    name = m.safe_id(pkg["name"])
    data = query("https://pypi.org/pypi/" + urllib.parse.quote(name, safe="") + "/json")
    latest = m.safe_id(data["info"]["version"])
    files = []
    for f in data.get("urls", []):
        fn = f.get("filename", "")
        if f.get("packagetype") == "sdist" or any(t in fn for t in TARGET_TAGS):
            digest = f.get("digests", {}).get("sha256")
            if digest is not None and not m.SHA.fullmatch(digest):
                raise ValueError("invalid publisher digest")
            files.append({"filename": fn, "sha256": digest, "yanked": bool(f.get("yanked"))})
    uploaded = max((f.get("upload_time_iso_8601") or f.get("upload_time") or "" for f in data.get("urls", [])), default="")
    return {"kind": "pypi", "component": name, "current": pkg.get("version"), "latest": latest,
            "released": uploaded, "source": "https://pypi.org/project/%s/%s/" % (name, latest),
            "publisher_digests": files[:8]}


def github_item(src, query):
    repo = m.safe_id(src["repo"])
    data = query("https://api.github.com/repos/" + repo + "/releases/latest")
    tag = m.safe_id(data["tag_name"])
    assets = []
    for a in data.get("assets", [])[:40]:
        d = a.get("digest")
        if d is not None and not (isinstance(d, str) and d.startswith("sha256:") and m.SHA.fullmatch(d[7:])):
            raise ValueError("invalid GitHub asset digest")
        assets.append({"name": a.get("name"), "size": a.get("size"), "sha256": d[7:] if d else None})
    return {"kind": "github_release", "component": src["id"], "current": src.get("version"), "latest": tag,
            "released": data.get("published_at"), "source": "https://github.com/%s/releases/tag/%s" % (repo, urllib.parse.quote(tag)),
            "publisher_digests": assets, "prerelease": bool(data.get("prerelease"))}


def npm_item(src, query):
    """Official npm registry 'latest' dist-tag; integrity (SRI sha512) is carried for later staging."""
    name = m.safe_id(src["package"])
    data = query("https://registry.npmjs.org/%s/latest" % name.replace("/", "%2F"))
    latest = m.safe_id(data["version"])
    integrity = data.get("dist", {}).get("integrity")
    if not isinstance(integrity, str) or not integrity.startswith("sha512-"):
        raise ValueError("npm metadata without sha512 integrity")
    return {"kind": "npm", "component": name, "current": src.get("version"), "latest": latest,
            "source": "https://registry.npmjs.org/%s/-/%s-%s.tgz" % (name, name.split("/")[-1], latest),
            "latest_integrity": integrity}


def check(registry, root, query=m.api, read=m.request, workers=4):
    packages = [p for p in m.version_candidates(registry, root) if p["ecosystem"] == "PyPI"]
    items, errors = [], []

    def run(fn, arg, ident):
        try:
            return fn(arg, query)
        except Exception as exc:  # noqa: BLE001 - recorded, never treated as clean
            errors.append({"component": ident, "error_type": type(exc).__name__})
            return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(run, pypi_item, p, p["name"]) for p in packages]
        futs += [pool.submit(run, github_item, s, s["id"]) for s in registry["sources"] if s["kind"] == "github_release"]
        futs += [pool.submit(run, npm_item, s, s["id"]) for s in registry["sources"] if s["kind"] == "npm"]
        for f in futs:
            r = f.result()
            if r:
                items.append(r)
    # Advisories for the exact CURRENT pins (OSV batch).
    adv = {}
    try:
        npm = [{"name": s["package"], "ecosystem": "npm", "version": s["version"]} for s in registry["sources"] if s["kind"] == "npm" and s.get("version")]
        for row in m.advisories([p for p in packages if p.get("version")] + npm, query):
            adv[m.package_key(row.get("ecosystem", "PyPI"), row["name"])] = row["advisories"]
    except Exception as exc:  # noqa: BLE001
        errors.append({"component": "OSV", "error_type": type(exc).__name__})
    for it in items:
        eco = {"pypi": "PyPI", "npm": "npm"}.get(it["kind"])
        it["current_advisories"] = adv.get(m.package_key(eco, it["component"]), []) if eco else []
        it["status"] = classify(it["current"], it["latest"], it["current_advisories"]) if it["current"] else "UNPINNED_REVIEW"
    # Hugging Face weights: revision + LFS hash comparison (reuses monitor logic).
    for s in registry["sources"]:
        if s["kind"] == "hf":
            try:
                meta = m.source_metadata(s, query, read)
                changed = [a for a in meta["assets"] if a["status"] != "MATCH"]
                items.append({"kind": "hf", "component": s["id"], "current": "bundled-sha256", "latest": meta["revision"],
                              "source": "https://huggingface.co/" + s["repo"], "assets": meta["assets"],
                              "status": "UP_TO_DATE" if not changed else "REVIEW"})
            except Exception as exc:  # noqa: BLE001
                errors.append({"component": s["id"], "error_type": type(exc).__name__})
    # Node.js: official release index (LTS line), not GitHub 'latest' which can be a prerelease tag.
    node = next((s for s in registry["sources"] if s["id"] == "Node.js"), None)
    if node:
        try:
            rows = query("https://nodejs.org/dist/index.json")
            lts = next(r for r in rows if r.get("lts"))
            cur = node.get("version")
            same_line = [r for r in rows if r.get("lts") and parse_version(r["version"])[0][0] == parse_version(cur)[0][0]] if cur else []
            items = [i for i in items if i["component"] != "Node.js"]
            items.append({"kind": "nodejs_dist", "component": "Node.js", "current": cur, "latest": m.safe_id(lts["version"]),
                          "latest_same_major": same_line[0]["version"] if same_line else None, "released": lts.get("date"),
                          "source": "https://nodejs.org/dist/%s/SHASUMS256.txt.asc" % lts["version"],
                          "current_advisories": [], "status": classify(cur, same_line[0]["version"] if same_line else lts["version"], [])})
        except Exception as exc:  # noqa: BLE001
            errors.append({"component": "Node.js", "error_type": type(exc).__name__})
    # Bundled native libraries are invisible to version APIs: attach the offline wheel audit.
    try:
        from wheel_security import scan as wheel_scan
        ws = wheel_scan(root / "wheelhouse") if (root / "wheelhouse").is_dir() else {"wheels": []}
        findings = [{"wheel": w["path"], "findings": w["findings"]} for w in ws["wheels"] if w["findings"]]
        if findings:
            items.append({"kind": "native", "component": "wheelhouse-native-libs", "current": "bundled", "latest": None,
                          "source": "maintenance/wheel_security.py", "findings": findings, "status": "SECURITY_UPDATE"})
    except Exception as exc:  # noqa: BLE001
        errors.append({"component": "wheel_security", "error_type": type(exc).__name__})
    items.sort(key=lambda x: (x["kind"], x["component"].lower()))
    body = json.dumps(items, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()
    plan = {"schema": "guardian-update-plan/1", "project": registry["project"],
            "checked_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "plan_sha256": hashlib.sha256(body).hexdigest(), "items": items, "errors": errors,
            "summary": {}, "activation": False,
            "note": "Read-only report. Updates are staged only with --approve <plan_sha256>; installation always stays manual after tests + owner approval."}
    for it in items:
        plan["summary"][it["status"]] = plan["summary"].get(it["status"], 0) + 1
    return plan


def exit_code(plan):
    if plan["errors"]:
        return 2
    st = {i["status"] for i in plan["items"]}
    if "SECURITY_UPDATE" in st or "ADVISORY_NO_FIX_RELEASED" in st:
        return 4
    if st & {"UPDATE_AVAILABLE", "REVIEW", "UNPINNED_REVIEW"}:
        return 3
    return 0


def render_table(plan):
    rows = ["| component | kind | current | latest | status |", "|---|---|---|---|---|"]
    for i in plan["items"]:
        rows.append("| %s | %s | %s | %s | %s |" % (i["component"], i["kind"], i.get("current"), i.get("latest"), i["status"]))
    return "\n".join(rows)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--online", action="store_true", help="explicitly allow public metadata queries")
    p.add_argument("--root", type=pathlib.Path, default=m.ROOT)
    p.add_argument("--plan-dir", type=pathlib.Path, help="write update-plan-<sha>.json + .md here")
    p.add_argument("--approve", metavar="PLAN_SHA256", help="owner approval of an existing plan (stages, never installs)")
    p.add_argument("--plan", type=pathlib.Path, help="plan file to approve")
    p.add_argument("--stage", type=pathlib.Path, help="new isolated folder outside the checkout for staged artifacts")
    a = p.parse_args(argv)
    if not a.online:
        p.error("network use requires --online (no implicit network)")
    root = a.root.resolve()
    if a.approve:
        if not (a.plan and a.stage):
            p.error("--approve needs --plan and --stage")
        plan = json.loads(a.plan.read_text(encoding="utf-8"))
        body = json.dumps(plan["items"], sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode()
        if not m.SHA.fullmatch(a.approve) or hashlib.sha256(body).hexdigest() != a.approve or plan.get("plan_sha256") != a.approve:
            print("APPROVAL REJECTED: plan hash mismatch (plan edited or wrong id)", file=sys.stderr)
            return 2
        import candidate_quarantine as cq
        report = cq.run(root, a.stage, weekly=True, download=True)
        report["approved_plan_sha256"] = a.approve
        print(json.dumps(report, indent=2))
        return 2  # staged != approved for install; full gates still required
    registry = json.loads((root / "maintenance/registry.json").read_text(encoding="utf-8"))
    plan = check(registry, root)
    if a.plan_dir:
        a.plan_dir.mkdir(parents=True, exist_ok=True)
        stem = a.plan_dir / ("update-plan-" + plan["plan_sha256"][:16])
        stem.with_suffix(".json").write_text(json.dumps(plan, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
        stem.with_suffix(".md").write_text("# Update plan %s\n\n%s\n\nApprove staging: `python3 -S maintenance/update_check.py --online --approve %s --plan %s --stage <new-folder-outside-repo>`\n"
                                           % (plan["checked_utc"], render_table(plan), plan["plan_sha256"], stem.with_suffix(".json")), encoding="utf-8")
    print(json.dumps({"plan_sha256": plan["plan_sha256"], "summary": plan["summary"], "errors": plan["errors"]}, indent=2))
    print(render_table(plan))
    return exit_code(plan)


if __name__ == "__main__":
    sys.exit(main())
