// SPDX-License-Identifier: AGPL-3.0-only
// Only execute newly generated scripts from a trusted source checkout.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const dir = process.argv[2]+'/extension/';
const context = vm.createContext({chrome:{runtime:{getURL:name=>'chrome-extension://test/'+name}},URL});
for(const path of ['locked_search_data.js','locked_search_fuzzy_exceptions.js','locked_search.js','search.js','search_routes.js','personal_topic.js'])
  vm.runInContext(fs.readFileSync(dir+path,'utf8'),context);
const matches = vm.runInContext('GuardianCombinedSearch.matches',context);
const additional = vm.runInContext('GuardianCombinedSearch.additional',context);
for(const q of ['adult movies','إباحية','p%256Frn','أفلام للكبار','مواقع إباحية','nude videos','x'.repeat(2049)])
  assert.equal(matches(q),true);
for(const q of ['adult learning','weather','توقعات الطقس','sexual health','museum visit'])
  assert.equal(additional(q),false);
for(const q of ['weather forecast','توقعات الطقس','museum visit'])assert.equal(matches(q),false);
assert.equal(context.GuardianPersonalTopic.matches('adult videos'),true);
assert.equal(context.GuardianPersonalTopic.matches('weather today'),false);
const manifest=JSON.parse(fs.readFileSync(dir+'manifest.json'));
assert.equal(manifest.declarative_net_request.rule_resources.filter(r=>r.enabled).length,13);
const old=JSON.parse(fs.readFileSync('extension/manifest.json'));
for(const key of ['permissions','host_permissions'])assert.deepEqual(manifest[key],old[key]);
// Verify runtime order, coverage and the independent supplementary classifier.
const terms=new Set(JSON.parse(fs.readFileSync('policy/source_records.json')).map(x=>x.term));
assert.equal(terms.size,919);
assert.deepEqual(Array.from(vm.runInContext('GuardianLockedData.terms',context)),[...terms]);
assert.equal(vm.runInContext('GuardianLockedData.record_count',context),2348);
assert.equal([...terms].filter(matches).length,919);
assert.equal([...terms].filter(additional).length,160);
console.log('Mandatory 919/919, supplement alone 160/919');
const {positives,negatives}=require('./compare.js');
const durations=[];
for(let i=0;i<12;i++){
  const start=performance.now();
  for(const q of positives.concat(negatives))matches(q);
  if(i)durations.push(1000*(performance.now()-start)/(positives.length+negatives.length));
}
console.log('Integrated search TP FP median µs',positives.filter(matches).length,
  negatives.filter(matches).length,durations.sort((a,b)=>a-b)[5]);
assert.equal(positives.filter(matches).length,16);
assert.ok(negatives.filter(matches).length<=7);
assert.ok(negatives.filter(additional).length<=4);
assert.equal(terms.size-[...terms].filter(additional).length,759);
const routes=manifest.declarative_net_request.rule_resources.filter(r=>r.id.startsWith('guardian_locked_'));
assert.equal(routes.length,4);
assert.ok(routes.every(r=>r.enabled));
assert.equal(routes.reduce((n,r)=>n+JSON.parse(fs.readFileSync(dir+r.path)).length,0),11288);
assert.ok(manifest.content_scripts[0].js.indexOf('locked_search_data.js')===0);
assert.ok(fs.readFileSync(dir+'background.js','utf8').includes('GuardianCombinedSearch.matches('));
