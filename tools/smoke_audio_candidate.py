"""Synthetic/public-fixture offline check; not an accuracy or installed-extension test."""
import argparse, hashlib, json, pathlib, shutil, sys, tempfile, wave
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from whisper_local import WhisperCppSpeech,WEIGHTS
from audio_signals import SileroDiagnostic,YamnetDiagnostic
from temporal import assess_audio
from native_egress import install
from guardian import Guardian,DEFAULT_CONFIG
from model_trust import sign_manifest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat,PrivateFormat,NoEncryption

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('cli',type=pathlib.Path);p.add_argument('fixture',type=pathlib.Path);a=p.parse_args()
    with wave.open(str(a.fixture),'rb') as wav:
        assert wav.getnchannels()==1 and wav.getframerate()==16000 and wav.getsampwidth()==2
        pcm=wav.readframes(144000)
    assets=ROOT/'models/audio-candidate'
    with tempfile.TemporaryDirectory(prefix='speech-test-') as folder:
        d=pathlib.Path(folder);weights=d/'weights';weights.mkdir()
        for n in WEIGHTS:shutil.copy2(assets/n,weights/n)
        m=d/'speech.json';shutil.copy2(assets/'speech.manifest.template.json',m)
        private=d/'test.key';public=d/'test.pub';signature=d/'speech.sig'
        key=Ed25519PrivateKey.generate();private.write_bytes(key.private_bytes(Encoding.Raw,PrivateFormat.Raw,NoEncryption()));public.write_bytes(key.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw));sign_manifest(m,1,'speech',private,signature);private.unlink()
        with a.cli.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
        cfg=dict(DEFAULT_CONFIG,protection_profile='local-ai',blocklist=str(ROOT/'blocklist.example.txt'),speech_backend='whisper-cpp',speech_model_dir=str(weights),speech_manifest=str(m),speech_signature=str(signature),speech_cli_path=str(a.cli.resolve()),speech_cli_sha256=digest,model_manifest_public_key=str(public),model_state_dir=str(d/'state'),domain_expansion_enabled=True)
        install() # kernel egress block inherited by subprocesses; no filesystem sandbox claim
        g=Guardian(cfg);assert isinstance(g.speech,WhisperCppSpeech)
        text=g.speech.transcribe(pcm);assert 'country' in text.lower();print('PASS signed dual whisper.cpp via Guardian under seccomp; public fixture recognized; transcript not logged',flush=True)
        # Speech can veto but cannot approve without independently calibrated acoustic classifier.
        r=assess_audio(pcm,lambda *a,**k:{'decision':'allow'},g.speech,None);assert r['decision']=='unknown';print('PASS non-silent audio stays unknown without verified acoustic model',flush=True)
        assert g.check_url('https://sub.'+min(g.domains))['decision']=='block';print('PASS opt-in local domain suffix block',flush=True)
        vad=SileroDiagnostic(assets/'silero_vad.onnx');quiet=vad.scores(bytes(32000));spoken=vad.scores(pcm)
        assert max(quiet)<.5 and max(spoken)>.5;print('PASS real ONNX VAD on silence/public speech; diagnostic only',flush=True)
        try:
            y=YamnetDiagnostic(assets/'yamnet.tflite'); scores=y.scores(pcm); assert scores and len(scores[0])==521;print('PASS real YAMNet diagnostic; no safety classification')
        except ImportError:print('NOT RUN YAMNet interpreter unavailable')
if __name__=='__main__':main()
