"""Build a private source-only integration tree. No checkout-wide copies or downloads."""
# SPDX-License-Identifier: AGPL-3.0-only
import json
from pathlib import Path
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import ROOT, build, encode, pinned, sha

LAB = 'b8e18cc97c3fb0bc884286603371eba53feebdcd90c04bd6b9196e2f6f0d2e04'
# Original bilingual policy for this profile. Do not derive these from historical records.
TERMS = ('porn pornography pornographic xxx nsfw erotica hentai بورنو إباحي إباحية إباحيات سكس'.split()
         + [a+' '+b for a in ('adult','explicit','porn','nude') for b in
            ('videos','movies','clips','photos','sites','streams')]
         + [a+' '+b for a in ('أفلام','مقاطع','صور','فيديوهات','مواقع','مشاهد')
            for b in ('للكبار','جنسية','إباحية','ساخنة')])
ENGINE = """audio_signals bounded_file decoder_sandbox evidence filesystem_sandbox
local_models local_player media_process media_scan model_trust native_egress portable_policy
process_lock profiles provider_contract rule_catalog runtime_privacy search_redirect secure_ipc
segmented_video server signed_updates singleflight stream_guard strict_json temporal
visual_cascade visual_regions visual_stage2 warm_media whisper_local worker_policy
tools/init_config tools/setup_hybrid""".split()
EXT = """adapters.js admin_guard.js blocked.html blocked.js content.css content.js
device_vault.js live.html live.js live_protocol.js mirrors.css reddit.css
search_routes.js secure_ipc.js x.css""".split()

def source(path):
    p = ROOT/path
    if not p.is_file() or p.is_symlink() or p.resolve()!=p:
        raise ValueError('unsafe source')
    return p.read_bytes()

def span(path, digest):
    # Line selections are valid only against the exact reviewed bytes.
    lines = pinned(ROOT/path, digest).decode().splitlines(True)
    return lambda a,b: ''.join(lines[a-1:b])

def engine_filter():
    take = span('adult_filter.py','ad8a035a838dc27e3093db9e4df313adc0b29a699f085bf78ed7c38c35ede11d')
    constants = """
STRONG_SUB = {'pornography', 'pornographic'}
CONTEXT_WORDS_EXTRA = EXTRA_CONTEXT_WORDS = CONTEXT_PHRASES = EXTRA_CONTEXT_PHRASES = set()
MODIFIERS = FUZZY_ROOTS = set()
CIRCUMVENTION_WORDS = {'proxy','vpn'}
CIRCUMVENTION_PHRASES = {'encrypted dns'}
SHORTENERS = {'t.co','bit.ly','tinyurl.com'}
class T:
    CONTEXT_PHRASES_EXTRA = MODIFIERS_EXTRA = CIRCUMVENTION_WORDS_EXTRA = set()
"""
    factory = """
    @classmethod
    def from_file(cls, path, extra_exact=(), threshold=2, strict=True, identity=False,
                  extra_file=None, allow_file=None):
        base = {_prep_term(t) for t in POLICY}
        extra = _read_terms(path) | _read_terms(extra_file) | set(extra_exact)
        allow = {_prep_term(t) for t in _read_terms(allow_file)} - base
        return cls(base | {_prep_term(t) for t in extra if t.strip()}, set(),
                   threshold=threshold, allow=allow)
"""
    return (take(16,213)+constants+'POLICY = '+repr(TERMS)+'\n'+take(306,310)
            +take(319,359)+factory+take(397,572)).encode()

def extension(files, layers):
    root = 'extension/'
    for name in EXT:
        files[root+name] = source(root+name)
    files[root+'search_guard.js'] = source('review/submission.js')
    data = 'const GuardianLockedData=Object.freeze({video:chrome.runtime.getURL("blocked.html"),terms:Object.freeze('+json.dumps(TERMS)+')});'
    files[root+'policy.js'] = data.encode()
    scanner = span(root+'locked_search.js','b71a4368bb0e41c9c6ec713e371c13c1f4175a40df5e9f5e4bade55162604e14')
    core = 'const GuardianLockedSearch=(()=>{\n'+source('review/search.js').decode()+scanner(97,141)+"""
 const normalize = q => q.normalize('NFKD').toLowerCase().replace(/[\u0640\\p{M}\\p{Cf}]/gu,'')
   .replace(/[^\\p{L}\\p{N}]+/gu,' ').trim();
 const phrases = GuardianLockedData.terms.map(x=>' '+normalize(x)+' ');
 function contains(q){const text=" "+normalize(q)+" ";return phrases.some(p=>text.includes(p));}
 function matches(q){
   if(typeof q!=='string'||q.length>2048)return true;
   for(let i=0;i<=3;i++){
     if(classify(q)==='block'||contains(q))return true;
     if(!/%[0-9a-f]{2}/i.test(q))return false;
     if(i===3)return true;
     try{q=decodeURIComponent(q);}catch{return true;}
   }
 }
 return Object.freeze({matches,createTextScanner,video:GuardianLockedData.video});
})();
"""
    files[root+'search.js'] = core.encode()
    topic = span(root+'personal_topic.js','8db9e90e2eeaf0ca8a421617d199a015b08a8f657552ae8c1a83dd9ede5d45c7')
    files[root+'personal_topic.js'] = (topic(5,9)+'  const maps = {};\n'+topic(12,41)
        +'  const terms = GuardianLockedData.terms;\n  const core = GuardianLockedSearch;\n'+topic(62,None)).encode()
    old = ['locked_search_data.js','locked_search_fuzzy_exceptions.js','locked_search.js']
    manifest = json.loads(source(root+'manifest.json'))
    scripts = manifest['content_scripts'][0]['js']
    bg = source(root+'background.js').decode()
    line = ','.join(json.dumps(x) for x in old)
    if scripts[:3]!=old or bg.count(line)!=1:
        raise ValueError('review script order')
    files[root+'background.js'] = bg.replace(line,'"policy.js","search.js"').encode()
    scripts[:3] = ['policy.js','search.js']
    html = pinned(ROOT/root/'options.html','6e14c357d6ea675968cf980f4c3eb3b04ee3a91826155e6fb45cd53602011699').decode().splitlines()
    html[31] = '<p id="lockedInfo" role="status"></p>'
    html[36] = '<label for="redirectVideo">صفحة الحجب المحلية</label>'
    html[54:56] = ['<script src="policy.js"></script>']
    files[root+'options.html'] = ('\n'.join(html)+'\n').encode()
    js = pinned(ROOT/root/'options.js','58c39e960560a033bc83c1200dd741187ef9ad838affabe8682e9b33b6a0462b').decode().splitlines()
    js[18] = "$('lockedInfo').textContent='سياسة تجريبية محلية | Internal evaluation';"
    files[root+'options.js'] = ('\n'.join(js)+'\n').encode()
    manifest.update(name='Guardian integrated review ONLY',version='0.28.0.1',
                    description='Experimental local policy. No deployment approval.')
    # No external redirects. Native rules also apply in subframes before script execution.
    patterns = ['porn','pornography','xxx','hentai','nsfw','adult+videos','adult+movies']
    from urllib.parse import quote
    patterns.extend(w.replace('+','%20') for w in tuple(patterns) if '+' in w)
    patterns.extend(quote(x) for x in ('إباحية','سكس','أفلام للكبار'))
    rules = []
    for key in ('q','query','p','search_query','search'):
        for word in patterns:
            for sep in ('?','&'):
                rules.append(dict(id=len(rules)+1,action=dict(type='block'),
                    condition=dict(urlFilter=sep+key+'='+word+'^',resourceTypes=['main_frame','sub_frame'])))
    files[root+'navigation.json'] = encode(rules)
    manifest['declarative_net_request']['rule_resources'] = layers + [
        dict(id='navigation',path='navigation.json',enabled=True)]
    files[root+'manifest.json'] = encode(manifest)

def assemble(inputs):
    files = {}
    with tempfile.TemporaryDirectory() as tmp:
        lab = Path(tmp)/'inputs.zip'
        if build(inputs,lab)!=LAB:
            raise ValueError('unreviewed policy build')
        with zipfile.ZipFile(lab) as z:
            layers = json.loads(z.read('extension/manifest.json'))['declarative_net_request']['rule_resources']
            for name in z.namelist():
                if name.startswith(('sources/','third_party/','extension/layer')) or name=='LICENSE':
                    files[name] = z.read(name)
                elif name.startswith('review/'):
                    files['upstream/'+name] = z.read(name)
            originals = {c['name']:c for c in json.loads(z.read('sbom.cdx.json'))['components']}
    extension(files,layers)
    for name in ENGINE:
        files[name+'.py'] = source(name+'.py')
    files['adult_filter.py'] = engine_filter()
    mount = span('filesystem_sandbox.py','9a6b188f36fc24184bd972676970385b7522c11d094eb619b236121c79dedced')
    worker = span('worker_policy.py','690926f030ceb32f20f3f70347c99ee196c6614052c18644b5cfd93e90fbf0ec')
    files['filesystem_sandbox.py'] = (mount(1,164)+"""
    for i in range(8):
        name = f'layer{i}.json'
        bind_file(APP/'extension'/name, '/app/extension/'+name)
"""+mount(170,None)).encode()
    files['worker_policy.py'] = (worker(1,18)+"""
        paths.extend(Path(__file__).resolve().parent/'extension'/f'layer{i}.json' for i in range(8))
"""+worker(21,None)).encode()
    engine = pinned(ROOT/'guardian.py','b02540182f213f03dcfcd147e5c72e90fe714d915ec137c3729a8dee097dd638').decode()
    # Keep the existing page threshold for weak or incidental evidence.
    engine = engine.replace('if r["blocked"] and r["score"] >= thr:',
        '''if r["blocked"] and (r["score"] >= thr or
                (kind == "page" and len(text) <= 120 and
                 any(k in ("exact","phrase","strong") for k,_ in r["hits"]))):''')
    files['guardian.py'] = engine.replace('Rev O: StevenBlack porn-only + HaGeZi NSFW delta (policy/domain_public)','Reviewed DNR layers').encode()
    pins = [sha(files['extension/'+layer['path']]) for layer in layers]
    files['domain_public.py'] = ('PINS = '+repr(pins)+'\n'+source('review/layers.py').decode()).encode()
    files['domain_expansion.py'] = b'from domain_public import layer\ndef load_domains():\n    return layer(0)\n'
    files['blocklist.example.txt'] = b'# Local additions only. Mandatory terms are compiled.\n'
    files['INTERNAL.txt'] = b"""Internal source experiment only. No user installation or redistribution.
Guardian code remains AGPL-3.0-only. Layer data retains each upstream license.
See upstream/review/NOTICES.txt for the original data transformations and credits.
The original experiment description applies only to that upstream stage.
The eight unchanged layer files are now also read by the Python service.
No wheel, model, native dependency, credentials or signing key is included.
Separate review required for OS dependencies, optional models and source grants.
The search submission guard comes from review/submission.js. No historical
Basar-adapted submission script or legacy policy data is included.
The source tree must not be distributed or installed for everyday use.
"""
    components = []
    for path,body in sorted(files.items()):
        c = originals.get(path,dict(type='file',version='0.28.0-dev.1',
            licenses=[dict(license=dict(id='AGPL-3.0-only'))]))
        if path.startswith('upstream/') or path in ('LICENSE','INTERNAL.txt'):
            c.pop('licenses',None)
        c.update(name=path,hashes=[dict(alg='SHA-256',content=sha(body))])
        c['bom-ref'] = path
        components.append(c)
    files['sbom.cdx.json'] = encode(dict(bomFormat='CycloneDX',specVersion='1.5',version=1,components=components))
    files['SHA256SUMS'] = ''.join(sha(b)+'  '+p+'\n' for p,b in sorted(files.items())).encode()
    return files

def materialize(inputs, dest):
    dest = Path(dest)
    files = assemble(inputs)
    dest.mkdir(mode=0o700)
    for path,body in sorted(files.items()):
        target = dest/path
        target.parent.mkdir(exist_ok=True,parents=True)
        with target.open('xb') as f:
            f.write(body)
    print(len(files),sum(map(len,files.values())),sha(files['SHA256SUMS']))

if __name__=='__main__':
    materialize(*sys.argv[1:])
