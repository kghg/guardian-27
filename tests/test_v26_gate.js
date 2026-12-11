const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../extension/background.js'), 'utf8');
// Load the real gate helper in isolation, without unrelated worker scheduling.
const start = source.indexOf('const TOPIC_GATE_CSS');
const end = source.indexOf('chrome.runtime.onMessage.addListener', start);
const ctx = vm.createContext({});
vm.runInContext(source.slice(start,end)+';globalThis.install=installTopicGate;',ctx);
(async()=>{
 const calls=[]; const api={runtime:{id:'fixture'},scripting:{insertCSS:async opts=>calls.push(opts)}};
 assert.equal((await ctx.install(api,{id:'other',tab:{id:1},frameId:0,url:'https://fixture.test/'})).ok,false);
 assert.equal((await ctx.install(api,{id:'fixture',tab:{id:1},frameId:0,url:'file:///tmp/test'})).ok,false);
 assert.equal((await ctx.install(api,{id:'fixture',tab:{id:1},frameId:2,documentId:'doc1',url:'https://fixture.test/'})).ok,true);
 assert.equal(calls.length,1);assert.equal(calls[0].origin,'USER');assert.equal(calls[0].target.documentIds[0],'doc1');
 assert.equal((await ctx.install(api,{id:'fixture',tab:{id:1},frameId:2,url:'https://fixture.test/'})).ok,true);
 assert.equal(calls[1].target.frameIds[0],2);
 api.scripting.insertCSS=async()=>{throw Error('unavailable')};
 assert.equal((await ctx.install(api,{id:'fixture',tab:{id:1},frameId:2,url:'https://fixture.test/'})).ok,false);
 console.log('PASS USER CSS broker sender/document checks (mock API, not actual injection)');
})().catch(e=>{console.error(e);process.exitCode=1});
