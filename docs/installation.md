# Isolated Linux evaluation · تجربة لينكس المعزولة

هذه تجربة للمطورين وليست حزمة عامة. ابدأ باختبار القواعد المؤقت أدناه. لا تُدخل بيانات حقيقية. إذا فشل التحقق فتوقف واحتفظ بالنتيجة. لا تتجاوز العزل ولا تغيّر البصمات. لإزالة التجربة أزل الإضافة وأوقف الخدمة ثم راجع ملفات الإعداد الخاصة قبل حذفها.

Use a disposable account or VM, no personal browsing profile. See [Linux target](linux-wheel-target.md) and [release blockers](integrity-review.md). Budget disk for the checkout, five downloads, extracted wheels and a private test directory. No minimum RAM or five-minute setup has been demonstrated.

## الحصول على النسخة · Get the source

استخدم نسخة نظيفة داخل جهاز افتراضي أو حساب اختبار. يحتاج الاستنساخ إلى الشبكة. افصل الاتصال الخارجي قبل التجربة وأبقِ الاتصال المحلي متاحاً. احفظ معرّف النسخة للمقارنة عند الإبلاغ عن مشكلة.

Clone on a staging machine with Git and adequate disk space. Record the commit locally. Disconnect external networking before testing, leaving loopback available. Skip the clone if you already have a clean checkout.

```sh
git clone --depth=1 https://github.com/kghg/guardian-27.git
cd guardian-27
git rev-parse HEAD
python3 -BS maintenance/monitor.py --mode integrity --source-only
```

فحص المصدر يستثني مجلدَي النماذج والعجلات بالكامل. توقّف عند أي اختلاف. The source check excludes all of `models/` and `wheelhouse/`, including the five separately restored assets. The temporary test below checks its three pinned wheels during installation. Stop on discrepancies. Use [full verification](README.md#verification) before media evaluation.

## تجربة الخدمة بأمر واحد · One-command service trial

على لينكس x86-64 مع Python 3.13 ودعم venv وpip يدعم `--python` ومكتبة `libseccomp.so.2`، شغّل الأمر التالي بحساب عادي في بيئة اختبار معزولة. أبقِ الاتصال المحلي متاحاً. عند ظهور PASS تنتهي الخدمة وتُحذف بيئة التجربة. لا تبدأ حماية التصفح تلقائياً.

Use Bash on Linux x86-64 with CPython 3.13, venv, pip supporting `--python`, sha256sum, an executable /tmp and libseccomp.so.2. Use an unprivileged disposable account with external traffic blocked and loopback available.

```sh
bash tools/try_rules.sh
```

The [trial](../tools/try_rules.sh) checks source inventory and a pinned three-wheel test lock, creates a private temporary environment and starts the actual rules server on a temporary loopback port. The [client](../tools/trial_ipc.py) checks the encrypted profile reply and two synthetic weather queries in Arabic and English. No token needs to be entered. PASS means the service stopped after those checks. It does not verify the browser, filtering accuracy or hybrid mode. Normal exit removes the trial directory. After an interrupted run, inspect only your own temporary directory for remnants. No autostart entry or permanent installation is created.

For browser evaluation continue to manual integration below. For visual analysis review [hybrid prerequisites](../HYBRID_SETUP.md) separately. Keep existing configurations and trust keys separate. On failure stop and consult [troubleshooting](troubleshooting.md). Do not disable isolation, edit pins or run as root.

## اختبار دون متصفح · Test without a browser

From a clean checkout with Bash, Python 3.13, venv support and pip with --python support, inspect [the three pins](../manifests/linux-cp313-x86_64.candidate.lock). This temporary smoke test needs the tracked wheels only.

```sh
bash tools/smoke_rules_install.sh "$(command -v python3.13)"
```

It checks dependency resolution, private configuration, a neutral weather query and absence of an imported ONNX runtime. It removes its temporary environment. For separate media inventory review, [restore the assets](../LARGE_FILES.md) on an authorized staging machine, then run `python3 -BS maintenance/check_wheel_evidence.py`. Keep the runtime offline. Do not install a failed or unreviewed candidate on a personal device.

ينشئ الاختبار بيئة مؤقتة، ويختبر عبارة طقس محايدة ثم ينظف ملفاته. إذا ظهر خطأ، راجع [حل المشكلات](troubleshooting.md). لا تشارك المخرجات الخام.

## توصيل المتصفح يدوياً · Manual integration after review

استخدم ملف متصفح جديداً وفعّل وضع المطوّر في صفحة الإضافات. حمّل مجلد الإضافة وسجّل معرّفها محلياً. أنشئ إعداداً مؤقتاً بالأوامر أدناه، وأضف معرّف الإضافة وحده إلى الأصول المسموح بها. شغّل الخدمة ثم أدخل الرمز داخل خيارات الإضافة واختبر الاتصال. لا تمنح إذن جميع المواقع لمجرد اختبار الاتصال.

1. In an isolated Linux test system, use a fresh Chromium profile. Open chrome://extensions, enable developer mode and load the [extension directory](../extension/) unpacked. Record the assigned extension ID locally.
2. From the checkout, create an unused private test directory outside Git and install only local wheels.

```sh
umask 077
trial=$(mktemp -d)
python3.13 -m venv --without-pip "$trial/env"
py="$trial/env/bin/python"
python3 -m pip --python "$py" install --no-index --only-binary=:all: --require-hashes --find-links=wheelhouse -r manifests/linux-cp313-x86_64.candidate.lock
"$py" tools/init_config.py --output "$trial/rules.json"
```

3. In the private JSON set allowed_origins to a one-element array with `chrome-extension://<ID>`, substituting the actual 32 lowercase letters without brackets or trailing slash. An empty array rejects browser origins. Leave host, integrity and sandbox controls intact. Run `"$py" run_rules.py "$trial/rules.json"` in the same shell.
4. Open extension options, enroll a local administrator password, select rules-only, enter the private token and loopback address, then save. Re-enter the token for **اختبار الاتصال**. Reload test tabs. A successful connection alone says nothing about filtering accuracy. Use synthetic fixtures in [the tests](../tests/) to check behavior.
5. If connection fails, check the server terminal, port, enrollment, token and exact extension ID. If isolation or native libraries fail, stop and inspect the environment. Do not open a firewall port. For visual analysis review [hybrid setup](../HYBRID_SETUP.md) separately. It requires additional libraries and trusted models.

Stop the foreground process with Ctrl+C. Remove the extension and disposable browser profile. Inspect the trial directory before discarding its environment and configuration, including the token. Review backups and crash remnants separately. Keep older installations separate during upgrades. See [rollback notes](MIGRATION_ROLLBACK.md). This manual browser path and a complete upgrade cycle still require physical validation.

للتجربة من أرشيف محلي، راجع [بناء حزم الاختبار والتحقق منها · Build and verify local trial archives](packaging.md).
