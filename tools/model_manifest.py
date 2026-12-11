"""Create a digest inventory AFTER independently reviewing model provenance. Not a signature."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('output');p.add_argument('--name',required=True);p.add_argument('--version',required=True);p.add_argument('--source',required=True);p.add_argument('--license',required=True);a=p.parse_args();root=Path(a.directory).resolve();out=Path(a.output).resolve()
if root==out or root in out.parents:raise SystemExit('manifest must be outside model directory')
files={}
for f in sorted(root.rglob('*')):
    if f.is_symlink():raise SystemExit('symlink not permitted')
    if f.is_file():
        with f.open('rb') as r:files[f.relative_to(root).as_posix()]=hashlib.file_digest(r,'sha256').hexdigest()
if not files:raise SystemExit('empty directory')
with out.open('x',encoding='utf-8') as f:json.dump(dict(name=a.name,version=a.version,source=a.source,license=a.license,files=files),f,indent=2)
