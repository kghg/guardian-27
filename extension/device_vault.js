/* Extension-origin IndexedDB stores a non-extractable Web Crypto HMAC key.
 * This is not an OS hardware vault; native ports must use their platform secret store.
 * No creation on verification, no plaintext fallback, no network. */
(function(root){'use strict';
 const DB='guardian-admin-vault-v1',STORE='keys',ID='verifier-hmac';
 function create(){
  let dbPromise,queue=Promise.resolve();
  function db(){return dbPromise ||= new Promise((resolve,reject)=>{
   const r=indexedDB.open(DB,1);r.onupgradeneeded=()=>r.result.createObjectStore(STORE);r.onerror=()=>reject(Error('vault unavailable'));r.onblocked=()=>reject(Error('vault blocked'));r.onsuccess=()=>{r.result.onversionchange=()=>{r.result.close();dbPromise=undefined;};resolve(r.result);};
  }).catch(e=>{dbPromise=undefined;throw e;});}
  async function read(){const d=await db();return new Promise((resolve,reject)=>{const t=d.transaction(STORE,'readonly'),r=t.objectStore(STORE).get(ID);t.oncomplete=()=>resolve(r.result);t.onabort=t.onerror=()=>reject(Error('vault read'));});}
  async function write(key){const d=await db();return new Promise((resolve,reject)=>{const t=d.transaction(STORE,'readwrite');t.objectStore(STORE).add(key,ID);t.oncomplete=()=>resolve();t.onabort=t.onerror=()=>reject(Error('vault write'));});}
  function get(allowCreate=false){const task=queue.catch(()=>{}).then(async()=>{let key=await read();if(!key&&allowCreate){const fresh=await crypto.subtle.generateKey({name:'HMAC',hash:'SHA-256',length:256},false,['sign']);try{await write(fresh);}catch(e){key=await read();if(!key)throw e;}key ||= fresh;}if(!key||key.extractable||key.type!=='secret'||key.algorithm.name!=='HMAC'||key.algorithm.hash.name!=='SHA-256'||key.algorithm.length!==256||!key.usages.includes('sign'))throw Error('vault key unavailable');return key;});queue=task.then(()=>{},()=>{});return task;}
  return Object.freeze({get});
 }
 root.GuardianVault=Object.freeze({create});
})(globalThis);
