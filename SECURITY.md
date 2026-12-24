# Reporting security concerns

**Do not disclose vulnerability details in public issues, pull requests or discussions.** Keep private browsing data off GitHub, including private reports.

لا تنشر أي تفاصيل عن الثغرة في بلاغ عام. عند مراجعة الإعدادات في 24 ديسمبر 2026، كان الإبلاغ الخاص عبر GitHub معطّلًا. إذا لم يظهر خيار الإبلاغ الخاص، اطلب وسيلة تواصل خاصة فقط وانتظر تأكيد مالك المستودع.

## Reporting privately

GitHub private vulnerability reporting was disabled when checked on 24 December 2026. No alternative private address is published here.

1. Check [Security Advisories](https://github.com/kghg/guardian-27/security/advisories). If GitHub now offers **Report a vulnerability**, use that private form.
2. Otherwise, withhold all details. You may open a [public issue](https://github.com/kghg/guardian-27/issues) containing only “Please provide a private security contact”. Wait for the repository owner to confirm a private channel before sharing anything else.
3. In private, give the revision, OS, browser and runtime versions, affected component, expected boundary, observed impact and a minimal synthetic reproduction. Report only on systems you control. Avoid real URLs, cookies, tokens, keys, configs, user files, explicit material, raw logs and screenshots of browsing activity.

If credentials were exposed, notify their owner privately without repeating the secret. Removing a file alone cannot invalidate a credential.

## Versions and expectations

Only the current development revision on `main` is supported. Include its exact commit in a private report. Historical revisions and the Rev N asset collection are unsupported. There are no promised backports.

الدعم يقتصر على نسخة التطوير الحالية في `main`. لا نضمن وقتًا للرد أو موعدًا للإصلاح.

No response or fix deadline is guaranteed. Request acknowledgment in the same private channel. Keep follow-up evidence there and coordinate disclosure with the maintainer. A repository inventory check alone cannot certify an installation. See [verification guidance](docs/README.md#verification).
