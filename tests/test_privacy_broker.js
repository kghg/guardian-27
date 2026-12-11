// Test actual broker functions with mocked browser APIs and fetch. No network traffic.
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
let calls=[];const event={addListener(){}};let ctx=vm.createContext({URL,Uint8Array,AbortSignal,fetch:async(u,o)=>{calls.push([u,o]);return {ok:true,headers:{get(){return '1'}},body:{getReader(){let n=0;return {async read(){return n++?{done:true}:{done:false,value:new Uint8Array([1])}},async cancel(){}}}},async json(){return {decision:'block',policy_id:'test'}}}},chrome:{storage:{local:{setAccessLevel:async()=>{},get:async()=>({})},onChanged:event},runtime:{onMessage:event},webNavigation:{onCommitted:event,onHistoryStateUpdated:event},tabs:{onRemoved:event},alarms:{create(){},onAlarm:event}}});
ctx.GuardianIPC={request:async (base,token,path,body)=>{calls.push([base+path,{}]);return {decision:'block',policy_id:'test'};}};
vm.runInContext(fs.readFileSync('extension/background.js','utf8'),ctx);
(async()=>{
const run=s=>vm.runInContext(s,ctx);
assert.equal(await run('checkMedia("https://i.redd.it/fixture.png",DEFAULTS).then(x=>x.decision)'),'unknown');assert.equal(calls.length,0);
assert.equal(await run('checkMedia("https://untrusted.invalid/image.png",{...DEFAULTS,publisherRefetch:true}).then(x=>x.decision)'),'unknown');assert.equal(calls.length,0);
assert.equal(await run('checkMedia("https://i.redd.it/fixture.png",{...DEFAULTS,publisherRefetch:true}).then(x=>x.decision)'),'unknown');assert.equal(calls.length,0);
assert.throws(()=>run('endpoint("https://example.invalid")'));assert.throws(()=>run('endpoint("http://127.0.0.1@evil.invalid")'));
calls=[];await run('checkMedia("data:image/png;base64,AA==",DEFAULTS)');assert.equal(calls.length,2);assert.ok(calls[0][0].startsWith('data:'));assert.ok(calls[1][0].startsWith('http://127.0.0.1:'));
console.log('PASS: broker denies ALL external media refetch even if stale settings opt in; local endpoint; data URL; no credentials/referrer');
})().catch(e=>{console.error(e);process.exitCode=1});
