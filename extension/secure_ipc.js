/* Versioned authenticated encrypted loopback channel. No cloud endpoint. */
(function(root){'use strict';
const enc=new TextEncoder(),dec=new TextDecoder('utf-8',{fatal:true});
const cat=(...a)=>{const r=new Uint8Array(a.reduce((n,v)=>n+v.length,0));let off=0;for(const v of a){r.set(v,off);off+=v.length;}return r;};
let cachedSessionKey,cachedKeys;
const sessions=new Map();
async function keys(token,session){if(typeof token!=='string'||token.length<32||token.length>256||/[^\x21-\x7e]/.test(token))throw Error('installation secret');const key=session+"\0"+token;if(cachedSessionKey===key&&cachedKeys)return cachedKeys;
 const p=Promise.all(['request','response'].map(async dir=>crypto.subtle.importKey('raw',await crypto.subtle.digest('SHA-256',enc.encode('guardian-ipc-v2:'+dir+'-key\0'+session+'\0'+token)),{name:'AES-GCM'},false,[dir==='request'?'encrypt':'decrypt'])));cachedSessionKey=key;cachedKeys=p;return p;}
function endpoint(s){const u=new URL(s);if(u.protocol!=='http:'||u.hostname!=='127.0.0.1'||u.username||u.password||u.pathname!=='/'||u.search||u.hash)throw Error('local endpoint');return u.origin;}
async function readLimited(response, limit) {
  if (!response.ok || !response.body) throw Error('IPC response');
  const declared = response.headers.get('content-length');
  if (declared !== null && (!/^[0-9]{1,9}$/.test(declared) || Number(declared) > limit)) {
    void response.body.cancel().catch(() => {});
    throw Error('response budget');
  }
  const reader = response.body.getReader();
  let data = new Uint8Array(Math.min(limit, 4096)), size = 0, chunks = 0;
  try {
    while (true) {
      const {done, value} = await reader.read();
      if (done) break;
      if (++chunks > 65536 || !(value instanceof Uint8Array) || value.length > limit - size) throw Error('response budget');
      const required = size + value.length;
      if (required > data.length) {
        const next = new Uint8Array(Math.min(limit, Math.max(required, data.length * 2)));
        next.set(data.subarray(0, size));
        data = next;
      }
      data.set(value, size);
      size = required;
    }
    if (declared !== null && Number(declared) !== size) throw Error('response length');
    return data.subarray(0, size);
  } finally {
    // Abort/error cleanup must not block the caller waiting for a malicious stream.
    void reader.cancel().catch(() => {});
  }
}
async function sessionFor(base){
 const origin=endpoint(base);
 if(!sessions.has(origin)){
  if(sessions.size>=8)sessions.clear();
  const pending=(async()=>{
   const r=await fetch(origin+'/health',{credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store',signal:AbortSignal.timeout(3000)});
   const session=JSON.parse(dec.decode(await readLimited(r,1024))).ipc_session;
   if(typeof session!=='string'||!/^[0-9a-f]{64}$/.test(session))throw Error('IPC session');
   return session;
  })();sessions.set(origin,pending);pending.catch(()=>{if(sessions.get(origin)===pending)sessions.delete(origin);});
 }
 return sessions.get(origin);
}
async function request(base,token,path,body,binary=false,retry=true){
 if(!/^\/(?:health|capabilities|metrics|events|heartbeat|check\/(?:text|url|image|video|audio|temporal|search-redirect))$/.test(path))throw Error('route');
 const session=await sessionFor(base);const [send,receive]=await keys(token,session),nonce=crypto.getRandomValues(new Uint8Array(12));const raw=body===undefined?new Uint8Array():binary?new Uint8Array(body):enc.encode(JSON.stringify(body));if(raw.length>12*1024*1024)throw Error('request size');
 const plain=cat(enc.encode(path+'\n'+Math.floor(Date.now()/1000)+'\n'),raw);const wire=cat(nonce,new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv:nonce,additionalData:enc.encode('guardian-ipc-v2:request')},send,plain)));
 const r=await fetch(endpoint(base)+'/ipc/v2',{method:'POST',credentials:'omit',referrerPolicy:'no-referrer',headers:{'Content-Type':'application/octet-stream'},body:wire,signal:AbortSignal.timeout(['/check/video','/check/audio'].includes(path)?27000:7000),redirect:'error',cache:'no-store'});
 if(r.status===401&&retry){void r.body?.cancel().catch(()=>{});const origin=endpoint(base);const cached=sessions.get(origin);if(cached&&await cached.catch(()=>null)===session&&sessions.get(origin)===cached)sessions.delete(origin);return request(base,token,path,body,binary,false);}
 const data=await readLimited(r,24*1024*1024);if(data.length<29)throw Error('response');
 const plainResponse=await crypto.subtle.decrypt({name:'AES-GCM',iv:data.slice(0,12),additionalData:cat(enc.encode('guardian-ipc-v2:response\0'),nonce)},receive,data.slice(12));return JSON.parse(dec.decode(plainResponse));
}
root.GuardianIPC=Object.freeze({request,endpoint});
})(globalThis);
