import json
from pathlib import Path
import subprocess
import sys
import unittest


class RedactionTests(unittest.TestCase):
    def run_filter(self, data):
        script = Path(__file__).resolve().parents[1] / "tools/redact_history.py"
        return subprocess.run([sys.executable, "-IS", str(script)], input=data,
                              capture_output=True, timeout=10)

    def test_synthetic_record(self):
        src = {"checks": [{"status": "FAIL", "reason": "timeout", "output":
               "/home/example/cache /mnt/data/synthetic/test.py /tmp/demo/x "
               "/opt/example/bin/python /tmp/demo/artifact_tool/test.py "
               "subprocess 123 is still running FileIO name=4"}],
               "passed": 0, "failed": 1}
        result = self.run_filter(json.dumps(src).encode())
        self.assertEqual(result.returncode, 0)
        src["checks"][0]["output"] = (
            "<USER_HOME>/cache <WORKSPACE>/test.py <TEST_TMP>/x "
            "<PYTHON_EXECUTABLE> <EXTERNAL_TOOL_PATH>/artifact_tool/test.py "
            "subprocess <PID> is still running FileIO name=<FD>")
        self.assertEqual(json.loads(result.stdout), src)
        self.assertEqual(self.run_filter(result.stdout).stdout, result.stdout)

    def test_bad_encoding_never_echoes_input(self):
        result = self.run_filter(b"synthetic-private\xff")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(result.stderr.splitlines(), [b"Cannot process UTF-8 evidence"])


if __name__ == "__main__":
    unittest.main()
