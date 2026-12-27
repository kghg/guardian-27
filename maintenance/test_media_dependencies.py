"""Prevent direct use in first-party Python. Does not inspect native code."""
import ast
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


def restricted(source):
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        if isinstance(node, ast.ImportFrom):
            names.update(f"{node.module}.{a.name}" for a in node.names)
        if isinstance(node, ast.Attribute) and node.attr in {"ImageMath", "_imagingmath"}:
            names.add("PIL." + node.attr)
        if isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            fn = node.func
            if (isinstance(fn, ast.Name) and fn.id in {"__import__", "import_module"}
                    or isinstance(fn, ast.Attribute) and fn.attr == "import_module"):
                if isinstance(node.args[0].value, str):
                    names.add(node.args[0].value)
    return sorted(n for n in names if n.split(".")[0] in {"brotli", "brotlicffi", "_brotli"}
                  or n.startswith(("PIL.ImageMath", "PIL._imagingmath")))


class MediaDependencies(unittest.TestCase):
    def test_guard(self):
        for source in ("from PIL import ImageMath as m", "import PIL.ImageMath",
                       "from PIL.ImageMath import lambda_eval", "import _brotli",
                       'importlib.import_module("PIL._imagingmath")',
                       '__import__("brotli")', "import brotli as b", "from brotlicffi import decompress"):
            self.assertTrue(restricted(source))
        self.assertFalse(restricted("from PIL import Image"))

    def test_runtime(self):
        tracked = subprocess.check_output(["git", "ls-files", "-z", "*.py"], cwd=ROOT)
        paths = [ROOT / p for p in tracked.decode().split("\0") if p]
        self.assertIn(ROOT / "guardian.py", paths)
        for path in paths:
            with self.subTest(module=path.name):
                self.assertEqual(restricted(path.read_text(encoding="utf8")), [])


if __name__ == "__main__":
    unittest.main()
