"""Audit a local lab archive as data. Never execute or extract candidate code."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import zipfile
from build import build, SOURCES

def check(ok):
    if not ok:
        raise ValueError('review artifact mismatch')

def covered(d, table):
    labels = d.split('.')
    return any('.'.join(labels[i:]) in table for i in range(len(labels)-1))

def main(inputs, candidate):
    candidate = Path(candidate)
    check(candidate.is_file() and not candidate.is_symlink())
    with tempfile.TemporaryDirectory() as t:
        fresh = Path(t)/'new.zip'
        digest = build(inputs,fresh)
        check(candidate.stat().st_size == fresh.stat().st_size and candidate.read_bytes()==fresh.read_bytes())
    with zipfile.ZipFile(candidate) as z:
        names = z.namelist()
        check(len(set(names))==len(names) and all('..' not in x and not x.startswith('/') for x in names))
        components = json.loads(z.read('sbom.cdx.json'))['components']
        check({c['name'] for c in components}==set(names)-{'sbom.cdx.json','SHA256SUMS'})
        check(len(components)==len(names)-2)
        for c in components:
            check(hashlib.sha256(z.read(c['name'])).hexdigest()==c['hashes'][0]['content'])
        for line in z.read('SHA256SUMS').decode().splitlines():
            h,path = line.split('  ')
            check(hashlib.sha256(z.read(path)).hexdigest()==h)
        current = set()
        for i,(key,_) in enumerate(SOURCES):
            rules=json.loads(z.read('extension/layer%d.json'%i))
            hosts=[d for r in rules for d in r['condition']['requestDomains']]
            check(len(hosts)==len(set(hosts)) and all(r['action']=={'type':'block'} for r in rules))
            current.update(hosts)
            print(key,len(hosts),len(rules))
        print('files, SBOM records, unique hosts, bytes, SHA256',len(names),len(components),len(current),candidate.stat().st_size,digest)
        old=set()
        for f in ('domain_candidate/domains.txt','domain_public/adult_public.txt','domain_public/bypass.txt','../domains.seed.txt'):
            names = {s.partition('#')[0].strip() for s in (Path('policy')/f).read_text().splitlines()}-{''}
            old.update(names)
            print(f,len(names),'missing',sum(not covered(d,current) for d in names))
        for f in ('allow','exceptions'):
            names = [x.partition('#')[0].strip() for x in Path('policy/domain_public',f+'.txt').read_text().splitlines()]
            names = list(filter(None,names))
            hits=sum(covered(d,current) for d in names)
            print(f,len(names),'blocked',hits)
            check(hits==0)
        print('raw union loss, expansion',sum(not covered(d,current) for d in old),sum(not covered(d,old) for d in current))
if __name__=='__main__':
    main(*sys.argv[1:])
