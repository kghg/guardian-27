"""Offline model adapters. Admin-approved complete file digest manifests required."""
import hashlib,json,math,threading,os
os.environ["ORT_DISABLE_TELEMETRY"]="1"
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
os.environ["HF_HUB_DISABLE_TELEMETRY"]="1"
os.environ["DO_NOT_TRACK"]="1"
from pathlib import Path

def verify_model(root,manifest):
    root=Path(root).resolve(strict=True);m=json.loads(Path(manifest).read_text())
    if not all(isinstance(m.get(k),str) and m[k] for k in ('name','version','source','license')):raise ValueError('provenance')
    files=m['files'];actual=set();size=0
    if not isinstance(files,dict) or not 0<len(files)<=4096:raise ValueError('manifest')
    for p in root.rglob('*'):
        if p.is_symlink():raise ValueError('symlink')
        if p.is_file():actual.add(p.relative_to(root).as_posix());size+=p.stat().st_size
        if size>3*1024**3:raise ValueError('size')
    if actual!=set(files):raise ValueError('file set')
    for rel,h in files.items():
        with (root/rel).open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=h:raise ValueError('digest')
    return str(root),m['name']+'@'+m['version']
class LocalNLI:
    labels=['explicit sexual content','sexual health or education','nonsexual discussion','sexual suggestion']
    def __init__(self,root,manifest):
        root,self.version=verify_model(root,manifest)
        from transformers import AutoTokenizer,AutoModelForSequenceClassification,pipeline
        self.tokenizer=AutoTokenizer.from_pretrained(root,local_files_only=True,trust_remote_code=False)
        model=AutoModelForSequenceClassification.from_pretrained(root,local_files_only=True,trust_remote_code=False,use_safetensors=True)
        self.pipe=pipeline('zero-shot-classification',model=model,tokenizer=self.tokenizer,device=-1);self.lock=threading.Lock()
    def classify(self,text):
        if len(text)>2000 or len(self.tokenizer.encode(text,add_special_tokens=False))>384 or not self.lock.acquire(False):return {'decision':'unknown','reason':'semantic-budget'}
        try:
            r=self.pipe(text,candidate_labels=self.labels,multi_label=True);s=dict(zip(r['labels'],r['scores']))
            if set(s)!=set(self.labels) or any(not math.isfinite(v) or not 0<=v<=1 for v in s.values()):raise ValueError('output')
            risk=max(s[self.labels[0]],s[self.labels[3]])
            benign=max(s[self.labels[1]],s[self.labels[2]])
            decision='review' if s[self.labels[0]]>=.65 or s[self.labels[3]]>=.85 else 'no-escalation' if benign>=.8 and risk<=.2 else 'unknown'
            return {'decision':decision,'reason':'semantic-output'}
        finally:self.lock.release()
class LocalSpeech:
    def __init__(self,root,manifest):
        root,self.version=verify_model(root,manifest)
        if not all((Path(root)/f).is_file() for f in ("model.bin","tokenizer.json","config.json")):raise ValueError("speech model incomplete")
        from faster_whisper import WhisperModel
        self.model=WhisperModel(root,device='cpu',compute_type='int8',local_files_only=True,cpu_threads=2,num_workers=1);self.lock=threading.Lock()
    def transcribe(self,pcm):
        import numpy as np
        if len(pcm)>320000 or len(pcm)%2 or not self.lock.acquire(False):raise ValueError('audio budget')
        try:
            segs,_=self.model.transcribe(np.frombuffer(pcm,dtype='<i2').astype(np.float32)/32768,beam_size=1,condition_on_previous_text=False,vad_filter=False)
            parts=[];n=0
            for s in segs:
                n+=len(s.text)
                if n>4000:raise ValueError('transcript budget')
                parts.append(s.text)
            return ' '.join(parts)
        finally:self.lock.release()

class LocalAcoustic:
    """Optional reviewed local, single-label audio moderation classifier.
    Requires an administrator-provided policy mapping and calibration evidence bundled in
    the verified model directory. Generic sound-event classifiers cannot establish safety.
    """
    def __init__(self,root,manifest):
        root,self.version=verify_model(root,manifest)
        cfg=json.loads((Path(root)/'guardian_audio_policy.json').read_text())
        if cfg.get('schema')!=1 or cfg.get('model_version')!=self.version or not cfg.get('validation_reference'):raise ValueError('audio calibration missing')
        self.safe=set(cfg['safe_labels']);self.risk=set(cfg['risk_labels']);self.unknown=set(cfg['unknown_labels'])
        if not self.safe or not self.risk or not self.unknown or (self.safe&self.risk or self.safe&self.unknown or self.risk&self.unknown):raise ValueError('audio taxonomy')
        self.allow_threshold=float(cfg['allow_threshold']);self.block_threshold=float(cfg['block_threshold'])
        if not .5<=self.allow_threshold<=1 or not .5<=self.block_threshold<=1:raise ValueError('audio thresholds')
        from transformers import AutoFeatureExtractor, AutoModelForAudioClassification
        self.fe=AutoFeatureExtractor.from_pretrained(root,local_files_only=True,trust_remote_code=False)
        self.model=AutoModelForAudioClassification.from_pretrained(root,local_files_only=True,trust_remote_code=False,use_safetensors=True)
        self.model.eval();self.lock=threading.Lock()
        self.labels=[self.model.config.id2label[i] for i in range(self.model.config.num_labels)]
        if set(self.labels)!=self.safe|self.risk|self.unknown or len(set(self.labels))!=len(self.labels) or self.fe.sampling_rate!=16000:raise ValueError('audio model contract')
    def classify(self,pcm):
        import numpy as np,torch
        if not 0<len(pcm)<=320000 or len(pcm)%2 or not self.lock.acquire(False):return 'unknown'
        try:
            wave=np.frombuffer(pcm,dtype='<i2').astype(np.float32)/32768
            # Every sample is covered by overlapping <=2s windows; avoid averaging risk away.
            results=[]
            for start in range(0,len(wave),16000):
                window=wave[start:start+32000]
                if len(window)<8000:window=np.pad(window,(0,8000-len(window)))
                inputs=self.fe(window,sampling_rate=16000,return_tensors='pt')
                with torch.inference_mode():logits=self.model(**inputs).logits[0]
                scores=torch.softmax(logits,dim=0).tolist()
                if len(scores)!=len(self.labels) or any(not math.isfinite(v) or not 0<=v<=1 for v in scores):return 'unknown'
                risk=sum(v for k,v in zip(self.labels,scores) if k in self.risk);safe=sum(v for k,v in zip(self.labels,scores) if k in self.safe)
                if risk>=self.block_threshold:return 'block'
                results.append('allow' if safe>=self.allow_threshold else 'unknown')
            return 'allow' if results and all(x=='allow' for x in results) else 'unknown'
        finally:self.lock.release()
