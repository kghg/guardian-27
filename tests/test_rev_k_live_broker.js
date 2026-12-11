const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const ev={addListener(){}};let listener, enabled=[],calls=[];
const chrome={storage:{local:{get:async()=>({runtimeMode:"local-ai",enabled:true}),setAccessLevel:async()=>{}},onChanged:ev},
 runtime:{id:"fixture",getURL:p=>"chrome-extension://fixture/"+p,onMessage:{addListener:f=>listener=f},onInstalled:ev,onStartup:ev},
 tabs:{onRemoved:ev,query:async()=>[]},webNavigation:{onCommitted:ev,onHistoryStateUpdated:ev},alarms:{create(){},onAlarm:ev},
 declarativeNetRequest:{updateEnabledRulesets:async({enableRulesetIds})=>{enabled=[...new Set([...enabled,...enableRulesetIds])]},getEnabledRulesets:async()=>enabled}};
let policy="rev1";
const ctx=vm.createContext({URL,Uint8Array,AbortSignal,chrome,setTimeout,clearTimeout,fetch:async()=>new Response(new Uint8Array([26,69,223,163]))});
ctx.GuardianIPC={request:async(_base,_token,path)=>{calls.push(path);return path==="/health"?{policy_id:policy}:{decision:"allow",policy_id:policy,render_data:"data:video/webm;base64,GkXfow==",frames:1,coverage:"all-decoded-frames",audio:"absent"}}};
vm.runInContext(fs.readFileSync("extension/background.js","utf8"),ctx);
(async()=>{
 await new Promise(r=>setImmediate(r));
 assert(enabled.includes("guardian_seed"));assert(enabled.includes("adult_expansion_candidate"));
 const send=(msg,sender)=>new Promise(resolve=>assert.equal(listener(msg,sender,resolve),true));
 const live={id:"fixture",url:"chrome-extension://fixture/live.html"};
 assert.equal(listener({type:"guardianLiveStatus"},{id:"fixture",url:"https://example.invalid",tab:{id:1}},()=>assert.fail()),false);
 assert.equal(listener({type:"guardianLiveSegment"},{id:"other",url:live.url},()=>assert.fail()),false);
 assert.equal((await send({type:"guardianLiveStatus"},live)).policy_id,"rev1");
 const good=await send({type:"guardianLiveSegment",src:"data:video/webm;base64,GkXfow=="},live);assert.equal(good.decision,"allow");assert.equal(good.policy_id,"rev1");
 assert.equal((await send({type:"guardianLiveSegment",src:"https://example.invalid/raw.webm"},live)).decision,"unknown");
 policy="rev2";assert.equal((await send({type:"guardianLiveStatus"},live)).decision,"unknown");
 assert.deepEqual(calls,["/health","/check/video","/health"]);
 console.log("PASS live broker sender, exact local data, policy revision and requested DNR reconciliation (mock APIs)");
})().catch(e=>{console.error(e);process.exitCode=1});
