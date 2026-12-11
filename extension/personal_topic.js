/* Private owner-selected topic exclusion, distinct from explicit-content classification.
 * Public page text only; never reads input values, sends messages, or logs text.
 * DOM-level best effort, not a network/OS security boundary.
 */
(function (root) {
  'use strict';
  const normalize = text => text.normalize('NFKD').toLowerCase()
    .replace(/[\p{Mn}\p{Cf}\p{Default_Ignorable_Code_Point}\u0640]/gu, '')
    .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه');
  const maps = (typeof GuardianLockedData !== 'undefined' ? GuardianLockedData :
    typeof require === 'function' ? require('./locked_search_data.js') : null)?.maps || {};
  const tokens = text => normalize(text).match(/[\p{L}\p{N}]+/gu) || [];
  const translate = (word, table) => Array.from(word, c => table?.[c] ?? c).join('');
  function variants(word) {
    if (/^[a-z]+$/.test(word) && !word.endsWith('s') && !/(.)\1\1/u.test(word)) return [word];
    const result = new Set([word]);
    const normalized = /^[\x00-\x7f]+$/.test(word) ? word : translate(translate(word, maps._DIGITS), maps._HOMOGLYPH);
    result.add(normalized);
    // Runs of three or more identical letters ("seeex") collapse to one; two-letter doubles are left alone.
    if (/(.)\1\1/u.test(normalized)) result.add(normalized.replace(/(.)\1{2,}/gu, '$1'));
    if (/[a-z]/.test(normalized)) result.add(translate(normalized, maps._LEET));
    for (const base of [...result]) {
      if (/^[\u0600-\u06ff]+$/u.test(base)) {
        let layer = [base];
        for (let depth = 0; depth < 2; depth++) {
          const next = [];
          for (const value of layer) {
            if (value.startsWith('لل')) next.push('ال' + value.slice(2));
            if ('وفبكل'.includes(value[0])) next.push(value.slice(1));
            if (value.startsWith('ال')) next.push(value.slice(2));
          }
          layer = next.filter(value => value.length >= 3 && !result.has(value));
          for (const value of layer) result.add(value);
        }
      } else if (/^[a-z]+$/.test(base)) {
        if (base.length > 4 && base.endsWith('es')) result.add(base.slice(0, -2));
        if (base.length > 3 && base.endsWith('s')) result.add(base.slice(0, -1));
      }
    }
    return [...result];
  }
  // Explicit topic vocabulary, not a classifier. Broad ambiguous terms such as
  // "video", "adult", and "training" remain in the owner's search policy only.
  const terms = [
    'sex', 'sexual', 'sexuality', 'sexually', 'sexual health', 'sex education',
    'porn', 'pornography', 'pornographic', 'erotic', 'erotica', 'nudity',
    'masturbation', 'masturbate', 'nsfw', 'hentai',
    'gay', 'lesbian', 'lesbians', 'bisexual', 'bisexuality', 'homosexual',
    'homosexuality', 'transgender', 'transgenderism', 'queer', 'lgbt', 'lgbtq',
    'lgbtqia', 'same-sex', 'gender identity', 'gender fluid', 'nonbinary',
    'non binary', 'sexual orientation', 'pride month', 'femboy', 'crossdressing',
    'جنس', 'الجنس', 'جنسي', 'الجنسي', 'الجنسية المثلية', 'تثقيف جنسي', 'صحة جنسية', 'علاقة جنسية',
    'ميول جنسية', 'إباحية', 'إباحي', 'الاباحية', 'اباحيات', 'سكس', 'سيكس',
    'عري', 'العري', 'استمناء', 'الاستمناء', 'عادة سرية', 'مثلية', 'المثلية',
    'مثلي', 'مثليين', 'مثليات', 'مثلي الجنس', 'علاقات مثلية',
    'المثليين', 'المثليين جنسيا', 'شذوذ', 'الشذوذ', 'لواط', 'اللواط',
    'سحاق', 'السحاق', 'سحاقيات', 'متحول جنسيا', 'متحولة جنسيا',
    'المتحولين جنسيا', 'التحول الجنسي', 'هوية جندرية', 'ترانس', 'جندر'
  ];
  const core = typeof GuardianLockedSearch !== 'undefined' ? GuardianLockedSearch :
    typeof require === 'function' ? require('./locked_search.js') : null;
  const scanner = core?.createTextScanner(terms, tokens, variants);
  function matches(text) {
    if (!scanner) return typeof text === 'string' && text.length > 0;
    return scanner.scan(text);
  }
  const policy = Object.freeze({matches, termCount: terms.length});
  if (typeof module !== 'undefined') module.exports = policy;
  root.GuardianPersonalTopic = policy;
  if (typeof document === 'undefined' || !/^https?:$/.test(location.protocol)) return;
  const doc = document;
  const marker = 'data-guardian-topic-state';
  const excluded = 'script,style,noscript,template,textarea,input,select,option,[contenteditable],[role="textbox"],[role="searchbox"]';
  const roots = new Set();
  // A bounded registry, exposed only to cooperating scripts in the isolated world.
  root.GuardianTopicRoots = roots;
  const maxRoots = 2048;
  function shadowOf(element) {
    try { return element.shadowRoot || root.chrome?.dom?.openOrClosedShadowRoot?.(element) || root.browser?.dom?.openOrClosedShadowRoot?.(element) || null; }
    catch { return null; }
  }
  function privateAncestor(element) {
    for (let current = element; current; current = current.getRootNode()?.host) {
      if (current.closest(excluded)) return true;
    }
    return false;
  }
  const queue = [];
  let queued = new WeakSet();
  let dirty = new WeakSet();
  let blocked = false, scheduled = false, href = location.href, ready = false;
  // One queued turn at a time. MessageChannel avoids nested setTimeout clamping,
  // but the browser can still delay a turn. Time budget remains unchanged.
  const channel = typeof MessageChannel === 'function' ? new MessageChannel() : null;
  if (channel) channel.port1.onmessage = () => drain();
  function scheduleDrain() {
    if (scheduled || blocked) return;
    scheduled = true;
    if (channel) channel.port2.postMessage(0);
    else setTimeout(drain, 0);
  }
  // Use exactly the same context for a mutation rescan as for the initial scan.
  // Rescanning only a newly inserted text node can miss a word split across
  // its unchanged siblings, and a removal can join two previously safe fragments.
  const textGroupSelector = 'p,li,article,h1,h2,h3,h4,h5,h6,td,div,section';
  function mutationContext(node) {
    const element = node.nodeType === 1 ? node : node.parentElement;
    if (!element) {
      const tree = node.nodeType === 11 ? node : node.getRootNode();
      return roots.has(tree) && !privateAncestor(tree.host) ? tree : null;
    }
    if (privateAncestor(element)) return null;
    return element.closest(textGroupSelector) || element;
  }
  let carry = '', carryParent = null;
  function gate() {
    const element = doc.documentElement;
    const state = blocked ? 'blocked' : ready ? 'ready' : 'pending';
    if (element && element.getAttribute(marker) !== state) element.setAttribute(marker, state);
  }
  function block() {
    blocked = true;
    queue.length = 0;
    gate();
  }
  function scanText(node) {
    const parent = node.parentElement || node.getRootNode()?.host;
    if (!parent || privateAncestor(parent)) { carry = ''; carryParent = null; return; }
    const text = node.data;
    // A huge untrusted text node must not monopolize the main thread or be silently allowed.
    if (text.length > 32768) { block(); return; }
    const group = parent.closest(textGroupSelector) || parent;
    if (group !== carryParent) carry = '';
    if (matches(carry + text) || (carry && matches(carry + ' ' + text))) { block(); return; }
    carry = (carry + text).slice(-160);
    carryParent = group;
  }
  function enqueue(node, discovery = false) {
    if (!node || blocked || (node.nodeType === 1 && privateAncestor(node))) return;
    if (queued.has(node)) { if (!discovery) dirty.add(node); return; }
    if (!discovery && queue.length >= maxRoots + 64) {
      // Backpressure: keep the page hidden until a fresh full scan completes.
      queue.length = 0; queued = new WeakSet(); dirty = new WeakSet(); resetRoots(); queued.add(doc);
      queue.push({node:doc, walker:doc.createTreeWalker(doc, (NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT)), first:false});
    } else {
      queued.add(node);
      queue.push({node, walker:node.nodeType === 3 ? null : doc.createTreeWalker(node, (NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT)), first:true});
    }
    ready = false;
    gate();
    scheduleDrain();
  }
  function registerShadow(node) {
    const shadow = shadowOf(node);
    if (!shadow || roots.has(shadow)) return;
    if (roots.size >= maxRoots) { block(); return; }
    roots.add(shadow);
    observer.observe(shadow, {subtree:true, childList:true, characterData:true,
      attributes:true, attributeFilter:['alt','title','aria-label','contenteditable','role','type']});
    root.GuardianGuardRoot?.(shadow);
    enqueue(shadow, true);
  }
  function drain() {
    scheduled = false;
    if (blocked) return;
    const start = performance.now();
    let visited = 0;
    while (queue.length && !blocked && visited++ < 1024 && performance.now() - start < 2) {
      const job = queue[0];
      const node = job.first && (job.node.nodeType === 3 || job.node.nodeType === 1) ? job.node : job.walker?.nextNode();
      job.first = false;
      if (node && node.isConnected) {
        if (node.nodeType === 3) scanText(node);
        else if (node.nodeType === 1 && !privateAncestor(node)) {
          registerShadow(node);
          if (blocked) return;
          for (const attribute of ['alt','title','aria-label']) {
            const value = node.getAttribute(attribute);
            if (value && (value.length > 32768 || matches(value))) { block(); return; }
          }
        }
      }
      else if (node) { /* Detached node; continue its iterator. */ }
      else { queued.delete(job.node); queue.shift(); carry = ''; carryParent = null; if(dirty.has(job.node)){dirty.delete(job.node); enqueue(job.node);} }
    }
    if (blocked) return;
    if (queue.length) scheduleDrain();
    else { ready = true; gate(); }
  }
  function navigation() {
    if (href === location.href) return;
    href = location.href; blocked = false; ready = false;
    queue.length = 0; queued = new WeakSet(); dirty = new WeakSet(); resetRoots(); carry = ''; carryParent = null;
    enqueue(doc);
  }
  const observer = new MutationObserver(records => {
    navigation();
    if (!blocked && records.some(change => change.type === 'childList' && change.removedNodes.length) && [...roots].some(shadow => !shadow.host.isConnected)) {
      resetRoots(); enqueue(doc);
    }
    if (!blocked) {
      for (const change of records) {
        if (change.type === 'attributes' && change.attributeName !== marker) {
          // A change of privacy scope can make previously excluded public text visible.
          if (['contenteditable','role','type'].includes(change.attributeName)) {
            const context = mutationContext(change.target);
            if (context) enqueue(context);
          } else enqueue(change.target);
        } else if (change.type === 'characterData') {
          const context = mutationContext(change.target);
          if (context) enqueue(context);
        } else if (change.type === 'childList') {
          const target = change.target;
          const context = mutationContext(target);
          // Coalesce contextual jobs in the existing bounded queue. For large
          // document roots, block-level additions can be inspected independently.
          const rootAppend = context &&
            (context === doc.body || context === doc.documentElement) &&
            !change.removedNodes.length && change.addedNodes.length &&
            Array.from(change.addedNodes).every(node => node.nodeType === 1 && node.matches(textGroupSelector));
          if (context && !rootAppend) enqueue(context);
          else if (!context && target.nodeType === 11 && roots.has(target)) enqueue(target);
          else if (rootAppend || target.nodeType === 9) for (const node of change.addedNodes) {
            if (node.nodeType === 1) enqueue(node);
            else if (node.nodeType === 3) enqueue(node.parentElement || node);
          }
        }
      }
    }
    gate();
  });
  function resetRoots() {
    observer.disconnect();
    roots.clear();
    observer.observe(doc, {subtree:true, childList:true, characterData:true, attributes:true, attributeFilter:[marker,'alt','title','aria-label','contenteditable','role','type']});
  }
  resetRoots();
  // A host can attach a shadow tree after insertion without a light-DOM mutation.
  // Discovery is best-effort: do not claim a pre-paint guarantee for those trees.
  let discoveryWalker = null;
  let discoveryRootQueue = [];
  function discover() {
    if (blocked || doc.visibilityState === 'hidden') {
      discoveryWalker = null; discoveryRootQueue = [];
      setTimeout(discover, 2000); return;
    }
    if (!discoveryWalker && !discoveryRootQueue.length) discoveryRootQueue = [doc, ...roots];
    const started = performance.now();
    let visited = 0;
    while (!blocked && visited++ < 512 && performance.now() - started < 2) {
      if (!discoveryWalker) {
        if (!discoveryRootQueue.length) break;
        discoveryWalker = doc.createTreeWalker(discoveryRootQueue.shift(), NodeFilter.SHOW_ELEMENT);
      }
      const element = discoveryWalker.nextNode();
      if (!element) { discoveryWalker = null; continue; }
      if (element.isConnected && !privateAncestor(element)) registerShadow(element);
    }
    setTimeout(discover, discoveryWalker || discoveryRootQueue.length ? 25 : 2000);
  }
  setTimeout(discover, 2000);
  root.addEventListener('popstate', navigation, true);
  root.addEventListener('pageshow', navigation, true);
  gate(); enqueue(doc);
  // No page data is transmitted. The broker derives the destination from the trusted sender.
  try {
    const api = root.browser ?? root.chrome;
    if (api?.runtime?.getManifest?.().permissions?.includes('scripting')) {
      if (root.browser) Promise.resolve(api.runtime.sendMessage({type:'guardianTopicGate'})).catch(() => {});
      else api.runtime.sendMessage({type:'guardianTopicGate'}, () => { void api.runtime.lastError; });
    }
  } catch { /* Author-origin gate remains; no claim of tamper resistance. */ }
})(globalThis);
