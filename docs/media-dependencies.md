# Media dependency review, 26 December 2026

[Guardian](../guardian.py), [media scanning](../media_scan.py) and [temporal analysis](../temporal.py) use Pillow. The [local build](../manifests/pillow-local-build.json) remains at 13.0.0. Its wheel contains the native math extension. [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) affects integer division and modulo in ImageMath. No patched release was listed at review. Keep the advisory open, prohibit direct use with the [regression test](../maintenance/test_media_dependencies.py) and retest a corrected build before distribution.

The registry tracks a historical Brotli 1.2.0 exposure separately. No standalone Brotli wheel appeared in the candidate directory. The recorded local Pillow hash matched, and readelf -d on its five shared objects showed no direct Brotli dependency. This leaves static linkage, transitive system codecs and alternative wheels unverified. [GHSA-9v8h-qqgm-4m35](https://github.com/advisories/GHSA-9v8h-qqgm-4m35) lists Brotli 1.2.1 as fixed. Preserve the [wheel gate](../maintenance/wheel_security.py) and monitor until the native closure is proven.

Run `python -BS maintenance/test_media_dependencies.py` to check root Python imports. This static guard cannot bound dynamic or indirect dependencies. Keep release approval blocked.
