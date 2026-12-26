"""Export candidate stage-2 classifiers (safetensors, no pickle, trust_remote_code=False) to ONNX and check parity."""
import os
os.environ["ORT_DISABLE_TELEMETRY"] = "1"
import json, hashlib, pathlib, numpy as np, torch
torch.set_num_threads(3)
from safetensors.torch import load_file
OUT = pathlib.Path("eval-o/models/onnx"); OUT.mkdir(parents=True, exist_ok=True)
rep = {}
def export(name, model, size):
    model.eval(); x = torch.rand(1, 3, size, size)
    p = OUT/f"{name}.onnx"
    torch.onnx.export(model, (x,), str(p), input_names=["pixel_values"], output_names=["logits"], opset_version=17, dynamo=False)
    import onnxruntime as ort
    ort.disable_telemetry_events()
    s = ort.InferenceSession(str(p), providers=["CPUExecutionProvider"])
    diffs = []
    for _ in range(3):
        x = torch.rand(1, 3, size, size)
        with torch.no_grad(): a = model(x).numpy()
        b = s.run(None, {"pixel_values": x.numpy()})[0]; diffs.append(float(np.abs(a - b).max()))
    rep[name] = {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "max_abs_logit_diff_vs_torch": max(diffs)}
    print(name, rep[name], flush=True)
from transformers import AutoModelForImageClassification
class Wrap(torch.nn.Module):
    def __init__(s, m): super().__init__(); s.m = m
    def forward(s, x): return s.m(pixel_values=x).logits
for n in ["nano", "mini"]:
    m = AutoModelForImageClassification.from_pretrained(f"eval-o/models/viddexa__nsfw-detection-2-{n}", use_safetensors=True, trust_remote_code=False)
    export(f"viddexa_{n}", Wrap(m), 224)
import timm
m = timm.create_model("vit_tiny_patch16_384", num_classes=2, pretrained=False)
m.load_state_dict(load_file("eval-o/models/Marqo__nsfw-image-detection-384/model.safetensors")); export("marqo_384", m, 384)
json.dump(rep, open("logs/rev-o/o3-onnx-export.json", "w"), indent=1)
