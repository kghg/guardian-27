"""Rev I local resource and concurrency regressions (synthetic data only)."""
import concurrent.futures
import math
import threading
import time
import unittest
from unittest.mock import patch
from singleflight import SingleFlight
from evidence import Metrics

class RevI(unittest.TestCase):
    def test_waiter_budget_and_release(self):
        gate=SingleFlight(limit=2, wait=2, max_waiters=2)
        started=threading.Event()
        release=threading.Event()
        def work():
            started.set()
            if not release.wait(2):
                raise TimeoutError
            return {"decision":"allow","reasons":[]}
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            leader=pool.submit(gate.run,b"k",work)
            self.assertTrue(started.wait(1))
            waiting=[pool.submit(gate.run,b"k",work) for _ in range(2)]
            try:
                deadline=time.monotonic()+1
                while time.monotonic()<deadline:
                    with gate.lock:
                        if gate.waiters==2:break
                    time.sleep(.001)
                self.assertEqual(gate.waiters,2)
                self.assertEqual(gate.run(b"k",work),
                    {"decision":"unknown","reasons":["flight-waiter-budget"],"retryable":True})
            finally:release.set()
            self.assertEqual(leader.result()["decision"],"allow")
            for f in waiting:self.assertEqual(f.result()["decision"],"allow")
        self.assertEqual(gate.waiters,0)
        self.assertFalse(gate.pending)

    def test_waiter_timeout_releases_budget(self):
        gate=SingleFlight(wait=.01,max_waiters=1)
        started=threading.Event();release=threading.Event()
        def work():
            started.set();release.wait(2);return {"decision":"allow"}
        with concurrent.futures.ThreadPoolExecutor(1) as pool:
            leader=pool.submit(gate.run,b"k",work)
            try:
                self.assertTrue(started.wait(1))
                for _ in range(3):
                    self.assertEqual(gate.run(b"k",work)["reasons"],["flight-timeout"])
                    self.assertEqual(gate.waiters,0)
            finally:release.set()
            self.assertEqual(leader.result()["decision"],"allow")

    def test_result_isolation_and_copy_failure(self):
        gate=SingleFlight()
        original={"decision":"allow","reasons":["fixture"]}
        result=gate.run(b"k",lambda:original)
        result["reasons"].append("changed")
        self.assertEqual(original["reasons"],["fixture"])
        class Broken:
            def __deepcopy__(self,memo):raise ValueError("fixture")
        self.assertEqual(gate.run(b"k",lambda:{"decision":"allow","x":Broken()})["decision"],"unknown")
        self.assertEqual(gate.run(b"k",lambda:{"decision":"allow"})["decision"],"allow")
        self.assertFalse(gate.pending)

    def test_metrics_snapshot_and_percentiles(self):
        metrics=Metrics()
        for i in range(1,1301):metrics.record("text","allow",i/1000)
        expected=list(range(277,1301))
        result=metrics.report()
        self.assertEqual(result["counts"]["text:allow"],1300)
        self.assertEqual(result["latency_ms"]["text"],{"n_recent":1024,
            **{f"p{p}":expected[math.ceil(1024*p/100)-1] for p in (50,95,99)},"max":1300})

    def test_metrics_sort_does_not_hold_record_lock(self):
        metrics=Metrics();metrics.record("text","allow",.001)
        entered=threading.Event();release=threading.Event()
        def sorting(values):
            entered.set();release.wait(2);return sorted(values)
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            with patch("evidence.sorted",side_effect=sorting,create=True):
                report=pool.submit(metrics.report)
                try:
                    self.assertTrue(entered.wait(1))
                    pool.submit(metrics.record,"text","allow",.002).result(timeout=.5)
                finally:release.set()
                self.assertEqual(report.result()["counts"]["text:allow"],1)
        self.assertEqual(metrics.report()["counts"]["text:allow"],2)

if __name__=="__main__":unittest.main()
