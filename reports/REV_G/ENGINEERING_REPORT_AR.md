# Guardian وبَصَر — التقرير الهندسي Rev G
7 ديسمبر 2026 — مرشح تطوير، وليس اعتماداً نهائياً.
## ما تم
- Guardian: عامل وسائط دافئ اختياري `warm_media.py` مع حدود الذاكرة والوقت والطلبات، وإبقاء النموذج محمّلاً بين الطلبات. لا رجوع تلقائي إلى العامل غير المعزول. الوضع الافتراضي لم يتغير.
- Guardian: `BoundAVSession` يربط هوية المصدر واستمرارية التوقيت ببوابة فحص الصوت والصورة. لم يربط بالبث الفعلي داخل المتصفح؛ يجب أن تأتي الهوية والتوقيت من demuxer موثوق.
- المشروعان: تشديد تدقيق قواعد النطاقات الـ434 (الأولوية، الهوية، الشروط، نوع الإطارات) مع 216,853 نطاقاً دون تغيير القائمة أو تفعيلها افتراضياً.
- المشروعان: منع اعتبار نتيجة مراقبة التبعيات نظيفة بمجرد غياب بلاغات PyPI/OSV، لأن تدقيق المكونات الأصلية المضمّنة غير مكتمل.
## نتائج فعلية
Guardian: 165/165 Python، 20/20 مجموعات JavaScript. بَصَر: 53/53 Node. المراقبة 16/16 لكل مشروع. احتُفظ بفشل الجولة الأولية (3 أخطاء مهلة/تهيئة) وبفشل اختبار بنية نطاق بسبب fixture خاطئ ثم إعادة الاختبار بنجاح.
فحص النموذج البصري المحلي لصورة محايدة: القديم 2133.18ms، الجديد أول طلب 1080.41ms، ثم طلبان 279.24 و381.96ms في نفس العملية. الوسيط الدافئ 330.60ms. عينة صغيرة وليست قياساً شاملاً.
## ما بقي
العزل الكامل لنظام الملفات، قياس ضغط العامل واستهلاك RAM، ربط البث داخل المتصفحات، المصنف الصوتي المتخصص، دمج iOS/Core ML، فحص التبعيات الفعلي عبر كل المنصات، التحقق من التصنيف ومراجعة المصدر الدقيقة للنطاقات، وكل بوابات كلود غير المغلقة واختبارات الأجهزة والبطارية.
Brotli: دمج المطور إصلاحاً في مصدر Pillow في 27 أكتوبر 2026، ولكن لم يُستبدل ملف Pillow 13.0.0 في المشروع؛ لا نعتمد العجلة القديمة كإصدار إنتاج.
OpenCV: راجعنا البلاغ الرسمي، وقسنا الإصدارات المبلغ عنها من البيئة الفعلية، دون اعتماد خلو الثغرات أو تحديث غير مختبر.
لم نرفع إلى GitHub، ولم نغير بنك الكلمات أو رابط YouTube أو مدد الإيقاف أو الحمايات الافتراضية. التقرير التقني الكامل أدناه.

---
# Guardian / بَصَر — Rev G: bounded warm media and release-gate hardening
2026-12-07. Engineering candidate, not production approval. Exact Rev F baseline verified
552/552 Guardian and 358/358 Basar. No GitHub mutations.

## Actual changes
- Guardian `warm_media.py`: optional persistent Linux worker, one in-flight request,
  framed bounded protocol, absolute deadline, process-group termination and retained
  reference to an unreaped generation. New `media_process_warm` boolean defaults false;
  existing `media_process_enabled` also stays false. When both are explicitly selected,
  Guardian uses the warm worker instead of the previous one-shot candidate. No fallback.
  16 requests/generation, 90 s max lifetime checked by parent/child, 30 s child idle
  deadline; 32 MiB input, 48 MiB output, 64 KiB config, 4 GiB address space, 120/121 s
  cumulative CPU, 128 descriptors, no core dumps, native egress filter before model
  imports; no site/.pth hooks in the warm child. Existing trusted Python import paths
  remain part of the trust boundary. These are limits, not measured RSS or filesystem
  isolation. No guarantee of secure RAM erasure, immutable live policy files, or
  integrity if worker itself is compromised. Parent model duplication remains.
- `BoundAVSession` binds caller-supplied source identity and exact rational PTS continuity
  to `AVWindowGate`; reject mismatched source, repeated/gapped PTS and stale/cancelled
  admissions. Source identity and timestamps must originate in a trusted demuxer.
  No browser capture, HLS/DASH/DRM integration, or synchronized playback claimed.
- Both projects: domain audit verifies exact 434 group IDs, priority, action, allowed
  condition fields, main_frame/sub_frame resource types and group bounds in addition
  to matching the 216,853 names. Structural check passes, including libpsl and 12
  protected names; list bytes and default-disabled activation unchanged. Source
  revision and classification correctness remain unverified.
- Both projects: periodic monitor reports incomplete native-library review and
  historical Brotli issue even if OSV/PyPI returns no advisories. New integrity
  snapshot used by existing monitor; no online audit or scheduled GitHub execution.
- Original search policy, reminder redirect, pause configuration, privacy rules,
  model files and existing runtime defaults preserved.

## Tests actually performed
Guardian initial full run 164 cases, three startup/deadline errors associated with
environmental startup hook and subprocesses; logs retained. Clean rerun after
disabling only that environment hook: 164/164. After final reaping guard and added
test: targeted 8/8, full 165/165 in 34.194 seconds. Guardian JS 20/20 scripts.
Basar Node 53/53. Maintenance 16/16 each, after fixing an initially malformed
test fixture (literal backslash-n); initial failed logs retained. Both real domain
structural audits pass. Real warm-worker inference uses synthetic neutral PNG and
verified local visual model, no raw browsing data. Final smoke: old one-shot
2133.18 ms; new cold 1080.41 ms; two warm requests 279.24 and 381.96 ms,
same process ID; malformed input refused. Median warm 330.60 ms, 84.50% lower
than one old request, 6.45x ratio; very small sample, not browser performance.
Earlier runs and stderr retained. Not a validation of acoustic accuracy.

## Public-source findings (7 Dec 2026)
- Pillow upstream merged Brotli 1.2.1 update on 27 Oct 2026:
  https://github.com/python-pillow/Pillow/pull/10340 . Maintainer indicated next
  release scheduled Jan 2 (2027): https://github.com/python-pillow/Pillow/issues/10337 .
  Installed/bundled Pillow 13.0.0 not replaced. Source merge is not a verified
  corrected binary. Do not install third-party rebuilt wheels.
- OpenCV official issue reports discrepancy in bundled FFmpeg for 4.13.0.92:
  https://github.com/opencv/opencv-python/issues/1212 . Actual observed cv2
  reports 4.13.0, avcodec 62.11.100, avformat 62.3.100, avutil 60.8.100 and
  swscale 9.1.100; the report does not establish what all shipped wheels contain.
  Upstream later release notes mention FFmpeg update for CVE-2026-8461:
  https://github.com/opencv/opencv-python/releases . Audit exact target artifacts;
  no blind upgrade or claim of fix/exposure based on version strings alone.
- LAION Audio Data Filter uses custom code; no approved model/independent acoustic
  calibration found: https://huggingface.co/laion/audio-data-filter . No model
  installed. Existing Whisper, Silero and YAMNet are not dedicated explicit-audio
  approval evidence. No change to audio approval policy.
- ShadowWhisperer source repository: https://github.com/ShadowWhisperer/BlockLists .
  No verified raw historical revision or classification proof; no auto-activation.

## Still open
Full filesystem/native isolation; safe worker-generation lifecycle/policy binding
and real pressure/recycle/idle/resource measurement; browser integration of paired
AV gate; specialized calibrated acoustic classifier and iOS audio integration;
complete transitive/native/OS advisory closure and reproducible wheel builds;
domain source and accuracy validation; all original Claude F1–F10 release gates;
real installed browsers, Windows/macOS/iPhone, Core ML/Xcode, battery and thermal
measurements. No guarantee of perfect protection or no UX cost. Keep candidate
features off by default and authorized owner recovery intact.
