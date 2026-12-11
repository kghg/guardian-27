"""Rebuild pinned Unicode search tables offline. Validate retained source digests first."""
from pathlib import Path
import argparse,json,hashlib
from import_unicode_confusables import convert
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);args=p.parse_args();src=args.source
prov=json.loads((src/'provenance.json').read_text())
for name,digest in prov['files'].items():
    if hashlib.sha256((src/name).read_bytes()).hexdigest()!=digest:raise ValueError('source integrity mismatch: '+name)
version,conf=convert((src/'confusables.txt').read_bytes())
if version!='17.0.0':raise ValueError('unexpected Unicode version')
ccc={}; decomp={}; fold={}; ignore=[]; categories=[]; pending=None
for line in (src/'UCD-UnicodeData.txt').read_bytes().decode().splitlines():
 f=line.split(';'); cp=int(f[0],16); cat=f[2]; c=int(f[3]); d=f[5]
 if f[1].endswith(', First>'): pending=(cp,cat);continue
 if f[1].endswith(', Last>'):
  start,pc=pending; assert pc==cat; pending=None
 else: start=cp
 if cat[0] in 'LNM': categories.append([start,cp])
 if c: ccc[chr(cp)]=c
 if d and not d.startswith('<'): decomp[chr(cp)]=''.join(chr(int(x,16)) for x in d.split())
for line in (src/'UCD-CaseFolding.txt').read_bytes().decode().splitlines():
 a=line.split('#')[0].strip()
 if not a:continue
 cp,typ,d,*_=map(str.strip,a.split(';'))
 if typ in ('C','F'):fold[chr(int(cp,16))]=''.join(chr(int(x,16)) for x in d.split())
for line in (src/'UCD-DerivedCoreProperties.txt').read_bytes().decode().splitlines():
 a=line.split('#')[0].strip()
 if not a:continue
 f=list(map(str.strip,a.split(';')))
 if f[1]=='Default_Ignorable_Code_Point':
  r=f[0].split('..');ignore.append([int(r[0],16),int(r[-1],16)])
def merge(ranges):
 out=[]
 for a,b in sorted(ranges):
  if out and a<=out[-1][1]+1:out[-1][1]=max(b,out[-1][1])
  else:out.append([a,b])
 return out
payload={'version':version,'confusables':conf,'ccc':ccc,'decomp':decomp,'fold':fold,'ignore':merge(ignore),'word':merge(categories)}
args.output.write_text(json.dumps(payload,ensure_ascii=False,separators=(',',':'))+'\n')
