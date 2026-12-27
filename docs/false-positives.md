# الإبلاغ عن أخطاء التصفية · Filtering reports

البلاغات علنية. لا ترفق صفحات حقيقية أو صوراً أو سجلّات أو قوائم خاصة أو إعدادات. إذا تعلّق الأمر بثغرة فاتبع [الإبلاغ الخاص](../SECURITY.md).

Reports are public. Omit real queries, URLs, screenshots, media, logs, private rules and configuration. Use the [private security route](../SECURITY.md) for vulnerabilities.

| ما حدث · Outcome | النموذج · Form |
| --- | --- |
| حُجب محتوى سليم · Safe content blocked | [False positive](https://github.com/kghg/guardian-27/issues/new?template=false-positive.yml) |
| مرّ محتوى توقّعت حجبه · Expected block missed | [False negative](https://github.com/kghg/guardian-27/issues/new?template=false-negative.yml) |
| لا يوجد اتصال أو تعذّر اتخاذ قرار · Connection failed or result unknown | [Troubleshooting](troubleshooting.md) then [Bug](https://github.com/kghg/guardian-27/issues/new?template=bug.yml) |

اذكر نسخة المشروع والمتصفح والنظام والوضع واللغة، ثم صف الخطوات والنتيجة المتوقعة والفعلية. إذا اختفى الخطأ عند استبدال المثال، اذكر ذلك واحتفظ بالأصل خارج البلاغ.

Include the commit, OS, browser, mode, language, surface, steps, expected result and observation. Run `git rev-parse HEAD` from the checkout. If a substitute no longer reproduces the issue, say so and withhold the original.

**مثال افتراضي · Fictional example**

> وضع القواعد، بحث عربي، «توقعات الطقس». توقعت السماح، وظهرت صفحة حجب.
>
> Rules-only, Arabic search, “توقعات الطقس” (weather forecast). Expected allow, observed a block.

This illustrates report structure only. For a missed block, describe the category with a placeholder and the surface involved. Never submit explicit material. See [support](../SUPPORT.md).
