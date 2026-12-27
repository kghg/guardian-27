"""Run one diagnostic in a disposable, offline Linux environment."""
import hashlib
from importlib.metadata import version
import inspect
import re
import os
from pathlib import Path
import sys


def require(condition):
    if not condition:
        raise ValueError("candidate contract failed")


def check_versions(case):
    lock = Path(__file__).resolve().parent / "trials" / (case + ".lock")
    seen = set()
    for line in lock.read_text(encoding="utf8").splitlines():
        if line.startswith("#"):
            continue
        match = re.fullmatch(r"([a-zA-Z0-9_.-]+)==([0-9.]+) --hash=sha256:[0-9a-f]{64}", line)
        require(match)
        name, expected = match.groups()
        key = re.sub(r"[-_.]+", "-", name.lower())
        require(key not in seen and version(name) == expected)
        seen.add(key)
    require(len(seen) == {"checklite": 5, "lite25": 7, "checkfw": 18, "checkst": 3}[case])


def speech():
    import ctranslate2
    import numpy as np
    from faster_whisper import WhisperModel
    from faster_whisper.feature_extractor import FeatureExtractor

    require("int8" in ctranslate2.get_supported_compute_types("cpu"))
    inspect.signature(WhisperModel).bind("unused", device="cpu", compute_type="int8",
                                         local_files_only=True, cpu_threads=2, num_workers=1)
    pcm = np.zeros(16000, dtype=np.float32)
    inspect.signature(WhisperModel.transcribe).bind(None, pcm, beam_size=1,
                                                   condition_on_previous_text=False, vad_filter=False)
    features = FeatureExtractor()(pcm)
    require(features.shape[0] == 80 and np.isfinite(features).all())


def tensors():
    import numpy as np
    import sentencepiece
    from safetensors import SafetensorError
    from safetensors.numpy import load, save

    import io
    data = io.BytesIO()
    sentencepiece.SentencePieceTrainer.train(
        sentence_iterator=iter(["hello world", "مرحبا بالعالم"]), model_writer=data,
        model_type="char", vocab_size=64, hard_vocab_limit=False, num_threads=1, minloglevel=2)
    processor = sentencepiece.SentencePieceProcessor(model_proto=data.getvalue())
    for phrase in ("hello world", "مرحبا بالعالم"):
        require(processor.decode(processor.encode(phrase)) == phrase)
    x = np.arange(12, dtype=np.float32).reshape(3, 4)
    raw = save({"example": x})
    require(np.array_equal(load(raw)["example"], x))
    try:
        load(raw[:-1])
    except SafetensorError:
        return
    raise ValueError("accepted truncated tensor")


def audio():
    import numpy as np
    from ai_edge_litert.interpreter import Interpreter
    from google.protobuf.wrappers_pb2 import Int32Value
    import flatbuffers

    value = Int32Value(value=37)
    require(Int32Value.FromString(value.SerializeToString()) == value)
    builder = flatbuffers.Builder(128)
    builder.Finish(builder.CreateString("guardian"))
    require(b"guardian" in builder.Output())
    model = Path("models/audio-candidate/yamnet.tflite").read_bytes()
    require(hashlib.sha256(model).hexdigest() == "4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf")
    engine = Interpreter(model_content=model, num_threads=1)
    engine.allocate_tensors()
    entry, = engine.get_input_details()
    engine.set_tensor(entry["index"], np.zeros(entry["shape"], dtype=entry["dtype"]))
    engine.invoke()
    outputs = [engine.get_tensor(v["index"]) for v in engine.get_output_details()]
    require(len(outputs) == 1 and outputs[0].shape == (1, 521))
    require(outputs and all(x.size and np.isfinite(x).all() for x in outputs))
    print([x.shape for x in outputs])


if __name__ == "__main__":
    require([row.split(":")[0].strip() for row in Path("/proc/net/dev").read_text().splitlines()[2:]] == ["lo"])
    os.environ.update(UCX_VFS_ENABLE="n", ORT_DISABLE_TELEMETRY="1", HF_HUB_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", DO_NOT_TRACK="1")
    probe = {"checkfw": speech, "checkst": tensors, "checklite": audio, "lite25": audio}[sys.argv[1]]
    check_versions(sys.argv[1])
    probe()
    print("passed", sys.argv[1])
