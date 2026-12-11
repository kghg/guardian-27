/* Explicit search submission only. Privacy gates adapted from Basar 1.5.3; never inspect ordinary typing. */
const GuardianSearchGuard=(()=>{
 'use strict';
 if(!/^https?:$/.test(location.protocol))return;
 const lock=GuardianLockedSearch;
 const matches=q=>lock.matches(q)||globalThis.GuardianPersonalTopic?.matches(q)===true;
 const api=globalThis.browser??globalThis.chrome;
 function notify(){try{if(globalThis.browser){Promise.resolve(api.runtime.sendMessage({type:'lockedSearchRedirect'})).catch(()=>{});}else api.runtime.sendMessage({type:'lockedSearchRedirect'},()=>{void api.runtime.lastError;});}catch{}}
 const keys=new Set(['q','p','query','search','search_query','search-query','searchterm','search_term','searchtext','keyword','keywords','term','s','text','k']);
 const label=/^(?:search\b|find\b|recherch(?:e|er)\b|buscar\b|suche\b|pesquisar\b|ricerca\b|cerca\b|поиск|بحث|ابحث|البحث|جستجو|חיפוש|検索|搜索|搜尋|검색|खोज)/iu;
 const sensitive='input[type=password],input[type=email],input[type=tel],input[type=number],input[type=file],[autocomplete~="username" i],[autocomplete~="email" i],[autocomplete~="one-time-code" i],[autocomplete*="password" i],[autocomplete*="cc-" i],[name*=password i],[name*=passcode i],[name=username i],[name=email i],[name=otp i],[name=pin i],[name=cvv i],[name=cvc i],[name=cardnumber i],[name=card_number i],[name*=token i],[name*=secret i]';
 const textField='input:not([type]),input[type=text],input[type=search],textarea,[contenteditable][role=searchbox]';
 const scopeSelector='[role=search],search,reddit-search,reddit-search-large,shreddit-search-bar';
 const pathRx=/(?:^|\/)(?:search(?:\.php|\.aspx?|\/results)?|results|find|query|suche|recherche|buscar|pesquisa|ricerca)\/?$/i;
 const attr=(el,n)=>el?.getAttribute?.(n)||'';
 const formGet=Object.getOwnPropertyDescriptor(HTMLFormElement.prototype,'elements').get;
 function formFields(form){try{const fields=formGet.call(form);return fields.length<=128?Array.from(fields):null;}catch{return null;}}
 function formFor(el){return el?.form||el?.closest?.('form');}
 function sensitiveForm(form){if(!form)return false;const fields=formFields(form);return !fields||fields.some(el=>el.type!=='hidden'&&el.matches(sensitive));}
 function field(el,form=formFor(el)){
  if(!el?.matches?.(textField)||el.disabled||el.readOnly||el.closest(sensitive)||sensitiveForm(form))return false;
  const path=[];for(let n=el;n?.nodeType===1&&path.length<32;n=n.assignedSlot||n.parentElement||n.getRootNode()?.host)path.push(n);
  if(path.some(n=>n.matches(sensitive)))return false;
  const labels=[attr(el,'aria-label'),attr(el,'placeholder')];
  for(const id of attr(el,'aria-labelledby').split(/\s+/).filter(Boolean).slice(0,8))labels.push(el.getRootNode().getElementById?.(id)?.textContent?.slice(0,200)||'');
  for(const l of Array.from(el.labels||[]).slice(0,8))labels.push(l.textContent?.slice(0,200)||'');
  const name=attr(el,'name').toLowerCase();
  if(el.type==='search'||attr(el,'role')==='searchbox'||['search','search_query','search-query','searchterm','search_term','searchtext'].includes(name)||labels.some(x=>label.test(x.trim())))return true;
  if(el.tagName==='TEXTAREA'||el.isContentEditable)return false;
  let action='';try{action=new URL(attr(form,'action'),location.href).pathname;}catch{}
  return keys.has(name)&&(path.some(n=>n.matches(scopeSelector))||!!form&&(form.matches(scopeSelector)||!!attr(form,'action')&&pathRx.test(action)));
 }
 function candidates(fields){if(!fields||fields.length>128)return [];const found=Array.from(fields).filter(el=>field(el));if(found.length<=1)return found; // Do not guess which ambiguous private field is a search field.
  const names=found.map(el=>attr(el,'name').toLowerCase());return names.every(n=>keys.has(n))&&new Set(names).size===names.length?found:[];}
 function decisionValue(value,ev){if(!ev.isTrusted||ev.defaultPrevented||typeof value!=='string'||!matches(value))return false;ev.preventDefault();ev.stopImmediatePropagation();notify();return true;}
 function decision(el,ev){return !!el&&decisionValue(el.isContentEditable?el.textContent:el.value,ev);}
 function decideFields(fields,ev){for(const el of candidates(fields))if(decision(el,ev))return true;return false;}
 const path=e=>e.composedPath?.().filter(n=>n?.nodeType===1)||[];
 const handlers = new Map();
 const listen = (type, fn, capture) => { handlers.set(type, fn); window.addEventListener(type, fn, capture); };
 listen('submit',e=>{const f=path(e)[0];if(f?.matches('form'))decideFields(formFields(f),e);},true);
 listen('keydown',e=>{if(e.key!=='Enter'||e.isComposing||e.keyCode===229||e.repeat||e.shiftKey||e.ctrlKey||e.altKey||e.metaKey)return;const el=path(e).find(n=>n.matches(textField));if(field(el)&&el.tagName!=='TEXTAREA'&&(!el.isContentEditable||attr(el,'role')==='searchbox'))decision(el,e);},true);
 listen('search',e=>{const el=path(e).find(n=>n.matches('input[type=search]'));if(field(el))decision(el,e);},true);
 listen('auxclick',e=>{const a=path(e).find(n=>n.matches('a[href]'));if(a&&typeof GuardianSearch!=='undefined'){const route=GuardianSearch.route(a.href);if(route)decisionValue(route.query,e);}},true);
 listen('click',e=>{const p=path(e);const a=p.find(n=>n.matches('a[href]'));if(a&&typeof GuardianSearch!=='undefined'){const route=GuardianSearch.route(a.href);if(route&&decisionValue(route.query,e))return;}const btn=p.find(n=>n.matches('button,input[type=submit],input[type=image],[role=button]'));if(!btn||btn.matches(':disabled,[aria-disabled=true]'))return;const f=formFor(btn);const named=label.test((attr(btn,'aria-label')||attr(btn,'title')||attr(btn,'value')||btn.textContent||'').trim())||/(?:^|[_-])search(?:[_-](?:box[_-])?)?[_-]?button$/i.test(attr(btn,'data-testid'));if(f){if(['submit','image'].includes(btn.type)||named)decideFields(formFields(f),e);return;}if(!named)return;const region=p.find(n=>n.matches(scopeSelector))||btn.parentElement;if(!region||region===document.body||region===document.documentElement)return;const candidates=region.querySelectorAll(textField);decideFields(candidates,e);},true);
 const watchedRoots = new WeakSet();
 function guardRoot(root) {
  if (!root || watchedRoots.has(root)) return;
  watchedRoots.add(root);
  for (const [type, handler] of handlers) root.addEventListener(type, handler, true);
 }
 // The page scanner reports discovered roots only; no page-world bridge or field values.
 globalThis.GuardianGuardRoot = guardRoot;
 globalThis.GuardianTopicRoots?.forEach(guardRoot);
 let lastNavigation='';
 function checkLocation(){if(typeof GuardianSearch==='undefined')return false;const href=location.href;if(href===lastNavigation)return true;const route=GuardianSearch.route(href);if(!route||!matches(route.query)){lastNavigation='';return false;}lastNavigation=href;if(window!==window.top){location.replace('about:blank');return true;}notify();return true;}
 window.addEventListener('popstate',checkLocation,true);window.addEventListener('pageshow',e=>{if(e.persisted)lastNavigation='';checkLocation();},true);
 checkLocation();
 // Post-navigation fallback for an already committed subframe; never expose the query to another frame.
 api?.runtime?.onMessage?.addListener((message, sender) => {
  if (message?.type !== 'guardianFrameHold' || sender.id !== api.runtime.id || window === window.top) return;
  const route = typeof GuardianSearch !== 'undefined' && GuardianSearch.route(location.href);
  if (route && matches(route.query)) location.replace('about:blank');
 });
 // Used only by cooperating isolated content scripts after a site navigation event.
 return Object.freeze({checkLocation});
})();
