const {performance}=require('node:perf_hooks');
const L=require(process.argv[2]);
const tok=t=>t.toLowerCase().split(/\s+/).filter(Boolean);
const v=w=>[...new Set([w,w.endsWith('s')?w.slice(0,-1):w])];
const sc=L.createTextScanner(['amber lantern','violet','silver orchard','quartz','cedar'],tok,v);
const text='neutral weather forecast road river map '.repeat(500);
let sum=0;
for(let i=0;i<20;i++) if(sc.scan(text)) throw Error('fixture');
let samples=[];
for(let i=0;i<100;i++){const t=performance.now();if(sc.scan(text)) throw Error('fixture');samples.push(performance.now()-t);}
samples.sort((a,b)=>a-b);
console.log(JSON.stringify({median_ms:samples[50],p95_ms:samples[94],words:tok(text).length,iterations:samples.length}));
