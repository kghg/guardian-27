# حل المشكلات · Troubleshooting

ابدأ في بيئة تجريبية منفصلة. لا تنشر إعداداتك ولا تفتح منفذاً خارج الجهاز. Use a disposable profile. Keep the token, configuration and browsing data private.

| العَرَض · Symptom | الإجراء · Action |
| --- | --- |
| تعذّر بدء تجربة القواعد · Rules test fails to start | تحقق من الأدوات · Run `command -v python3.13`, `python3.13 -m venv --help` and `python3 -m pip --help`. Check for `--python`. Start from the repository root on [Linux x86-64](linux-wheel-target.md). |
| بصمة مختلفة · Digest mismatch | توقّف ولا تُعِد توليد البصمات · Stop. Compare the commit and [restore pinned assets](../LARGE_FILES.md) only if missing. Repeat [verification](README.md#verification). A changed file requires review. |
| فشل اتصال الإضافة · Cannot connect | راجع المعرّف والرمز · Check the running service, exact extension ID in `allowed_origins`, loopback port and private token. Re-enter the token for the connection test. Follow [setup](installation.md). Never expose the port. |
| القواعد تعمل دون فحص الصور · Images not evaluated | وضع القواعد لا يشغّل نموذج الرؤية · Check the mode and [hybrid prerequisites](../HYBRID_SETUP.md). An unavailable detector or busy queue may return unknown. Never disable required isolation. |
| حجب خاطئ أو محتوى فائت · Incorrect decision | استخدم مثالاً مصطنعاً · Follow [filtering reports](false-positives.md). A successful heartbeat alone cannot verify a decision. |

لإنهاء التجربة أوقف الخدمة وأزل الإضافة من الملف التجريبي. Stop the foreground service with Ctrl+C. Remove the extension from the disposable profile and review the private trial directory before discarding it. See [retention](privacy.md) and [rollback](MIGRATION_ROLLBACK.md).
