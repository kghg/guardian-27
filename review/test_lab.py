"""Independent deny-list, mutation and round-trip checks for the policy experiment."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import zipfile
import build
from verify import main,check

def reject(action):
    try:
        action()
    except ValueError:
        return
    raise RuntimeError('invalid case accepted')

def test(src, out):
    original = out/'a.zip'
    digest = build.build(src,original)
    check(original.stat().st_mode & 0o077 == 0)
    reject(lambda: build.build(src,original))
    main(src,original)
    with zipfile.ZipFile(original) as z:
        expected = {'extension/manifest.json','extension/guard.js','extension/search.js'}
        expected.update('extension/layer%d.json'%i for i in range(8))
        check({p for p in z.namelist() if p.startswith('extension/')} == expected)
        check(not any(x in p for p in z.namelist() for x in
                      ('source.pdf','source_records','locked_search','models/','wheelhouse/','reports/','clefspeare','sb-porn-only')))
        check(set(z.namelist()) == {l[66:] for l in z.read('SHA256SUMS').decode().splitlines()}|{'SHA256SUMS'})
        for i in range(8):
            layer = json.loads(z.read('extension/layer%d.json'%i))
            check([r['id'] for r in layer]==list(range(1,len(layer)+1)))
            check(all(0<len(r['condition']['requestDomains'])<=500 for r in layer))
        check(sum(len(json.loads(z.read('extension/layer%d.json'%i))) for i in range(8))==807)
    bad = out/'bad.zip'
    bad.write_bytes(original.read_bytes()[:-1]+b'X')
    reject(lambda:main(src,bad))
    staging=out/'inputs'
    staging.mkdir()
    for name in build.INPUTS:
        shutil.copyfile(src/name,staging/name)
    victim=staging/'sw-Adult'
    victim.write_bytes(b'changed')
    reject(lambda:build.build(staging,out/'bad-input.zip'))
    victim.unlink()
    reject(lambda:build.build(staging,out/'missing.zip'))
    victim.symlink_to((src/'sw-Adult').resolve())
    reject(lambda:build.build(staging,out/'linked.zip'))
    print('Rebuild and negative checks passed',digest)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        test(Path(sys.argv[1]),Path(tmp))
