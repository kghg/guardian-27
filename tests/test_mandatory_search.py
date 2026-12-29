"""Aggregate-only offline contract for the required word index and compiled browser layer."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import mandatory_search
from guardian import Guardian, DEFAULT_CONFIG


class MandatoryContract(unittest.TestCase):
    def test_exact_and_additive(self):
        records = json.loads(mandatory_search.RECORDS.read_bytes())
        terms = set(row['term'] for row in records)
        self.assertEqual((len(records),len(terms)),(2348,919))
        with tempfile.TemporaryDirectory() as d:
            allow = Path(d)/'allow'
            allow.write_text('\n'.join(sorted(terms)),encoding='utf8')
            cfg = dict(DEFAULT_CONFIG,protection_profile='rules-only',allowlist=str(allow))
            service = Guardian(cfg)
            count = 0
            for term in terms:
                out = service.check_text(term,kind='query')
                count += out['decision']=='block' and 'mandatory-search' in out['reasons']
            self.assertEqual(count,919)
            for text in ['weather forecast','توقعات الطقس','museum visit']:
                self.assertEqual(service.check_text(text)['decision'],'allow')
            self.assertFalse(service.mandatory_search.matches('  '))
            self.assertTrue(all(service.mandatory_search.matches(' '+q.upper()+' ') for q in terms))

    def test_no_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'missing'
            with patch.object(mandatory_search,'RECORDS',path):
                with self.assertRaises(FileNotFoundError):
                    mandatory_search.MandatorySearch()
                path.write_bytes(b'[]')
                with self.assertRaisesRegex(ValueError,'mandatory search integrity'):
                    mandatory_search.MandatorySearch()


if __name__=='__main__':
    unittest.main()
