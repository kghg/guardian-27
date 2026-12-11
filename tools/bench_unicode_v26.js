/* Compare trusted V25 code and V26; local Node VM proxy only, not browser performance. */
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const current=path.resolve(__dirname,'../extension'); const baseline=process.argv[2];
if (!baseline) throw Error('Supply trusted V25 extension directory');
function load(dir){
 const data=fs.readFileSync(path.join(dir,'locked_search_data.js'),'utf8');
 const code=fs.readFileSync(path.join(dir,'locked_search.js'),'utf8');
 const ctx=vm.createContext({TextDecoder,Uint8Array,atob});
 const start=performance.now(); vm.runInContext(data+'\n'+code+'\n;globalThis.engine=GuardianLockedSearch;',ctx);
 return {m:ctx.engine,setup:performance.now()-start,bytes:Buffer.byteLength(data)};
}
const rows=[];
for(let i=0;i<9;i++) for(const [name,dir] of i%2?[['v26',current],['v25',baseline]]:[['v25',baseline],['v26',current]]){
 const x=load(dir);let t=performance.now(); x.m.matches('weather forecast');let ascii=performance.now()-t;
 t=performance.now(); x.m.matches('حالة الطقس');let unicode=performance.now()-t;
 const cases=['weather forecast','train timetable','garden plants','حالة الطقس','learn mathematics','الجنسية الأردنية'];
 t=performance.now();for(let j=0;j<600;j++)x.m.matches(cases[j%cases.length]);let warm=performance.now()-t;
 rows.push({name,setup_ms:x.setup,first_ascii_ms:ascii,first_nonascii_ms:unicode,warm_600_ms:warm,bytes:x.bytes});
}
const median=a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)]; const summary={};
for(const name of ['v25','v26']) {const a=rows.filter(x=>x.name===name);summary[name]={};for(const key of ['setup_ms','first_ascii_ms','first_nonascii_ms','warm_600_ms','bytes'])summary[name][key]=median(a.map(x=>x[key]));}
console.log(JSON.stringify({summary,rows,note:'9 alternating Node VM contexts; not installed browser, memory or energy measurement'},null,2));
