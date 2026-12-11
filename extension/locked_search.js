/* Mandatory local search policy. No storage, server, fetch, analytics or AI dependency. */
const GuardianLockedSearch=(()=>{
 const D=typeof GuardianLockedData!=='undefined'?GuardianLockedData:require('./locked_search_data.js');
 // Rev N+: optional, separately versioned exception layer for the fuzzy rule only (never exact/leet/spacing rules).
 const FX=typeof GuardianLockedFuzzyExceptions!=='undefined'?GuardianLockedFuzzyExceptions:(()=>{try{return typeof require==='function'?require('./locked_search_fuzzy_exceptions.js'):null;}catch{return null;}})();
 const fuzzySafe=new Set(FX?.words||[]);
 const map=(s,m)=>Array.from(s,c=>m[c]??c).join('');
 const norm=s=>{if(/^[\x00-\x7f]*$/.test(s))return s.toLowerCase();s=s.normalize('NFKC').toLowerCase().replace(/[\p{Cf}\p{Default_Ignorable_Code_Point}\u034f]/gu,'');for(const k of ['_ENCLOSED','_SMALLCAPS','_STROKE'])s=map(s,D.maps[k]);s=s.normalize('NFKD').replace(/\p{Mn}/gu,'').replace(/\u0640/g,'');for(const k of ['_AR_EXTRA','_AR_MAP','_DIGITS','_HOMOGLYPH'])s=map(s,D.maps[k]);return s.replace(/ي{2,}/g,'ي');};
 const deleet=s=>/[a-z]/.test(s)?map(s,D.maps._LEET):s;
 const tok=s=>norm(s).match(/[\p{L}\p{N}@$!+*]+/gu)||[];
 const collapse=s=>s.replace(/(.)\1+/gu,'$1');
 let swapPhrases,strongIdx,fuzzyLens,rawCompact,rawCompactPrefixes,compact,exact,rawExact,stretch,arabic,strong,prefix,suffix,fuzzy,lengths,lens,maxWords,visualSkeletons,officialSkeletons,aliasExact,compactPrefixes,stretchPrefixes,initialized=false;
 // ICU 76.1 offline confusable data; compare exact normalized skeletons only.
 const skeleton=s=>Array.from(s.normalize('NFKC').toLowerCase().normalize('NFD'),c=>D.icuSkeleton?.[c]??c).join('').normalize('NFD').toLowerCase().replace(/[\p{Mn}\p{Cf}\p{Default_Ignorable_Code_Point}]/gu,'');
 // Pinned Unicode 17 canonical normalization and internal skeleton (not bidiSkeleton).
 const U=D.unicode17;
 function inRanges(n,r){let lo=0,hi=r.length-1;while(lo<=hi){const m=(lo+hi)>>>1,[a,b]=r[m];if(n<a)hi=m-1;else if(n>b)lo=m+1;else return true;}return false;}
 function nfd17(s){const result=[],marks=[];const flush=()=>{marks.sort((a,b)=>a[1]-b[1]);for(const [c] of marks)result.push(c);marks.length=0;};function emit(c){const n=c.codePointAt(0);if(n>=0xac00&&n<=0xd7a3){const x=n-0xac00;emit(String.fromCodePoint(0x1100+Math.floor(x/588)));emit(String.fromCodePoint(0x1161+Math.floor(x%588/28)));if(x%28)emit(String.fromCodePoint(0x11a7+x%28));return;}const d=U.decomp[c];if(d){for(const a of d)emit(a);return;}const cc=U.ccc[c]||0;if(cc)marks.push([c,cc]);else{flush();result.push(c);}}for(const c of s)emit(c);flush();return result.join('');}
 const strip17=s=>Array.from(s,c=>inRanges(c.codePointAt(0),U.ignore)?'':c).join('');
 const internalSkeleton17=s=>nfd17(Array.from(strip17(nfd17(s)),c=>U.confusables[c]??c).join(''));
 // Search-specific case folding and punctuation removal, not normative UTS #39 comparison.
 const fold17=s=>Array.from(s,c=>U.fold[c]??c).join('');
 const officialKey=s=>fold17(internalSkeleton17(fold17(s.normalize('NFKC')))).replace(/[\p{Mn}\p{Cf}]/gu,'').replace(/[^\p{L}\p{N}]/gu,'');
 function officialTokens(s){const out=[];let t='';for(const c of strip17(s.normalize('NFKC'))){if(inRanges(c.codePointAt(0),U.word))t+=c;else if(t){out.push(t);t='';}}if(t)out.push(t);return out;}
 const aliasKey=s=>s.normalize('NFKC').toLowerCase().replace(/[\p{Mn}\p{Cf}]/gu,'').replace(/[^a-z0-9]+/g,' ').trim();
 function extra(v){const a=aliasKey(v);if(a&&aliasExact.has(a))return true;
 // Apply broad skeleton matching only to non-ASCII queries; do not classify normal Latin text via collisions.
 if(!/[^\x00-\x7f]/.test(v))return false;
 initSkeletons();
 if(U){const ot=officialTokens(v);if(ot.length>64)return true;const os=ot.map(officialKey);for(let i=0;i<os.length;i++){let z='';for(let j=i;j<Math.min(os.length,i+8);j++){z+=os[j];if(z.length>120)break;if(officialSkeletons.has(z))return true;}}}
 const ts=v.normalize('NFKC').match(/[\p{L}\p{N}\p{M}]+/gu)||[];
 if(ts.length>64)return true;const sk=ts.map(t=>skeleton(t).replace(/[^\p{L}\p{N}]/gu,''));for(let i=0;i<ts.length;i++){let z='';for(let j=i;j<Math.min(ts.length,i+8);j++){z+=sk[j];if(z.length>120)break;if(visualSkeletons.has(z))return true;}}return false;}

 // Skeleton sets are policy-only and are initialized on demand, not in every ASCII-only frame.
 function initSkeletons() {
  if (visualSkeletons && officialSkeletons) return;
  const visual = new Set(D.terms.map(t => skeleton(t).replace(/[^\p{L}\p{N}]/gu, '')).filter(t => t.length >= 4));
  const official = new Set(U ? D.terms.map(officialKey).filter(t => t.length >= 4) : []);
  visualSkeletons = visual;
  officialSkeletons = official;
 }
 const LIMIT=2048, MAX_VARIANTS=24, MAX_DEPTH=3;
 function init(){if(initialized)return;compact=new Set();rawCompact=new Set();exact=new Set();rawExact=new Set();stretch=new Set();arabic=new Set();strong=new Set();prefix=new Set();suffix=new Set();fuzzy=new Map();lengths=new Set();
 fuzzyLens=new Set();const addFuzzy=s=>{if(s.length<6||s.length>60)return;fuzzyLens.add(s.length);fuzzyLens.add(s.length-1);for(const k of [s,...Array.from({length:s.length},(_,i)=>s.slice(0,i)+s.slice(i+1))]){if(!fuzzy.has(k))fuzzy.set(k,new Set());fuzzy.get(k).add(s);}};
 swapPhrases=new Set();const swapSrc=[];for(const t of D.terms){const ts=tok(t),tokRaw=ts,a=ts.map(deleet),p=a.join(' '),c=a.join('');if(!c)continue;if(a.length>1&&!t.includes('*'))swapSrc.push(a);exact.add(p);rawExact.add(ts.join(' '));lengths.add(a.length);if(c.length>=3){compact.add(c);rawCompact.add(tokRaw.join(''));stretch.add(collapse(c));if(/[\u0600-\u06ff]/.test(c)&&c.length>=4)arabic.add(map(c,D.maps._AR_SKEL));}if(a.length===1)addFuzzy(c);if(t.endsWith('*')&&c.length>=4)prefix.add(c.replace(/\*+$/,''));if(t.startsWith('*')&&c.length>=4)suffix.add(c.replace(/^\*+/,''));}
 // Rev O: one adjacent-letter transposition inside one word (len>=4) of a multi-word term; exact phrase lookup only.
 for(const a of swapSrc)for(let w=0;w<a.length;w++){const x=a[w];if(x.length<4)continue;for(let k=0;k+1<x.length;k++){if(x[k]===x[k+1])continue;const b=a.slice();b[w]=x.slice(0,k)+x[k+1]+x[k]+x.slice(k+2);const p=b.join(' ');if(!exact.has(p))swapPhrases.add(p);}}
 for(const x of D.strong){const c=tok(x).map(deleet).join('');if(c.length>=5)strong.add(c);}

 aliasExact=new Set(Object.values(D.reviewedAliases||{}).flat().map(aliasKey));
 compactPrefixes=new Set();rawCompactPrefixes=new Set();stretchPrefixes=new Set();
 for(const term of compact)for(let i=1;i<=term.length;i++)compactPrefixes.add(term.slice(0,i));for(const term of rawCompact)for(let i=1;i<=term.length;i++)rawCompactPrefixes.add(term.slice(0,i));
 for(const term of stretch)for(let i=1;i<=term.length;i++)stretchPrefixes.add(term.slice(0,i));
 strongIdx=new Map();for(const r of strong){const k=r.slice(0,5);if(!strongIdx.has(k))strongIdx.set(k,[]);strongIdx.get(k).push(r);}
 lens=[...lengths].sort((a,b)=>a-b);maxWords=Math.max(...lens,8);initialized=true;
 }
 function within1(a,b){if(Math.abs(a.length-b.length)>1)return false;if(a.length>b.length)[a,b]=[b,a];let i=0,j=0,d=0;while(i<a.length&&j<b.length){if(a[i]===b[j]){i++;j++;continue;}if(++d>1)return false;if(a.length===b.length)i++;j++;}return d+b.length-j+a.length-i<=1;}
 function variants(s){const out=new Set([s,s.replace(/^[!+*@$]+|[!+*@$]+$/g,'')]);for(const b of [...out]){if(/[\u0600-\u06ff]/.test(b))for(const p of ['وال','بال','لل','ال','و','ب'])if(b.startsWith(p)&&b.length-p.length>=3)out.add(b.slice(p.length));if((b.match(/\*/g)||[]).length===1)for(const v of 'aeiou')out.add(b.replace('*',v));}return [...out].map(deleet);}
 const rot=s=>s.replace(/[A-Za-z]/g,c=>String.fromCharCode((c<='Z'?65:97)+(c.charCodeAt(0)-(c<='Z'?65:97)+13)%26));
 const printable=b=>{try{let s=new TextDecoder('utf-8',{fatal:true}).decode(b);return /[\p{Cc}]/u.test(s.replace(/[\t\n\r]/g,''))?'':s;}catch{return '';}};
 // RFC 3492 bounded decoder, only for explicitly encoded labels.
 function puny(s){let n=128,i=0,bias=72,out=[],a=s.lastIndexOf('-');if(a>=0){out=Array.from(s.slice(0,a),c=>c.charCodeAt(0));s=s.slice(a+1);}let pos=0;const digit=c=>/[a-z]/i.test(c)?c.toLowerCase().charCodeAt(0)-97:/[0-9]/.test(c)?c.charCodeAt(0)-22:99;while(pos<s.length&&out.length<256){let old=i,w=1;for(let k=36;;k+=36){if(pos>=s.length||k>360)throw Error();let d=digit(s[pos++]);if(d>=36)throw Error();i+=d*w;if(i>1e8)throw Error();let t=k<=bias?1:k>=bias+26?26:k-bias;if(d<t)break;w*=36-t;}let delta=i-old;delta=old===0?Math.floor(delta/700):delta>>1;delta+=Math.floor(delta/(out.length+1));let k=0;while(delta>455){delta=Math.floor(delta/35);k+=36;}bias=k+Math.floor(36*delta/(delta+38));n+=Math.floor(i/(out.length+1));i%=out.length+1;out.splice(i,0,n);i++;}return String.fromCodePoint(...out);}
 // Bounded breadth-first decoding. Never access network/storage or evaluate decoded code.
 function* decoded(q){
  const seen=new Set([q]),queue=[[q,0]];
  for(let i=0;i<queue.length;i++){
   const [v,depth]=queue[i];yield v;if(depth>=MAX_DEPTH)continue;
   const add=x=>{if(typeof x==='string'&&x&&x.length<=LIMIT&&!seen.has(x)&&seen.size<MAX_VARIANTS){seen.add(x);queue.push([x,depth+1]);}};
   if(/%[\da-f]{2}/i.test(v))try{add(decodeURIComponent(v));}catch{add(v.replace(/(?:%[\da-f]{2})+/gi,m=>{try{return decodeURIComponent(m);}catch{return m;}}));}
   if(v.includes('+'))add(v.replace(/\+/g,' '));
   if(/\\[ux]/i.test(v))add(v.replace(/\\u\{([\da-f]{1,6})\}|\\u([\da-f]{4})|\\x([\da-f]{2})/gi,(m,a,b,c)=>{try{return String.fromCodePoint(parseInt(a||b||c,16));}catch{return m;}}));
   if(v.includes('&'))add(v.replace(/&#(x[\da-f]{1,6}|\d{1,7});|&(amp|lt|gt|quot|apos|nbsp);/gi,(m,n,k)=>{try{return n?String.fromCodePoint(parseInt(n.replace(/^x/i,''),/^x/i.test(n)?16:10)):({amp:'&',lt:'<',gt:'>',quot:'"',apos:"'",nbsp:' '})[k.toLowerCase()]||m;}catch{return m;}}));
   if(v.includes('<'))add(v.replace(/<[^>]{0,80}>/g,''));
   if(/[*_~`|]/.test(v))add(v.replace(/[*_~`|]/g,''));
   if(/[A-Za-z]/.test(v))add(rot(v));
   for(let t of v.split(/\s+/).slice(0,32)){
    t=t.replace(/^["'.,;()[\]]+|["'.,;()[\]]+$/g,'');
    try{
     if(/^(?:[\da-f]{2}){2,}$/i.test(t))add(printable(Uint8Array.from(t.match(/../g),x=>parseInt(x,16))));
     if(/^[a-z0-9+/_-]{4,}={0,2}$/i.test(t)||/^[a-z0-9+/_-]{2,3}={1,2}$/i.test(t)){
      const z=t.replace(/-/g,'+').replace(/_/g,'/').replace(/=+$/,'');
      if(z.length%4!==1)add(printable(Uint8Array.from(atob(z.padEnd(Math.ceil(z.length/4)*4,'=')),c=>c.charCodeAt(0))));
     }
     if(/xn--/i.test(t))add(t.split('.').map(x=>x.toLowerCase().startsWith('xn--')?puny(x.slice(4)):x).join('.'));
    }catch{}
   }
  }
 }
 function transposed(a,b){if(a.length!==b.length||a.length<6||a.length>60)return false;let i=0;while(i<a.length&&a[i]===b[i])i++;return i+1<a.length&&a[i]===b[i+1]&&a[i+1]===b[i]&&a.slice(i+2)===b.slice(i+2);}
 const BIDI=/[\u202a-\u202e\u2066-\u2069]/u;
 function matchInternal(q){if(typeof q!=='string')return false;if(q.length>LIMIT)return true;init();if(BIDI.test(q)&&matchCore(Array.from(q.replace(/[\u202a-\u202e\u2066-\u2069]/gu,'')).reverse().join('')))return true;return matchCore(q);}
 function matchCore(q){for(const v of decoded(q)){if(extra(v))return true;const raw=tok(v);if(raw.length>64)return true;const ts=raw.map(deleet);const HL=[],SY=[],LT=[];let LD=false;for(let k=0;k<raw.length;k++){const t=raw[k],h=/[a-z]/.test(t);HL.push(h);SY.push(!h&&/^[\d@$!+]+$/.test(t));let l=ts[k];if(!h&&/[^\p{L}]/u.test(t)){l=map(t,D.maps._LEET);if(l!==ts[k])LD=true;}LT.push(l);}for(let i=0;i<ts.length;i++){let a='',b='',j=0;for(const n of lens){if(n>ts.length-i)break;while(j<n){a+=(j?' ':'')+ts[i+j];b+=(j?' ':'')+raw[i+j];j++;}if(exact.has(a)||rawExact.has(b)||swapPhrases.has(a))return true;}if(raw.length>1&&'وفبلا'.includes(raw[i][0])&&/^(?:[وفبل]|ال)/.test(raw[i])){for(const f of variants(raw[i])){if(f===ts[i])continue;let a2=f,j2=1;for(const n of lens){if(n>ts.length-i)break;while(j2<n){a2+=' '+ts[i+j2];j2++;}if(n>=2&&exact.has(a2))return true;}}}for(const c of variants(raw[i])){if(exact.has(c))return true;if(c.length>=4&&/[\u0600-\u06ff]/.test(c)&&arabic.has(map(c,D.maps._AR_SKEL)))return true;if(c.length>=5){for(let g=0;g+5<=c.length;g++){const cand=strongIdx.get(c.slice(g,g+5));if(cand)for(const r of cand)if(c.startsWith(r,g))return true;}for(const r of prefix)if(c.startsWith(r))return true;for(const r of suffix)if(c.endsWith(r))return true;if(c.length<=61&&!fuzzySafe.has(c)&&(fuzzyLens.has(c.length)||fuzzyLens.has(c.length-1)))for(const k of new Set([c,...Array.from({length:c.length},(_,j)=>c.slice(0,j)+c.slice(j+1))]))for(const x of fuzzy.get(k)||[])if(within1(c,x)||transposed(c,x))return true;}}
 let c='',r='',lx='',hl=false,sy=true;for(let j=i;j<Math.min(ts.length,i+Math.max(maxWords,Math.min(32,ts.length)));j++){c+=ts[j];r+=raw[j];lx+=LT[j];hl=hl||HL[j];sy=sy&&SY[j];if(c.length>120)break;const x=LD&&hl?lx:'';if(compact.has(c)||rawCompact.has(r)||(x&&compact.has(x))||(/(.)\1\1/u.test(c)&&stretch.has(collapse(c))))return true;if(!compactPrefixes.has(c)&&!rawCompactPrefixes.has(r)&&!(x&&compactPrefixes.has(x))&&!stretchPrefixes.has(collapse(c))&&!sy)break;}
 }}return false;}
 // Generic long-text exact/morphological scanner. Policy-specific tokenizers and vocabularies
 // remain separate; never reuse the short-query limit as a document decision.
 function createTextScanner(vocabulary, tokenize, wordVariants) {
  const index = new Map();
  let longest = 1;
  for (const term of vocabulary) {
   const parts = tokenize(term);
   if (!parts.length) continue;
   longest = Math.max(longest, parts.length);
   if (!index.has(parts[0])) index.set(parts[0], []);
   index.get(parts[0]).push(parts);
  }
  function scan(text) {
   if (typeof text !== 'string' || !text) return false;
   const words = tokenize(text);
   // Tokenize once, compute deterministic token variants only when needed.
   // A ring of the longest phrase size bounds the retained variant arrays;
   // the previous eager map retained variants for the entire document.
   const variants = new Array(longest);
   const positions = new Array(longest).fill(-1);
   function at(i) {
    if (i >= words.length) return undefined;
    const slot = i % longest;
    if (positions[slot] !== i) {
     variants[slot] = wordVariants(words[i]);
     positions[slot] = i;
    }
    return variants[slot];
   }
   for (let i = 0; i < words.length; i++) {
    for (const form of at(i)) {
     for (const phrase of index.get(form) || []) {
      if (phrase.every((word, offset) => at(i + offset)?.includes(word))) return true;
     }
    }
    // Bounded adjacent single-character runs, not arbitrary concatenation of ordinary words.
    if (words[i].length !== 1) continue;
    let joined = '';
    for (let j = i; j < Math.min(i + 24, words.length) && words[j].length === 1; j++) {
     joined += words[j];
     if (joined.length >= 3 && wordVariants(joined).some(v => index.get(v)?.some(p => p.length === 1))) return true;
    }
   }
   return false;
  }
  return Object.freeze({scan});
 }
 function matches(q){try{return matchInternal(q);}catch{return typeof q==='string';}}
 return Object.freeze({matches,createTextScanner,nfd17,internalSkeleton17,video:D.video,count:D.terms?.length??0,recordCount:D.record_count,sourceHash:D.source_sha256,limits:Object.freeze({input:LIMIT,variants:MAX_VARIANTS,depth:MAX_DEPTH})});
})();
if(typeof module!=='undefined')module.exports=GuardianLockedSearch;
