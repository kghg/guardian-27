# Redacting historical evidence

[Archive index](README.md) · [Verification records](verification/README.md)

Use this policy for public excerpts of historical records. Preserve the original file and its recorded outcome. **A redacted copy leaves the original values visible in the public repository and Git history.** Changing an original requires separate owner approval. Rewriting history also requires explicit authorization.

النسخة المنقّحة لا تزيل القيم الأصلية من المستودع العام أو تاريخ Git. يحتاج تعديل الأصل إلى موافقة مستقلة من المالك، وتحتاج إعادة كتابة التاريخ إلى إذن صريح.

## Review before sharing

1. Inspect the source locally. If you suspect a credential or sensitive personal data, stop publication and follow [private reporting instructions](../../SECURITY.md). Avoid pasting values into tickets, CI output or screenshots.
2. Record the source commit, repository-relative path, source SHA-256 and relevant line range or JSON fields. Label the excerpt as redacted and list the categories replaced. Never include a map back to the original values.
3. Replace only identifying portions. Use consistent placeholders within the excerpt. Preserve relative filenames where safe, command arguments needed for interpretation, test identifiers, exit codes, failure reasons and outcomes.

| Value to mask | Replacement |
| --- | --- |
| Home directory including account name | `<USER_HOME>` |
| Absolute checkout or work directory | `<WORKSPACE>` |
| Random test directory | `<TEST_TMP>` |
| Absolute interpreter path | `<PYTHON_EXECUTABLE>` |
| External tool location | `<EXTERNAL_TOOL_PATH>` |
| Process ID or file descriptor | `<PID>` or `<FD>` |

Keep relevant interpreter and dependency versions, architecture and operating system. Omit identifying host details and unnecessary build metadata.

## Check the excerpt

Compare it with the source locally. Confirm that every change is an intended substitution or a marked omission. Parse structured excerpts and compare check counts and statuses, including failed, partial and skipped checks. Inspect nested output strings and tracebacks for residual identifiers. Withhold the excerpt if safe redaction would misrepresent a result.

Record the excerpt digest separately if needed. Never substitute it for the source digest or regenerate a protection manifest to accommodate an excerpt.

## Release review on 28 December 2026

Owner-authorized redaction from [1a56d48](https://github.com/kghg/guardian-27/commit/1a56d4840eb288ce294e3fa704aa78e86ad3459e). The four records identified in the delivery review contained 14 occurrences. Two additional search runs contained 25 absolute checkout prefixes. Replace only the workspace root and its first directory with `<WORKSPACE>`. Preserve each suffix, line number, diagnostic and exit result. Original history remains public. Do not redistribute archives of historic logs.

| File | Occurrences | Original SHA-256 | Redacted SHA-256 |
| --- | ---: | --- | --- |
| `reports/REV_B_EVIDENCE/guardian-python.txt` | 4 | `7091761ea2dc3172c8b862fc441aaab435bbe4c0612bc68c5d9799cffdb54229` | `f5149c42876ecdf94b486c95d5ab4d4b3ae3d7357f47fb000ba2ef8067892d15` |
| `reports/REV_B_EVIDENCE/pair-preflight-first.txt` | 3 | `3fc33eb63c3634560f98ee80cdf486c993d41f2ade6e4092a21a1b4c854406d5` | `f400d39319700312bab2b92eb95cf47591255c562a7b821720f9dea0a00966b8` |
| `reports/hardening_rev_a/guardian-python-full.txt` | 6 | `64a2c8429b2dcc26b05f02fbdabe98cf3fcef4d58bd631e432bbc2b512d89e38` | `2eea8244705a6812af53a0babefcac7f3f34b3d5ec68ca3e6554e33e8b3415e2` |
| `reports/security-runs/20261206T100331Z-60315ed4.jsonl` | 1 | `7e50b08ac2ac271a802d00e94b5084b27c776a3fd3291e78f4a9066fdd2359e0` | `b9bb94f454a338297220a6e5d1f2c4203dcfeb308dc9063fd4f9ce370241ae7a` |
| `reports/security-runs/20261211T033516Z-ee1d0b21.jsonl` | 19 | `5b70f2f7c2fe3c8d4e247201a3e3c44de64c2df4f9b28721c0534aba715e93bb` | `5139d54ad3a988de6d256d42b4c0e41bf2127a4b582457670bc2a2b609b8af6c` |
| `reports/security-runs/20261211T034152Z-0ce41a7d.jsonl` | 6 | `e7d05446d0bec66d16ff0099273bfce3a95948d67f0174aa8d02f0adb7a28194` | `ad69f2a0e1e877b61bb386ce7b7b0778439122c6cdf17ea6b60f1856fffd0a74` |

Verify each original with `git show 1a56d48:PATH | sha256sum` and compare the committed file to the redacted hash. Compare bytes after applying only the prefix substitution and parse each JSON line. Policy v10 changes the three protected text hashes only. The maintenance map follows those three hashes and the policy manifest. No runtime change. To reverse, review the original in private and preserve the current public masking. Independent release approval remains open.

For an offline check from the root with the baseline available in Git, run the following. No original values are printed.

```python
import hashlib, json, pathlib, re, subprocess
ledger = pathlib.Path("docs/history/redaction-policy.md").read_text()
rows = re.findall(r"^\| `(reports/[^`]+)` \| (\d+) \| `([0-9a-f]{64})` \| `([0-9a-f]{64})` \|$", ledger, re.M)
if len(set(r[0] for r in rows)) != 6 or sum(int(r[1]) for r in rows) != 39:
    raise SystemExit("Check ledger scope")
for path, count, before, after in rows:
    old = subprocess.check_output(["git", "show", "1a56d48:" + path])
    new = pathlib.Path(path).read_bytes()
    masked, n = re.subn(rb"/(?:mnt/data|workspace)/[^/\s]+(?=/)", b"<WORKSPACE>", old)
    if (masked != new or n != int(count) or hashlib.sha256(old).hexdigest() != before
            or hashlib.sha256(new).hexdigest() != after):
        raise SystemExit("Check redaction")
    if path.endswith(".jsonl"):
        for line in new.splitlines():
            json.loads(line)
print("Verified six records")
```
