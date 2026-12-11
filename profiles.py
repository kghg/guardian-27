"""Explicit local runtime modes. No automatic downgrade from AI protection."""
MODES=('local-ai','rules-only')

def apply_profile(config):
    cfg=dict(config)
    mode=cfg.get('protection_profile','local-ai')
    if mode not in MODES:raise ValueError('invalid protection_profile')
    cfg['protection_profile']=mode
    if mode=='rules-only':
        # This is a separate limited product mode, not an AI failure fallback.
        cfg.update(semantic_required=False,trusted_local_model=False,temporal_enabled=False,browser_video_enabled=False,fail_closed_media=True)
        for role in ('visual','semantic','speech','acoustic'):
            cfg[role+'_model_dir']=None
    return cfg

def describe(g):
    cfg=g.cfg;mode=cfg['protection_profile']
    return {'schema':1,'profile':mode,'local_only':True,'cloud_inference':False,
      'text_rules':True,'url_rules':True,'semantic':g.semantic is not None,
      'visual':g.has_detector,'speech':g.speech is not None,'acoustic':g.acoustic is not None,
      'video_candidate':bool(cfg.get('browser_video_enabled') and g.has_detector),'silent_video':bool(cfg.get('silent_video')),
      'unknown_media':'hold','coverage':'limited-rules-only' if mode=='rules-only' else 'unverified-local-ai',
      'policy_id':g.policy_id}
