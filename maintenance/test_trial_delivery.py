import hashlib
from pathlib import Path
import tempfile
import unittest

from check_trial_delivery import KIT, compare, restored


class Delivery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "models").mkdir()
        self.script = 'TAG="v27-rev-n"\nREPO="kghg/guardian-27"\n'
        self.bom = []
        for i in range(5):
            name = f"models/{i}"
            data = bytes([i])
            (self.root / name).write_bytes(data)
            sha = hashlib.sha256(data).hexdigest()
            self.script += f'fetch "{name}" "{i}" "{sha}"\n'
            self.bom.append(dict(properties=[dict(name="file", value=name),
                                             dict(name="delivery", value="v27-rev-n release asset")],
                                 hashes=[dict(alg="SHA-256", content=sha)]))

    def test_asset_inventory(self):
        restored(self.root, self.script, self.bom)
        for bom in (self.bom[:-1], self.bom + self.bom[:1]):
            with self.assertRaises(ValueError):
                restored(self.root, self.script, bom)
        self.bom[0]["hashes"][0]["content"] = "0" * 64
        with self.assertRaises(ValueError):
            restored(self.root, self.script, self.bom)

    def test_recipe(self):
        for before, after in (("v27", "v28"), ("models/1", "models/../1"), ('"1"', '"2"')):
            with self.assertRaises(ValueError):
                restored(self.root, self.script.replace(before, after), self.bom)

    def test_modified_missing_and_linked(self):
        file = self.root / "models/1"
        file.write_bytes(b"modified")
        with self.assertRaises(ValueError):
            restored(self.root, self.script, self.bom)
        file.unlink()
        with self.assertRaises(ValueError):
            restored(self.root, self.script, self.bom)
        (self.root / "other").write_bytes(bytes([1]))
        file.symlink_to(self.root / "other")
        with self.assertRaises(ValueError):
            restored(self.root, self.script, self.bom)

    def test_kit(self):
        a, b = self.root / "candidate", self.root / "fresh"
        for directory in (a, b):
            directory.mkdir()
            for name in KIT:
                (directory / name).write_bytes(name.encode())
        compare(a, b)
        (a / "extra").touch()
        with self.assertRaises(ValueError):
            compare(a, b)
        (a / "extra").unlink()
        for name in KIT:
            path = a / name
            path.write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                compare(a, b)
            path.write_bytes(name.encode())


if __name__ == "__main__":
    unittest.main()
