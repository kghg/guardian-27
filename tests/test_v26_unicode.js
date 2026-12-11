const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const D = require('../extension/locked_search_data.js');
const policy = path.resolve(__dirname, '../policy');
const read = n => JSON.parse(fs.readFileSync(path.join(policy,n),'utf8'));
assert.equal(typeof Object.getOwnPropertyDescriptor(D,'icuSkeleton').get,'function');
const L = require('../extension/locked_search.js');
L.matches('weather');
assert.equal(typeof Object.getOwnPropertyDescriptor(D,'icuSkeleton').get,'function');
function same(actual, expected){
 assert.equal(Object.keys(actual).length,Object.keys(expected).length);
 for(const key of Object.keys(expected)) assert.deepEqual(actual[key],expected[key]);
}
same(D.icuSkeleton,read('icu_confusables.json'));
const original=read('unicode17_runtime.json');
for(const field of ['confusables','ccc','decomp','fold']) same(D.unicode17[field],original[field]);
for(const field of ['ignore','word']) assert.deepEqual(D.unicode17[field],original[field]);
assert.equal(typeof Object.getOwnPropertyDescriptor(D,'icuSkeleton').get,'undefined');
console.log('PASS full lossless table equivalence; ASCII query does not expand ICU table');
