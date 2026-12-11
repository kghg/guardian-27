import hashlib
import unittest
from tools.stage_domain_corpus import prepare, compile_approved

class StagingTests(unittest.TestCase):
    def test_staging_and_protected_domains(self):
        raw=b'# fixture\n0.0.0.0 example.test\nexample.test\nwww.youtube.com\nhttps://invalid.test/path\n'
        domains, conflicts, rejected=prepare(raw,hashlib.sha256(raw).hexdigest())
        self.assertEqual(domains,['example.test'])
        self.assertEqual(conflicts,['www.youtube.com'])
        self.assertEqual(rejected,1)
        self.assertEqual(compile_approved(domains)[0]['condition']['resourceTypes'],['main_frame','sub_frame'])
    def test_digest_and_limit(self):
        with self.assertRaises(ValueError): prepare(b'example.test','0'*64)
        with self.assertRaises(ValueError): compile_approved(['example.test']*28001)
        with self.assertRaises(ValueError): compile_approved(['youtube.com'])
