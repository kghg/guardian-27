// SPDX-License-Identifier: AGPL-3.0-only
// Integrated evaluation only. No input, change, paste or composition listeners.
(()=>{
  'use strict';
  if(!['http:','https:'].includes(location.protocol))return;
  const entries=Object.getOwnPropertyDescriptor(HTMLFormElement.prototype,'elements').get;
  const read=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').get;
  const sensitive=/pass|pwd|account|user|login|email|phone|tel|address|contact|card|payment|billing|secret|token|auth|otp|pin|private|message|comment|chat|coupon|رمز|كلمة السر|مرور|بطاقة|بريد|هاتف|رسالة/i;
  const named=/^(q|search|query|search_query|keyword|searchterm|p)$/i;
  const label=/search|find|بحث|ابحث|חיפוש|buscar|recherche|suche/i;
  const info=e=>['name','id','aria-label','placeholder','title','autocomplete']
    .map(key=>e.getAttribute(key)||'').join(' ');
  const isQuery=q=>GuardianLockedSearch.matches(q)||globalThis.GuardianPersonalTopic?.matches(q)===true;
  function inspect(scope,target){
    if(!(scope instanceof Element)||Element.prototype.closest.call(scope,'[contenteditable]'))return false;
    const attr=Element.prototype.getAttribute;
    const role=attr.call(scope,'role');
    if(sensitive.test(['action','id','name','aria-label'].map(k=>attr.call(scope,k)||'').join(' ')))return false;
    const form=scope instanceof HTMLFormElement;
    const fields=form?entries.call(scope):scope.querySelectorAll('input,textarea,select,button');
    if(!fields.length||fields.length>64||Element.prototype.querySelector.call(scope,'[contenteditable]'))return false;
    const eligible=[];
    for(const field of fields){
      if(field instanceof HTMLButtonElement)continue;
      if(!(field instanceof HTMLInputElement))return false;
      if(['button','submit','reset','hidden'].includes(field.type))continue;
      if(!['search','text'].includes(field.type)||field.disabled||field.readOnly||
         field.closest('[hidden],[inert],[aria-hidden="true"]')||!field.getClientRects().length||
         sensitive.test(info(field))||field.hasAttribute('aria-labelledby')||
         !['','off'].includes((field.getAttribute('autocomplete')||'').toLowerCase()))return false;
      if(field.type!=='search'&&!label.test(info(field))&&
         !(named.test(field.name)&&role==='search'))return false;
      if(Array.from(field.labels||[]).some(l=>sensitive.test(l.textContent)))return false;
      eligible.push(field);
    }
    if(!eligible.length||(target&&!eligible.includes(target)))return false;
    if(eligible.length>1&&(!eligible.every(f=>named.test(f.name))||
        new Set(eligible.map(f=>f.name)).size!==eligible.length))return false;
    // Read only after the entire control group passed classification.
    return eligible.some(f=>isQuery(read.call(f)));
  }
  function explicit(event){
    if(!event.isTrusted||event.defaultPrevented||!event.cancelable)return;
    const item=event.composedPath()[0];
    if(!(item instanceof Element))return;
    let cancel=false;
    if(event.type==='submit'){
      if(item instanceof HTMLFormElement)cancel=inspect(item);
    }else if(event.type==='keydown'){
      if(event.key!=='Enter'||event.isComposing||event.repeat||!(item instanceof HTMLInputElement))return;
      cancel=inspect(item.form||item.closest('[role="search"],search'),item);
    }else{
      const link=item.closest('a[href]');
      if(link){
        const route=GuardianSearch.route(link.href);
        cancel=!!route&&isQuery(route.query);
      }else{
        const button=item.closest('button,input[type="submit"],[role="button"]');
        if(!button)return;
        if(button.type!=='submit'&&!label.test(info(button)+' '+button.textContent.slice(0,64)))return;
        cancel=inspect(button.form||button.closest('[role="search"],search'));
      }
    }
    if(cancel){
      event.preventDefault();
      event.stopImmediatePropagation();
      chrome.runtime.sendMessage({type:'lockedSearchRedirect'},()=>{void chrome.runtime.lastError;});
    }
  }
  for(const type of ['click','keydown','submit'])window.addEventListener(type,explicit,true);
})();
