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
