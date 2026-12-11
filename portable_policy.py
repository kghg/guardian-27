"""Platform-neutral evidence contract. Only trusted classifier outputs belong here.
This is a pure decision function, not an attestation or content acquisition layer.
"""
MODALITIES=frozenset(('text','image','video','speech','acoustic','url','ocr','visual','audio'))
DECISIONS=frozenset(('allow','block','review','unknown','restrict'))

def decide(required,evidence):
    if not isinstance(evidence,dict) or not isinstance(required,(set,list,tuple,frozenset)):
        return 'unknown'
    if any(not isinstance(k,str) or k not in MODALITIES for k in required):return 'unknown'
    if any(k not in MODALITIES or not isinstance(v,str) or v not in DECISIONS for k,v in evidence.items()):return 'unknown'
    if 'block' in evidence.values():return 'block'
    if 'review' in evidence.values():return 'review'
    if 'restrict' in evidence.values():return 'restrict'
    if not required or any(evidence.get(k)!='allow' for k in required):return 'unknown'
    return 'allow'
