import hashlib,json,sys
from pathlib import Path
m=json.loads((Path(__file__).resolve().parents[1]/'manifests/nudenet-wheel.json').read_text());p=Path(sys.argv[1]);assert p.name==m['wheel'], 'filename mismatch'
with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
if h!=m['sha256']:raise SystemExit('FAIL: digest mismatch')
print('PASS: matches reviewed PyPI wheel SHA-256; not a model quality or security audit')
