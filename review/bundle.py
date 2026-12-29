"""Reproducible, unsigned source-only review archive. Never upload this output."""
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path
import os
import sys
import zipfile
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from integrate import assemble, sha

def archive(inputs, destination):
    items = assemble(inputs)
    with destination.open('xb') as stream, zipfile.ZipFile(stream,'w') as z:
        for name, data in sorted(items.items()):
            info = zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,data)
    return destination.stat().st_size, sha(destination.read_bytes())

def verify(inputs, path):
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink!=1:
        raise ValueError('not a private file')
    with tempfile.TemporaryDirectory() as tmp:
        size,digest = archive(inputs, Path(tmp)/'expected.zip')
        if path.stat().st_size!=size or sha(path.read_bytes())!=digest:
            raise ValueError('archive mismatch')
    return size,digest

if __name__=='__main__':
    os.umask(0o077)
    mode, inputs, path = sys.argv[1:]
    path = Path(path)
    if mode=='build':
        archive(inputs,path)
    elif mode!='verify':
        raise SystemExit('expected build or verify')
    print('Verified internal unsigned source ZIP',*verify(inputs,path))
