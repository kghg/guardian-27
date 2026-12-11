import os, unittest
from unittest import mock
import whisper_local


class WhisperThreadsTest(unittest.TestCase):
    def test_never_oversubscribes_cpu(self):
        with mock.patch.object(os, "sched_getaffinity", return_value={0}):
            self.assertEqual(whisper_local._threads(), 1)
        with mock.patch.object(os, "sched_getaffinity", return_value={0, 1, 2, 3}):
            self.assertEqual(whisper_local._threads(), 2)

    def test_falls_back_when_affinity_is_unavailable(self):
        with mock.patch.object(os, "sched_getaffinity", side_effect=AttributeError), mock.patch.object(os, "cpu_count", return_value=None):
            self.assertEqual(whisper_local._threads(), 1)


if __name__ == "__main__":
    unittest.main()
