"""Regression tests for bounded file snapshots and pinned visual loading."""
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from media_scan import postprocess_candidates
from signed_updates import read
from visual_cascade import load_verified_weight, build_detector, WEIGHTS
from process_lock import exclusive_lock


class SnapshotTests(unittest.TestCase):
    def test_size_and_type(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            p = root / 'model'
            p.write_bytes(b'abc')
            self.assertEqual(read(p, 3), b'abc')
            with self.assertRaises(ValueError):
                read(p, 2)
            with self.assertRaises(ValueError):
                read(root)
            if os.name == 'posix':
                link = root / 'link'
                link.symlink_to(p)
                with self.assertRaises(ValueError):
                    read(link)
                fifo = root / 'fifo'
                os.mkfifo(fifo)
                with self.assertRaises(ValueError):
                    read(fifo)
                with self.assertRaises(ValueError):
                    with exclusive_lock(fifo):
                        self.fail('FIFO lock accepted')

    def test_replace_between_stat_and_open(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            p = root / 'file'
            p.write_bytes(b'abc')
            replacement = root / 'replacement'
            replacement.write_bytes(b'xyz')
            original_open = os.open
            def replaced(path, flags):
                os.replace(replacement, p)
                return original_open(path, flags)
            with patch('signed_updates.os.open', side_effect=replaced):
                with self.assertRaises(ValueError):
                    read(p)

    def test_detector_receives_pinned_bytes_not_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            p = root / '320n.onnx'
            p.write_bytes(b'approved')
            seen = []
            def detector(data, resolution):
                p.write_bytes(b'changed!')
                seen.append((data, resolution))
                return object()
            with patch.dict(WEIGHTS, {320: (8, hashlib.sha256(b'approved').hexdigest())}):
                build_detector(root, '320n', detector)
                self.assertEqual(seen, [(b'approved', 320)])
                with self.assertRaises(ValueError):
                    load_verified_weight(p, 320)


class PostprocessTests(unittest.TestCase):
    def test_exact_upstream_parity(self):
        from runtime_privacy import private_ort
        private_ort()
        from nudenet.nudenet import _postprocess
        rng = np.random.default_rng(20261206)
        for n in (320, 640):
            count = 2100 if n == 320 else 8400
            geometry = (0, 0, 1., 1., n, n, n, n)
            for hits in (0, 1, 2, 16, 100):
                with self.subTest(n=n, hits=hits):
                    a = rng.uniform(0, .19, (1, 22, count)).astype(np.float32)
                    a[:, :4, :] *= n
                    for i in range(hits):
                        a[0, 4 + i % 18, i] = (.2, .25, .26, .55, .95)[i % 5]
                    if hits == 1:
                        a[0, 4, 0] = .9
                    self.assertEqual(postprocess_candidates(a, *geometry), _postprocess([a], *geometry))
