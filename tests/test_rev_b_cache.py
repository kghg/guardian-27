"""F10: conservative cache accounting, compatibility, bounds and concurrency."""
import hmac
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from evidence import DecisionCache, CACHE_ENTRY_OVERHEAD

class CacheTests(unittest.TestCase):
    def test_key_compatibility(self):
        c = DecisionCache(b'x'*32, 'policy')
        for payload in (b'', b'x'*100000, 'عربي'.encode()):
            self.assertEqual(c.key('post', payload), hmac.digest(b'x'*32,b'policy\\0post\\0'+payload,'sha256'))

    def test_small_values_count_overhead(self):
        c = DecisionCache(b'x'*32, 'a', max_entries=100, max_bytes=800)
        for i in range(10):
            c.put(c.key('text',str(i)), {'decision':'allow'})
        self.assertEqual(c.summary()['entries'],2)
        self.assertGreaterEqual(c.summary()['bytes'],2*CACHE_ENTRY_OVERHEAD)
        self.assertLessEqual(c.summary()['bytes'],800)

    def test_overwrite_expire_clear(self):
        c = DecisionCache(b'x'*32,'a',ttl=1)
        k = c.key('post','fixture')
        with patch('evidence.time.monotonic', return_value=100):
            c.put(k,{'decision':'allow'})
            c.put(k,{'decision':'block','fixture':True})
            self.assertEqual(c.summary()['entries'],1)
            self.assertEqual(c.get(k)['decision'],'block')
        with patch('evidence.time.monotonic', return_value=102):
            self.assertIsNone(c.get(k))
            self.assertEqual(c.summary()['bytes'],0)
        c.put(k,{'decision':'unknown'})
        self.assertEqual(c.summary()['entries'],0)
        c.put(k,{'decision':'allow'})
        c.clear()
        self.assertEqual(c.summary()['bytes'],0)

    def test_concurrent_bounds(self):
        c = DecisionCache(b'x'*32,'a',max_entries=16,max_bytes=4096)
        def run(i):
            k = c.key('text',str(i%40))
            c.put(k,{'decision':'allow','fixture':i})
            result = c.get(k)
            if result is not None:
                assert result['decision']=='allow'
        with ThreadPoolExecutor(max_workers=8) as pool:
            list(pool.map(run,range(2000)))
        with c.lock:
            self.assertEqual(c.size,sum(c._cost(v[1]) for v in c.items.values()))
            self.assertLessEqual(c.size,4096)
            self.assertLessEqual(len(c.items),16)

if __name__ == '__main__': unittest.main()
