"""Bounded per-runtime exact-work coalescing. No raw payload retained as a key."""
import copy
import threading
from dataclasses import dataclass, field

@dataclass
class Flight:
    done: threading.Event = field(default_factory=threading.Event)
    value: dict | None = None

class SingleFlight:
    def __init__(self, limit=8, wait=1.0, max_waiters=32):
        if type(limit) is not int or limit < 1 or type(max_waiters) is not int or max_waiters < 0:
            raise ValueError("flight limits")
        self.limit = limit
        self.wait = wait
        self.max_waiters = max_waiters
        self.waiters = 0
        self.lock = threading.Lock()
        self.pending = {}

    @staticmethod
    def unknown(reason):
        return {'decision':'unknown','reasons':[reason],**({'retryable':True} if reason in ('flight-budget','flight-timeout','flight-waiter-budget') else {})}

    def run(self, key, work):
        with self.lock:
            flight = self.pending.get(key)
            leader = flight is None
            if leader:
                if len(self.pending) >= self.limit:
                    return self.unknown('flight-budget')
                flight = Flight()
                self.pending[key] = flight
            else:
                if self.waiters >= self.max_waiters:
                    return self.unknown('flight-waiter-budget')
                self.waiters += 1
        if not leader:
            try:
                if not flight.done.wait(self.wait):
                    return self.unknown('flight-timeout')
                return copy.deepcopy(flight.value)
            except Exception:
                return self.unknown('flight-error')
            finally:
                with self.lock:
                    self.waiters -= 1
        try:
            value = work()
            # Publish an independent snapshot, never a reference still owned by work().
            flight.value = copy.deepcopy(value) if isinstance(value, dict) else self.unknown('flight-invalid')
        except Exception:
            flight.value = self.unknown('flight-error')
        finally:
            if flight.value is None:
                flight.value = self.unknown('flight-aborted')
            with self.lock:
                self.pending.pop(key, None)
                flight.done.set()
        try:
            return copy.deepcopy(flight.value)
        except Exception:
            return self.unknown('flight-error')
