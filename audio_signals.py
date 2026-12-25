"""Local diagnostic sound signals. Neither VAD nor YAMNet authorizes playback.
Unverified publisher identity for the ONNX/TFLite files remains a release gate.
"""
from pathlib import Path
from hashlib import sha256
import io, zipfile, threading
from signed_updates import read
import math
import time
SILERO = 'f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31'
YAMNET = '4d8b4a53282dc83ef04e3e7dbc4fbc98082e34e44ed798e16c3a0cdd4c584faf'

def asset(path,digest,limit):
    raw=read(path,limit)
    if sha256(raw).hexdigest()!=digest:raise ValueError('audio asset digest')
    return raw

def pcm_float(pcm):
    import numpy as np
    if type(pcm) is not bytes or not 0<len(pcm)<=320000 or len(pcm)%2:raise ValueError('PCM budget')
    return np.frombuffer(pcm,dtype='<i2').astype(np.float32)/32768

class SileroDiagnostic:
    def __init__(self,path):
        from runtime_privacy import private_ort
        ort = private_ort()
        opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
        self.session=ort.InferenceSession(asset(path,SILERO,4*1024**2),sess_options=opts,providers=['CPUExecutionProvider'])
        if {x.name for x in self.session.get_inputs()}!={'input','state','sr'}:raise ValueError('VAD inputs')
        self.lock=threading.Lock()
    def scores(self,pcm):
        import numpy as np
        samples=pcm_float(pcm)
        if not self.lock.acquire(False):raise ValueError('VAD busy')
        try:
            state=np.zeros((2,1,128),np.float32);context=np.zeros(64,np.float32);scores=[]
            for offset in range(0,len(samples),512):
                chunk=samples[offset:offset+512];chunk=np.pad(chunk,(0,512-len(chunk)))
                data=np.concatenate((context,chunk))[None,:];context=chunk[-64:]
                value,state=self.session.run(['output','stateN'],{'input':data,'state':state,'sr':np.array(16000,dtype=np.int64)})
                if value.shape!=(1,1) or state.shape!=(2,1,128) or not np.isfinite(state).all() or not 0<=float(value[0,0])<=1:raise ValueError('VAD output')
                scores.append(float(value[0,0]))
            return tuple(scores)
        finally:self.lock.release()

class YamnetDiagnostic:
    def __init__(self,path):
        import numpy as np
        raw=asset(path,YAMNET,8*1024**2)
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            info=archive.getinfo('yamnet_label_list.txt')
            if info.file_size>65536:raise ValueError('labels budget')
            self.labels=tuple(archive.read(info).decode('utf-8').splitlines())
        if len(self.labels)!=521 or len(set(self.labels))!=521:raise ValueError('labels contract')
        try:from ai_edge_litert.interpreter import Interpreter
        except ImportError:from tflite_runtime.interpreter import Interpreter
        self.model=Interpreter(model_content=raw,num_threads=1);self.model.allocate_tensors()
        ins=self.model.get_input_details();outs=self.model.get_output_details()
        if len(ins)!=1 or ins[0]['dtype']!=np.float32 or tuple(ins[0]['shape']) not in ((15600,),(1,15600)):raise ValueError('YAMNet input contract')
        matches=[o for o in outs if o['dtype']==np.float32 and tuple(o['shape']) in ((521,),(1,521))]
        if len(matches)!=1:raise ValueError('YAMNet output contract')
        self.input=ins[0];self.output=matches[0];self.lock=threading.Lock()
    def scores(self,pcm):
        import numpy as np
        samples=pcm_float(pcm)
        if not self.lock.acquire(False):raise ValueError('YAMNet busy')
        try:
            # Overlap windows. No sound class maps to 'allow'.
            results=[]
            for offset in range(0,len(samples),7800):
                window=samples[offset:offset+15600];window=np.pad(window,(0,15600-len(window)))
                self.model.set_tensor(self.input['index'],window.reshape(self.input['shape']));self.model.invoke()
                scores=self.model.get_tensor(self.output['index']).reshape(-1)
                if scores.shape!=(521,) or not np.isfinite(scores).all() or (scores<0).any() or (scores>1).any():raise ValueError('YAMNet output')
                results.append(tuple(map(float,scores)))
            return tuple(results)
        finally:self.lock.release()


class AudioSignalGate:
    """Opt-in verified local signal path; diagnostic signals never grant permission.
    Lazy initialization avoids model load on visual-only browsing. No raw scores leave this object.
    Deadline is cooperative; native process isolation is still a release gate.
    """
    def __init__(self, root, *, budget=3.0):
        self.root=Path(root)
        self.budget=budget
        self.lock=threading.Lock()
        self.vad=self.events=None

    def check(self, pcm):
        if type(pcm) is not bytes or not 0<len(pcm)<=320000 or len(pcm)%2:
            return False
        if not self.lock.acquire(False):
            return False
        start=time.monotonic()
        try:
            if self.vad is None or self.events is None:
                self.vad=SileroDiagnostic(self.root/'silero_vad.onnx')
                self.events=YamnetDiagnostic(self.root/'yamnet.tflite')
            vad=self.vad.scores(pcm)
            if len(vad)!=(len(pcm)//2+511)//512 or time.monotonic()-start>self.budget:
                return False
            events=self.events.scores(pcm)
            expected=(len(pcm)//2+7799)//7800
            return (len(events)==expected and all(len(row)==521 for row in events)
                    and time.monotonic()-start<=self.budget)
        except Exception:
            return False
        finally:
            self.lock.release()
