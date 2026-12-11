import unittest
from unittest.mock import patch
from evidence import DecisionCache

class RevH(unittest.TestCase):
    def test_expired_unrelated_entries_removed_on_activity(self):
        cache=DecisionCache(b'x'*32,'p',ttl=2)
        with patch('evidence.time.monotonic',return_value=100):
            cache.put(b'a',{'decision':'allow'})
            cache.put(b'b',{'decision':'block'})
        with patch('evidence.time.monotonic',return_value=103):
            self.assertIsNone(cache.get(b'other'))
            self.assertEqual(cache.size,0)
            self.assertEqual(cache.summary()['expired'],2)
    def test_expiration_summary_and_overwrite(self):
        cache=DecisionCache(b'x'*32,'p',ttl=2)
        with patch('evidence.time.monotonic',return_value=100):
            cache.put(b'a',{'decision':'allow'})
        with patch('evidence.time.monotonic',return_value=101):
            cache.put(b'a',{'decision':'block'})
        with patch('evidence.time.monotonic',return_value=102.5):
            self.assertEqual(cache.get(b'a')['decision'],'block')
        with patch('evidence.time.monotonic',return_value=104):
            self.assertEqual(cache.summary()['entries'],0)
            self.assertEqual(cache.summary()['bytes'],0)

    def test_worker_policy_revision_guard(self):
        import tempfile
        from pathlib import Path
        from guardian import DEFAULT_CONFIG
        from media_process import MediaProcess
        from warm_media import WarmMediaProcess
        with tempfile.TemporaryDirectory() as tmp:
            policy=Path(tmp)/'rules';policy.write_text('initial fixture')
            cfg=dict(DEFAULT_CONFIG,blocklist=str(policy))
            for cls,reason in ((MediaProcess,'media-process-policy-changed'),(WarmMediaProcess,'warm-media-policy-changed')):
                policy.write_text('initial fixture')
                worker=cls(cfg)
                self.assertTrue(worker.policy_inputs.current())
                policy.write_text('changed fixture')
                with patch('subprocess.Popen') as start:
                    self.assertEqual(worker.run('image',b'x')['reasons'],[reason])
                    start.assert_not_called()

    def test_worker_policy_new_file_and_symlink(self):
        import tempfile
        from pathlib import Path
        from worker_policy import WorkerPolicy
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'new';guard=WorkerPolicy({'blocklist':str(path)})
            self.assertTrue(guard.current())
            path.write_text('fixture')
            self.assertFalse(guard.current())
            link=Path(tmp)/'link';link.symlink_to(path)
            with self.assertRaises(ValueError):WorkerPolicy({'blocklist':str(link)})
