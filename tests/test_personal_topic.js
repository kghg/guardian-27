const assert = require('node:assert/strict');
const test = require('node:test');
const P = require('../extension/personal_topic.js');
test('personal topic rules also apply to cultural contexts without NSFW classification',()=>{
  for (const text of ['sexual health education','LGBT history','معلومات عن المثلية','تثقيف جِنْسِي','sexual orientation','s\u200bex education']) assert.equal(P.matches(text),true);
  for (const text of ['weather forecast','adult education','video game training','الجنسية الأردنية','Essex history','hello world']) assert.equal(P.matches(text),false);
});
