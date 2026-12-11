/* Actual WebCrypto, synthetic HTTP fixture. The 401 cleanup must not block retry. */
const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm'), path=require('node:path');
const crypto=require('node:crypto').webcrypto;
const code=fs.readFileSync(path.join(__dirname,'../extension/secure_ipc.js'),'utf8');
test('retry progresses even when cancellation never settles',async()=>{
 const token='fixture-only-secret-01234567890123456789';
 let health=0,posts=0,cancels=0;
 const enc=new TextEncoder();
 const fetch=async(url,opts)=>{
   if(url.endsWith('/health')){
     health++;
     return new Response(JSON.stringify({ipc_session:String(health).repeat(64)}),{status:200});
   }
   posts++;
   if(posts===1)return {status:401,body:{cancel(){cancels++;return new Promise(()=>{});}}};
   const session='2'.repeat(64);
   const key=await crypto.subtle.importKey('raw',await crypto.subtle.digest('SHA-256',enc.encode('guardian-ipc-v2:response-key\0'+session+'\0'+token)),{name:'AES-GCM'},false,['encrypt']);
   const iv=crypto.getRandomValues(new Uint8Array(12));
   const prefix=enc.encode('guardian-ipc-v2:response\0');
   const aad=new Uint8Array(prefix.length+12);aad.set(prefix);aad.set(opts.body.slice(0,12),prefix.length);
   const cipher=new Uint8Array(await crypto.subtle.encrypt({name:'AES-GCM',iv,additionalData:aad},key,enc.encode('{"ok":true}')));
   const data=new Uint8Array(12+cipher.length);data.set(iv);data.set(cipher,12);
   return new Response(data,{status:200});
 };
 const ctx=vm.createContext({TextEncoder,TextDecoder,Uint8Array,URL,crypto,fetch,AbortSignal});
 vm.runInContext(code,ctx);
 let timeout;
 try{
  const result=await Promise.race([ctx.GuardianIPC.request('http://127.0.0.1:8710',token,'/health'),new Promise((_,reject)=>{timeout=setTimeout(()=>reject(Error('retry blocked')),1500);})]);
  assert.equal(result.ok,true);
  assert.equal(health,2);assert.equal(posts,2);assert.equal(cancels,1);
 }finally{clearTimeout(timeout);}
});
