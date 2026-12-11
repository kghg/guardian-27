const test=require('node:test'),assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const root=path.resolve(__dirname,'..');
const res=fs.existsSync(path.join(root,'extension'))?path.join(root,'extension'):path.join(root,'Extension/Resources');
const D=require(path.join(res,'locked_search_data.js'));
const L=require(path.join(res,'locked_search.js'));
const P=require(path.join(res,'personal_topic.js'));
test('generated maps are populated and all direct source terms still match',()=>{
 for(const [key,n] of Object.entries({_LEET:13,_DIGITS:20,_SMALLCAPS:24,_HOMOGLYPH:45})) assert.equal(Object.keys(D.maps[key]).length,n);
 assert.equal(D.terms.length,919); for(const term of D.terms) assert(L.matches(term));
});
test('existing topic vocabulary supports bounded morphology and common textual variation without inspecting values',()=>{
 for(const q of ['s3x','s e x','s.e.x','pоrn','بالجنس','وبالجنس','للشذوذ','والمثلية','gays','bisexuals'])assert(P.matches(q),q);
 for(const q of ['الجنسية الأردنية','واط كهربائي','للتعليم','weather forecast','gas prices','bus schedule','Essex history','trans fat labels'])assert.equal(P.matches(q),false,q);
});
