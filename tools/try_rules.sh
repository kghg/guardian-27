#!/usr/bin/env bash
# Isolated Linux trial only. No persistent setup or model activation.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
if (( EUID == 0 )) || [[ $(uname -sm) != 'Linux x86_64' ]]; then
    echo 'Use an unprivileged Linux x86-64 account. لا تستخدم حساب المدير.' >&2
    exit 2
fi
if ! command -v python3.13 >/dev/null || ! python3 -I -m pip --version >/dev/null; then
    echo 'Install CPython 3.13 and pip with --python support. راجع دليل التثبيت.' >&2
    exit 2
fi
export ORT_DISABLE_TELEMETRY=1 PIP_CONFIG_FILE=/dev/null
trial=$(mktemp -d /tmp/guardian-trial.XXXXXXXXXX)
trap 'rm -rf -- "$trial"' EXIT
trap 'exit 130' INT TERM HUP
echo '1/3  Checking source files · فحص ملفات المصدر'
python3.13 -BS maintenance/monitor.py --mode integrity --source-only
echo '2/3  Installing three local test wheels · إعداد بيئة مؤقتة دون تنزيل'
cp manifests/linux-cp313-x86_64.candidate.lock "$trial/rules.lock"
printf '%s  %s\n' 549956ea0930e4b56455abe404faf523bd2c769b4d1ec6922cf9c65e902efeb7 "$trial/rules.lock" | sha256sum --check --status || {
    echo 'Unexpected trial lock. توقّف التحقق.' >&2
    exit 1
}
python3.13 -I -m venv --without-pip "$trial/env"
py="$trial/env/bin/python"
pip_cmd=(python3 -I -m pip --isolated --disable-pip-version-check --no-cache-dir --python "$py")
"${pip_cmd[@]}" install --quiet --no-index --only-binary=:all: --require-hashes \
    --find-links=wheelhouse -r "$trial/rules.lock"
"${pip_cmd[@]}" check
echo '3/3  Testing local service · اختبار الاتصال المحلي'
"$py" -IB tools/trial_ipc.py "$trial"
echo 'PASS · نجحت تجربة القواعد فقط. لم تُثبّت الإضافة. Browser protection is not active from this trial.'
