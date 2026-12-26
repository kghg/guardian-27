"""Prevent direct use in first-party Python. Does not inspect native code."""
import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def restricted(source):
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        if isinstance(node, ast.ImportFrom):
            names.update(f"{node.module}.{a.name}" for a in node.names)
        if isinstance(node, ast.Attribute) and node.attr == "ImageMath":
            names.add("PIL.ImageMath")
    return sorted(n for n in names if n.split(".")[0] in {"brotli", "brotlicffi"}
                  or n.startswith(("PIL.ImageMath", "PIL._imagingmath")))


class MediaDependencies(unittest.TestCase):
    def test_guard(self):
        for source in ("from PIL import ImageMath as m", "import PIL.ImageMath",
                       "import brotli as b", "from brotlicffi import decompress"):
            self.assertTrue(restricted(source))
        self.assertFalse(restricted("from PIL import Image"))

    def test_runtime(self):
        for path in ROOT.glob("*.py"):
            with self.subTest(module=path.name):
                self.assertEqual(restricted(path.read_text(encoding="utf8")), [])


if __name__ == "__main__":
    unittest.main()
