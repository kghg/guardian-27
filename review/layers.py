"""Appended after the generated SHA-256 pins. Read the same DNR bytes as Chromium."""
from pathlib import Path
from hashlib import sha256
import json
from bounded_file import read

ROOT = Path(__file__).resolve().parent/'extension'

def layer(i):
    raw = read(ROOT/f'layer{i}.json',8*1024*1024)
    if sha256(raw).hexdigest()!=PINS[i]:
        raise ValueError('domain layer integrity')
    return frozenset(d for r in json.loads(raw) for d in r['condition']['requestDomains'])

def load(name):
    indexes = {'adult_public.txt':(1,3,4,5,6,7),'bypass.txt':(2,),'exceptions.txt':()}
    return frozenset().union(*(layer(i) for i in indexes[name]))
