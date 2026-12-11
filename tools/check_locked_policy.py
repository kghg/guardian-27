"""Offline integrity audit. A trusted external release digest/signature is still required."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 manifest=json.loads((ROOT/'policy/integrity.json').read_text())
 errors=[]
 for name,digest in manifest['sha256'].items():
  path=ROOT/name
  if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:errors.append(name)
 if errors:
  print('FAIL: modified/missing locked policy files: '+', '.join(errors));return 1
 print(f'PASS: {len(manifest["sha256"])} file digests match. No external signature is implied.');return 0
if __name__=='__main__':sys.exit(main())
