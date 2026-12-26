"""Opt-in, private Linux CPU speech candidate. No acoustic approval or live capture.
The existing signed-model gate remains in Guardian; each invocation copies pinned bytes
into a private directory to avoid checking a weight and reopening another file.
"""
from hashlib import sha256
from pathlib import Path
import os
import subprocess
import tempfile
import threading
import time
import wave
from signed_updates import read
from local_models import verify_model

WEIGHTS = {
    'ggml-tiny-q5_1.bin': (32152673, '818710568da3ca15689e31a743197b520007872ff9576237bda97bd1b469c3d7'),
    'ggml-base-q5_1.bin': (59707625, '422f1ae452ade6f30a004d7e5c6a43195e4433bc370bf23fac9cc591f01a8898'),
}
MAX_PCM = 320000
MAX_TRANSCRIPT = 4000
DEADLINE = 18.0


def snapshot(path, expected, limit, exact=None):
    data = read(path, limit)
    if (exact is not None and len(data) != exact) or sha256(data).hexdigest() != expected:
        raise ValueError('audio asset integrity')
    return data



def _threads():
    """Never oversubscribe: on a 1-CPU host '-t 2' made whisper.cpp 5-7x slower (spin-waiting threads)."""
    try:
        usable = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        usable = os.cpu_count() or 1
    return max(1, min(2, usable))

class WhisperCppSpeech:
    def __init__(self, root, manifest, executable, executable_digest):
        if os.name != 'posix' or not isinstance(executable_digest, str) or len(executable_digest) != 64:
            raise ValueError('reviewed executable required')
        root, self.version = verify_model(root, manifest)
        self.root = Path(root)
        self.executable = Path(executable).absolute()
        self.executable_digest = executable_digest
        # Validate at construction and revalidate exact snapshots at inference.
        snapshot(self.executable, self.executable_digest, 64*1024**2)
        for name,(size,digest) in WEIGHTS.items():
            snapshot(self.root/name,digest,size,size)
        self.lock = threading.Lock()

    def transcribe(self, pcm):
        if type(pcm) is not bytes or not 0 < len(pcm) <= MAX_PCM or len(pcm)%2:
            raise ValueError('audio budget')
        if not self.lock.acquire(False):
            raise ValueError('speech busy')
        try:
            started = time.monotonic()
            # No cross-request transcripts or raw content cache. Files are ephemeral;
            # filesystem persistence on crash/swap still needs OS isolation/tmpfs review.
            with tempfile.TemporaryDirectory(prefix='guardian-speech-') as folder:
                tmp = Path(folder)
                cli = tmp/'whisper-cli'
                cli.write_bytes(snapshot(self.executable,self.executable_digest,64*1024**2))
                cli.chmod(0o500)
                audio = tmp/'input.wav'
                with wave.open(str(audio),'wb') as wav:
                    wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(16000); wav.writeframes(pcm)
                transcripts=[]
                for index,(name,(size,digest)) in enumerate(WEIGHTS.items()):
                    model = tmp/name
                    model.write_bytes(snapshot(self.root/name,digest,size,size))
                    output=tmp/f'out{index}'
                    remaining=DEADLINE-(time.monotonic()-started)
                    if remaining <= 0: raise TimeoutError('speech deadline')
                    # Full window for both models. VAD must not suppress a possible risky utterance.
                    args=[str(cli),'-m',str(model),'-f',str(audio),'-ng','-t',str(_threads()),'-l','auto',
                          '-bs','1','-bo','1','-nf','-otxt','-of',str(output),'-np','-nt']
                    subprocess.run(args,cwd=tmp,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL,check=True,timeout=remaining,
                                   env={'ORT_DISABLE_TELEMETRY':'1','PATH':'/usr/bin:/bin','HOME':str(tmp),'LC_ALL':'C.UTF-8','TMPDIR':str(tmp)})
                    if time.monotonic()-started > DEADLINE:raise TimeoutError('speech deadline')
                    text=read(output.with_suffix('.txt'),MAX_TRANSCRIPT*4).decode('utf-8','strict').strip()
                    if not text or len(text)>MAX_TRANSCRIPT:raise ValueError('speech inconclusive')
                    transcripts.append(text)
                    model.unlink()
                result='\n'.join(transcripts)
                if len(result)>MAX_TRANSCRIPT:raise ValueError('transcript budget')
                return result
        finally:
            self.lock.release()
