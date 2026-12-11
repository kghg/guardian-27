"""Bounded custom search-only rules. Never classifies a name as explicit content."""
from functools import lru_cache
import re
from adult_filter import normalize, deobfuscate, deleet, tokenize, collapse1, _within1, _ar_skel, _variants

MAX_TERMS=256
MAX_QUERY=2048
MAX_WORDS=32

def tokens(s):
    return [deleet(t) for t in tokenize(normalize(s))[0] if t]

def forms(s):
    t=tokens(s)
    return ' '.join(t), ''.join(t)

class RedirectRules:
    def __init__(self, terms):
        self.exact=set();self.compact=set();self.stretched=set();self.arabic=set();self.fuzzy={};self.lengths=set();self.fuzzy_words={}
        if len(terms)>MAX_TERMS:raise ValueError('too many terms')
        for term in terms:
            if not isinstance(term,str) or not 1<=len(term)<=120:raise ValueError('invalid term')
            a,b=forms(term)
            if not b or not any(c.isalnum() for c in b) or len(b)>100 or len(a.split())>8:raise ValueError('invalid normalized term')
            self.exact.add(a);self.lengths.add(len(a.split()))
            if len(b)>=4:
                self.compact.add(b);self.stretched.add(collapse1(b))
                if re.search('[\u0600-\u06ff]',b):self.arabic.add(_ar_skel(b))
            if len(b)>=6:
                for key in {b,*(b[:i]+b[i+1:] for i in range(len(b)))}:self.fuzzy.setdefault(key,set()).add(b)
                self.fuzzy_words.setdefault(b,set()).add(len(a.split()))
    def matches(self,query):
        if not isinstance(query,str) or len(query)>MAX_QUERY:raise ValueError('invalid query')
        if not self.exact:return False
        for text,_ in deobfuscate(query,MAX_QUERY):
            raw=tokenize(normalize(text))[0]
            if len(raw)>MAX_WORDS:raise ValueError('query token budget')
            ts=[deleet(t) for t in raw]
            for i in range(len(ts)):
                for n in self.lengths:
                    if ' '.join(ts[i:i+n]) in self.exact:return True
                # Join bounded windows; exact match only (avoid approximate cross-word collisions).
                for end in range(i+1,min(len(ts),i+8)+1):
                    c=''.join(ts[i:end])
                    if len(c)>100:break
                    if c in self.compact:return True
                    if re.search(r'(.)\1\1',c) and collapse1(c) in self.stretched:return True
                    if end==i+1:
                        variants,_stretch=_variants(raw[i])
                        if variants & self.exact:return True
                        if len(c)>=4 and _ar_skel(c) in self.arabic:return True
                    if len(c)>=5 and (end==i+1 or end-i in self.lengths):
                        keys={c,*(c[:j]+c[j+1:] for j in range(len(c)))}
                        candidates=set().union(*(self.fuzzy.get(k,()) for k in keys))
                        if any((end==i+1 or end-i in self.fuzzy_words[x]) and _within1(c,x) for x in candidates):return True
        return False

@lru_cache(maxsize=4)
def compiled(terms):return RedirectRules(terms)

def check(query,terms):
    if not isinstance(terms,list) or len(terms)>MAX_TERMS or any(not isinstance(t,str) or len(t)>120 for t in terms):raise ValueError('invalid terms')
    return compiled(tuple(terms)).matches(query)
