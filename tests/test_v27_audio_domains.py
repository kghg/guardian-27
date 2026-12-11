import unittest, tempfile, pathlib, json, sys
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from domain_expansion import load_domains,COUNT
from whisper_local import WhisperCppSpeech,snapshot
from temporal import assess_audio
from audio_signals import pcm_float
class TestV27(unittest.TestCase):
    def test_domain_corpus(self):
        names=load_domains();self.assertEqual(len(names),COUNT);self.assertNotIn('youtube.com',names);self.assertNotIn('google.com',names)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'data';p.write_bytes(b'x')
            with self.assertRaises(ValueError):load_domains(p)
            with self.assertRaises(ValueError):snapshot(p,'0'*64,2)
    def test_speech_requires_acoustic(self):
        class S:
            def transcribe(self,pcm):return 'neutral synthetic fixture'
        self.assertEqual(assess_audio(b'\x01\x00'*512,lambda *a,**kw:{'decision':'allow'},S())['decision'],'unknown')
        self.assertEqual(assess_audio(b'\x01\x00'*512,lambda *a,**kw:{'decision':'block'},S())['decision'],'block')
    def test_pcm_bounds(self):
        for x in (b'',b'1',b'0'*320002,bytearray(2)):
            with self.assertRaises(ValueError):pcm_float(x)
    def test_dnr_no_truncation(self):
        p=pathlib.Path(__file__).resolve().parents[1]/'extension/expanded_domains_candidate.json';rules=json.loads(p.read_text());n=[d for r in rules for d in r['condition']['requestDomains']];self.assertEqual(set(n),load_domains());self.assertEqual(len(n),COUNT);self.assertTrue(all(r['condition']['resourceTypes']==['main_frame','sub_frame'] for r in rules))
if __name__=='__main__':unittest.main()
