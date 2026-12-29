// SPDX-License-Identifier: AGPL-3.0-only
// Event and privacy contract. No network, browser profile or real user values.
const vm=require('node:vm'),assert=require('node:assert/strict'),fs=require('node:fs');
let reads=0,notifications=0;
class Element{
  constructor(attrs={}){this.attrs=attrs;}
  closest(){return null;}
  getAttribute(name){return this.attrs[name]||null;}
  hasAttribute(name){return name in this.attrs;}
  querySelector(){return null;}
}
class HTMLInputElement extends Element{
  constructor(type,attrs={}){super(attrs);this.type=type;this.name=attrs.name||'';}
  get value(){reads++;return 'test marker';}
  getClientRects(){return [1];}
}
class HTMLFormElement extends Element{
  get elements(){return this.fields;}
}
class HTMLButtonElement extends Element{}
const hooks={};
const env={Element,HTMLFormElement,HTMLInputElement,HTMLButtonElement,location:{protocol:'https:'},
  window:{addEventListener:(name,fn)=>{hooks[name]=fn;}},
  GuardianLockedSearch:{matches:v=>v==='test marker'},
  chrome:{runtime:{sendMessage(msg){assert.deepEqual(Object.keys(msg),['type']);
    assert.equal(msg.type,'lockedSearchRedirect');notifications++;}}}};
vm.runInNewContext(fs.readFileSync('review/submission.js','utf8'),env);
assert.deepEqual(Object.keys(hooks).sort(),['click','keydown','submit']);
const query=new HTMLInputElement('search',{name:'q'});
function submit(fields,trusted=true){
  const form=new HTMLFormElement({role:'search'});
  form.fields=fields;
  hooks.submit({type:'submit',isTrusted:trusted,cancelable:true,composedPath:()=>[form],
                preventDefault(){},stopImmediatePropagation(){}});
}
submit([query],false);
for(const other of [new HTMLInputElement('password'),new HTMLInputElement('email'),
   new HTMLInputElement('search',{autocomplete:'one-time-code'}),
   new HTMLInputElement('text',{autocomplete:'cc-number'}),
   new HTMLInputElement('search',{id:'token'}),new HTMLInputElement('search')])
  submit([query,other]);
assert.equal(reads,0);
assert.equal(notifications,0);
submit([query]);
assert.equal(reads,1);
assert.equal(notifications,1);
console.log('PASS explicit submit, synthetic event and six sensitive/ambiguous controls');
