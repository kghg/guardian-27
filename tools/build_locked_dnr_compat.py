"""Rev N: Chromium-admissible pre-request DNR layer for the locked search policy.

Why: Chromium's RE2 memory limit rejects every regexFilter in locked_search_dnr.json and
locked_search_frames.json (chrome.declarativeNetRequest.isRegexSupported -> memoryLimitExceeded,
400/400 each; measured on Chromium 156). Those files are part of the locked policy bytes and are
kept unchanged. This script derives an additive layer that uses indexed urlFilter rules only
(no regex), so it is admitted and is cheaper per request.

Semantics: a rule matches when the search parameter value STARTS WITH a locked term followed by a
URL separator or end of URL (urlFilter '^'). locked_search.js already redirects every '<term> <more>'
query (verified 919/919), so this layer is a strict subset of the existing policy: it can only move
a redirect earlier (before the request leaves the browser); it adds no new blocked query.
Terms are read from policy/source_records.json; nothing is added or removed.
"""
import hashlib, json, sys, urllib.parse
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
VIDEO = 'https://www.youtube.com/shorts/HLHFiUS-UGM'
ROUTES = [  # (requestDomains, urlFilter prefix before the encoded term)
    (['google.com', 'google.co.il', 'google.co.uk', 'google.de', 'google.fr', 'bing.com', 'x.com', 'twitter.com', 'search.brave.com', 'reddit.com'], '/search*q='),
    (['duckduckgo.com'], 'q='),
    (['search.yahoo.com'], '/search*p='),
    (['youtube.com'], '/results*search_query='),
]
VERSION = 'rev-n-dnr-compat-v1'

def forms(term):
    q = urllib.parse.quote(term, safe='')
    out = {q, q.replace('%20', '+'), urllib.parse.quote_plus(term, safe='-._')}
    # urlFilter special characters must never appear literally in a value.
    bad = [f for f in out if any(c in f for c in '*^|')]
    if bad: raise ValueError(f'unsafe urlFilter form: {bad}')
    return sorted(out)

def build(write=True):
    raw = (ROOT / 'policy/source_records.json').read_bytes()
    terms = list(dict.fromkeys(r['term'] for r in json.loads(raw)))
    main, frames = [], []
    for t in terms:
        for f in forms(t):
            for domains, prefix in ROUTES:
                cond = {'urlFilter': prefix + f + '^', 'requestDomains': domains, 'isUrlFilterCaseSensitive': False}
                main.append({'id': 1 + len(main), 'priority': 20, 'action': {'type': 'redirect', 'redirect': {'url': VIDEO}},
                             'condition': dict(cond, resourceTypes=['main_frame'])})
                frames.append({'id': 1 + len(frames), 'priority': 20, 'action': {'type': 'block'},
                               'condition': dict(cond, resourceTypes=['sub_frame'])})
    meta = {'version': VERSION, 'source_sha256': hashlib.sha256(raw).hexdigest(), 'terms': len(terms),
            'main_rules': len(main), 'frame_rules': len(frames)}
    if write:
        for name, rules in [('locked_search_dnr_compat.json', main), ('locked_search_frames_compat.json', frames)]:
            (ROOT / 'extension' / name).write_text(json.dumps(rules, separators=(',', ':')) + '\n')
        meta['sha256'] = {n: hashlib.sha256((ROOT / 'extension' / n).read_bytes()).hexdigest()
                          for n in ['locked_search_dnr_compat.json', 'locked_search_frames_compat.json']}
        (ROOT / 'policy/locked_dnr_compat.meta.json').write_text(json.dumps(meta, indent=2) + '\n')
    return main, frames, meta

if __name__ == '__main__':
    m, f, meta = build(write='--check' not in sys.argv)
    print(json.dumps(meta))
