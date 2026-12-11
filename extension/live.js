(() => {
"use strict";
const L=GuardianLive,$=id=>document.getElementById(id),video=$("video");
let generation=0,uri=null,controller=null,playbackCancel=null;
function status(t){$("status").textContent=t;}
function stop(t){generation++;controller?.abort();controller=null;playbackCancel?.();playbackCancel=null;
 video.pause();video.removeAttribute("src");video.load();if(uri)URL.revokeObjectURL(uri);uri=null;
 $("start").disabled=false;if(t)status(t);}
function valid(id){if(id!==generation)throw Error("cancelled");}
function ask(message){return new Promise((resolve,reject)=>{
 let timer=setTimeout(()=>reject(Error("broker timeout")),message.type==="guardianLiveStatus"?8000:34000);
 try{chrome.runtime.sendMessage(message,r=>{clearTimeout(timer);if(chrome.runtime.lastError||!r)reject(Error("broker"));else resolve(r);});}catch(e){clearTimeout(timer);reject(e);}
});}
async function health(policy,id){const r=await ask({type:"guardianLiveStatus"});valid(id);
 if(r.decision!=="allow"||typeof r.policy_id!=="string"||(policy!==null&&policy!==r.policy_id))throw Error("policy");return r.policy_id;}
async function fetchBytes(url,limit,id){
 valid(id);const c=new AbortController();controller=c;const timer=setTimeout(()=>c.abort(),5000);
 try{const r=await fetch(url,{credentials:"omit",referrerPolicy:"no-referrer",redirect:"error",cache:"no-store",signal:c.signal});
 const bytes=await L.bounded(r,limit);valid(id);return bytes;}finally{clearTimeout(timer);if(controller===c)controller=null;}
}
function asData(bytes,mime){return new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(r.result);r.onerror=()=>reject(Error("data"));r.readAsDataURL(new Blob([bytes],{type:mime}));});}
function waitPlayback(bytes,id,policy){
 valid(id);
 return new Promise((resolve,reject)=>{
 let checking=false,done=false;
 const cleanup=()=>{clearTimeout(deadline);clearInterval(heartbeat);video.removeEventListener("ended",ended);video.removeEventListener("error",error);playbackCancel=null;};
 const finish=(err)=>{if(done)return;done=true;cleanup();video.pause();video.removeAttribute("src");video.load();if(uri)URL.revokeObjectURL(uri);uri=null;err?reject(err):resolve();};
 const ended=()=>finish(),error=()=>finish(Error("playback"));
 const deadline=setTimeout(()=>finish(Error("playback timeout")),45000);
 const heartbeat=setInterval(async()=>{if(checking||done)return;checking=true;try{await health(policy,id);}catch(e){finish(e);}finally{checking=false;}},2000);
 playbackCancel=()=>finish(Error("cancelled"));
 video.addEventListener("ended",ended);video.addEventListener("error",error);
 uri=URL.createObjectURL(new Blob([bytes],{type:"video/webm"}));video.src=uri;
 video.play().catch(()=>{if(id===generation&&!done)status("المقطع مفحوص؛ اضغط تشغيل خلال المهلة.");});
 });
}
async function run(){
 stop();const id=generation; $("start").disabled=true;
 try{
 const base=L.endpoint($("source").value.trim());const start=performance.now(),state={session:null,next:null,last:null};let policy=await health(null,id),emptySince=performance.now();
 while(performance.now()-start<7200000){
  valid(id);status("انتظار المقطع التالي وفحصه...");
  const raw=await fetchBytes(base.href,L.MAX_INDEX,id);
  const m=L.manifest(JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw))),row=L.select(m,state);
  if(!row){if(m.ended){stop("انتهى البث المفحوص.");return;}if(performance.now()-emptySince>30000)throw Error("stalled");await new Promise(r=>setTimeout(r,1000));continue;}
  const bytes=await fetchBytes(L.segmentURL(base,row),L.MAX_BYTES,id);
  if(await L.digest(bytes)!==row.sha256)throw Error("digest");valid(id);
  const src=await asData(bytes,row.mime);valid(id);
  const result=await ask({type:"guardianLiveSegment",src});valid(id);
  const canonical=L.approved(result,policy);await health(policy,id);valid(id);
  status("عرض المقطع المفحوص "+row.sequence+" فقط.");
  await waitPlayback(canonical,id,policy);valid(id);state.last=row;state.next=row.sequence+1;emptySince=performance.now();
 }
 throw Error("session deadline");
 }catch(e){if(id===generation)stop("توقف البث: فشل الفحص أو المصدر أو المهلة. لم يُعرض المقطع غير المعتمد.");}
}
$("start").addEventListener("click",run);$("stop").addEventListener("click",()=>stop("تم الإيقاف."));
chrome.storage.onChanged.addListener(()=>stop("تغيرت الإعدادات؛ أعد بدء الفحص."));
window.addEventListener("pagehide",()=>stop());
})();
