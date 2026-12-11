// Portable pure policy reference for native/web ports; not a source of evidence.
const MODALITIES = new Set(['text','image','video','speech','acoustic','url','ocr','visual','audio']);
const DECISIONS = new Set(['allow','block','review','unknown','restrict']);
function decide(required,evidence){
  if(!Array.isArray(required)||!evidence||typeof evidence!=='object'||Array.isArray(evidence))return 'unknown';
  if(required.some(k=>typeof k!=='string'||!MODALITIES.has(k))||Object.entries(evidence).some(([k,v])=>!MODALITIES.has(k)||!DECISIONS.has(v)))return 'unknown';
  const values=Object.values(evidence);
  if(values.includes('block'))return 'block';
  if(values.includes('review'))return 'review';
  if(values.includes('restrict'))return 'restrict';
  return required.length&&required.every(k=>Object.hasOwn(evidence,k)&&evidence[k]==='allow')?'allow':'unknown';
}
if(typeof module!=='undefined')module.exports={decide};
