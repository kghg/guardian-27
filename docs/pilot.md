# تجربة اختيارية · Voluntary pilot

هذه خطة لجمع ملاحظات مستقبلية. لا يلزم التسجيل أو نشر نتيجة. يمكنك مراجعة التعليمات دون تشغيل البرنامج. استخدم جهازاً معزولاً وبيانات مصطنعة فقط. توقف عند فشل العزل أو التحقق. لا تنشر سجلات أو صوراً أو روابط حقيقية أو بيانات شخصية. بلاغ GitHub علني ويظهر اسم حسابك. أرسل الثغرات عبر [القناة الخاصة](../SECURITY.md) فقط.

This protocol makes no claim about participants or results. No recruitment list, analytics, background reporting or external survey is required. Participation is optional. Stop at any time. Use only a disposable environment you control. Never test on someone else's traffic or rely on Guardian for protection.

**Current boundary.** No real participant results were collected in the release review. The [policy experiment](../review/README.md) is for offline maintainer comparison only. Do not use its archive for participant installation. No production platform is supported.

## Choose a session

1. **Instructions only.** Read [setup](installation.md). Identify prerequisites, the expected success signal and how to remove the trial. Record the first unclear step or “clear”. Use this route on unqualified platforms.
2. **Rules installation.** On isolated Linux x86-64 with CPython 3.13, follow the staged setup and verification instructions. Block external traffic during testing. Time the temporary smoke command from invocation to exit, excluding download time. Check the neutral weather decision and cleanup. Record the first failing stage. Never bypass missing assets or isolation.
3. **Optional developer session.** Only after local prerequisites pass, use the disposable Chromium profile and temporary rules service described in setup. Check enrollment, connection, tab reload and removal. Record which step needed help. For decision checks follow the [offline fixture procedure](evaluation/ipc/README.md) separately. Keep search and page contexts apart. Skip hybrid unless its own model, license and isolation prerequisites pass. Do not distribute builds.

Stop on an integrity mismatch, unexpected network activity, exposure of private data or missing isolation. Disconnect and follow [security guidance](../SECURITY.md) for suspected vulnerabilities. End every run by following the relevant cleanup instructions, even after a failure. Mark skipped or inconclusive checks explicitly.

## Optional public feedback · نموذج الملاحظات

Keep the worksheet local by default. To share a safe observation, use [support](../SUPPORT.md) and the appropriate documentation, bug or [filtering form](false-positives.md). Put “Pilot” in the title. Use only applicable fields in the existing form. Public issues expose your account and may be copied permanently. Omit the report if the form would require sensitive details.

| Field | Enter only |
| --- | --- |
| Environment | Guardian commit, OS family and major version, architecture, Python and browser versions if applicable, mode |
| Task | Guide step or synthetic fixture ID, Arabic or English, search or page if relevant |
| Usability | Independent, needed help, blocked or skipped. First unclear step and suggested wording |
| Compatibility | Install, enrollment, connection, reload, cleanup separately as pass, fail or untested |
| Decision | Expected and observed allow, block or unknown, number of attempts and mismatches. Use a neutral invented example only |
| Performance | Optional rounded elapsed seconds for setup or milliseconds per fixture. State units, repetitions and cold or warm start. Mark unmeasured values |
| Consent | “I agree to inclusion of these outcomes in aggregate summaries” or “Issue follow-up only” |

No real queries, URLs, media, personal paths, tokens, identifiers for people or devices, timestamps, configuration, attachments or raw diagnostics. To withdraw from future summaries, update the same issue. Existing public copies may remain.

## Review a round

The maintainer groups reports by revision, task, platform and mode. Merge repeat updates to one session, mark duplicates, exclude ambiguous or missing consent from summaries and avoid retaining a separate participant list. Keep only aggregate counts after the round. Suppress identifying combinations. Public issues remain subject to GitHub retention.

List attempted, completed, failed and skipped sessions with denominators. Separate unexpected blocks, misses and unknowns by fixture and language. Report timing ranges only for comparable runs with sample counts. Do not infer unique users, retention or field accuracy. Reproduce each failure independently, link a sanitized regression and ask for an optional retest on the fix. Close a round with unresolved risks and the next test, or record insufficient evidence. Pause a round if a privacy or security boundary fails.
