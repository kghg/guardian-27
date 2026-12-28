"""Offline source-inclusive policy experiment. Never package the development tree."""
# SPDX-License-Identifier: AGPL-3.0-only
import hashlib
import os
import json
from pathlib import Path
import re
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SW = 'https://raw.githubusercontent.com/ShadowWhisperer/BlockLists/ac07df3f4eb33b1a7f897a93ef645712b2fca160/'
HG = 'https://raw.githubusercontent.com/hagezi/dns-blocklists/f926561c795a9f3daa5ea5e4db202a1ea2840c68/'
INPUTS = {
    'sw-Adult': (SW+'Lists/Adult','00a20d1e5f831561ae858ffd4f5edf125c30880556e65f5884b5e839091554e7'),
    'sw-LICENSE': (SW+'LICENSE','6b0382b16279f26ff69014300541967a356a666eb0b91b422f6862f6b7dad17e'),
    'hagezi-nsfw.txt': (HG+'wildcard/nsfw-onlydomains.txt','b960789e5d1325485ef76c4c11445be6d11f117076b379610c06b09fc486ca34'),
    'hagezi-bypass.txt': (HG+'wildcard/doh-vpn-proxy-bypass-onlydomains.txt','a8c5ec430c5ccc6aa19664c4e99a43ae791b5fe0e49b14b353f4e45950b064a9'),
    'hg-LICENSE': (HG+'LICENSE','3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986'),
    'hg-README.md': (HG+'README.md','f927197500b3627c8b7216ae1c63de47720e84d2117c6ba22d14e1eab57eebbb'),
}
SB = 'https://raw.githubusercontent.com/StevenBlack/hosts/eb148e08206b672f572f5c3f5c1ea014e2987707/extensions/porn/'
CONTRIBUTORS = {'bigdargon': 'MIT', 'sinfonietta': 'MIT', 'sinfonietta-snuff': 'MIT', 'brijrajparmar27': 'CC-BY-4.0', 'tiuxo': 'CC-BY-4.0'}
NOTICES = {'BigDargon.txt': 'cc2838265743cf60eba810025e50f880cccf24e5a17768533b7f8cc5c0dc7e67', 'Sinfonietta.txt': 'b32ce488900c449c858b636ac18aab77ae483586508e3aa2e6a916d7a6ace1ae', 'StevenBlack.txt': '8fea4b3d2ea66f1186ab6a029231441d6f3a9b4a36648d63711eb25f9eb72aa5', 'CC-BY-4.0.txt': '9e5f1b3c610b9c2da5c313bf81d577a7d1acec686bdb0384edefa6df0f90cd94'}
for key, digest in {'bigdargon': 'a5da81145c41edc7783ac3057a57b892b43afca453504ac5a140747d52c2001b', 'sinfonietta': 'd017cacf564e80382c5bc659b7998f4bc07c32bfa0d0a1d084f99292529203a4', 'sinfonietta-snuff': 'b3a520a880082714add887c81b57810e8668238c4fec689c1a79b7f2cf511de8', 'brijrajparmar27': 'cf62eb5440dd85799b410303fe50df6eaf75c499f5605756420707088d56ce9a', 'tiuxo': '2e30d7012de8560ced54c92963a1fc9e8b755c437d691d20fa268e810897399c'}.items():
    INPUTS[key] = (SB+key+'/hosts',digest)
# Omit individually reviewed public suffixes and shared services and five unvalidated additions by
# upstream row, tied to these exact digests. Never copy the legacy lists.
OMIT = {
    'sw-Adult': (38734,182311),
    'hagezi-nsfw.txt': (18379,21547,25024,28020,57694,64373,88505,103879),
    'hagezi-bypass.txt': (9614,11279,11882,11929,11931,12308,13104,13917,14279),
    'sinfonietta': (114,381,912,7644,12785,25507,25508,57643,59234,59235,60981),
}
SKIP_SW = set([35283, 56704, 165270, 168032, 183440, 190288])
SAFE = ('google.com','bing.com','apple.com','microsoft.com','github.com',
        'youtube.com','reddit.com','duckduckgo.com','google.co.il','mozilla.org',
        'google','cloudflare.com','quad9.net','opendns.com','dns.sb','adguard.com')
SOURCES = (('sw-Adult',216859), ('hagezi-nsfw.txt',105352), ('hagezi-bypass.txt',15804),
           ('bigdargon',1989),('sinfonietta',61162),('sinfonietta-snuff',23),
           ('brijrajparmar27',231),('tiuxo',369))
VERSION = '0.1.0-dev.1'
def sha(data):
    return hashlib.sha256(data).hexdigest()

def encode(obj):
    return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()

def pinned(path, digest):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 5000000:
        raise ValueError('missing or unsafe input')
    data = path.read_bytes()
    if sha(data) != digest:
        raise ValueError('untrusted input')
    return data

def domains(data, name, expected):
    raw = []
    seen = set()
    for i,line in enumerate(data.decode('utf-8').splitlines(),1):
        fields = line.partition('#')[0].lower().split()
        if len(fields)==2 and fields[0] in ('0.0.0.0','127.0.0.1','::'):
            fields = fields[1:]
        if len(fields)!=1:
            continue
        host = fields[0].rstrip('.')
        if host in seen or host=='0.0.0.0' or len(host)>253 or '.' not in host:
            continue
        if all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',v) for v in host.split('.')):
            raw.append((i,host))
            seen.add(host)
    if len(raw) != expected or len(set(d for _,d in raw)) != expected:
        raise ValueError(name+' review input cardinality '+str(len(raw)))
    result = []
    for i,d in raw:
        if not re.fullmatch(r'[a-z0-9.-]+',d) or '.' not in d:
            raise ValueError('unexpected host')
        if i in OMIT.get(name,()) or (name == 'sw-Adult' and i in SKIP_SW):
            continue
        if any(d==s or d.endswith('.'+s) or s.endswith('.'+d) for s in SAFE):
            continue
        result.append(d)
    return sorted(result)

def build(src, out):
    src, out = Path(src), Path(out)
    if src.is_symlink() or out.exists() or out.is_symlink():
        raise ValueError('use a new private output')
    files = {}
    def put(name, data, license_id='AGPL-3.0-only', origin='Guardian', version=VERSION):
        if name in files:
            raise ValueError('duplicate entry')
        files[name] = (data, license_id, origin, version)
    for key,(url,digest) in INPUTS.items():
        sw = url.startswith(SW)
        put('sources/'+key,pinned(src/key,digest),CONTRIBUTORS.get(key,'Unlicense' if sw else 'GPL-3.0-only'),
            url, url.split('/')[5])
    for name,digest in NOTICES.items():
        path = 'third_party/licenses/'+name
        put(path,pinned(ROOT/path,digest),'CC-BY-4.0' if name.startswith('CC-') else 'MIT')
    put('LICENSE', pinned(ROOT/'LICENSE','0d96a4ff68ad6d4b6f1f30f713b18d5184912ba8dd389f86aa7710db079abcb0'))
    for name in ('build.py','search.js','guard.js','NOTICES.txt'):
        path = HERE/name
        if path.is_symlink() or not path.is_file():
            raise ValueError('invalid source')
        put('review/'+name,path.read_bytes())
    resources = []
    for index,(key,count) in enumerate(SOURCES):
        data,lic,url,rev = files['sources/'+key]
        hosts = domains(data,key,count)
        rules = [dict(id=1+i//500,priority=1,action=dict(type='block'),
                      condition=dict(requestDomains=hosts[i:i+500],resourceTypes=['main_frame','sub_frame']))
                 for i in range(0,len(hosts),500)]
        name = 'layer'+str(index)
        put('extension/'+name+'.json',encode(rules),lic,url,rev)
        resources.append(dict(id=name,enabled=True,path=name+'.json'))
    for name in ('search.js','guard.js'):
        put('extension/'+name,files['review/'+name][0])
    put('extension/manifest.json',encode(dict(
        manifest_version=3, name='Guardian policy lab (internal)',version='0.1.0.1',
        permissions=['declarativeNetRequest'],
        declarative_net_request=dict(rule_resources=resources),
        content_scripts=[dict(matches=['http://*/*','https://*/*'],run_at='document_start',
                              js=['search.js','guard.js'])])))
    components = []
    for path,(data,lic,url,rev) in sorted(files.items()):
        c = {'type':'file','name':path,'version':rev,'bom-ref':path,
             'hashes':[{'alg':'SHA-256','content':sha(data)}],
             'licenses':[{'license':{'id':lic}}]}
        if url.startswith('https://'):
            c['externalReferences']=[dict(type='distribution',url=url)]
        components.append(c)
    put('sbom.cdx.json',encode(dict(bomFormat='CycloneDX',specVersion='1.5',
        version=1,components=components)))
    put('SHA256SUMS',''.join(sha(row[0])+'  '+k+'\n' for k,row in sorted(files.items())).encode())
    with open(out,'xb',opener=lambda f,flags: os.open(f,flags,0o600)) as stream, zipfile.ZipFile(stream,'w') as z:
        for path,row in sorted(files.items()):
            info = zipfile.ZipInfo(path,(1980,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,row[0])
    return sha(out.read_bytes())

if __name__ == '__main__':
    print(build(*sys.argv[1:]))
