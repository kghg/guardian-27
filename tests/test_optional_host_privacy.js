// Exercise the real options script against synthetic browser APIs only.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

async function exercise(outcome) {
  const handlers = new Map();
  const elements = new Map();
  const requested = [];
  const expected = ['http://*/*', 'https://*/*'];
  let granted = false;
  const document = {
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, {
        addEventListener(event, fn) { handlers.set(id + '/' + event, fn); }
      });
      return elements.get(id);
    }
  };
  const chrome = {
    runtime: {sendMessage: async () => ({ok: false, error: 'fixture'})},
    permissions: {
      async contains({origins}) {
        assert.deepEqual([...origins], expected);
        return granted;
      },
      async request({origins}) {
        requested.push([...origins]);
        if (outcome === 'error') throw Error('synthetic refusal');
        granted = outcome === 'grant';
        return granted;
      }
    }
  };
  const source = fs.readFileSync(path.join(__dirname, '../extension/options.js'), 'utf8');
  vm.runInNewContext(source, {document, chrome, GuardianLockedData: {terms: []}});
  await new Promise(resolve => setImmediate(resolve));
  assert.deepEqual(requested, []);
  assert.equal(elements.get('grantGate').disabled, false);
  await handlers.get('grantGate/click')();
  assert.deepEqual(requested, [expected]);
  assert.equal(elements.get('grantGate').disabled, outcome === 'grant');
}

(async () => {
  for (const choice of ['refuse', 'error', 'grant']) await exercise(choice);
  console.log('PASS optional host access requires a click, no automatic retry');
})().catch(error => { console.error(error); process.exitCode = 1; });
