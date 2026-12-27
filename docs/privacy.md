# Where browsing data goes

يفحص المحرك المحتوى على الجهاز. قد تصل نصوص وصور حساسة إلى خدمة محلية، وتظل اتصالات المتصفح بالمواقع قائمة. لا تشارك إعداداتك أو سجل التصفح. لا يثبت اختبار Linux غياب اتصالات على منصات أخرى.

## From the page to the decision

The [manifest](../extension/manifest.json) injects scripts into HTTP and HTTPS frames, including matching blank frames. Treat page content as untrusted. Site-specific host access includes search and social sites. Loopback access connects to the local service. This is broad access even when only rules are selected.

| Permission | Use to review before changing |
|---|---|
| storage | Local settings and connection token |
| tabs | Act on affected tabs and deliver decisions |
| webNavigation | Check committed and history-state navigation |
| alarms | Periodic service heartbeat |
| declarativeNetRequest | Apply packaged domain, frame and search rules |
| scripting | Insert the topic gate stylesheet in a target frame |

[Content scripts](../extension/content.js) can read eligible cached same-origin media and blobs. The [broker](../extension/background.js) accepts bounded media data URLs and rejects external refetch even with legacy settings. The [live protocol](../extension/live_protocol.js) separately constrains its source to IPv4 loopback. Ordinary browsing still contacts publishers. Asset restoration and supply-chain monitoring use external services separately from inference.

[Extension IPC](../extension/secure_ipc.js) uses local HTTP health and encrypted message routes, not a native messaging host. The default service is 127.0.0.1 port 8765. [Server](../server.py) checks local Host and, if present, a single allowed Origin. An absent Origin is permitted and cannot establish identity. Keep the shared secret private. Never forward the port or share a profile between users.

Locked browser rules can still operate during a service outage. A busy media queue or unsupported input can yield unknown. Do not count unknown as a safe verdict or assume every surface blocks on failure. A local administrator can disable controls. See the [threat model](THREAT_MODEL.md).

## Storage and operational limits

Browser local storage and private configuration persist across restarts. Remove the extension and retire its matching private configuration when uninstalling. Review temporary media after crashes. No guaranteed deletion interval is established for OS logs, dumps or backups. Use synthetic examples only for diagnostics. Never attach a browser profile.

[Runtime controls](../runtime_privacy.py) override inherited ORT_DISABLE_TELEMETRY before ONNX initialization and disable telemetry via the API. Review [Silero](../audio_signals.py), [NudeNet](../media_scan.py), [Stage 2](../visual_stage2.py), [temporary](../media_process.py) and [warm workers](../warm_media.py) together with the [sandbox environment](../filesystem_sandbox.py). Python audit hooks cannot constrain all native code.

Run the following in a network-isolated Linux environment with reviewed media dependencies.

    ORT_DISABLE_TELEMETRY=0 python -B tests/test_ort_privacy.py
    node tests/test_privacy_broker.js
    node tests/test_ipc_v23.js

These check import order, launch environments and broker boundaries. They do not trace packets. Before release, repeat on installed Windows and macOS systems and under enforced production Bubblewrap on Linux. Check DNS, TCP and UDP attempts with external traffic denied. Inspect Windows TraceLogging independently of ONNX network opt-out. Record synthetic fixture results and versions without payloads. Portable CI alone cannot establish these properties.

## Optional site access and local retention

قد تطلب الإضافة إذناً اختيارياً لجميع صفحات HTTP وHTTPS عند الضغط على زر تحصين الصفحات. رفض الإذن لا يلغي سكربتات المحتوى المعلنة مسبقاً. يحتفظ المحرك بآخر 200 حدث في الذاكرة، وقد تتضمن ذاكرة الوسائط المؤقتة محتوى قابلاً للعرض إذا فعّلتها. مهلة صلاحية النتيجة لا تضمن محوها فوراً.

The [options page](../extension/options.js) checks two optional origins, `http://*/*` and `https://*/*`. Clicking the gate button requests both for the [frame stylesheet](../extension/background.js). Leave this off unless you want that additional access. Declining the request does not revoke already granted site access or remove declared content scripts. The [options test](../tests/test_optional_host_privacy.js) simulates grant, refusal and API failure. Verify real prompts and revocation on an installed browser separately. The background script requests trusted-context-only local storage where available. That call can fail. Protect the browser profile and never share its token.

The [engine](../guardian.py) keeps up to 200 in-memory events with a timestamp, kind, decision and reason count capped at six. They have no age-based expiry. Runtime review logging is disabled. The [legacy training utility](../text_ml.py) has a separate opt-in logging path. Do not run training on private browsing data.

- The text decision cache defaults to enabled, bounded by 2,048 entries and a 2 MiB accounting budget. Allowed media caching defaults to off. Enabling it can retain render data in memory, with up to 256 entries and an 8 MiB accounting budget.
- The [decision cache](../evidence.py) uses a 120-second validity period with activity-driven eviction. These budgets do not bound total process memory. Blocked image decisions have a separate count-limited cache, default 256, without a timed purge. Process exit does not guarantee erasure from swap or crash dumps.
- In encrypted IPC mode a plain health request can return `ok` and a session identifier. The [local contract test](../tests/test_runtime_privacy_contract.py) checks rejection of duplicate Host or Origin, foreign Origin and legacy token access to protected routes. The session identifier alone does not authorize those routes.

## Reproducing Linux checks

Use a clean checkout, a disposable loopback-only Linux network namespace with external traffic blocked, and an isolated Python environment containing the verified media dependencies. Restore the [pinned large files](../LARGE_FILES.md) before disconnecting. Run from the repository root as an unprivileged user. Run each case in a fresh process. The deliberately incorrect environment value tests the pre-import override. Never use it to start a normal session.

```sh
set -eu
python -BS maintenance/check_wheel_evidence.py
for case_name in native rules silero visual workers; do
    ORT_DISABLE_TELEMETRY=0 python -IB maintenance/probe_runtime_privacy.py "$case_name"
done
python -IB tests/test_runtime_privacy_contract.py
node tests/test_optional_host_privacy.js
for mode in 320n-s2 dual; do
    ORT_DISABLE_TELEMETRY=1 python -B tools/real_isolated_smoke.py --visual-mode "$mode"
done
```

The [probe](../maintenance/probe_runtime_privacy.py) checks the visible interface list. It does not establish isolation itself. On Linux x86-64 with CPython 3.13, socket creation succeeded before the [kernel filter](../native_egress.py) and failed with EPERM afterwards for IPv4 TCP and UDP. Rules-only loaded neither ONNX Runtime nor NudeNet during the synthetic checks. Silero, 320n, 640m and Stage 2 performed inference. The temporary worker and two requests to one warm worker returned the expected decision on a synthetic PNG. Both server smoke modes also processed a synthetic PNG, GIF and video.

No selected Python name-resolution, connect or addressed-send events were counted in the five probe processes. Counters do not cover native code, child interpreters or separate HTTP smoke tests. No syscall trace was obtained because the environment denied tracing. Repeat native DNS, TCP and UDP observation in an authorized tracing VM before making any broader network claim.

Both [temporary](../media_process.py) and [warm](../warm_media.py) workers are optional. They restrict input to 32 MiB, configuration to 64 KiB and output to 48 MiB. The warm worker checks its 16-request and 90-second limits before reuse. These are worker limits, separate from HTTP route limits.

A minimal Bubblewrap mount test succeeded inside an already isolated network namespace. A separate all-namespace test could not initialize loopback. Guardian's [mount plan](../filesystem_sandbox.py) uses kernel socket restrictions rather than creating a network namespace. Neither exercise qualifies the production root filesystem. On an isolated target with a separately reviewed root, run the following with the absolute root path and its internal site directory. Repeat the site flag for additional directories.

```sh
python -B tools/check_filesystem_sandbox.py --rootfs "$REVIEWED_ROOT" --site-dir "$INTERNAL_SITE"
```

Keep production filesystem isolation, native tracing, installed Windows TraceLogging and macOS validation open as release gates. Never disable a required sandbox to obtain a passing result.
