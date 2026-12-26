# Reporting security concerns

**Do not disclose vulnerability details in public issues, pull requests or discussions.** Keep private browsing data off GitHub, including private reports.

أبلغ عن الثغرة عبر [نموذج GitHub الخاص](https://github.com/kghg/guardian-27/security/advisories/new) بعد تسجيل الدخول. استخدم مثالًا مصطنعًا واذكر معرّف الالتزام المتأثر. لا ترسل بيانات التصفح أو الأسرار حتى في البلاغ الخاص. إذا تعذّر الوصول إلى النموذج، احتفظ بالتفاصيل ولا تنشرها علنًا.

## Reporting privately

1. Sign in to GitHub and [report a vulnerability privately](https://github.com/kghg/guardian-27/security/advisories/new). You can also select **Report a vulnerability** under **Security and quality** in this repository.
2. If the private form is unavailable, withhold details until you can use it. Do not use a public issue or pull request.
3. In private, give the revision, OS, browser and runtime versions, affected component, expected boundary, observed impact and a minimal synthetic reproduction. Report only on systems you control. Avoid real URLs, cookies, tokens, keys, configs, user files, explicit material, raw logs and screenshots of browsing activity.

If credentials were exposed, notify their owner privately without repeating the secret. Removing a file alone cannot invalidate a credential.

## Versions and expectations

Only the current development revision on `main` is supported. Include its exact commit in a private report. Historical revisions and the Rev N asset collection are unsupported. There are no promised backports.

الدعم يقتصر على نسخة التطوير الحالية في `main`. لا نضمن وقتًا للرد أو موعدًا للإصلاح.

No response or fix deadline is guaranteed. Request acknowledgment in the same private channel. Keep follow-up evidence there and coordinate disclosure with the maintainer. A repository inventory check alone cannot certify an installation. See [verification guidance](docs/README.md#verification).

Review [data flows and platform limits](docs/privacy.md) before reproducing a report. Keep external traffic blocked during media diagnostics.
