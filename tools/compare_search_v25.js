/* Compare V25 performance-only changes against V24 with the same repaired policy maps.
   Supply the trusted original V24 matcher source; no raw input is printed. */
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const D=require('../extension/locked_search_data.js');
const current=load(path.join(__dirname,'..','extension','locked_search.js'),D);
function load(file,data){const ctx=vm.createContext({GuardianLockedData:data,TextDecoder,Uint8Array,atob});vm.runInContext(fs.readFileSync(file,'utf8')+';globalThis.engine=GuardianLockedSearch;',ctx);return ctx.engine;}
const fixedBaseline=load(process.argv[2],D);
const old=process.argv[3]?load(process.argv[2],require(path.resolve(process.argv[3]))):null;
const controls=['weather forecast','learn mathematics','garden plants','train timetable','الجنسية الأردنية','حالة الطقس'];
let seed=2501;const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n;};
const samples=[];for(let i=0;i<6000;i++){const t=D.terms[rnd(D.terms.length)];const mode=i%6;samples.push(mode===0?controls[rnd(controls.length)]:mode===1?t:mode===2?t.toUpperCase():mode===3?[...t].join(' '):mode===4?Buffer.from(t).toString('base64'):controls[rnd(controls.length)]+' '+t);}
const measure=m=>{m.matches('warmup');let start=performance.now();const r=samples.map(t=>m.matches(t));return {r,ms:performance.now()-start};};
const a=measure(fixedBaseline),b=measure(current);const mismatches=a.r.filter((v,i)=>v!==b.r[i]).length;
const replacements={a:'4',e:'3',i:'1',o:'0',s:'5',t:'7'};const substitute=t=>[...t].map(c=>replacements[c]??c).join('');
const forms=D.terms.filter(t=>/^[a-z]{4,12}$/.test(t)&&substitute(t)!==t).map(substitute);
console.log(JSON.stringify({cases:samples.length,mismatches_same_fixed_policy:mismatches,baseline_ms:a.ms,current_ms:b.ms,leet_total:forms.length,leet_v24:old?forms.filter(t=>old.matches(t)).length:null,leet_v25:forms.filter(t=>current.matches(t)).length},null,2));
process.exitCode=Number(mismatches!==0);
