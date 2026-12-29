"""Mandatory query vocabulary. The external compilation has unresolved rights."""
from hashlib import sha256
import json
from pathlib import Path
import unicodedata

from bounded_file import read

RECORDS = Path(__file__).resolve().parent/'policy/source_records.json'
DIGEST = '23927691143d399eb92217874c6aa16b4f339a2b372797bec18610677308c3d7'


def normalized(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


class MandatorySearch:
    """A startup snapshot, independent of optional media, user lists and exceptions."""
    def __init__(self):
        data = read(RECORDS, 256 * 1024)
        if sha256(data).hexdigest() != DIGEST:
            raise ValueError('mandatory search integrity')
        rows = json.loads(data)
        terms = frozenset(row['term'] for row in rows)
        if len(rows) != 2348 or len(terms) != 919 or not all(t.strip() for t in terms):
            raise ValueError('mandatory search coverage')
        self.terms = terms
        self.keys = frozenset(map(normalized,terms))

    def matches(self, text):
        return text in self.terms or normalized(text) in self.keys
