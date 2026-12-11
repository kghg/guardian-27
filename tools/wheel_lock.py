"""Create candidate hashes from local wheel files. Independent provenance/CVE review required."""
import argparse,hashlib,re,zipfile,email
from pathlib import Path

def inventory(directory):
    items=[]
    for p in sorted(Path(directory).glob('*.whl')):
        if p.is_symlink() or not p.is_file():raise ValueError('wheel path')
        with zipfile.ZipFile(p) as z:
            paths=[x for x in z.namelist() if x.endswith('.dist-info/METADATA')]
            if len(paths)!=1 or z.getinfo(paths[0]).file_size>1024*1024:raise ValueError('wheel metadata')
            meta=email.message_from_bytes(z.read(paths[0]))
        name=re.sub(r'[-_.]+','-',meta['Name']).lower();v=meta['Version']
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*',name) or not re.fullmatch(r'[A-Za-z0-9.!+_-]+',v):raise ValueError('metadata')
        with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        items.append({'name':name,'version':v,'filename':p.name,'sha256':sha})
    return items

def candidate(directory):
    groups={}
    for x in inventory(directory):
        k=x['name'];v=x['version'];h=x['sha256']
        if k in groups and groups[k][0]!=v:raise ValueError('multiple versions for '+k)
        groups.setdefault(k,(v,[]))[1].append(h)
    if not groups:raise ValueError('empty wheelhouse')
    return '\n'.join(k+'=='+v+''.join(' --hash=sha256:'+h for h in sorted(set(hs))) for k,(v,hs) in sorted(groups.items()))+'\n'

def checked_lock(path):
    lines=[];seen=set()
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.lstrip().startswith('#'):continue
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*==[A-Za-z0-9.!+_-]+(?: --hash=sha256:[0-9a-f]{64})+',line):raise ValueError('unsafe lock syntax')
        name=line.split('==')[0]
        if name in seen:raise ValueError('duplicate package')
        seen.add(name);lines.append(line)
    if not lines:raise ValueError('empty approved lock')
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('wheel_dir');p.add_argument('output');a=p.parse_args()
    with open(a.output,'x',encoding='utf-8') as f:f.write('# CANDIDATE ONLY; verify every artifact and dependency before approving.\n'+candidate(a.wheel_dir))
