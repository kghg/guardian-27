# Reporting security concerns

**Do not disclose vulnerability details in public issues, pull requests or discussions.** Keep private browsing data off GitHub, including private reports.

لا تنشر تفاصيل الثغرات أو مفاتيح الاتصال أو سجل التصفح. استخدم خيار الإبلاغ الخاص إن ظهر في تبويب الأمان. إذا لم يظهر، اطلب قناة خاصة من دون ذكر تفاصيل المشكلة.

## Reporting privately

1. Open the [repository Security tab](https://github.com/kghg/guardian-27/security). If **Report a vulnerability** is available, use that private form. Check the destination before entering details.
2. If the form is unavailable, withhold details. You may request a private contact using only “Please provide a private security contact” in a public issue. Wait for a channel verified by the repository owner. No fallback address has been confirmed here.
3. In private, give the revision, OS, browser and runtime versions, affected component, expected boundary, observed impact and a minimal synthetic reproduction. Report only on systems you control. Avoid real URLs, cookies, tokens, keys, configs, user files, explicit material, raw logs and screenshots of browsing activity.

If credentials were exposed, notify their owner privately without repeating the secret. Removing a file alone cannot invalidate a credential.

## Versions and expectations

| Target | Reporting guidance |
|---|---|
| Current main | Include the exact commit. This is the starting point for reproducing reports. |
| Rev N assets and historical revisions | Include the asset name and digest or commit. No maintained backport branch is documented here. |

No stable support window, response deadline or fix date is promised. Request acknowledgment in the same private channel. Keep follow-up evidence there and coordinate disclosure with the maintainer. A repository inventory check alone cannot certify an installation. See [verification guidance](docs/README.md#verification).
