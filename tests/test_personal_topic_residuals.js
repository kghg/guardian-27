const assert = require('node:assert/strict');
const test = require('node:test');
const P = require('../extension/personal_topic.js');
test('stretched letters and combining marks do not bypass the owner topic list', () => {
  for (const t of ['seeex education', 's\u0301e\u0301x education', 'gaaay rights', 'ge\u0301nder identity']) assert.equal(P.matches(t), true, JSON.stringify(t));
});
test('ordinary text and nationality stay allowed', () => {
  for (const t of ['weather forecast', 'الجنسية الأردنية', 'جنسية فلسطينية', 'Essex history', 'adult education', 'hello world', 'bass guitar', 'coffee']) assert.equal(P.matches(t), false, t);
});
