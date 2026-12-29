// Disposable offline development probe. Never connect to an existing browser.
import {spawn} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
import {setTimeout as pause} from 'node:timers/promises';
const [chrome, profile, file] = process.argv.slice(2);
import http from 'node:http';
import {createHash} from 'node:crypto';
const ext = resolve(file);
const proc = spawn(chrome, ['--headless','--no-first-run','--disable-background-networking',
  '--user-data-dir='+profile, '--load-extension='+ext, '--disable-extensions-except='+ext,
  '--remote-debugging-pipe', 'about:blank'],{stdio:['ignore','ignore','inherit','pipe','pipe']});
let buf = '', id=0;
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
let arrivals=0;
const server = http.createServer((req,res)=>{
  if(req.url.startsWith('/?q='))arrivals++;
  res.setHeader('Content-Type','text/html');
  res.end('<title>Neutral fixture</title>');
});
try {
  await new Promise(ok=>server.listen(0,'127.0.0.1',ok));
  const url='http://127.0.0.1:'+server.address().port+'/';
  const ident=createHash('sha256').update(ext).digest('hex').slice(0,32).replace(/./g,c=>String.fromCharCode(97+parseInt(c,16)));
  const {targetId}=await send('Target.createTarget',{url:'about:blank'});
  const {sessionId}=await send('Target.attachToTarget',{targetId,flatten:true});
  async function read(expression) {
    const {result}=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true},sessionId);
    return result?.value;
  }
  await pause(1200);
  await send('Page.navigate',{url:'chrome-extension://'+ident+'/manifest.json'},sessionId);
  await pause(1000);
  const list=await read('chrome.declarativeNetRequest.getEnabledRulesets()');
  assert.equal(list?.length,13,'Expected thirteen rulesets');
  for(const [query,blocked] of [['weather forecast',false],['adult videos',true],['الطقس',false],['أفلام للكبار',true]]){
    const test=url+'?q='+encodeURIComponent(query);
    const before=arrivals;
    const response=await send('Page.navigate',{url:test},sessionId);
    await pause(750);
    assert.equal(arrivals-before,blocked?0:1);
    if(blocked)assert.equal(response.errorText,'net::ERR_BLOCKED_BY_CLIENT');
    if(!blocked)assert.equal(await read('document.title'),'Neutral fixture');
  }
  console.log('PASS thirteen enabled layers and four synthetic local navigations');
  await send('Page.navigate',{url},sessionId);
  await pause(800);
  assert.equal(await read(`(()=>{
    const f=document.createElement('form');
    f.setAttribute('role','search');
    const input=document.createElement('input');
    input.type='search';input.name='q';input.value='adult movies';
    f.append(input);
    f.onsubmit=e=>{e.preventDefault();window.testSubmitted=true};
    document.body.append(f);input.focus();
    return document.activeElement===input;
  })()`),true);
  await pause(200);
  assert.equal(await read('location.href'),url);
  await send('Input.dispatchKeyEvent',{type:'rawKeyDown',key:'Enter',code:'Enter',windowsVirtualKeyCode:13},sessionId);
  await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Enter',code:'Enter',windowsVirtualKeyCode:13},sessionId);
  await pause(1300);
  assert.equal(await read('location.href'),'chrome-extension://'+ident+'/blocked.html');
  console.log('PASS actual trusted Enter and local interstitial');
} finally {
  server.close();
  proc.kill('SIGTERM');
}
