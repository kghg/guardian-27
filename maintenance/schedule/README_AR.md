# فحص التحديثات الدوري — Rev N

**شو بيعمل:** مرة بالأسبوع (أو يدويًا) بيسأل المصادر الرسمية فقط: PyPI JSON API، وGitHub Releases API لمستودعات الناشرين الرسميين، وHugging Face API، وnodejs.org/dist، وOSV للثغرات. بيقارن كل نسخة عندنا بآخر إصدار، وبيسجّل بصمة SHA-256 اللي نشرها الناشر، وبيكتب خطة في `reports/updates/update-plan-<hash>.md`.

**شو ما بيعمل:** ما بينزّل، ما بيثبّت، وما بيغيّر السياسة ولا قائمة الكلمات المقفلة.

| الحالة | المعنى |
|---|---|
| `UP_TO_DATE` | آخر إصدار |
| `UPDATE_AVAILABLE` | في إصدار أحدث، بدّه مراجعة واختبارات |
| `SECURITY_UPDATE` | النسخة الحالية عليها ثغرة معروفة وفي إصلاح |
| `ADVISORY_NO_FIX_RELEASED` | في ثغرة وما في إصلاح منشور |
| `REVIEW` / `REVIEW_PRERELEASE` / `UNPINNED_REVIEW` | لازم إنسان يقرر |

## التشغيل
- يدوي: `python3 -S maintenance/update_check.py --online --plan-dir reports/updates`
- Linux (systemd --user): انسخ `guardian-update-check.service` و`.timer` إلى `~/.config/systemd/user/` ثم `systemctl --user enable --now guardian-update-check.timer`
- cron: `crontab.example` — ويندوز: `windows-task.cmd` — GitHub: الـ workflows الموجودة.
- الاختبارات (بدون شبكة): `python3 -S maintenance/test_update_check.py`

## الموافقة (Staging فقط)
بعد مراجعة الخطة: `python3 -S maintenance/update_check.py --online --approve <plan_sha256> --plan <plan.json> --stage <مجلد جديد خارج المشروع>`
إذا تعدّلت الخطة بعد كتابتها، الموافقة بتنرفض. التنزيل بيتحقق من البصمة (candidate_quarantine.py). التثبيت يبقى يدوي بعد الاختبارات وموافقتك.
