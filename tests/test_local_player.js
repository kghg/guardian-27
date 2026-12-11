/* Simulated DOM, actual WebCrypto and Blob. Not a file:// browser navigation. */
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict'),{webcrypto,createHash}=require('node:crypto');
const source=fs.readFileSync('local_player.py','utf8').split("JS=r'''\n")[1].split("\n'''\n")[0];
const good=new Uint8Array([1,2,3]),bad=new Uint8Array([4,5,6]);const hash=createHash('sha256').update(good).digest('hex');
function el(){return {events:{},src:'',disabled:false,textContent:'',addEventListener(n,f){this.events[n]=f},pause(){},load(){},removeAttribute(n){this[n]=''},async play(){}};}
const elements=Object.fromEntries(['video','summary','files','next','status','start','stop'].map(x=>[x,el()]));let blobs=0,revoked=0;
const ctx=vm.createContext({document:{getElementById:x=>elements[x]},window:{addEventListener(){}},crypto:webcrypto,Uint8Array,Blob,URL:{createObjectURL(){blobs++;return 'blob:approved'},revokeObjectURL(){revoked++}},manifest:{status:'complete',clips:[{name:'clip-000000.webm',sha256:hash}]}});vm.runInContext(source,ctx);
function select(b){elements.files.files=[{name:'clip-000000.webm',size:b.length,arrayBuffer:async()=>b.buffer}];elements.files.events.change();}
(async()=>{select(good);await elements.start.events.click();assert.equal(elements.video.src,'blob:approved');elements.stop.events.click();assert.equal(elements.video.src,'');assert.equal(revoked,1);select(bad);await elements.start.events.click();assert.equal(elements.video.src,'');assert.equal(blobs,1);assert(elements.status.textContent.includes('تعذر التحقق'));console.log('PASS simulated DOM, real SHA-256, approved bytes only, tamper rejected, stop');})().catch(e=>{console.error(e);process.exitCode=1});
