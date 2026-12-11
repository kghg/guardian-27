"""Offline staging of an explicitly reviewed domain list. No fetch or automatic activation."""
import argparse
import hashlib
import json
import re
from pathlib import Path

# Preserve the existing 800 search rules and leave margin below Chrome's 30k floor.
MAX_ACTIVE_DOMAINS = 28_000
MAX_INPUT_BYTES = 32 * 1024 * 1024
PROTECTED = ('google.com', 'google.co.il', 'bing.com', 'duckduckgo.com', 'youtube.com',
             'youtu.be', 'reddit.com', 'x.com', 'twitter.com', 'apple.com', 'github.com',
             'microsoft.com', 'mozilla.org', 'localhost')


def normalize(line):
    line = line.partition('#')[0].strip()
    if not line:
        return None
    parts = line.split()
    if len(parts) == 2 and parts[0] in ('0.0.0.0', '127.0.0.1', '::'):
        line = parts[1]
    elif len(parts) != 1:
        raise ValueError('unsupported record format')
    name = line.rstrip('.').lower().encode('idna').decode('ascii')
    labels = name.split('.')
    if (len(name) > 253 or len(labels) < 2 or not re.fullmatch(r'[a-z]{2,63}|xn--[a-z0-9-]{1,59}', labels[-1])
            or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', x) for x in labels)):
        raise ValueError('invalid domain')
    return name


def prepare(raw, expected_sha256, *, protected=PROTECTED):
    if len(raw) > MAX_INPUT_BYTES or hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('input size or digest mismatch')
    domains, rejected = set(), 0
    for line in raw.decode('utf-8-sig', errors='strict').splitlines():
        try:
            name = normalize(line)
        except (ValueError, UnicodeError):
            rejected += 1
            continue
        if name:
            domains.add(name)
    conflicts = {d for d in domains if any(d == p or d.endswith('.' + p) or p.endswith('.' + d) for p in protected)}
    return sorted(domains - conflicts), sorted(conflicts), rejected


def compile_approved(domains):
    if len(domains) > MAX_ACTIVE_DOMAINS:
        raise ValueError('static rule budget exceeded; provide reviewed subset; never silently truncate')
    if any(normalize(d) != d for d in domains) or len(set(domains)) != len(domains):
        raise ValueError('invalid or duplicate approved domain')
    if any(d == p or d.endswith('.'+p) or p.endswith('.'+d) for d in domains for p in PROTECTED):
        raise ValueError('protected domain conflict')
    return [{'id': 30000+i, 'priority': 1, 'action': {'type': 'block'},
             'condition': {'urlFilter': '||'+d+'^', 'resourceTypes': ['main_frame', 'sub_frame']}}
            for i,d in enumerate(sorted(domains))]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path); p.add_argument('--sha256', required=True)
    p.add_argument('--source', required=True); p.add_argument('--license-file', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    if a.input.stat().st_size > MAX_INPUT_BYTES or not 0 < a.license_file.stat().st_size <= 256*1024:
        p.error('invalid corpus/license size')
    raw = a.input.read_bytes(); license_bytes = a.license_file.read_bytes()
    domains, conflicts, rejected = prepare(raw, a.sha256)
    a.out.mkdir(mode=0o700, parents=False, exist_ok=False)
    (a.out/'candidates.txt').write_text('\n'.join(domains)+'\n', encoding='utf-8')
    (a.out/'protected-conflicts.txt').write_text('\n'.join(conflicts)+'\n', encoding='utf-8')
    (a.out/'LICENSE.txt').write_bytes(license_bytes)
    (a.out/'provenance.json').write_text(json.dumps({'source':a.source,'sha256':a.sha256,
        'license_sha256':hashlib.sha256(license_bytes).hexdigest(),'candidate_count':len(domains),
        'protected_conflicts':len(conflicts),'invalid_records':rejected,'activated':False,
        'requires_review':True},indent=2)+'\n')
    print('STAGED ONLY:', len(domains), 'candidates;', len(conflicts), 'protected conflicts;', rejected,'invalid records')

if __name__ == '__main__':
    main()
