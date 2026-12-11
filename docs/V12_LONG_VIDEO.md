# Local long-video path (Guardian 12)

This is an explicitly invoked **local silent export**, not a web-stream interceptor. First finish the hybrid setup and confirm the trusted NudeNet model is available. Then:

```sh
python tools/scan_long_video.py --config /path/to/hybrid.json --input /path/to/video.mp4 --output /path/to/new-checked-folder --accept-silent-export
```

Use the Python in the configured hybrid environment, not a different interpreter. Output directory must not exist; parent must exist. Open `player.html` in the output directory, select that directory, and start the approved clips. The viewer validates each selected clip's digest before creating its Blob. In browsers that deny local file pages, playback is unavailable; do not change administrator policy solely to run the test. Exported clips are actual media files; keep them private and delete them when no longer needed. The digest does not protect against someone with write access to both player and clips. No original source file or transcript is copied into the export. The source is not deleted. All sound is intentionally removed; no full audio classification is claimed. Re-encoding, clip boundaries and reconstructed timing can change experience. A non-allow, timeout, unsupported input or exhausted budget stops export; only prior approved prefix remains. No perceptual similarity shortcuts.

Test: `python tools/check_long_video.py` with all hybrid deps installed; synthetic neutral input does not measure true-positive accuracy. See V12 release acceptance for current blockers. The short-video browser path and mandatory search policy are unchanged in scope. Future HLS/DASH adapters must gate each actual presentation segment, including audio and timeline discontinuities; arbitrary site support cannot be inferred from this local tool.
