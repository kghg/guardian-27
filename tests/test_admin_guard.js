const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),{webcrypto}=require('node:crypto');
const ctx=vm.createContext({crypto:webcrypto,TextEncoder,Uint8Array,URL});vm.runInContext(fs.readFileSync('extension/admin_guard.js','utf8'),ctx);
const A=ctx.GuardianAdmin;let now=1000000,shift=0,data={enabled:true,token:'local-test-token'},opened=[];
const store={async get(keys){return Object.fromEntries(keys.map(k=>[k,structuredClone(data[k])]));},async set(v){Object.assign(data,structuredClone(v));},async remove(k){delete data[k];}};
let deviceKey;const vault={async get(create){if(!deviceKey&&create)deviceKey=await webcrypto.subtle.generateKey({name:"HMAC",hash:"SHA-256",length:256},false,["sign"]);if(!deviceKey)throw Error("key missing");return deviceKey;}};
const make=()=>A.create({store,vault,openVideo:async u=>opened.push(u),video:'https://www.youtube.com/shorts/HLHFiUS-UGM',now:()=>now,monotonic:()=>now+shift});let a=make();const pass='example test phrase 53148',next='another test phrase 88291';
const settings={serverUrl:'http://127.0.0.1:8765',runtimeMode:'rules-only',mediaMode:'strict',token:'',redirectTerms:[],publisherRefetch:true,enabled:false,redirectVideo:'https://evil.invalid/'};
(async()=>{
assert.equal((await a.handle({action:'save',settings,password:pass})).ok,false);
assert.equal((await a.handle({action:'enroll',newPassword:'123456'})).ok,false);
const r=await a.handle({action:'enroll',newPassword:pass});assert(r.ok);assert.match(r.recovery,/^[0-9a-f]{48}$/);assert(!JSON.stringify(data).includes(pass));assert(!JSON.stringify(data).includes(r.recovery));assert.equal(data.gdAdminV11.password.iterations,600000);assert.notEqual(data.gdAdminV11.password.salt,data.gdAdminV11.recovery.salt);
const status=await a.handle({action:'status'});assert(!JSON.stringify(status).includes('digest'));assert(!JSON.stringify(status).includes('local-test-token'));assert.equal(status.enrolled,true);
assert.equal((await a.handle({action:'save',settings,password:'wrong'})).ok,false);assert(data.gdAdminV11.retry>now);assert.equal((await a.handle({action:'save',settings,password:pass})).ok,false);now=data.gdAdminV11.retry+1;
assert.equal((await a.handle({action:'save',settings:{...settings,serverUrl:'https://evil.invalid/'},password:pass})).ok,false);
assert.equal((await a.handle({action:'save',settings,password:pass})).ok,true);assert.equal(data.enabled,true);assert.equal(data.redirectVideo,undefined);assert.equal(data.publisherRefetch,false);assert.equal(data.token,'local-test-token');
assert.equal((await a.handle({action:'beginDisable'})).opened,true);assert.deepEqual(opened,['https://www.youtube.com/shorts/HLHFiUS-UGM']);assert.equal(data.enabled,true);a=make();const repeat=await a.handle({action:'beginDisable'});assert.equal(repeat.opened,true); // restart discards unfinished review, cannot shorten wait
assert(repeat.reminders.length>=4);assert(repeat.waitMs>0);assert.equal((await a.handle({action:'confirmDisable',password:pass,confirm:true})).ok,false);
now+=A.WAIT+1;assert.equal((await a.handle({action:'confirmDisable',password:pass,confirm:true})).ok,false);assert.equal((await a.handle({action:'reflectDisable',phrase:A.PHRASE})).ok,true);assert.equal((await a.handle({action:'confirmDisable',password:pass,confirm:false})).ok,false);assert.equal((await a.handle({action:'confirmDisable',password:pass,confirm:true})).ok,true);assert.equal(data.enabled,false);assert(a.validPause(data));shift+=60000;assert(!a.validPause(data));shift=0;now+=A.PAUSE+1;assert.equal((await a.handle({action:'status'})).enabled,true);assert.equal(data.enabled,true);
await a.handle({action:'enable'});assert.equal(data.enabled,true);await a.handle({action:'beginDisable'});await a.handle({action:'cancelDisable'});now+=A.WAIT+1;assert.equal((await a.handle({action:'confirmDisable',password:pass,confirm:true})).ok,false);
const rotated=await a.handle({action:'rotate',kind:'recovery',password:r.recovery,newPassword:next});assert(rotated.ok);assert.notEqual(rotated.recovery,r.recovery);assert.equal((await a.handle({action:'save',kind:'recovery',password:r.recovery,settings})).ok,false);now=data.gdAdminV11.retry+1;assert.equal((await a.handle({action:'save',password:next,settings})).ok,true);
// Weakening settings requires its own cooldown; cannot reuse it as a disable request.
const downgrade={...settings,mediaMode:'metadata'};
const weak=await a.handle({action:'save',settings:downgrade,password:next,reflect:true});assert.equal(weak.ok,false);assert.equal(weak.pendingKind,'settings');assert.equal(data.mediaMode,'strict');
assert.equal((await a.handle({action:'confirmDisable',password:next,confirm:true})).ok,false);
assert.equal((await a.handle({action:'save',settings:downgrade,password:next,reflect:true})).ok,false);now+=A.WAIT+1;
assert.equal((await a.handle({action:'save',settings:downgrade,password:next,reflect:true})).ok,true);assert.equal(data.mediaMode,'metadata');assert.equal(data.enabled,true);
assert.equal((await a.handle({action:'save',settings,password:next})).ok,true);assert.equal(data.mediaMode,'strict');
// Expired requests cannot authorize a later disable.
await a.handle({action:'beginDisable'});now+=A.WINDOW+1;assert.equal((await a.handle({action:'confirmDisable',password:next,confirm:true})).ok,false);
// Legacy PIN upgrade is gated by existing PIN and throttled. No plaintext or SHA-only verifier retained.
data={pinHash:Buffer.from(await webcrypto.subtle.digest('SHA-256',new TextEncoder().encode('123456'))).toString('hex')};a=make();assert.equal((await a.handle({action:'enroll',newPassword:pass,password:'bad'})).ok,false);assert(data.gdAdminV11.retry>now);now=data.gdAdminV11.retry+1;assert.equal((await a.handle({action:'enroll',newPassword:pass,password:'123456'})).ok,true);assert.equal(data.pinHash,undefined);
assert.equal(data.gdAdminV11.password.scheme,'PBKDF2-SHA256-HMAC-DEVICE-v2');assert.equal(deviceKey.extractable,false);
const savedKey=deviceKey;deviceKey=undefined;a=make();assert.equal((await a.handle({action:'save',settings,password:pass})).ok,false);assert.equal(deviceKey,undefined);deviceKey=savedKey;
console.log('PASS enrollment, salted PBKDF2, no plaintext, rate limits, recovery, config authorization, fixed video, cooldown, cancellation, expiry, re-enable, legacy migration');
})().catch(e=>{console.error(e);process.exitCode=1});
