"""Check external rules-test dependencies. Output a companion inventory, never an approval."""
# SPDX-License-Identifier: AGPL-3.0-only
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'maintenance'))
sys.path.insert(0,str(ROOT/'review'))
from build import pinned,sha
from wheel_security import wheel
from test_integration import require

def evidence(online=False):
    lock = pinned(ROOT/'manifests/linux-cp313-x86_64.candidate.lock',
        '549956ea0930e4b56455abe404faf523bd2c769b4d1ec6922cf9c65e902efeb7')
    pins = {}
    for line in lock.decode().splitlines():
        if line.startswith('#'):
            continue
        name,version,digest = re.fullmatch(r'([a-z0-9]+)==([0-9.]+) --hash=sha256:([0-9a-f]{64})',line).groups()
        require(name not in pins)
        pins[name]=(version,digest)
    require(set(pins)=={'cffi','cryptography','pycparser'})
    source = json.loads((ROOT/'sbom/sbom.cdx.json').read_bytes())['components']
    packages = []
    checks = []
    for name,(version,digest) in sorted(pins.items()):
        item, = [c for c in source if c['name']==name and c['version']==version]
        rel, = [p['value'] for p in item['properties'] if p['name']=='file']
        path = ROOT/rel
        require(path.parent==ROOT/'wheelhouse' and path.resolve()==path)
        binary = pinned(path,digest)
        require(item['hashes']==[{'alg':'SHA-256','content':digest}])
        findings = wheel(path)
        require(not findings['findings'] and findings['name'].lower()==name and findings['version']==version)
        members=[]
        with zipfile.ZipFile(path) as z:
            for part in z.namelist():
                if part.endswith('/'):
                    continue
                kind = 'notice' if '/licenses/' in part else 'native' if re.search(r'\.so($|\.)|\.pyd$|\.dll$|\.dylib$',part) else None
                if kind:
                    members.append(dict(kind=kind,path=part,sha256=sha(z.read(part))))
        require(any(m['kind']=='notice' for m in members))
        packages.append(dict(component=item,bytes=len(binary),members=members))
        if online:
            import monitor
            info = monitor.api(f'https://pypi.org/pypi/{name}/{version}/json')
            row, = [r for r in info['urls'] if r['filename']==path.name]
            require(row['yanked'] is False and row['size']==len(binary) and row['digests']['sha256']==digest)
            checks.append(dict(name=name,version=version,ecosystem='PyPI'))
    if online:
        records = monitor.advisories(checks)+[monitor.pypi_release_advisory(p) for p in checks]
        for r in records:
            print(r['name'],r['status'],file=sys.stderr)
        require(len(records)==6 and all(r['status']=='NO_KNOWN_ADVISORY_RETURNED' for r in records))
    return dict(scope='External Linux x86-64 CPython 3.13 rules trial only. No OS closure or approval.',packages=packages)

if __name__=='__main__':
    require(sys.argv[1:] in ([],['--online']))
    result=evidence(bool(sys.argv[1:]))
    print(json.dumps(result,indent=2,sort_keys=True))
