# Guardian platform portability — v14
These are **reference implementations**, not native applications. `apple/PortablePolicy.swift` and `android/PortablePolicy.kt` implement the same pure decision and region functions; the Python and JS implementations remain the desktop baseline. Run `python tools/check_native_contracts.py` to compile and verify vectors. A pure decision has no ability to access pixels, intercept search, control playback or enforce OS isolation.

| Target | Local inference | Secrets | Acquisition/enforcement (requires implementation and test) |
|---|---|---|---|
| iOS/iPadOS, macOS Safari | ORT ObjC/Core ML or verified converted model; Vision OCR | Keychain ThisDeviceOnly | Safari Web Extension + native messaging; no access to other apps; AVFoundation/ImageIO where bytes accessible |
| Android/Android TV | ORT Mobile / approved accelerator | Android Keystore | managed browser or first-party WebView; VPN/DNS only domain filtering; no inspection of unrelated apps |
| Windows | ORT native CPU/DirectML after validation | DPAPI/Credential Manager | browser adapter + native messaging or local service; Windows sandbox/firewall with owner approval |
| macOS desktop | ORT/Core ML | Keychain | browser/native messaging, app sandbox; Safari separate |
| Linux | ORT CPU/validated backend | Secret Service / owner-managed key | browser + existing isolated process; validate distribution and sandbox |
| Firefox/Edge | local browser/host | native vault preferred | WebExtensions differences, DNR support and installed tests |
| tvOS/visionOS | Core ML where supported | Keychain | first-party app only unless documented extension surface exists |
| Router | none for encrypted content | platform admin store | DNS/domain only; no TLS interception |
| ChromeOS, BSD, other | evaluate local runtime | native vault | implement supported extension/acquisition; no support claims until validated |

Never weaken the mandatory search policy, reinterpret identity as sexual content, capture private form fields, bypass OS protections, embed secrets or transmit raw content. Local-only provider ABI is in `provider_contract.py`; future remote API requires explicit owner consent, separate build and network/retention review, never enabled in this edition. For each port: implement capability reporting, source/content/policy revision checks, offline model manifests, cancellation, budgets, secure vault, signed updates and native tests. Use independently trusted keys, not self-verifying receipts. Preserve user-authorized recovery/uninstall.

Reference docs (verified for design, not runtime): https://onnxruntime.ai/docs/get-started/with-obj-c.html ; https://onnxruntime.ai/docs/execution-providers/CoreML-ExecutionProvider.html ; https://developer.apple.com/documentation/safariservices/messaging-between-the-app-and-javascript-in-a-safari-web-extension .
