if(typeof importScripts==="function")importScripts("locked_search_data.js","locked_search_fuzzy_exceptions.js","locked_search.js","search_routes.js","personal_topic.js","device_vault.js","admin_guard.js","secure_ipc.js");
// Strict local broker. Only the canonical image that the server classified may be displayed.
const DEFAULTS = {serverUrl:'http://127.0.0.1:8765', token:'', enabled:true,pauseStarted:null,pauseUntil:null,pauseMono:null,pauseSession:null, publisherRefetch:false,runtimeMode:'rules-only',mediaMode:'strict',redirectTerms:typeof GuardianSearch!=='undefined'?GuardianSearch.defaults.terms:[],redirectVideo:typeof GuardianSearch!=='undefined'?GuardianSearch.defaults.video:''};
const UNKNOWN = () => ({decision:'unknown', reasons:['unavailable']});
const TRANSIENT_UNKNOWN = () => ({decision:'unknown', reasons:['unavailable'], retryable:true});
const MAX_BYTES = 4*1024*1024;
let configPromise;
async function cfg(){const c=await (configPromise ||= chrome.storage.local.get(Object.keys(DEFAULTS)).then(s=>({...DEFAULTS,...s,publisherRefetch:false})));const n=Date.now();if(c.enabled===false&&!adminGuard?.validPause(c)){return {...c,enabled:true};}return c;}
let epoch=0;
chrome.storage.onChanged.addListener((changes, area)=>{if(area==='local'&&Object.keys(changes).some(k=>k in DEFAULTS)){configPromise=undefined; epoch++; chrome.tabs.query({}).then(tabs=>{for(const t of tabs)chrome.tabs.sendMessage(t.id,{type:"policyChanged"}).catch(()=>{});}).catch(()=>{});}});
// Keep secrets out of content script storage access where supported.
chrome.storage.local.setAccessLevel?.({accessLevel:'TRUSTED_CONTEXTS'}).catch(()=>{});
function endpoint(s){const u=new URL(s); if(u.protocol!=='http:' || u.hostname!=='127.0.0.1' || u.username || u.password || u.pathname!=='/' || u.search || u.hash) throw Error('local-only'); return u.origin;}
async function api(path, c, body, binary=false){
  const data=await GuardianIPC.request(endpoint(c.serverUrl),c.token,path,body,binary);if(path.startsWith('/check/')){if(typeof data.policy_id!=='string')throw Error('policy');if(serverPolicy!==null&&serverPolicy!==data.policy_id){serverPolicy=data.policy_id;await invalidateTabs();throw Error('policy changed');}serverPolicy=data.policy_id;}return data;
}
async function readBounded(r){
  if(!r.ok || !r.body || +(r.headers.get('content-length')||0)>MAX_BYTES) throw Error('size');
  const reader=r.body.getReader(); const chunks=[];let size=0;
  try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>MAX_BYTES)throw Error('size');chunks.push(value);}}
  finally{await reader.cancel().catch(()=>{});}
  const out=new Uint8Array(size);let offset=0;for(const x of chunks){out.set(x,offset);offset+=x.byteLength;}return out;
}
let imageActive=0, textActive=0;
const pendingText=[];
let textTimer=null;
function queueText(text,kind,c,rev){
  if(pendingText.length>=64)return Promise.resolve({decision:'unknown',reasons:['busy'],retryable:true});
  return new Promise(resolve=>{
    pendingText.push({text,kind,c,rev,resolve});
    if(textTimer===null)textTimer=setTimeout(flushText,2);
  });
}
function flushText(){
  textTimer=null;
  while(textActive<4 && pendingText.length){
    const first=pendingText.shift();
    if(first.rev!==epoch){first.resolve(UNKNOWN());continue;}
    const batch=[first];let chars=first.text.length;
    for(let i=0;i<pendingText.length&&batch.length<16;){
      const candidate=pendingText[i];
      if(candidate.rev===first.rev&&candidate.kind===first.kind&&candidate.c===first.c&&chars+candidate.text.length<=20000){
        batch.push(candidate);chars+=candidate.text.length;pendingText.splice(i,1);
      }else i++;
    }
    textActive++;
    (async()=>{
      try{
        const response=await api('/check/text',first.c,{kind:first.kind,texts:batch.map(item=>item.text)});
        if(first.rev!==epoch||!Array.isArray(response.results)||response.results.length!==batch.length)throw Error('batch');
        batch.forEach((item,i)=>{
          const result=response.results[i];
          item.resolve(result&&['allow','block','review','unknown'].includes(result.decision)?{...result,policy_id:response.policy_id}:UNKNOWN());
        });
      }catch{batch.forEach(item=>item.resolve(TRANSIENT_UNKNOWN()));}  // server busy/unreachable: ask the content script to retry (3 bounded attempts)
      finally{textActive--;if(pendingText.length&&textTimer===null)textTimer=setTimeout(flushText,0);}
    })();
  }
}
async function checkMedia(src,c,kind="image"){
  const video=kind==="video",audio=kind==="audio";
  if(typeof src!=='string'||src.length>MAX_BYTES*1.4+100) return UNKNOWN();
  if(imageActive>=2)return {decision:'unknown',reasons:['busy'],retryable:true};imageActive++;
  try{
    const u=new URL(src);
    if(u.protocol==='data:'){if(!(video?/^data:video\/(?:mp4|webm);base64,/i:audio?/^data:audio\/(?:wav|ogg|mpeg|flac);base64,/i:/^data:image\/(?:png|jpeg|gif|webp|bmp);base64,/i).test(src))return UNKNOWN();}
    else return UNKNOWN();
    const bytes=await readBounded(await fetch(src,{credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store',signal:AbortSignal.timeout(5000)}));
    const v=await api('/check/'+kind,c,bytes,true);
    if(v.decision==='allow' && (typeof v.render_data!=='string'||!v.render_data.startsWith(video?'data:video/webm;base64,':audio?'data:audio/wav;base64,':'data:image/png;base64,')||v.render_data.length>MAX_BYTES*1.4+100))return UNKNOWN();
    return v;
  }finally{imageActive--;}
}
// Administration is isolated from website/content-script messages. No secret is returned by status.
const adminGuard=typeof GuardianAdmin==='undefined'?null:GuardianAdmin.create({store:chrome.storage.local,vault:GuardianVault.create(),video:GuardianLockedSearch.video,openVideo:url=>chrome.tabs.create({url})});

// USER-origin hardening is defense in depth, not proof of zero first-paint exposure.
const TOPIC_GATE_CSS = "html:not([data-guardian-topic-state=\"ready\"]):not([data-guardian-topic-state=\"blocked\"]) { opacity:0!important; visibility:hidden!important; pointer-events:none!important; }\nhtml[data-guardian-topic-state=\"blocked\"] :is(body,frameset) { display:none!important; }\nhtml[data-guardian-topic-state=\"blocked\"] { background-image:none!important; }\n";
async function installTopicGate(api, sender) {
  if (sender.id !== api.runtime.id || !Number.isInteger(sender.tab?.id) || sender.tab.id < 0 ||
      !Number.isInteger(sender.frameId) || sender.frameId < 0 || !/^https?:/.test(sender.url ?? '') ||
      !api.scripting?.insertCSS) return {ok:false};
  // Chrome document IDs prevent stale requests affecting a replacement document.
  const target = typeof sender.documentId === 'string' && sender.documentId
    ? {tabId: sender.tab.id, documentIds:[sender.documentId]}
    : {tabId: sender.tab.id, frameIds:[sender.frameId]};
  try {
    await api.scripting.insertCSS({target, css: TOPIC_GATE_CSS, origin:'USER'});
    return {ok:true};
  } catch { return {ok:false}; }
}

chrome.runtime.onMessage.addListener((msg,sender,respond)=>{
  if (msg?.type === 'guardianTopicGate') { installTopicGate(chrome, sender).then(respond, () => respond({ok:false})); return true; }
  if(msg?.type==='guardianAdmin'){
    if(!adminGuard||sender.id!==chrome.runtime.id||sender.url!==chrome.runtime.getURL('options.html'))return false;
    adminGuard.handle(msg).then(respond,()=>respond({ok:false,error:'admin request failed'}));return true;
  }
  if(msg?.type==='guardianLiveSegment'||msg?.type==='guardianLiveStatus'){
    if(sender.id!==chrome.runtime.id||sender.url!==chrome.runtime.getURL('live.html'))return false;
    (async()=>{const rev=epoch,c=await cfg();if(c.enabled===false||c.runtimeMode!=='local-ai')return UNKNOWN();
      if(msg.type==='guardianLiveStatus'){const h=await api('/health',c);if(rev!==epoch||typeof h.policy_id!=='string')return UNKNOWN();if(serverPolicy!==null&&serverPolicy!==h.policy_id){serverPolicy=h.policy_id;await invalidateTabs();return UNKNOWN();}serverPolicy=h.policy_id;return {decision:'allow',policy_id:h.policy_id};}
      const result=await checkMedia(msg.src,c,'video');
      return rev===epoch?result:UNKNOWN();
    })().then(respond,()=>respond(UNKNOWN()));return true;
  }
  if(sender.id!==chrome.runtime.id || !sender.tab || !msg || typeof msg!=='object')return false;
  if(msg.type==='lockedSearchRedirect' && sender.frameId!==undefined && sender.frameId!==0)return false;
  if(msg.type==='lockedSearchRedirect'){
    if(typeof GuardianLockedSearch==='undefined')return false;
    // Only our isolated content script can send this. No query is transmitted.
    (async()=>{const tab=await chrome.tabs.get(sender.tab.id);if(sender.tab.url&&tab.url!==sender.tab.url)return {ok:false};await chrome.tabs.update(sender.tab.id,{url:GuardianLockedSearch.video});return {ok:true};})().then(respond,()=>respond({ok:false}));return true;
  }
  (async()=>{const rev=epoch,c=await cfg();let result;
    if(msg.type==='status') return {enabled:c.enabled!==false,pauseRemaining:c.enabled===false?adminGuard?.remaining(c)||0:0, publisherRefetch:false, runtimeMode:c.runtimeMode==='local-ai'?'local-ai':'rules-only', mediaMode:c.mediaMode==='metadata'?'metadata':'strict', epoch:rev};
    if(c.enabled===false)return {decision:'unknown',reasons:['disabled']};
    if(c.runtimeMode!=='local-ai'&&['imageUrl','imageData','videoUrl','audioUrl'].includes(msg.type))return UNKNOWN();
    if(msg.type==='imageUrl'||msg.type==='imageData') result=await checkMedia(msg.src,c);
    else if(msg.type==='videoUrl') result=await checkMedia(msg.src,c,'video');
    else if(msg.type==='audioUrl') result=await checkMedia(msg.src,c,'audio');
    else if(msg.type==='text'){
      if(typeof msg.text!=='string'||msg.text.length>10000||!['post','page','query','chat'].includes(msg.kind) )return UNKNOWN();
      result=await queueText(msg.text,msg.kind,c,rev);
    }else return UNKNOWN();
    return rev===epoch?result:UNKNOWN();
  })().then(respond,()=>respond(UNKNOWN()));return true;
});
const navRev=new Map();
async function navCheck(d){
  if(!/^https?:/i.test(d.url))return;
  if(d.frameId!==0){
    try {
      const route=GuardianSearch.route(d.url);
      if(route&&(GuardianLockedSearch.matches(route.query)||globalThis.GuardianPersonalTopic?.matches(route.query)===true)) {
        await chrome.tabs.sendMessage(d.tabId,{type:'guardianFrameHold'},{frameId:d.frameId});
      }
    } catch { setHealthBadge(false); }
    return;
  }
  const rev=Symbol(); navRev.set(d.tabId,rev);const e=epoch;
  try{const route=typeof GuardianSearch!=='undefined'?GuardianSearch.route(d.url):null;
    if(route&&typeof GuardianLockedSearch!=='undefined'&&(GuardianLockedSearch.matches(route.query)||globalThis.GuardianPersonalTopic?.matches(route.query)===true)){
      const tab=await chrome.tabs.get(d.tabId);if(tab.url===d.url&&navRev.get(d.tabId)===rev)await chrome.tabs.update(d.tabId,{url:GuardianLockedSearch.video});return;
    }
    const c=await cfg();if(c.enabled===false)return;
    const target=typeof GuardianLockedSearch!=='undefined'?GuardianLockedSearch.video:(typeof GuardianSearch!=='undefined'?GuardianSearch.destination(c.redirectVideo):null);
    if(route&&target&&Array.isArray(c.redirectTerms)&&c.redirectTerms.length){
      const r=await api('/check/search-redirect',c,{query:route.query,terms:c.redirectTerms});
      if(r.decision==='redirect'&&e===epoch&&navRev.get(d.tabId)===rev){const tab=await chrome.tabs.get(d.tabId);if(tab.url===d.url&&navRev.get(d.tabId)===rev&&e===epoch)await chrome.tabs.update(d.tabId,{url:target});return;}
    }
    // Search query is checked locally even when the optional redirect list is empty.
    if(route){const q=await api('/check/text',c,{text:route.query,kind:'query'});if(['block','review'].includes(q.decision)&&e===epoch&&navRev.get(d.tabId)===rev){const tab=await chrome.tabs.get(d.tabId);if(tab.url===d.url&&navRev.get(d.tabId)===rev&&e===epoch)await chrome.tabs.update(d.tabId,{url:chrome.runtime.getURL('blocked.html')});return;}}
    const u=new URL(d.url);u.search='';u.hash='';u.username='';u.password='';
    const r=await api('/check/url',c,{url:u.href});
    if(r.decision==='block'&&e===epoch&&navRev.get(d.tabId)===rev){const tab=await chrome.tabs.get(d.tabId);if(tab.url===d.url&&navRev.get(d.tabId)===rev&&e===epoch)await chrome.tabs.update(d.tabId,{url:chrome.runtime.getURL('blocked.html')});}
  }catch{setHealthBadge(false);} // Post-navigation failure cannot prove the page safe.
}
chrome.webNavigation.onCommitted.addListener(navCheck);
chrome.webNavigation.onHistoryStateUpdated.addListener(navCheck);
chrome.tabs.onRemoved.addListener(id=>navRev.delete(id));
let serverPolicy=null;
function setHealthBadge(healthy){
  if(!chrome.action)return;
  Promise.resolve(chrome.action.setBadgeText({text:healthy?'':'!'})).catch(()=>{});
  if(!healthy)Promise.resolve(chrome.action.setBadgeBackgroundColor({color:'#a33b00'})).catch(()=>{});
}
async function invalidateTabs(){epoch++;try{for(const t of await chrome.tabs.query({}))chrome.tabs.sendMessage(t.id,{type:'policyChanged'}).catch(()=>{});}catch{}}
async function beat(){try{const c=await cfg();if(!c.token)return;
  const h=await GuardianIPC.request(endpoint(c.serverUrl),c.token,'/health');
  if(typeof h.policy_id!=='string')throw Error();if(serverPolicy!==null&&serverPolicy!==h.policy_id)await invalidateTabs();serverPolicy=h.policy_id;
  await api('/heartbeat',c,{enabled:c.enabled});setHealthBadge(true);
}catch{setHealthBadge(false);if(serverPolicy!==null){serverPolicy=null;await invalidateTabs();}}}
chrome.alarms.create('gd-beat',{periodInMinutes:1});chrome.alarms.onAlarm.addListener(a=>{if(a.name==='gd-beat'){beat();restoreExpiredPause();}});

// Browser request gate is active before navigation, independent of server readiness.
// Serialize config reconciliation so an older setting cannot win a later update.
let dnrQueue=Promise.resolve();
function reconcileDomainGate(){
  if(!chrome.declarativeNetRequest)return;
  dnrQueue=dnrQueue.catch(()=>{}).then(async()=>{await chrome.declarativeNetRequest.updateEnabledRulesets({enableRulesetIds:['guardian_seed','adult_expansion_candidate']});
    if(chrome.declarativeNetRequest.getEnabledRulesets){const active=await chrome.declarativeNetRequest.getEnabledRulesets();if(!active.includes('adult_expansion_candidate'))throw Error('domain activation');}});
  dnrQueue.catch(()=>{});
}
chrome.storage.onChanged.addListener((changes,area)=>{if(area==='local'&&'enabled' in changes)reconcileDomainGate();});
chrome.runtime.onInstalled?.addListener(reconcileDomainGate);
chrome.runtime.onStartup?.addListener(reconcileDomainGate);
reconcileDomainGate();

// No indefinite pause; expiry is rechecked on requests and on the browser alarm.
async function restoreExpiredPause(){try{const raw=await chrome.storage.local.get(['enabled','pauseStarted','pauseUntil','pauseMono','pauseSession']);const n=Date.now();if(raw.enabled===false&&!adminGuard?.validPause(raw)){await chrome.storage.local.set({enabled:true,pauseStarted:null,pauseUntil:null,pauseMono:null,pauseSession:null});}await reconcileDomainGate();}catch{}}
restoreExpiredPause();
