# Incremental audit: Guardian 4.0 → 5.0

|ID|Severity|Observed source defect/gap|Change and evidence|
|---|---|---|---|
|V5-01|High|v4 content.js permanently restricted video/audio despite file-level endpoint|Canonical WebM/WAV routes and binding, tested codecs and offline DOM (Mock). Live gap remains.|
|V5-02|High|v4 temporal route returned original video after decode; renderer equivalence unproven|New browser route re-encodes bounded topology and scans output, checks frame count; legacy route retained separately. Cross-decoder proof remains open.|
|V5-03|High|No acoustic classification contract; speech alone insufficient|LocalAcoustic adapter and conjunction; no specialist weights. Test-doubles only.|
|V5-04|High|NLP optional by default, low-risk score counted as no escalation|New strict semantic default, ambiguous evidence unknown; provisional thresholds not calibrated. Historical tests explicitly retain legacy policy.|
|V5-05|High|Model digest manifest unsigned; replay possible|Ed25519 model signatures and per-role sequence; tamper/replay tests. Local state integrity assumed.|
|V5-06|Medium|No reviewed rule database|SQLite proposal/review/history/export to existing signed-rule workflow. Only explicit literal export supported.|
|V5-07|Medium|Exact repeated inputs and frames reprocessed|Bounded cache, HMAC, exact intra-scan frame dedup, metrics; tests and microbenchmark. Raw-media cache disabled by default.|
|V5-08|High|Source policy change and media playback not immediately reconciled by existing content paths|Policy id on checks, invalidate/recheck, pause on invalidation, revision checks. No proof of zero exposure.|
|V5-09|Medium|Platform extraction coupled to content script, missing X generic article fallback|adapters.js + tests; no live proof.|
|V5-10|Medium|No independent evaluation/verification runner|tools/verify.py, evaluate.py, VALIDATION.md. Dataset and actual models absent.|
|V5-11|Medium|No reproducible model acquisition entry point|Pinned candidate preparation + known PyPI wheel digest; network blocked and download unverified.|

Remaining critical acceptance risks: unknown live/real classifier quality, CSS/DOM not trusted enforcement, incomplete surface coverage, resource/performance under real load, no sandbox. These are blockers, not resolved findings. No claim to exhaustive audit.
