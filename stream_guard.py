"""Offline incremental admission gates, not HLS/DASH/DRM interceptors.
Only independently checked canonical bytes leave a gate. No raw source bytes.
A gap, policy change, resource limit or verification failure closes the session.
"""
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from threading import Lock
import io
import time
import wave
from segmented_video import checked_clip, FrameCache
from temporal import MAX_PIXELS, MAX_BYTES, assess_audio

MAX_SESSION_SECONDS = 7200
MAX_SESSION_SEGMENTS = 18000
MAX_SESSION_OUTPUT = 512 * 1024**2


@dataclass(frozen=True)
class ApprovedClip:
    sequence: int
    digest: str
    frames: int
    data: bytes


@dataclass(frozen=True)
class ApprovedAudio:
    sequence: int
    digest: str
    samples: int
    data: bytes


class SessionBudget:
    def __init__(self, revision):
        if not isinstance(revision, str) or not 1 <= len(revision) <= 128:
            raise ValueError('revision')
        self.revision = revision
        self.started = time.monotonic()
        self.duration = Fraction(0)
        self.output = 0
        self.next = 0
        self.closed = False
        self.lock = Lock()
        self.state_lock = Lock()

    def check(self, sequence, revision, duration):
        if (self.closed or type(sequence) is not int or sequence != self.next or
                revision != self.revision or self.next >= MAX_SESSION_SEGMENTS or
                time.monotonic() - self.started >= MAX_SESSION_SECONDS or
                self.duration + duration > MAX_SESSION_SECONDS):
            raise ValueError('session or policy budget')

    def commit(self, duration, data):
        if (type(data) is not bytes or not 0 < len(data) <= MAX_BYTES or
                self.output + len(data) > MAX_SESSION_OUTPUT or
                time.monotonic() - self.started >= MAX_SESSION_SECONDS):
            raise ValueError('output budget')
        self.duration += duration
        self.output += len(data)
        self.next += 1

    def close(self):
        # Do not wait for native inference; commit checks cancellation under the same lock.
        with self.state_lock:
            self.closed = True


class StreamGate(SessionBudget):
    def __init__(self, scanner, revision):
        super().__init__(revision)
        self.scanner = scanner
        self.cache = FrameCache()

    def close(self):
        super().close()
        # Idle session can release its cache immediately; an in-flight job clears on exit.
        if self.lock.acquire(False):
            try:self.cache = FrameCache()
            finally:self.lock.release()

    def submit(self, sequence, revision, width, height, fps, frames):
        # Never queue arbitrary concurrent chunks behind a long-running inference.
        if not self.lock.acquire(blocking=False):
            return None
        try:
            with self.state_lock:
                if self.closed:
                    return None
            if (type(width) is not int or type(height) is not int or
                    not 0 < width * height <= MAX_PIXELS or not 1 <= width <= 1280 or not 1 <= height <= 1280):
                raise ValueError('dimensions')
            if not isinstance(fps, Fraction) or not 1 <= fps <= 60:
                raise ValueError('rate')
            if type(frames) not in (list, tuple) or not 1 <= len(frames) <= min(90, 4 * fps):
                raise ValueError('frames')
            frames = tuple(frames[:91])  # bounded immutable container snapshot
            if not 1 <= len(frames) <= min(90, 4 * fps) or len(frames) * width * height * 3 > 32 * 1024**2 or any(type(f) is not bytes or len(f) != width * height * 3 for f in frames):
                raise ValueError("frame bytes")
            duration = Fraction(len(frames), 1) / fps
            with self.state_lock:
                self.check(sequence, revision, duration)
            result, data = checked_clip(self.scanner, width, height, fps, frames, self.cache)
            if data is None or result.get('decision') != 'allow' or result.get('frames') != len(frames) or result.get('coverage') != 'all-decoded-frames':
                raise ValueError('unverified')
            output = ApprovedClip(sequence, sha256(data).hexdigest(), len(frames), data)
            with self.state_lock:
                self.check(sequence, revision, duration)
                self.commit(duration, data)
                return output
        except Exception:
            self.close()
            return None
        finally:
            if self.closed:
                self.cache = FrameCache()
            self.lock.release()


class AudioWindowGate(SessionBudget):
    """Sequence-bound local mono PCM candidate; speech + acoustic checks required for non-silence.
    This is not a live-site integration or proof of classification accuracy.
    """
    def __init__(self, revision, text_check, speech=None, acoustic=None, *, signals=None):
        super().__init__(revision)
        self.text_check = text_check
        self.speech = speech
        self.acoustic = acoustic
        self.signals = signals

    def submit(self, sequence, revision, pcm):
        if not self.lock.acquire(blocking=False):
            return None
        try:
            with self.state_lock:
                if self.closed:
                    return None
            if type(pcm) is not bytes or not 0 < len(pcm) <= 320000 or len(pcm) % 2:
                raise ValueError('audio input budget')
            duration = Fraction(len(pcm), 32000)
            with self.state_lock:
                self.check(sequence, revision, duration)
            decision = assess_audio(pcm, self.text_check, self.speech, self.acoustic, signals=self.signals)
            if decision.get('decision') != 'allow':
                raise ValueError('audio unverified')
            target = io.BytesIO()
            with wave.open(target, 'wb') as wav:
                wav.setnchannels(1)
                wav.setsampwidth(2)
                wav.setframerate(16000)
                wav.writeframes(pcm)
            data = target.getvalue()
            output = ApprovedAudio(sequence, sha256(data).hexdigest(), len(pcm) // 2, data)
            with self.state_lock:
                self.check(sequence, revision, duration)
                self.commit(duration, data)
                return output
        except Exception:
            self.close()
            return None
        finally:
            self.lock.release()

@dataclass(frozen=True)
class ApprovedAV:
    sequence: int
    revision: str
    video: ApprovedClip
    audio: ApprovedAudio

class AVWindowGate:
    """Atomic paired admission of caller-supplied CFR frames and aligned PCM.
    Caller must bind these to a trusted source/PTS and consume both together.
    This is not a network interceptor or a synchronized player.
    """
    def __init__(self, scanner, revision, text_check, speech=None, acoustic=None, *, signals=None):
        self.video=StreamGate(scanner,revision)
        self.audio=AudioWindowGate(revision,text_check,speech,acoustic,signals=signals)
        self.lock=Lock()
        self.state_lock=Lock()
        self.closed=False
    def close(self):
        with self.state_lock:
            self.closed=True
            self.video.close()
            self.audio.close()
    def submit(self,sequence,revision,width,height,fps,frames,pcm):
        if not self.lock.acquire(False):return None
        try:
            with self.state_lock:
                if self.closed:return None
            if (type(frames) not in (list,tuple) or not 1<=len(frames)<=90 or
                    not isinstance(fps,Fraction) or not 1<=fps<=60 or
                    type(pcm) is not bytes or not 0<len(pcm)<=128000 or len(pcm)%2):
                raise ValueError("paired input")
            frames=tuple(frames[:91])
            if not 1<=len(frames)<=90:raise ValueError("changed frames")
            if Fraction(len(pcm),32000)!=Fraction(len(frames),1)/fps:
                raise ValueError("unaligned window")
            video=self.video.submit(sequence,revision,width,height,fps,frames)
            if video is None:raise ValueError("video unverified")
            audio=self.audio.submit(sequence,revision,pcm)
            if audio is None:raise ValueError("audio unverified")
            with self.state_lock:
                if self.closed:return None
                return ApprovedAV(sequence,revision,video,audio)
        except Exception:
            self.close()
            return None
        finally:
            self.lock.release()

class BoundAVSession:
    """Caller must obtain source identity and PTS from trusted demuxer.
    Reject discontinuity/source replacement; never accept unverified input on seek.
    New source/seek requires a new independently reviewed session.
    """
    def __init__(self, gate, source_id, start_pts=Fraction(0)):
        if (type(source_id) is not bytes or len(source_id)!=32
                or not isinstance(start_pts,Fraction) or start_pts<0 or start_pts>10**9):
            raise ValueError("source identity or PTS")
        self.gate=gate
        self.source_id=source_id
        self.next_pts=start_pts
        self.lock=Lock()
        self.state_lock=Lock()
        self.closed=False

    def close(self):
        with self.state_lock:
            self.closed=True
            self.gate.close()

    def submit(self, source_id, pts, sequence, revision, width, height, fps, frames, pcm):
        if not self.lock.acquire(False):return None
        try:
            with self.state_lock:
                if self.closed:return None
                if (type(source_id) is not bytes or source_id!=self.source_id
                        or not isinstance(pts,Fraction) or pts!=self.next_pts
                        or type(pcm) is not bytes or not 0<len(pcm)<=128000 or len(pcm)%2):
                    raise ValueError("source/PTS discontinuity")
            duration=Fraction(len(pcm),32000)
            result=self.gate.submit(sequence,revision,width,height,fps,frames,pcm)
            if result is None:raise ValueError("unverified AV")
            with self.state_lock:
                if self.closed:return None
                self.next_pts+=duration
                return result
        except Exception:
            self.close()
            return None
        finally:self.lock.release()
