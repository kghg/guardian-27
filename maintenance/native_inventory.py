#!/usr/bin/env python3
"""Offline inventory of packaged wheels and native files; not a vulnerability verdict."""
import argparse, email, hashlib, json, pathlib, zipfile, re
def sha(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def inventory(root):
    wheels=[]; native=[]; declarations=[]
    for path in sorted(root.rglob('*')):
        if path.is_symlink() or not path.is_file(): continue
        rel=path.relative_to(root).as_posix()
        if path.suffix=='.whl':
            with zipfile.ZipFile(path) as z:
                metas=[n for n in z.namelist() if n.endswith('.dist-info/METADATA')]
                if len(metas)!=1 or z.getinfo(metas[0]).file_size>1048576: raise ValueError('invalid wheel metadata')
                m=email.message_from_bytes(z.read(metas[0]))
                libs=[]
                for item in z.infolist():
                    if re.search(r'\.so(?:\.|$)|\.dylib$|\.dll$|\.pyd$',item.filename) and not item.is_dir():
                        with z.open(item) as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
                        libs.append({'path':item.filename,'bytes':item.file_size,'sha256':digest})
                wheels.append({'path':rel,'name':m['Name'],'version':m['Version'],'sha256':sha(path),'requires_dist':m.get_all('Requires-Dist',[]),'native_files':libs})
        elif path.name in ('Package.resolved','Package.swift','package.json','package-lock.json','pnpm-lock.yaml','yarn.lock') or path.name.startswith('requirements') and path.suffix=='.txt':
            declarations.append({'path':rel,'sha256':sha(path)})
        elif re.search(r'\.so(?:\.|$)|\.dylib$|\.dll$|\.a$|\.framework/',rel):
            native.append({'path':rel,'sha256':sha(path)})
    return {'status':'PARTIAL_INVENTORY_ONLY','wheels':wheels,'native_files':native,'declarations':declarations,'limitations':['No online advisory result','Wheel metadata does not resolve complete per-platform dependency graph','Native filenames do not establish all upstream versions','Apple/Windows and OS component closure unverified']}
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('root',type=pathlib.Path); a=p.parse_args(); print(json.dumps(inventory(a.root),indent=2))
