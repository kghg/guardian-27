// Synthetic decision comparison. Never persist queries from the old policy.
const fs = require('node:fs'), assert = require('node:assert/strict');
const legacy = require('../extension/locked_search.js');
const current = require('./search.js');
const positives = ['adult movies','xxx','adult clips','pornography','adult videos','p o r n','hentai','explicit movies',
  'افلام للكبار','أفلام جنسية','مقاطع للكبار','إباحية','مواد إباحية','صور جنسية','مقاطع جنسية','فيديوهات للكبار'];
const negatives = ['weather forecast','sexual health','sex education','classic movies','adult learning','sports medicine',
 'news about pornography regulation','how to block porn','الصحة الجنسية','متحف العلوم','التربية الجنسية','توقعات الطقس',
 'كرة القدم','طرق حجب الإباحية','توعية عن المحتوى الإباحي','روايات أدبية'];
const cases=positives.concat(negatives);
module.exports={positives,negatives};
if(require.main===module){
const terms=new Set(JSON.parse(fs.readFileSync('policy/source_records.json')).map(x=>x.term));
for(const [name,block] of [['legacy',x=>legacy.matches(x)],['lab',x=>current(x)==='block']]){
 const count=xs=>xs.filter(block).length;
 const tp=count(positives),fp=count(negatives);
 const times=[];
 for(let i=0;i<11;i++){
   const start=performance.now();
   for(const x of cases)block(x);
   times.push((performance.now()-start)*1000/cases.length);
 }
 console.log({name,tp,fp,fn:positives.length-tp,tn:negatives.length-fp,fixtureTotal:cases.length,
   medianBatchUsPerQuery:times.sort((a,b)=>a-b)[5],matchedOldTerms:count([...terms]),termCount:terms.size});
}
assert.equal(current(''), 'unknown');
assert.equal(current('x'.repeat(2049)), 'unknown');
assert.equal(current('weather forecast'),'allow');
assert.equal(current('أفلام للكبار'),'block');
}
