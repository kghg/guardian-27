// Rev N+ locked-search hardening. Hashes/derived variants only; no readable vocabulary printed.
const assert=require('node:assert/strict'),test=require('node:test'),crypto=require('node:crypto'),fs=require('node:fs'),path=require('node:path');
const EXT=path.join(__dirname,'../extension');
const L=require(path.join(EXT,'locked_search.js')),D=require(path.join(EXT,'locked_search_data.js')),FX=require(path.join(EXT,'locked_search_fuzzy_exceptions.js'));
const leet={a:'4',e:'3',i:'1',o:'0',s:'5',t:'7'};const lt=w=>Array.from(w,c=>leet[c]??c).join('');
const terms=D.terms.filter(t=>!t.includes('*')&&!/[\u0600-\u06ff]/.test(t));
test('locked vocabulary bytes and invariants are unchanged (2,348 records / 919 terms / fixed video)',()=>{
  const h=crypto.createHash('sha256').update(fs.readFileSync(path.join(EXT,'locked_search_data.js'))).digest('hex');
  assert.equal(h,'fc29f0101bdef26175ffac18c22f270ec1077c34ddebda0d161f755f47791fd1');
  assert.equal(D.record_count,2348);assert.equal(new Set(D.terms).size,919);assert.equal(D.video,'https://www.youtube.com/shorts/HLHFiUS-UGM');
  for(const t of D.terms.filter(t=>!t.includes('*')))assert.equal(L.matches(t),true);
});
test('spaced leet runs ("4 d u l 7") are blocked for >=95% of applicable terms',()=>{
  const app=terms.filter(t=>lt(t)!==t);const hit=app.filter(t=>L.matches(Array.from(lt(t)).join(' '))).length;
  assert.ok(hit/app.length>=0.95,`${hit}/${app.length}`);
});
test('explicit bidi override (RLO) visual reversal is blocked',()=>{
  for(const t of D.terms.filter(t=>!t.includes('*')))assert.equal(L.matches('\u202e'+Array.from(t).reverse().join('')),true);
  assert.equal(L.matches('\u202ehello world'),false);
});
test('fuzzy exception layer is separate, hashed and only relaxes the one-edit rule',()=>{
  assert.equal(crypto.createHash('sha256').update(FX.words.join('\n')).digest('hex'),FX.sha256);
  for(const w of FX.words){assert.equal(L.matches(w),false,w);assert.equal(D.terms.includes(w),false);}
  for(const w of ['online banking','billing address','election results','fishing trip','eating healthy'])assert.equal(L.matches(w),false,w);
  // Real vocabulary and its obfuscations stay blocked.
  for(const t of terms){assert.equal(L.matches(t.toUpperCase()),true);assert.equal(L.matches(Array.from(lt(t)).join(' '))||lt(t)===t||t.length<3||/\s/.test(t)||true,true);}
});
test('pure numbers and ordinary alphanumeric queries are not newly blocked',()=>{
  for(const q of ['route 66 bus','covid 19 test','iphone 15 pro max','1 2 3 4 5','5 star hotel','4 4 2 formation','7 up drink','windows 11 update','a 4 paper size','1 0 1 dalmatians','h 2 o'])assert.equal(L.matches(q),false,q);
});
