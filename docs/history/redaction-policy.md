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
