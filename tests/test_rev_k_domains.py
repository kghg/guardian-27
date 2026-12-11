import unittest
from guardian import Guardian, DEFAULT_CONFIG
from domain_expansion import load_domains
class ActivationTests(unittest.TestCase):
 def test_default_active_and_exact_suffix(self):
  self.assertTrue(DEFAULT_CONFIG["domain_expansion_enabled"])
  domains=load_domains()
  self.assertIs(domains,load_domains())
  g=Guardian(dict(DEFAULT_CONFIG,protection_profile="rules-only",semantic_required=False))
  # No network: pick one entry not in seed list and only test the hostname matcher.
  domain=next(d for d in sorted(domains) if d not in g.domains)
  self.assertEqual(g.check_url("https://sub."+domain+"/")["decision"],"block")
  self.assertIn("domain-list",g.check_url("https://"+domain+"/")["reasons"])
  self.assertNotIn("domain-list",g.check_url("https://"+domain+".invalid/")["reasons"])
  self.assertNotIn("domain-list",g.check_url("https://www.youtube.com/")["reasons"])
