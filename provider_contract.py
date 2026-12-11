"""Provider ABI v1: local implementations only; no cloud adapters in this release.
An implementation's declarations are not proof of isolation. Enforce isolation externally.
"""
from typing import Protocol, runtime_checkable, Any
from dataclasses import dataclass
from portable_policy import decide, MODALITIES, DECISIONS
@dataclass(frozen=True)
class Evidence:
    modality:str
    decision:str
    content_revision:str
    policy_revision:str
    provider_id:str
    def __post_init__(self):
        if self.modality not in MODALITIES or self.decision not in DECISIONS:raise ValueError('evidence')
        if any(not isinstance(x,str) or not 1<=len(x)<=256 for x in (self.content_revision,self.policy_revision,self.provider_id)):raise ValueError('binding')
@runtime_checkable
class LocalVisualProvider(Protocol):
    def score_array(self,array:Any)->tuple[float,str]: ...

def decide_bound(required, evidence, *, content_revision, policy_revision, trusted_providers):
    """Stale, conflicting or untrusted evidence cannot authorize display."""
    values={}
    invalid=False
    for e in evidence:
        if not isinstance(e,Evidence) or e.content_revision!=content_revision or e.policy_revision!=policy_revision or e.provider_id not in trusted_providers:
            invalid=True
            continue
        previous=values.get(e.modality)
        if previous is not None and previous!=e.decision:
            invalid=True
        # A trusted block bound to this exact content cannot be downgraded by a conflicting verdict.
        if previous=='block' or e.decision=='block': values[e.modality]='block'
        else: values[e.modality]=e.decision
    if 'block' in values.values(): return 'block'
    if invalid:return 'unknown'
    return decide(required,values)
