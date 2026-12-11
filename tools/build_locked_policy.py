"""Deterministic packaging from preserved source records. No network or model dependencies."""
import sys,json,hashlib,re,urllib.parse
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import adult_filter as a

def translation_map(table):
    """Export Python translation values without losing integer code points."""
    result = {}
    for codepoint, value in table.items():
        if isinstance(value, int):
            value = chr(value)
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise TypeError("Unsupported translation value")
        result[chr(codepoint)] = value
    return result


def pack_table(table):
    """Lossless encoding of single-codepoint keys; choose the smaller representation."""
    if not all(len(key) == 1 for key in table):
        raise ValueError("Unicode table key must be one code point")
    groups = defaultdict(list)
    for key, value in table.items():
        groups[json.dumps(value, ensure_ascii=False, separators=(',', ':'))].append(key)
    grouped = [["".join(keys), json.loads(value)] for value, keys in groups.items()]
    columns = ["".join(table), list(table.values())]
    size = lambda value: len(json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))
    candidates = [{'mode': 'columns', 'data': columns}, {'mode': 'groups', 'data': grouped}]
    return min(candidates, key=size)


# Lazily expand only the tables actually needed. No table entries are discarded.
# Drop the packed representation after expansion to avoid retaining two copies.
UNPACK_JS = """
function guardianExpandTable(owner, name, packed) {
  Object.defineProperty(owner, name, { enumerable: true, configurable: true, get() {
    const result = Object.create(null);
    if (packed.mode === 'columns') {
      let index = 0;
      for (const key of packed.data[0]) result[key] = packed.data[1][index++];
      if (index !== packed.data[1].length) throw new Error('Unicode table length');
    } else if (packed.mode === 'groups') {
      for (const [keys, value] of packed.data) for (const key of keys) result[key] = value;
    } else throw new Error('Unicode table encoding');
    Object.freeze(result);
    packed = null;
    Object.defineProperty(owner, name, {value: result, enumerable: true});
    return result;
  }});
}
(() => {
  const packed = GuardianLockedData.packedUnicode;
  delete GuardianLockedData.packedUnicode;
  guardianExpandTable(GuardianLockedData, 'icuSkeleton', packed.icuSkeleton);
  for (const name of Object.keys(packed.unicode17)) {
    guardianExpandTable(GuardianLockedData.unicode17, name, packed.unicode17[name]);
  }
})();
"""


def build():
    src=ROOT/'policy/source_records.json'; raw=src.read_bytes(); records=json.loads(raw); terms=list(dict.fromkeys(r['term'] for r in records))
    video='https://www.youtube.com/shorts/HLHFiUS-UGM'
    payload={'version':1,'source_sha256':hashlib.sha256(raw).hexdigest(),'record_count':len(records),'terms':terms,'video':video,'maps':{k:translation_map(getattr(a,k)) for k in ['_ENCLOSED','_SMALLCAPS','_STROKE','_AR_EXTRA','_AR_MAP','_DIGITS','_HOMOGLYPH','_LEET','_AR_SKEL']},'strong':sorted(a.STRONG_SUB)}
    for key, name in [('icuSkeleton','icu_confusables.json'),('reviewedAliases','search_aliases_v17.json'),('unicode17','unicode17_runtime.json')]:
        if (ROOT/'policy'/name).is_file(): payload[key]=json.loads((ROOT/'policy'/name).read_text())
    if 'icuSkeleton' not in payload or 'unicode17' not in payload:
        raise ValueError('full Unicode source data required')
    unicode = payload['unicode17']
    payload['packedUnicode'] = {
        'icuSkeleton': pack_table(payload.pop('icuSkeleton')),
        'unicode17': {key: pack_table(unicode.pop(key)) for key in ('confusables', 'ccc', 'decomp', 'fold')},
    }
    (ROOT/'extension/locked_search_data.js').write_text(
        '/* Generated from policy/source_records.json; do not edit. */\nconst GuardianLockedData = '
        + json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + ';\n/* Lazy lossless Unicode tables */\n'
        + UNPACK_JS + 'if(typeof module!=="undefined")module.exports=GuardianLockedData;\n', encoding='utf-8')
    # Native pre-request optimization: exact literal query values on known provider routes.
    # The full normalization and multi-word containment rules remain in locked_search.js.
    # Use short RE2-compatible alternatives, no lookaround/backreferences.
    groups=[]; group=[]; size=0
    for t in terms:
        v=re.escape(urllib.parse.quote(t,safe='')).replace('%20','(?:%20|[+])')
        # JS/RE2 regex escape syntax: Python escapes hyphen even outside a class; replace with literal hyphen.
        v=v.replace(r'\-','-')
        if size+len(v)>260 and group:groups.append(group);group=[];size=0
        group.append(v);size+=len(v)+1
    if group:groups.append(group)
    routes=[(r'(?:www\.)?(?:google\.com|google\.co\.il|google\.co\.uk|google\.de|google\.fr|bing\.com|x\.com|twitter\.com|search\.brave\.com)/search','q'),(r'(?:www\.|old\.|new\.)?reddit\.com/(?:r/[^/?#]+/)?search','q'),(r'(?:www\.)?duckduckgo\.com/','q'),(r'search\.yahoo\.com/search','p'),(r'(?:www\.|m\.)?youtube\.com/results','search_query')]
    rules=[]
    for path,key in routes:
        for group in groups:
            pattern=rf'^https?://{path}/?\?(?:[^&#]*&)*{key}=(?:'+ '|'.join(group)+r')(?:[&#]|$)'
            rules.append({'id':10000+len(rules),'priority':20,'action':{'type':'redirect','redirect':{'url':video}},'condition':{'regexFilter':pattern,'isUrlFilterCaseSensitive':False,'resourceTypes':['main_frame']}})
    assert len(rules)<1000 and max(len(x['condition']['regexFilter']) for x in rules)<600
    # Keep a separate ruleset for embedded navigations; do not redirect an iframe to YouTube.
    frames = [dict(rule, id=20000+i, action={'type':'block'},
                   condition=dict(rule['condition'], resourceTypes=['sub_frame']))
              for i, rule in enumerate(rules)]
    (ROOT/'extension/locked_search_frames.json').write_text(json.dumps(frames,indent=2)+'\n')
    (ROOT/'extension/locked_search_dnr.json').write_text(json.dumps(rules,indent=2)+'\n')
    mpath=ROOT/'extension/manifest.json';m=json.loads(mpath.read_text());hosts=['google.com','google.co.il','google.co.uk','google.de','google.fr','bing.com','duckduckgo.com','x.com','twitter.com','reddit.com','youtube.com']
    for h in hosts:
        pattern=f'*://*.{h}/*'
        if pattern not in m['host_permissions']:m['host_permissions'].append(pattern)
    for h in ['search.brave.com','search.yahoo.com']:
        pattern=f'*://{h}/*'
        if pattern not in m['host_permissions']:m['host_permissions'].append(pattern)
    r=m['declarative_net_request']['rule_resources'];r[:]=[x for x in r if x['id'] not in ('guardian_locked_search','guardian_locked_frames')];r.append({'id':'guardian_locked_search','enabled':True,'path':'locked_search_dnr.json'});r.append({'id':'guardian_locked_frames','enabled':True,'path':'locked_search_frames.json'});mpath.write_text(json.dumps(m,indent=2)+'\n')
    print(f'{len(records)} records; {len(terms)} distinct terms; {len(rules)} native rules; source SHA-256 {payload["source_sha256"]}')
if __name__=='__main__':build()
