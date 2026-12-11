const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const event={addListener(){}};let calls=[],release;
const chrome={storage:{local:{get:async()=>({}),setAccessLevel:async()=>{}},onChanged:event},runtime:{onMessage:event},webNavigation:{onCommitted:event,onHistoryStateUpdated:event},tabs:{onRemoved:event},alarms:{create(){},onAlarm:event}};
const context=vm.createContext({chrome,URL,Uint8Array,AbortSignal,setTimeout,clearTimeout,GuardianIPC:{request:async(base,token,path,body)=>{calls.push(body);if(release)await release;return {policy_id:'test-policy',results:body.texts.map(text=>({decision:text==='blocked'?'block':'allow'}))};}}});
vm.runInContext(fs.readFileSync('extension/background.js','utf8'),context);
(async()=>{
 const run=src=>vm.runInContext(src,context);
 let results=await run("Promise.all(Array.from({length:12},(_,i)=>queueText(i===3?'blocked':'neutral '+i,'post',DEFAULTS,epoch)))");
 assert.equal(calls.length,1);assert.equal(calls[0].texts.length,12);assert.equal(results[3].decision,'block');assert.equal(results[4].decision,'allow');
 let resolve;release=new Promise(r=>resolve=r);const old=run("queueText('neutral','post',DEFAULTS,epoch)");while(calls.length<2)await new Promise(r=>setTimeout(r,1));run('epoch++');resolve();assert.equal((await old).decision,'unknown');
 console.log('PASS 12 texts / 1 encrypted broker call, stale batch rejected (mock IPC)');
})().catch(e=>{console.error(e);process.exitCode=1});
