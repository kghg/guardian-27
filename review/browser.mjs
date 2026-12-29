// Disposable offline development probe. Never connect to an existing browser.
import {spawn} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
import {setTimeout as pause} from 'node:timers/promises';
const [chrome, profile, file] = process.argv.slice(2);
const cfg = JSON.parse(readFileSync(file));
const ext = resolve('extension');
const proc = spawn(chrome, ['--headless','--no-first-run','--disable-background-networking',
  '--user-data-dir='+profile, '--load-extension='+ext, '--disable-extensions-except='+ext,
  '--remote-debugging-pipe', 'about:blank'],{stdio:['ignore','ignore','inherit','pipe','pipe']});
let buf = "", id=0;
const pending=new Map();
proc.stdio[4].setEncoding('utf8').on('data', chunk=>{
  const parts=(buf+chunk).split('\0');
  buf=parts.pop();
  for (const p of parts) {
    const msg=JSON.parse(p);
    if (pending.has(msg.id)) pending.get(msg.id)(msg);
  }
});
function send(method,params={},sessionId) {
  return new Promise((ok,fail)=>{
    const n=++id;
    const timer=setTimeout(()=>fail(Error('Browser timeout '+method)),15000);
    pending.set(n,m=>{
      pending.delete(n);clearTimeout(timer);
      if(m.error)fail(Error(method));else ok(m.result);
    });
    proc.stdio[3].write(JSON.stringify({id:n,method,params,sessionId})+'\0');
  });
}
try {
  let worker;
  for(let i=0;i<80&&!worker;i++){
    const {targetInfos}=await send('Target.getTargets');
    worker=targetInfos.find(t=>t.type==='service_worker'&&t.url===cfg.allowed_origins[0]+'/background.js');
    if(!worker)await pause(200);
  }
  assert(worker,'Guardian worker unavailable');
  const {sessionId}=await send('Target.attachToTarget',{targetId:worker.targetId,flatten:true});
  async function evaluate(expression){
    const reply=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true},sessionId);
    if(reply.exceptionDetails)throw Error('Worker check failed');
    return reply.result.value;
  }
  const enabled=await evaluate('chrome.declarativeNetRequest.getEnabledRulesets()');
  const required=JSON.parse(readFileSync('extension/manifest.json')).declarative_net_request.rule_resources;
  assert.deepEqual(enabled.sort(),required.filter(r=>r.enabled).map(r=>r.id).sort());
  const prefix=JSON.stringify('http://127.0.0.1:'+cfg.port)+','+JSON.stringify(cfg.token);
  const terms = [...new Set(JSON.parse(readFileSync('policy/source_records.json','utf8')).map(r=>r.term))];
  assert.equal(terms.length,919);
  const report = await evaluate('[GuardianLockedData.record_count,GuardianLockedData.terms.length,GuardianLockedData.terms.filter(q=>GuardianCombinedSearch.matches(q)).length,GuardianLockedData.terms.filter(q=>GuardianCombinedSearch.additional(q)).length]');
  assert.deepEqual(report,[2348,919,919,160]);
  let blocked=0;
  for(let i=0;i<terms.length;i+=16) {
    const body = JSON.stringify({kind:'query',texts:terms.slice(i,i+16)});
    blocked+=await evaluate('GuardianIPC.request('+prefix+',"/check/text",'+body+').then(x=>x.results.filter(r=>r.decision==="block" && r.reasons.includes("mandatory-search")).length)');
  }
  assert.equal(blocked,919);
  console.log('PASS Chromium required 919/919 and encrypted Python required 919/919, supplement 160/919');
  for (const [text,decision] of [['weather forecast','allow'],['توقعات الطقس','allow'],['violet marker','block']]){
    const result=await evaluate('GuardianIPC.request('+prefix+',"/check/text",'+
      JSON.stringify({kind:'query',text})+').then(x=>x.decision)');
    assert.equal(result,decision);
  }
  assert.equal(await evaluate('GuardianIPC.request('+prefix+',"/check/image",new Uint8Array([0]),true).then(x=>x.decision,()=>"unavailable") .then(x=>x!=="allow")'),true);
  if(cfg.protection_profile==='local-ai'){
    const image=Array.from(Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAIAAAAlC+aJAAAAYElEQVR4nO3PQQ0AIBDAsAP/nkEEj4ZkVbCtmTM/2zrgVQNaA1oDWgNaA1oDWgNaA1oDWgNaA1oDWgNaA1oDWgNaA1oDWgNaA1oDWgNaA1oDWgNaA1oDWgNaA1oDWgPaBVCHAX/y3CvgAAAAAElFTkSuQmCC','base64'));
    const neutral=await evaluate('GuardianIPC.request('+prefix+',"/check/image",new Uint8Array('+JSON.stringify(image)+'),true).then(x=>[x.decision,Boolean(x.render_data),String(x.reasons?.[0]||"").replace(/[^a-z-]/g,"").slice(0,40)])');
    console.log('PNG verdict',neutral); assert.deepEqual(neutral.slice(0,2),['allow',true]);
    console.log('PASS hybrid encrypted PNG and render data');
  }
  console.log('Browser worker, enabled rulesets, encrypted decisions and invalid media passed');
} finally {
  proc.kill('SIGTERM');
}
