const assert = require('node:assert/strict');
const versions = [2, 3, 4].map(v => require('../policy/search_contract_v' + v + '.json'));
const records = require('../policy/source_records.json');
for (const [i, current] of versions.entries()) {
  assert.equal(current.version, i + 2);
  assert.equal(current.mandatory, true);
  assert.equal(current.source_records, records.length);
  assert.equal(current.distinct_terms, new Set(records.map(r => r.term)).size);
  if (!i) continue;
  const previous = versions[i - 1];
  const added = Object.keys(current).filter(k => !(k in previous)).sort();
  assert.deepEqual(added, i === 1 ? ['reviewed_aliases', 'unicode_fallback'] : ['unicode17']);
  for (const key of Object.keys(previous)) {
    if (key !== 'version' && key !== 'limits') assert.deepEqual(current[key], previous[key], key);
  }
}
assert.equal(versions[1].reviewed_aliases, true);
assert.equal(versions[1].unicode_fallback.scalar_mappings, 17224);
assert.equal(versions[2].unicode17.mappings, 6565);
assert.equal(versions[2].unicode17.pinned_nfd, true);
assert.equal(versions[2].unicode17.bidi_skeleton, false);
