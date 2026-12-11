// Differential regression guard against Guardian 20: every locked-term variant (plain / spaced / dotted / hyphen /
// zero-width / leet / spaced-leet) that Guardian 20 blocked must stay blocked. Hashes only; no readable terms.
// Rev D regressed here because deleet() maps tokens only when they contain a letter, so a lone "0" token no longer
// matched raw vocabulary entries such as the literal leet spellings.
const assert = require('node:assert/strict');
const test = require('node:test');
const crypto = require('node:crypto');
const L = require('../extension/locked_search.js');
const D = require('../extension/locked_search_data.js');
const golden = require('./golden_guardian20_blocked.json');
const leet = { a: '4', e: '3', i: '1', o: '0', s: '5', t: '7' };
const toLeet = w => Array.from(w, c => leet[c] ?? c).join('');
const variants = w => [w, Array.from(w).join(' '), Array.from(w).join('.'), Array.from(w).join('-'), Array.from(w).join('\u200b'),
  toLeet(w), Array.from(toLeet(w)).join(' '), Array.from(toLeet(w)).join('.'), Array.from(toLeet(w)).join('-')];
const h = s => crypto.createHash('sha256').update(s, 'utf8').digest('hex').slice(0, 16);
const want = new Set(golden.hashes), gaps = new Set(golden.known_open_gaps);
test('no Guardian 20 locked-search decision is silently weakened', () => {
  const lost = [];
  for (const w of D.terms.filter(t => !t.includes('*'))) for (const q of variants(w)) {
    const id = h(q);
    if (want.has(id) && !gaps.has(id) && !L.matches(q)) lost.push(id);
  }
  assert.deepEqual(lost, [], `${lost.length} variants Guardian 20 blocked are now allowed`);
});
test('known open gaps are tracked, not silently grown', () => assert.ok(golden.known_open_gaps.length <= 3, 'open gaps may only shrink'));
