import unittest,json,re,urllib.parse
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class LockedDNR(unittest.TestCase):
 def test_literals(self):
  records=json.loads((R/'policy/source_records.json').read_text()); terms=set(x['term'] for x in records)
  rules=json.loads((R/'extension/locked_search_dnr.json').read_text());self.assertEqual(len({r['id'] for r in rules}),len(rules));self.assertLess(len(rules),1000)
  self.assertTrue(all(r['action']['redirect']['url']=='https://www.youtube.com/shorts/HLHFiUS-UGM' for r in rules))
  pats=[re.compile(r['condition']['regexFilter'],re.I) for r in rules];routes=['https://www.google.com/search?q=','https://www.reddit.com/r/test/search?q=','https://duckduckgo.com/?q=','https://search.yahoo.com/search?p=','https://www.youtube.com/results?search_query=']
  for route in routes:
   for term in terms:self.assertTrue(any(p.search(route+urllib.parse.quote_plus(term,safe='')) for p in pats))
  for u in ['https://www.youtube.com/shorts/HLHFiUS-UGM','https://example.invalid/search?q=adult','https://google.com.evil.invalid/search?q=adult','https://www.google.com/search?q=weather+forecast','https://www.google.com/account?q=adult']:
   self.assertFalse(any(p.search(u) for p in pats))
  print(f'{len(terms)*len(routes)} literal route cases verified by Python regex; browser DNR admission NOT RUN')
if __name__=='__main__':unittest.main(verbosity=2)
