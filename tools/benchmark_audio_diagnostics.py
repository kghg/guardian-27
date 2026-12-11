"""Linux-only diagnostic benchmark; no playback authorization, no speech/identity logs."""
import errno, json, math, pathlib, resource, socket, statistics, struct, sys, time
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from native_egress import install
install()
try:
    s=socket.socket();s.close();raise RuntimeError("socket unexpectedly allowed")
except OSError as e:
    if e.errno!=errno.EPERM:raise
from audio_signals import YamnetDiagnostic, SileroDiagnostic
assets=ROOT/'models/audio-candidate'
pcm=struct.pack("<16000h",*(int(4000*math.sin(2*math.pi*440*i/16000)) for i in range(16000)))
results={}
for cls,name,n in [(YamnetDiagnostic,"yamnet.tflite",521),(SileroDiagnostic,"silero_vad.onnx",None)]:
    start=time.perf_counter();model=cls(assets/name);init=1000*(time.perf_counter()-start)
    scores=model.scores(bytes(32000));assert scores
    timings=[]
    for _ in range(10):
        start=time.perf_counter();scores=model.scores(pcm);timings.append(1000*(time.perf_counter()-start))
        assert scores and (not n or all(len(row)==n for row in scores))
    results[cls.__name__]={"load_ms":round(init,3),"median_ms_per_one_second_pcm":round(statistics.median(timings),3),"max_ms":round(max(timings),3),"windows":len(scores),"samples":10,"diagnostic_only":True}
print(json.dumps({"socket_denied":True,"rss_peak_kib_combined_process":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,"results":results},indent=2))
