"""Offline reproducibility, exclusion and service tests. Use a trusted checkout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from integrate import REQUIRED, assemble, materialize, sha

def require(condition):
    if not condition:
        raise ValueError('integrated review failed')

def verify(inputs, root):
    expected = assemble(inputs)
    require(not root.is_symlink() and root.is_dir())
    actual = {}
    for p in root.rglob('*'):
        require(not p.is_symlink())
        if not p.is_dir():
            require(p.is_file() and p.stat().st_nlink==1)
            actual[p.relative_to(root).as_posix()] = p.read_bytes()
    require(expected==actual)
    components = json.loads(actual['sbom.cdx.json'])['components']
    require(len(components)==len(actual)-2)
    require({c['name']:c['hashes'][0]['content'] for c in components}==
            {k:sha(v) for k,v in actual.items() if k not in ('sbom.cdx.json','SHA256SUMS')})
    require(set(REQUIRED)<=actual.keys())
    for path in REQUIRED:
        if path.endswith('.json') and path.startswith('extension/'):
            before=json.loads(Path(path).read_bytes())
            for rule in before:
                if rule['action']['type']=='redirect':
                    rule['action']['redirect']={'extensionPath':'/blocked.html'}
            require(before==json.loads(actual[path]))
        else:
            require(sha(actual[path])==REQUIRED[path])
    require(not any('licenses' in c for c in components if c['name'] in REQUIRED))
    require(not any(k.startswith(('models/','wheelhouse/','reports/'))
                    or k.endswith(('.whl','terms_v3.py')) for k in actual))

def test(inputs):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)/'review'
        materialize(inputs,root)
        verify(inputs,root)
        subprocess.run(['node','review/integration_test.js',root],check=True)
        sys.path.insert(0,str(root))
        from guardian import Guardian, DEFAULT_CONFIG
        from worker_policy import WorkerPolicy
        from domain_public import layer
        marker = Path(tmp)/'markers'
        marker.write_text('violet marker\nعلامة تجريبية\n',encoding='utf8')
        cfg = dict(DEFAULT_CONFIG,protection_profile='rules-only',blocklist_extra=str(marker))
        for k in ('domains_seed','domains','allowlist','blocklist'):
            cfg[k] = str(root/cfg[k])
        service = Guardian(cfg)
        require(len(service.public_domains|service.expanded_domains)==320473)
        records = root/'policy/source_records.json'
        words = {r['term'] for r in json.loads(records.read_bytes())}
        require(len(words)==919)
        require(all('mandatory-search' in service.check_api_text(q,'query')['reasons'] for q in words))
        print('Python mandatory search 919/919')
        corpus = json.loads(subprocess.check_output(
            ['node','-p',"JSON.stringify(require('./review/compare.js'))"]))
        for kind in ('query','page'):
            for group,values in corpus.items():
                results = [service.check_text(q,kind)['decision'] for q in values]
                print(kind,group,'block',results.count('block'),'allow',results.count('allow'))
                require(results.count('block')==len(values) if group=='positives'
                        else results.count('allow')>=12)
        for i in range(8):
            host = min(layer(i))
            require(service.check_url('https://sub.'+host+'/')['decision']=='block')
        require(service.check_url('https://example.org/')['decision']=='allow')
        for kind in ('page','query'):
            for text in ('adult movies','إباحية','violet marker','علامة تجريبية'):
                require(service.check_text(text,kind)['decision']=='block')
            for text in ('weather report','adult learning','الصحة الجنسية','توقعات الطقس'):
                require(service.check_text(text,kind)['decision']=='allow')
        state = WorkerPolicy(cfg)
        require(state.current())
        saved = records.read_bytes()
        records.write_bytes(b'[]')
        require(not state.current())
        try:
            Guardian(cfg)
        except ValueError as error:
            require(str(error)=='mandatory search integrity')
        else:
            raise AssertionError('changed word index accepted')
        records.write_bytes(saved)
        state = WorkerPolicy(cfg)
        (root/'extension/layer3.json').write_bytes(b'[]')
        require(not state.current())
        try:
            Guardian(cfg)
        except ValueError as error:
            require(str(error)=='domain layer integrity')
        else:
            raise AssertionError('changed layer accepted')
        print('PASS matching rebuild, inventory, domains, worker change and tamper rejection')

if __name__=='__main__':
    if len(sys.argv)==3:
        verify(Path(sys.argv[1]),Path(sys.argv[2]))
    else:
        test(Path(sys.argv[1]))
