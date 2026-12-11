"""Offline dependency inventory, not a vulnerability scanner. Does not import packages."""
from pathlib import Path
import argparse
import hashlib
import importlib.metadata as metadata
import json
import re
import zipfile
from email.parser import BytesParser

ROOT = Path(__file__).resolve().parents[1]

def inventory(root):
    requirements=[]
    for file in sorted(root.glob('requirements*.txt')):
        for raw in file.read_text().splitlines():
            line=raw.partition('#')[0].strip()
            match=re.match(r'^([a-zA-Z0-9_.-]+)(.*)$', line)
            if not match: continue
            name,spec=match.groups()
            try: installed=metadata.version(name)
            except metadata.PackageNotFoundError: installed=None
            requirements.append({'file':file.name,'name':name,'constraint':spec,'installed_in_probe_environment':installed})
    wheels=[]
    for file in sorted((root/'wheelhouse').glob('*.whl')):
        with zipfile.ZipFile(file) as archive:
            matches=[n for n in archive.namelist() if n.endswith('.dist-info/METADATA')]
            if len(matches)!=1: raise ValueError('ambiguous wheel metadata')
            meta=BytesParser().parsebytes(archive.read(matches[0]))
        with file.open('rb') as stream: digest=hashlib.file_digest(stream,'sha256').hexdigest()
        wheels.append({'file':file.name,'name':meta['Name'],'version':meta['Version'],'sha256':digest,
                       'requires_dist':meta.get_all('Requires-Dist',[])})
    return {'schema':1,'scope':'declared requirements and bundled wheel artifacts',
            'requirements':requirements,'wheels':wheels,'vulnerability_status':'NOT_RUN',
            'limitations':['not a full transitive platform lock','no vulnerability database consulted','native libraries not fully enumerated']}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    args.out.write_text(json.dumps(inventory(ROOT),indent=2)+'\n');print('Inventory generated; CVE audit NOT RUN')
