"""Offline regression tests for V25 changes; no real user content or network targets."""
import json
import re
import unittest
from pathlib import Path

import adult_filter
from tools.build_locked_policy import translation_map

ROOT = Path(__file__).resolve().parents[1]


class EngineeringTests(unittest.TestCase):
    def test_translation_map_preserves_all_python_values(self):
        self.assertEqual(translation_map({65: 97, 66: 'bc', 67: None}), {'A': 'a', 'B': 'bc', 'C': ''})
        content = (ROOT / 'extension/locked_search_data.js').read_text()
        data = json.loads(content.split('const GuardianLockedData = ', 1)[1].split(';\n/* Lazy lossless Unicode tables */', 1)[0])
        for name, table in data['maps'].items():
            self.assertEqual(table, translation_map(getattr(adult_filter, name)))
        self.assertEqual(len(data['terms']), 919)

    def test_frame_rules_preserve_main_rules(self):
        read = lambda name: json.loads((ROOT / 'extension' / name).read_text())
        main, frames = read('locked_search_dnr.json'), read('locked_search_frames.json')
        self.assertEqual(len(main), len(frames))
        self.assertEqual(len({r['id'] for r in main + frames}), len(main + frames))
        self.assertLessEqual(len(main + frames), 1000)
        for original, frame in zip(main, frames):
            self.assertEqual(frame['action'], {'type': 'block'})
            self.assertEqual(frame['condition'], dict(original['condition'], resourceTypes=['sub_frame']))
        self.assertIn('locked_search_frames.json', [r['path'] for r in read('manifest.json')['declarative_net_request']['rule_resources']])

    def test_direct_classifier_rejects_truncated_inputs(self):
        f = adult_filter.Filter.from_file(ROOT / 'blocklist.example.txt', identity=False)
        with self.assertRaises(ValueError):
            f.check('a' * 10001)

    def test_fuzzy_index_superset_of_reference(self):
        f = adult_filter.Filter.from_file(ROOT / 'blocklist.example.txt', identity=False)
        for word in f.fuzzy:
            if not 6 <= len(word) <= 14:
                continue
            for query in (word, word[1:], word + 'x', 'x' + word[1:]):
                if 6 <= len(query) <= 14:
                    expected = {x for x in f.fuzzy_by_length[len(query)] if adult_filter._within1(query, x)}
                    got = {x for x in f._fuzzy_candidates(query) if adult_filter._within1(query, x)}
                    self.assertEqual(expected, got)

    def test_incomplete_headers_do_not_starve_health(self):
        import http.client
        import socket
        import threading
        from server import BoundedHTTPServer, Handler
        srv = BoundedHTTPServer(('127.0.0.1', 0), Handler, config={})
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        sockets = []
        try:
            for _ in range(8):
                connection = socket.create_connection(srv.server_address, timeout=3)
                connection.sendall(b'GET /health HTTP/1.1\r\nHost: ')
                sockets.append(connection)
            client = http.client.HTTPConnection(*srv.server_address, timeout=2)
            try:
                client.request('GET', '/health')
                response = client.getresponse()
                self.assertEqual(response.status, 200)
                response.read()
            finally:
                client.close()
            for connection in sockets:
                connection.settimeout(3)
                self.assertEqual(connection.recv(1), b'')
        finally:
            for connection in sockets:
                connection.close()
            srv.shutdown()
            srv.server_close()
            thread.join(3)
