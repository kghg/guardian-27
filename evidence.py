"""Small, bounded in-process evidence/decision cache and aggregate metrics.
No source text, URLs, or raw media are stored as keys or telemetry.
A cache instance belongs to one immutable runtime policy and isolation context.
"""
from collections import OrderedDict, Counter, deque
import hashlib, hmac, json, math, threading, time

# Conservative accounting estimate for key, tuple, timestamps and container
# entry; not an exact Python heap or process-RSS bound.
CACHE_ENTRY_OVERHEAD = 320

class DecisionCache:
    def __init__(self, secret, policy, max_entries=256, max_bytes=8*1024*1024, ttl=120):
        self.secret=secret; self.policy=policy; self.max_entries=max_entries; self.max_bytes=max_bytes; self.ttl=ttl
        self.items=OrderedDict(); self.size=0; self.lock=threading.Lock(); self.stats=Counter()
        self._next_sweep = 0.0

    def key(self, kind, payload):
        if isinstance(payload, str):
            payload = payload.encode('utf-8')
        # Identical domain-separated wire input, without a second payload-sized
        # allocation for large media.
        mac = hmac.new(self.secret, self.policy.encode()+b'\\0'+kind.encode()+b'\\0', 'sha256')
        mac.update(payload)
        return mac.digest()

    @staticmethod
    def _cost(raw):
        return len(raw) + CACHE_ENTRY_OVERHEAD

    def _expire(self, now, *, force=False):
        # Called under lock. Sweep occasionally, not on each cache hit.
        # Idle caches have no timer: expiry is enforced on access, and
        # resident expired objects are removed at the next sweep/activity.
        if not force and now < self._next_sweep:
            return
        self._next_sweep = now + min(1.0, max(0.0, self.ttl))
        expired = [key for key, (until, _) in self.items.items() if until <= now]
        for key in expired:
            _, raw = self.items.pop(key)
            self.size -= self._cost(raw)
            self.stats['expired'] += 1

    def get(self, key):
        with self.lock:
            now = time.monotonic()
            self._expire(now)
            item = self.items.pop(key, None)
            if item is not None:
                until, raw = item
                if until > now:
                    self.items[key] = item
                    self.stats['hit'] += 1
                else:
                    self.size -= self._cost(raw)
                    self.stats['expired'] += 1
                    item = None
            if item is None:
                self.stats['miss'] += 1
                return None
        # Immutable serialized data can be decoded outside the lock.
        return json.loads(raw)

    def put(self, key, value):
        # Only complete determinate decisions. Never persist source bytes or pending results.
        if value.get('decision') not in ('allow', 'block'):
            return
        raw = json.dumps(value, separators=(',', ':')).encode()
        cost = self._cost(raw)
        if len(raw) > self.max_bytes // 2 or cost > self.max_bytes:
            return
        with self.lock:
            now = time.monotonic()
            self._expire(now)
            old = self.items.pop(key, None)
            if old:
                self.size -= self._cost(old[1])
            self.items[key] = (now+self.ttl, raw)
            self.size += cost
            while len(self.items) > self.max_entries or self.size > self.max_bytes:
                _, v = self.items.popitem(last=False)
                self.size -= self._cost(v[1])
                self.stats['eviction'] += 1

    def clear(self):
        with self.lock:
            self.items.clear()
            self.size = 0
            self._next_sweep = 0.0

    def summary(self):
        with self.lock:
            self._expire(time.monotonic(), force=True)
            return dict(self.stats, entries=len(self.items), bytes=self.size)

class Metrics:
    def __init__(self):self.lock=threading.Lock();self.count=Counter();self.times={k:deque(maxlen=1024) for k in ('text','image','video','url')}
    def record(self,kind,decision,elapsed):
        if kind not in self.times:return
        with self.lock:
            self.count[kind+':'+(decision if decision in ('allow','block','review','unknown','restrict') else 'unknown')]+=1
            self.times[kind].append(elapsed*1000)
    def report(self):
        # Copy a coherent bounded snapshot under lock; sorting cannot delay writers.
        with self.lock:
            counts = dict(self.count)
            snapshot = {kind: tuple(vals) for kind, vals in self.times.items()}
        out = {'counts': counts, 'latency_ms': {}}
        for kind, vals in snapshot.items():
            s = sorted(vals)
            if s:
                out['latency_ms'][kind] = {
                    'n_recent': len(s),
                    **{f'p{p}': round(s[min(len(s)-1,max(0,math.ceil(len(s)*p/100)-1))],3)
                       for p in (50,95,99)},
                    'max': round(s[-1],3),
                }
        return out

# Shared pure policy; native clients must use trusted, revision-bound evidence only.
from portable_policy import decide as fuse
