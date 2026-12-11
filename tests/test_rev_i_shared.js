/* Local neutral synthetic differential test for the shared text scanner. */
const test=require('node:test'), assert=require('node:assert/strict'), path=require('node:path'), fs=require('node:fs');
const root=path.resolve(__dirname,'..');
const res=fs.existsSync(path.join(root,'extension'))?path.join(root,'extension'):path.join(root,'Extension/Resources');
const L=require(path.join(res,'locked_search.js'));
const tokenize=t=>t.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
const forms=w=>[...new Set([w,w.endsWith('s')&&w.length>3?w.slice(0,-1):w])];
const vocab=['amber lantern','silver orchard','violet','quartz','marble tile','cedar'];
const phrases=vocab.map(tokenize);
const scanner=L.createTextScanner(vocab,tokenize,forms);
function oracle(text){
 const words=tokenize(text);
 for(let i=0;i<words.length;i++){
  if(phrases.some(p=>p.every((w,j)=>i+j<words.length&&forms(words[i+j]).includes(w)))) return true;
  let join='';
  for(let j=i;j<Math.min(i+24,words.length)&&words[j].length===1;j++){
   join+=words[j];if(join.length>=3&&phrases.some(p=>p.length===1&&forms(join).includes(p[0])))return true;
  }
 }
 return false;
}
test('shared generic scanner matches independent naive reference across 3000 seeded documents',()=>{
 let state=91377;const next=n=>((state=(Math.imul(state,1664525)+1013904223)>>>0)%n);
 const bank=['weather','forecast','road','amber','lanterns','silver','orchard','marble','tiles','v','i','o','l','e','t','q','u','a','r','z','neutral','river'];
 for(let i=0;i<3000;i++){
  const words=Array.from({length:next(180)},()=>bank[next(bank.length)]);
  const text=words.join([' ','-','/','  '][next(4)]);
  assert.equal(scanner.scan(text),oracle(text),`fixture ${i}`);
 }
});
test('long documents are not governed by the short-query limit',()=>{
 const prefix='weather forecast '.repeat(1100);
 assert.equal(scanner.scan(prefix),false);
 assert.equal(scanner.scan(prefix+' amber lanterns'),true);
 assert.equal(scanner.scan(prefix+' v i o l e t'),true);
 assert.equal(scanner.scan(''),false);
});
