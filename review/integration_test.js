// SPDX-License-Identifier: AGPL-3.0-only
// Only execute newly generated scripts from a trusted source checkout.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const dir = process.argv[2]+'/extension/';
const context = vm.createContext({chrome:{runtime:{getURL:name=>'chrome-extension://test/'+name}},URL});
for(const path of ['policy.js','search.js','search_routes.js','personal_topic.js'])
  vm.runInContext(fs.readFileSync(dir+path,'utf8'),context);
const matches = vm.runInContext('GuardianLockedSearch.matches',context);
for(const q of ['adult movies','إباحية','p%256Frn','أفلام للكبار','مواقع إباحية','nude videos','x'.repeat(2049)])
  assert.equal(matches(q),true);
for(const q of ['adult learning','weather','توقعات الطقس','sexual health','museum visit'])
  assert.equal(matches(q),false);
assert.equal(context.GuardianPersonalTopic.matches('adult videos'),true);
assert.equal(context.GuardianPersonalTopic.matches('weather today'),false);
const manifest=JSON.parse(fs.readFileSync(dir+'manifest.json'));
assert.equal(manifest.declarative_net_request.rule_resources.filter(r=>r.enabled).length,9);
const old=JSON.parse(fs.readFileSync('extension/manifest.json'));
for(const key of ['permissions','host_permissions'])assert.deepEqual(manifest[key],old[key]);
// Historical terms never enter the output tree. Only print aggregate results.
const terms=new Set(JSON.parse(fs.readFileSync('policy/source_records.json')).map(x=>x.term));
console.log('Historical query matches',Array.from(terms).filter(matches).length,terms.size);
const {positives,negatives}=require('./compare.js');
const durations=[];
for(let i=0;i<12;i++){
  const start=performance.now();
  for(const q of positives.concat(negatives))matches(q);
  if(i)durations.push(1000*(performance.now()-start)/(positives.length+negatives.length));
}
console.log('Integrated search TP FP median µs',positives.filter(matches).length,
  negatives.filter(matches).length,durations.sort((a,b)=>a-b)[5]);
