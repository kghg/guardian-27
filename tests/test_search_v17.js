const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),res=fs.existsSync(path.join(root,'extension'))?path.join(root,'extension'):path.join(root,'Extension/Resources');
const L=require(path.join(res,'locked_search.js')),D=require(path.join(res,'locked_search_data.js'));
test('reviewed aliases and ICU table loaded in actual matcher',()=>{assert(Object.keys(D.icuSkeleton).length>6000);for(const a of Object.values(D.reviewedAliases).flat())assert(L.matches(a));assert(L.matches('p\u03bfrn'));assert(L.matches('p\u043ern'));});
test('normal controls and unrelated Arabic remain permitted',()=>{for(const q of ['Arabic language lesson','suwar al tabi3a','weather report','learn phonetics','مواعيد الصلاة','اللغة العربية','وصفة طبخ','معلومات طبية عن القلب'])assert.equal(L.matches(q),false);});
