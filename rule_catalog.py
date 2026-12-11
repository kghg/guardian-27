"""Offline rule governance: reviewed literal additions only, never direct runtime learning.
Existing rule files remain authoritative until an exported bundle is signed and activated.
"""
import argparse,sqlite3,hashlib,json,re,shutil,time
from pathlib import Path
from adult_filter import _prep_term, Filter
from signed_updates import NAMES
SCHEMA='''CREATE TABLE IF NOT EXISTS rules(
 rule_id TEXT PRIMARY KEY, revision INTEGER NOT NULL, pattern TEXT NOT NULL, normalized TEXT NOT NULL,
 locale TEXT NOT NULL, category TEXT NOT NULL, match_mode TEXT NOT NULL DEFAULT 'literal',
 provenance TEXT NOT NULL, license TEXT NOT NULL, status TEXT NOT NULL,
 reviewer TEXT, review_reason TEXT, tests_ref TEXT, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL,
 UNIQUE(normalized,locale,category));
 CREATE INDEX IF NOT EXISTS review_index ON rules(status,category);
 CREATE TABLE IF NOT EXISTS history(rule_id TEXT,revision INTEGER,status TEXT,reason TEXT,changed_at INTEGER);'''

def connect(path):
    db=sqlite3.connect(path);db.row_factory=sqlite3.Row;db.executescript(SCHEMA);return db

def propose(db,pattern,locale,category,provenance,license):
    if not isinstance(pattern,str) or not 1<=len(pattern)<=128 or any(c in pattern for c in '\n\r\0*') or pattern.startswith('#'):raise ValueError('pattern')
    if locale not in ('en','ar','he','other') or category not in ('explicit','context','custom','safe-exception') or not 1<=len(provenance)<=512 or not 1<=len(license)<=128:raise ValueError('metadata')
    n=_prep_term(pattern)
    if not n:raise ValueError('empty normalization')
    rule_id=hashlib.sha256((n+'\0'+locale+'\0'+category).encode()).hexdigest()[:32];now=int(time.time())
    with db:
        db.execute('INSERT INTO rules(rule_id,revision,pattern,normalized,locale,category,provenance,license,status,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(rule_id,1,pattern,n,locale,category,provenance,license,'proposed',now,now))
        db.execute('INSERT INTO history VALUES(?,?,?,?,?)',(rule_id,1,'proposed','proposal',now))
    return rule_id

def review(db,rule_id,decision,reviewer,reason,tests_ref):
    if decision not in ('approved','rejected','disabled') or any(not isinstance(x,str) or not x.strip() or len(x)>512 for x in (reviewer,reason,tests_ref)):raise ValueError('review')
    with db:
        r=db.execute('SELECT * FROM rules WHERE rule_id=?',(rule_id,)).fetchone()
        if not r:raise ValueError('unknown rule')
        now=int(time.time());revision=r['revision']+1
        db.execute('UPDATE rules SET revision=?,status=?,reviewer=?,review_reason=?,tests_ref=?,updated_at=? WHERE rule_id=?',(revision,decision,reviewer,reason,tests_ref,now,rule_id))
        db.execute('INSERT INTO history VALUES(?,?,?,?,?)',(rule_id,revision,decision,reason,now))

def export(db,base,out):
    base=Path(base);out=Path(out)
    if out.exists():raise FileExistsError('new output directory required')
    rows=db.execute("SELECT * FROM rules WHERE status='approved' ORDER BY rule_id").fetchall()
    # Legacy runtime has no scoped-rule contract. Only reviewed literal explicit entries are exportable.
    selected=[r for r in rows if r['category']=='explicit'];deferred=len(rows)-len(selected)
    if len(selected)>5000:raise ValueError('rule budget')
    out.mkdir(mode=0o700)
    try:
        for n in NAMES:
            p=base/n
            if p.exists():
                if p.is_symlink() or not p.is_file() or p.stat().st_size>2*1024*1024:raise ValueError('base rule file')
                shutil.copyfile(p,out/n)
            else:(out/n).write_text('',encoding='utf-8')
        f=out/'blocklist_extra.txt';existing=f.read_text(encoding='utf-8');old={_prep_term(x) for x in existing.splitlines() if x.strip() and not x.startswith('#')};new=[]
        for r in selected:
            if r['normalized'] not in old:new.append(r['pattern']);old.add(r['normalized'])
        f.write_text(existing.rstrip()+'\n'+'\n'.join(new)+'\n',encoding='utf-8')
        compiled=Filter.from_file(out/'blocklist.txt',extra_file=f,allow_file=out/'allowlist.txt',identity=False)
        if any(r['normalized'] not in compiled.exact_words|compiled.exact_phrases for r in selected):raise ValueError('rule rejected by runtime safety/normalization policy; review required')
        return {'approved':len(rows),'exported_new':len(new),'deferred_scoped':deferred,'signed':False}
    except Exception:shutil.rmtree(out);raise
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('database');sub=p.add_subparsers(dest='action',required=True);a=sub.add_parser('propose');a.add_argument('pattern');a.add_argument('locale');a.add_argument('category');a.add_argument('provenance');a.add_argument('license');a=sub.add_parser('review');a.add_argument('rule_id');a.add_argument('decision');a.add_argument('reviewer');a.add_argument('reason');a.add_argument('tests_ref');a=sub.add_parser('export');a.add_argument('base');a.add_argument('output');a=sub.add_parser('status');args=p.parse_args();db=connect(args.database)
    if args.action=='propose':print(propose(db,args.pattern,args.locale,args.category,args.provenance,args.license))
    elif args.action=='review':review(db,args.rule_id,args.decision,args.reviewer,args.reason,args.tests_ref)
    elif args.action=='export':print(json.dumps(export(db,args.base,args.output)))
    else:print(json.dumps([dict(r) for r in db.execute('SELECT status,category,count(*) AS count FROM rules GROUP BY status,category')]))
