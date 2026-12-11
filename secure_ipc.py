"""Versioned authenticated encrypted loopback IPC.

AES-256-GCM uses separate directional keys and a new random session per server
start. The installation secret is never transmitted. This is not a sandbox
against an administrator able to read or modify either endpoint.
"""
import hashlib
import os
import threading
import time

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MAX_BODY = 12 * 1024 * 1024 + 1024
ROUTES = frozenset((
    '/health', '/capabilities', '/metrics', '/events', '/check/text', '/check/url',
    '/check/image', '/check/video', '/check/audio', '/check/temporal',
    '/check/search-redirect', '/heartbeat',
))
READ_ONLY = frozenset(('/health', '/capabilities', '/metrics', '/events'))
PREFIX = b'guardian-ipc-v2:'
NONCE_BYTES = 12
TAG_BYTES = 16
CLOCK_SKEW = 60
ROLLBACK_TOLERANCE = 2
NONCE_RETENTION = 125
NONCE_BUDGET = 8192


def _direction_key(direction: bytes, context: bytes) -> AESGCM:
    return AESGCM(hashlib.sha256(PREFIX + direction + b'-key\0' + context).digest())


def _validate_nonce(nonce: bytes) -> None:
    if not isinstance(nonce, bytes) or len(nonce) != NONCE_BYTES:
        raise ValueError('invalid nonce')


class Channel:
    def __init__(self, token, session=None):
        if (not isinstance(token, str) or not 32 <= len(token) <= 256
                or any(not 33 <= ord(char) <= 126 for char in token)):
            raise ValueError('invalid installation secret')
        self.session = os.urandom(32).hex() if session is None else session
        if (not isinstance(self.session, str) or len(self.session) != 64
                or any(char not in '0123456789abcdef' for char in self.session)):
            raise ValueError('invalid IPC session')
        context = self.session.encode('ascii') + b'\0' + token.encode('ascii')
        self.request = _direction_key(b'request', context)
        self.response = _direction_key(b'response', context)
        self.seen = {}
        self.lock = threading.Lock()
        self.wall_highwater = time.time()

    def pack(self, path, body=b''):
        if (not isinstance(path, str) or path not in ROUTES or not isinstance(body, bytes)
                or len(body) > MAX_BODY - 512 or (path in READ_ONLY and body)):
            raise ValueError('request')
        nonce = os.urandom(NONCE_BYTES)
        plain = path.encode('ascii') + b'\n' + str(int(time.time())).encode('ascii') + b'\n' + body
        return nonce + self.request.encrypt(nonce, plain, PREFIX + b'request')

    def _admit_nonce(self, nonce, stamp):
        """Check both clocks under one lock; never evict a replayable nonce."""
        with self.lock:
            wall = time.time()
            now = time.monotonic()
            if wall < self.wall_highwater - ROLLBACK_TOLERANCE:
                raise ValueError('clock rollback')
            self.wall_highwater = max(self.wall_highwater, wall)
            if abs(stamp - wall) > CLOCK_SKEW:
                raise ValueError('route/time')
            while self.seen:
                first = next(iter(self.seen))
                seen_at, expires = self.seen[first]
                if seen_at >= now - NONCE_RETENTION or expires + ROLLBACK_TOLERANCE >= wall:
                    break
                self.seen.pop(first)
            if nonce in self.seen or len(self.seen) >= NONCE_BUDGET:
                raise ValueError('replay or request budget')
            self.seen[nonce] = (now, stamp + CLOCK_SKEW)

    def unpack(self, data):
        if not isinstance(data, bytes) or not NONCE_BYTES + TAG_BYTES < len(data) <= MAX_BODY:
            raise ValueError('envelope size')
        nonce = data[:NONCE_BYTES]
        plain = self.request.decrypt(nonce, data[NONCE_BYTES:], PREFIX + b'request')
        route, timestamp, body = plain.split(b'\n', 2)
        path = route.decode('ascii')
        if path not in ROUTES or (path in READ_ONLY and body):
            raise ValueError('route/time')
        # The wire format uses integer epoch seconds. Bound before conversion.
        if not 1 <= len(timestamp) <= 12 or not timestamp.isdigit():
            raise ValueError('route/time')
        self._admit_nonce(nonce, int(timestamp))
        return path, body, nonce

    def seal(self, request_nonce, body):
        _validate_nonce(request_nonce)
        if not isinstance(body, bytes) or len(body) > MAX_BODY * 2 - NONCE_BYTES - TAG_BYTES:
            raise ValueError('response size')
        nonce = os.urandom(NONCE_BYTES)
        return nonce + self.response.encrypt(nonce, body, PREFIX + b'response\0' + request_nonce)

    def open(self, request_nonce, data):
        _validate_nonce(request_nonce)
        if not isinstance(data, bytes) or not NONCE_BYTES + TAG_BYTES < len(data) <= MAX_BODY * 2:
            raise ValueError('response size')
        return self.response.decrypt(data[:NONCE_BYTES], data[NONCE_BYTES:], PREFIX + b'response\0' + request_nonce)
