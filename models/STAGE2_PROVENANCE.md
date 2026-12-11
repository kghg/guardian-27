# Stage-2 explicit classifier (Rev O)

- Model: `viddexa/nsfw-detection-2-nano` (EfficientNet-B0, 5 classes: safe, hentai, porn, sexy, drawing), Hugging Face revision `12e57200346246b37382f746e4d94d10b014f6a1`, license **Apache-2.0**.
- Source weight `model.safetensors` sha256 `011ef883033b5908994a06d3b6dcfbf55498206afc1cb55849f918588c7dfcba` (matches the Hub LFS digest).
- Local ONNX export (opset via torch 2.15 / transformers 5.27, `tools/export_stage2_onnx.py`): `nano-s2.onnx`, 16,075,426 bytes,
  sha256 `6ba5c6182f47174bf089c0d3a7f437d3dd89f61c287245390927afc34437cbf5`; max |logit diff| vs PyTorch 6.7e-6.
- Score = p(hentai) + p(porn). Preprocess: BGR->RGB, 224x224 nearest, mean [0.485,0.456,0.406], std [0.4785,0.4733,0.4743].
- Used only in `visual_mode = "320n-s2"`: runs when NudeNet 320n is in [0.05, 0.55); escalates to block at >= 0.70; never downgrades.
- Evidence: `logs/rev-o/o1-metrics.json`, `logs/rev-o/o3-cv.json` in the audit workspace (adult public-domain artwork positives; no photographs of real people; see REPORT_REV_O.md limitations).
- Pinned in `visual_stage2.NANO` (size + sha256) and in `models/visual-s2.manifest.json`. No download at runtime.
