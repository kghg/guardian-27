"""Check known reference downloads, without network or execution."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('directory');a=p.parse_args();d=Path(a.directory);bad=False
for item in json.loads((ROOT/'manifests/runtime-downloads.json').read_text())['files']:
 f=d/item['name']
 if not f.is_file():print('MISSING',f.name);bad=True;continue
 with f.open('rb') as r:ok=hashlib.file_digest(r,'sha256').hexdigest()==item['sha256']
 print('PASS' if ok else 'FAIL',f.name);bad|=not ok
raise SystemExit(1 if bad else 0)
