const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const code = fs.readFileSync(path.join(__dirname, '../extension/secure_ipc.js'), 'utf8');
const ctx = vm.createContext({TextEncoder, TextDecoder, Uint8Array});
vm.runInContext(code.replace('request,endpoint});', 'request,endpoint,readLimited});'),ctx);
const read = ctx.GuardianIPC.readLimited;
function fixture(parts, length = null) {
  let i = 0;
  return {ok: true, headers:{get:()=>length}, body:{cancel:async()=>{}, getReader:()=>({
    read:async()=>i<parts.length?{done:false,value:parts[i++]}:{done:true}, cancel:async()=>{}
  })}};
}
(async()=>{
  assert.deepEqual(Array.from(await read(fixture([Uint8Array.of(1),Uint8Array.of(2)],'2'),10)),[1,2]);
  await assert.rejects(read(fixture([new Uint8Array(11)]),10), /budget/);
  await assert.rejects(read(fixture([Uint8Array.of(1)],'2'),10), /length/);
  await assert.rejects(read(fixture([], 'NaN'),10), /budget/);
  await assert.rejects(read(fixture(Array(65537).fill(new Uint8Array(0))),10), /budget/);
  console.log('V23 bounded IPC response tests PASS');
})().catch(error=>{console.error(error);process.exitCode=1;});
