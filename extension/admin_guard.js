/* Voluntary self-control. Trusted extension UI only, no OS persistence or hidden recovery. */
(function(root){
'use strict';
const ITER=600000, WAIT=300000, WINDOW=15*60000, KEY='gdAdminV11', MAX=256, PAUSE=300000, PHRASE='أريد إيقاف الحماية مؤقتًا';
const REMINDERS=Object.freeze(['إن الله يرى ويسمع.','إن الله رحيم، وباب التوبة مفتوح.','استعذ بالله من الشيطان الرجيم.','«لَا تَقْنَطُوا مِن رَّحْمَةِ اللَّهِ» — الزمر: 53.','يمكنك ترك هذه اللحظة تمر والعودة لما ينفعك.']);
const hex=b=>Array.from(new Uint8Array(b),x=>x.toString(16).padStart(2,'0')).join('');
const unhex=s=>Uint8Array.from(s.match(/../g),x=>parseInt(x,16));
const random=n=>hex(crypto.getRandomValues(new Uint8Array(n)));
const validPass=p=>typeof p==='string'&&p.length>=14&&p.length<=MAX;
const inputOK=p=>typeof p==='string'&&p.length>0&&p.length<=MAX;
const equal=(a,b)=>{if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length)return false;let n=0;for(let i=0;i<a.length;i++)n|=a.charCodeAt(i)^b.charCodeAt(i);return n===0;};
async function derive(p,salt){const bytes=new TextEncoder().encode(p);try{const key=await crypto.subtle.importKey('raw',bytes,'PBKDF2',false,['deriveBits']);return hex(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:unhex(salt),iterations:ITER},key,256));}finally{bytes.fill(0);}}
const BOUND='PBKDF2-SHA256-HMAC-DEVICE-v2';
async function boundDigest(p,salt,vault,create){const key=await vault.get(create);const bits=unhex(await derive(p,salt));try{return hex(await crypto.subtle.sign('HMAC',key,bits));}finally{bits.fill(0);}}
async function verifier(p,vault,create){const salt=random(32);return {scheme:BOUND,iterations:ITER,salt,digest:await boundDigest(p,salt,vault,create)};}
function validVerifier(v){return !!v&&v.iterations===ITER&&/^[0-9a-f]{64}$/.test(v.digest)&&(v.scheme==='PBKDF2-SHA256'&&/^[0-9a-f]{32}$/.test(v.salt)||v.scheme===BOUND&&/^[0-9a-f]{64}$/.test(v.salt));}
async function verify(p,v,vault){return inputOK(p)&&validVerifier(v)&&equal(v.scheme===BOUND?await boundDigest(p,v.salt,vault,false):await derive(p,v.salt),v.digest);}
function parse(raw){if(raw===undefined)return {version:1,failures:0,retry:0,request:null};if(raw?.version!==1||(raw.password!==undefined||raw.recovery!==undefined)&&(!validVerifier(raw.password)||!validVerifier(raw.recovery))||!Number.isSafeInteger(raw.failures)||raw.failures<0||!Number.isFinite(raw.retry))throw Error('invalid admin state');return raw;}
function publicState(s,legacy,now){const r=s.request;return {enrolled:!!s.password,legacy:!!legacy,retryMs:Math.max(0,s.retry-now),pending:!!r&&r.expires>now,pendingKind:r&&r.expires>now?(r.kind||'disable'):null,waitMs:r&&r.expires>now?Math.max(0,r.ready-now):0,stage:r?.stage||0,reminders:REMINDERS};}
function validateConfig(x){if(!x||typeof x!=='object')throw Error('settings');const u=new URL(x.serverUrl);if(u.protocol!=='http:'||u.hostname!=='127.0.0.1'||u.username||u.password||u.pathname!=='/'||u.search||u.hash)throw Error('local only');if(!['local-ai','rules-only'].includes(x.runtimeMode)||!['strict','metadata'].includes(x.mediaMode))throw Error('mode');if(typeof x.token!=='string'||(x.token!==''&&(x.token.length<32||x.token.length>256||/[^\x21-\x7e]/.test(x.token))))throw Error('token');if(!Array.isArray(x.redirectTerms)||x.redirectTerms.length>256||x.redirectTerms.some(t=>typeof t!=='string'||!t.trim()||t.length>120||!/[\p{L}\p{N}]/u.test(t)))throw Error('terms');return {serverUrl:u.origin,runtimeMode:x.runtimeMode,mediaMode:x.mediaMode,publisherRefetch:false,redirectTerms:[...new Set(x.redirectTerms.map(t=>t.trim()))],...(x.token?{token:x.token}:{})};}
function create({store,openVideo,video,vault,now=()=>Date.now(),monotonic=()=>typeof performance==='undefined'?now():performance.now()}){
 const session=random(16);
 function clockValid(w,m,token,max){const a=now()-w,b=monotonic()-m;return token===session&&Number.isFinite(a)&&Number.isFinite(b)&&a>=0&&b>=0&&a<max&&b<max&&Math.abs(a-b)<10000;}
 function requestValid(r){return !!r&&clockValid(r.started,r.mono,r.session,WINDOW)&&r.ready===r.started+WAIT&&r.expires===r.started+WINDOW;}
 function validPause(c){return c.enabled===false&&c.pauseUntil===c.pauseStarted+PAUSE&&clockValid(c.pauseStarted,c.pauseMono,c.pauseSession,PAUSE);}
 function remaining(c){return validPause(c)?Math.max(0,Math.min(c.pauseUntil-now(),PAUSE-(monotonic()-c.pauseMono))):0;}

 let queue=Promise.resolve(), pending=0;
 async function run(m){const n=now(),data=await store.get([KEY,'pinHash','enabled','pauseUntil','pauseStarted','pauseMono','pauseSession','runtimeMode','mediaMode','publisherRefetch','serverUrl','redirectTerms','token']);const s=parse(data[KEY]);const legacy=data.pinHash;const save=()=>store.set({[KEY]:s});const state=()=>publicState(s,legacy,n);
  async function auth(p,kind='password'){
   if(s.retry>n)return false;
   let ok=false;if(s.password){const slot=kind==='recovery'?'recovery':'password';ok=await verify(p,s[slot],vault);if(ok&&s[slot].scheme!==BOUND){const existing=[s.password,s.recovery].some(v=>v.scheme===BOUND);s[slot]=await verifier(p,vault,!existing);}}else if(legacy&&inputOK(p)){ok=equal(hex(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(p))),legacy);}
   if(ok){s.failures=0;s.retry=0;}else{s.failures=Math.min(20,s.failures+1);s.retry=n+Math.min(300000,1000*2**Math.min(s.failures,8));}if(s.password||legacy)await save();return ok;
  }
  if(s.request&&!requestValid(s.request)){s.request=null;await save();}
  const active=!validPause(data);
  if(data.enabled===false&&active){await store.set({enabled:true,pauseUntil:null,pauseStarted:null,pauseMono:null,pauseSession:null});data.enabled=true;}
  const denied=()=>({ok:false,error:'كلمة المرور غير صحيحة أو يرجى الانتظار قبل المحاولة مجددًا.',...state()});
  if(m.action==='status')return {ok:true,...state(),enabled:data.enabled!==false,settings:{serverUrl:data.serverUrl||'http://127.0.0.1:8765',runtimeMode:data.runtimeMode==='local-ai'?'local-ai':'rules-only',mediaMode:data.mediaMode==='metadata'?'metadata':'strict',publisherRefetch:false,redirectTerms:Array.isArray(data.redirectTerms)?data.redirectTerms:[],hasToken:!!data.token}};
  if(m.action==='enroll'||m.action==='rotate'){
   if(!validPass(m.newPassword))return {ok:false,error:'اختر عبارة مرور من 14 إلى 256 حرفًا.'};
   if(m.action==='enroll'&&s.password)return {ok:false,error:'الحماية مفعلة مسبقًا.'};
   if(m.action==='rotate'&&!s.password)return {ok:false,error:'أنشئ كلمة المرور أولًا.'};
   if((s.password||legacy)&&!await auth(m.password,m.kind))return denied();
   const recovery=random(24);const existing=[s.password,s.recovery].some(v=>v?.scheme===BOUND);const password=await verifier(m.newPassword,vault,!existing);const recoveryVerifier=await verifier(recovery,vault,false);s.password=password;s.recovery=recoveryVerifier;s.request=null;s.failures=0;s.retry=0;await save();if(legacy)await store.remove('pinHash');return {ok:true,recovery,enrolled:true};
  }
  if(m.action==='beginDisable'){
   if(data.enabled===false)return {ok:true,disabled:true,...state()};
   if(!s.password)return {ok:false,error:'أنشئ كلمة مرور إدارة أولًا.'};
   if(!s.request||s.request.expires<=n||s.request.kind==='settings'||!Number.isFinite(s.request.started)||n<s.request.started){s.request={kind:'disable',started:n,mono:monotonic(),session,ready:n+WAIT,expires:n+WINDOW,stage:0};await save();let opened=false;try{await openVideo(video);opened=true;}catch{}return {ok:true,opened,...state()};}
   return {ok:true,opened:false,...state()};
  }
  if(m.action==='cancelDisable'){if(s.password){s.request=null;await save();}return {ok:true};}
  if(m.action==='enable'){await store.set({enabled:true,pauseUntil:null,pauseStarted:null,pauseMono:null,pauseSession:null});if(s.password){s.request=null;await save();}return {ok:true};}
  if(!s.password)return {ok:false,error:'أنشئ كلمة مرور إدارة أولًا.'};
  if(m.action==='reflectDisable'){
   const r=s.request;if(!r||r.kind!=='disable'||!Number.isFinite(r.started)||n<r.started||n<r.ready||monotonic()-r.mono<WAIT||n>=r.expires||m.phrase!==PHRASE)return {ok:false,error:'انتظر ثم اكتب عبارة التأكيد.',...state()};
   r.stage=1;await save();return {ok:true,...state()};
  }
  if(m.action==='confirmDisable'){
   if(!s.request||s.request.kind==='settings'||s.request.expires<=n||s.request.ready>n||monotonic()-s.request.mono<WAIT||!Number.isFinite(s.request.started)||n<s.request.started||s.request.stage!==1||m.confirm!==true)return {ok:false,error:'انتظر فترة المراجعة ثم أكد اختيارك.',...state()};
   if(!await auth(m.password,m.kind))return denied();if(!requestValid(s.request))return {ok:false,error:'انتهت المراجعة.'};s.request=null;const t=now();await store.set({[KEY]:s,enabled:false,pauseStarted:t,pauseUntil:t+PAUSE,pauseMono:monotonic(),pauseSession:session});return {ok:true,disabled:true};
  }
  if(m.action==='save'){
   const update=validateConfig(m.settings);
   // A mode downgrade or removal of optional rules is another protection-reduction path.
   // Do not store the proposed token or passphrase in the pending request.
   const weaker=(data.runtimeMode==='local-ai'&&update.runtimeMode==='rules-only')||
     (update.runtimeMode==='rules-only'&&update.mediaMode==='metadata'&&!(data.runtimeMode!=='local-ai'&&data.mediaMode==='metadata'))||
     (Array.isArray(data.redirectTerms)&&data.redirectTerms.some(t=>!update.redirectTerms.includes(t)))||
     (!!data.token&&((!!update.token&&update.token!==data.token)||(!!data.serverUrl&&update.serverUrl!==data.serverUrl)));
   if(weaker){
    const proposal=hex(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(update))));
    if(!s.request||s.request.kind!=='settings'||s.request.expires<=n||s.request.proposal!==proposal||!Number.isFinite(s.request.started)||n<s.request.started){s.request={kind:'settings',proposal,started:n,mono:monotonic(),session,ready:n+WAIT,expires:n+WINDOW};await save();try{await openVideo(video);}catch{}return {ok:false,error:'تغيير يقلل الحماية. راجع التذكيرات وانتظر ثم أعد الحفظ.',...state()};}
    if(s.request.ready>n||monotonic()-s.request.mono<WAIT||m.reflect!==true)return {ok:false,error:'انتظر فترة المراجعة قبل إعادة الحفظ.',...state()};
   }
   if(!await auth(m.password,m.kind))return denied();
   if(weaker){if(!requestValid(s.request))return {ok:false,error:'انتهت المراجعة.'};s.request=null;}
   // Allow deliberate administrator settings changes, but never accept enabled, locked list or video in this payload.
   await store.set({...update,[KEY]:s});return {ok:true};
  }
  return {ok:false,error:'طلب غير مدعوم.'};
 }
 return {validPause,remaining,handle(m){if(pending>=4)return Promise.resolve({ok:false,error:'طلبات كثيرة. حاول لاحقًا.'});pending++;const p=queue.catch(()=>{}).then(()=>run(m)).catch(()=>({ok:false,error:'تعذر تنفيذ إجراء الإدارة. راجع الاستعادة المصرح بها.'})).finally(()=>pending--);queue=p.then(()=>{},()=>{});return p;}};
}
root.GuardianAdmin=Object.freeze({create,validPass,validateConfig,WAIT,WINDOW,PAUSE,PHRASE});
})(globalThis);
