import tempfile, unittest, os, pathlib
from tools.live_publisher import bounded_file, Publisher
class PublisherTests(unittest.TestCase):
 def test_path_bounds_and_no_symlink(self):
  with tempfile.TemporaryDirectory() as root:
   p=pathlib.Path(root);(p/'segments').mkdir();(p/'live.json').write_bytes(b'{}');(p/'segments/0.webm').write_bytes(b'abc')
   self.assertEqual(bounded_file(p,'/live.json'),(b'{}','application/json'))
   self.assertEqual(bounded_file(p,'/segments/0.webm'),(b'abc','video/webm'))
   for name in ('/../secret','/segments/00.webm','/segments/18000.webm','/live.json?x=1','/segments/0.webm/'):
    with self.assertRaises(ValueError):bounded_file(p,name)
   (p/'segments/1.webm').symlink_to(p/'live.json')
   with self.assertRaises(OSError):bounded_file(p,'/segments/1.webm')
   os.link(p/'live.json',p/'segments/2.webm')
   with self.assertRaises(ValueError):bounded_file(p,'/segments/2.webm')
   (p/'segments/3.webm').write_bytes(b'x'*(4*1024*1024+1))
   with self.assertRaises(ValueError):bounded_file(p,'/segments/3.webm')
 def test_origin(self):
  with tempfile.TemporaryDirectory() as root:
   with self.assertRaises(ValueError):Publisher(root,0,'*')
   with Publisher(root,0,'chrome-extension://'+'a'*32) as s:self.assertEqual(s.server_address[0],'127.0.0.1')
