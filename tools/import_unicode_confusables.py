"""Offline import of a supplied official confusables.txt; review and pin the digest first.
Run build_locked_policy.py after import, regenerate both projects, test and review false positives.
"""
import argparse,hashlib,json,re
from pathlib import Path

def convert(raw):
    if len(raw)>8*1024*1024:raise ValueError('file size')
    text=raw.decode('utf-8-sig');version=re.search(r'^#\s*Version:\s*([0-9.]+)\s*$',text,re.M)
    if not version:raise ValueError('missing Unicode version')
    result={}
    def cp(x):
        if not re.fullmatch(r'[0-9A-Fa-f]{4,6}',x):raise ValueError('code point')
        n=int(x,16)
        if not 0<=n<=0x10ffff or 0xd800<=n<=0xdfff:raise ValueError('non-scalar')
        return chr(n)
    for line in text.splitlines():
        line=line.split('#',1)[0].strip()
        if not line:continue
        a,b,k=map(str.strip,line.split(';'))
        if k!='MA' or len(a.split())!=1 or not 1<=len(b.split())<=32:raise ValueError('mapping format')
        key=cp(a);value=''.join(map(cp,b.split()))
        if key in result:raise ValueError('duplicate source')
        result[key]=value
    if not 5000<=len(result)<=50000:raise ValueError('unexpected mapping count')
    return version.group(1),result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--sha256',required=True);p.add_argument('--license',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    raw=a.source.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    if digest!=a.sha256.lower():p.error('source hash mismatch')
    license=a.license.read_bytes()
    if not 100<=len(license)<=100000:p.error('license size')
    version,table=convert(raw);a.out.mkdir(parents=True,exist_ok=False)
    (a.out/'icu_confusables.json').write_text(json.dumps(table,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    (a.out/'confusables.txt').write_bytes(raw);(a.out/'LICENSE.txt').write_bytes(license)
    (a.out/'provenance.json').write_text(json.dumps({'unicode_version':version,'sha256':digest,'mappings':len(table),'license_sha256':hashlib.sha256(license).hexdigest()},indent=2)+'\n')
    print('Candidate generated; inspect provenance and test before promoting.')
