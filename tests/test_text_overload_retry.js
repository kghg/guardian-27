const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const event={addListener(){}};let calls=[],release;
const chrome={storage:{local:{get:async()=>({}),setAccessLevel:async()=>{}},onChanged:event},runtime:{onMessage:event},webNavigation:{onCommitted:event,onHistoryStateUpdated:event},tabs:{onRemoved:event},alarms:{create(){},onAlarm:event}};
const context=vm.createContext({chrome,URL,Uint8Array,AbortSignal,setTimeout,clearTimeout,GuardianIPC:{request:async(base,token,path,body)=>{calls.push(body);if(release)await release;return {policy_id:'test-policy',results:body.texts.map(text=>({decision:text==='blocked'?'block':'allow'}))};}}});
vm.runInContext(fs.readFileSync('extension/background.js','utf8'),context);
(async()=>{
 const run=src=>vm.runInContext(src,context);
 context.GuardianIPC.request=async()=>{throw Error('http 503')};
 let r=await run("queueText('neutral','post',DEFAULTS,epoch)");
 assert.equal(r.decision,'unknown');assert.equal(r.retryable,true,'overload/unreachable must be retryable, not a sticky unknown');
 context.GuardianIPC.request=async(b,t,p,body)=>({policy_id:'test-policy',results:body.texts.map(x=>({decision:x==='blocked'?'block':'allow'}))});
 r=await run("queueText('neutral','post',DEFAULTS,epoch)");assert.equal(r.decision,'allow');
 r=await run("queueText('blocked','post',DEFAULTS,epoch)");assert.equal(r.decision,'block');
 console.log('PASS transient server failure is retryable; normal decisions unchanged (mock IPC)');
})().catch(e=>{console.error(e);process.exitCode=1});
