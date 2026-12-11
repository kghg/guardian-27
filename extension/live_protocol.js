/* Restricted loopback segmented live protocol. No website or DRM interception. */
(function(root){
"use strict";
const MAX_BYTES=4*1024*1024, MAX_INDEX=16384, MAX_WINDOW=16;
function endpoint(input){
 const u=new URL(input);
 if(u.protocol!=="http:"||u.hostname!=="127.0.0.1"||!u.port||u.username||u.password||u.pathname!=="/live.json"||u.search||u.hash)throw Error("loopback manifest required");
 return u;
}
function manifest(v){
 if(!v||Object.getPrototypeOf(v)!==Object.prototype||Object.keys(v).sort().join()!=="ended,segments,session,version"||
 v.version!==1||typeof v.ended!=="boolean"||typeof v.session!=="string"||!/^[a-f0-9]{32}$/.test(v.session)||
 !Array.isArray(v.segments)||v.segments.length>MAX_WINDOW)throw Error("manifest");
 let prior=-1;
 for(const row of v.segments){
  if(!row||Object.keys(row).sort().join()!=="mime,sequence,sha256"||!Number.isSafeInteger(row.sequence)||row.sequence<0||row.sequence>=18000||
  (prior!==-1&&row.sequence!==prior+1)||!["video/mp4","video/webm"].includes(row.mime)||typeof row.sha256!=="string"||!/^[a-f0-9]{64}$/.test(row.sha256))throw Error("segment");
  prior=row.sequence;
 }
 return v;
}
function select(v,state){
 if(state.session!==null&&v.session!==state.session)throw Error("source changed");
 if(state.session===null){state.session=v.session;if(v.segments.length)state.next=v.segments[0].sequence;}
 if(state.next===null&&v.segments.length)state.next=v.segments[0].sequence;
 if(state.last){const old=v.segments.find(x=>x.sequence===state.last.sequence);if(old&&(old.sha256!==state.last.sha256||old.mime!==state.last.mime))throw Error("source rewrite");}
 if(v.segments.length&&state.next!==null&&v.segments[0].sequence>state.next)throw Error("gap");
 const row=v.segments.find(x=>x.sequence===state.next);
 if(!row&&v.ended&&v.segments.some(x=>x.sequence>=state.next))throw Error("gap");
 return row||null;
}
function segmentURL(base,row){return new URL(`/segments/${row.sequence}.${row.mime==="video/mp4"?"mp4":"webm"}`,base).href;}
async function bounded(response,limit){
 if(!response.ok||!response.body)throw Error("response");
 const n=response.headers.get("content-length");if(n!==null&&(!/^\d+$/.test(n)||Number(n)>limit))throw Error("size");
 const reader=response.body.getReader(),chunks=[];let size=0;
 try{for(;;){const {done,value}=await reader.read();if(done)break;if(!(value instanceof Uint8Array)||!value.length||size+value.length>limit)throw Error("size");size+=value.length;chunks.push(value);}}
 finally{try{void Promise.resolve(reader.cancel()).catch(()=>{});}catch{}}
 if(!size)throw Error("empty");
 const out=new Uint8Array(size);let off=0;for(const c of chunks){out.set(c,off);off+=c.length;}return out;
}
async function digest(bytes){return [...new Uint8Array(await crypto.subtle.digest("SHA-256",bytes))].map(x=>x.toString(16).padStart(2,"0")).join("");}
function approved(result,policy){
 const prefix="data:video/webm;base64,";
 if(!result||result.decision!=="allow"||result.policy_id!==policy||typeof result.render_data!=="string"||!result.render_data.startsWith(prefix)||result.render_data.length>MAX_BYTES*1.4+100||
 result.coverage!=="all-decoded-frames"||!["absent","speech+acoustic","canonical-silence"].includes(result.audio)||!Number.isInteger(result.frames)||result.frames<1||result.frames>90)throw Error("not approved");
 const raw=atob(result.render_data.slice(prefix.length));if(!raw.length||raw.length>MAX_BYTES)throw Error("size");
 const bytes=Uint8Array.from(raw,c=>c.charCodeAt(0));if(bytes.length<4||bytes[0]!==26||bytes[1]!==69||bytes[2]!==223||bytes[3]!==163)throw Error("container");
 return bytes;
}
root.GuardianLive=Object.freeze({MAX_BYTES,MAX_INDEX,endpoint,manifest,select,segmentURL,bounded,digest,approved});
})(globalThis);
