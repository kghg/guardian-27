(() => {
  'use strict';
  if(!/^https?:$/.test(location.protocol))return;
  const host=location.hostname;
  const adapter=GuardianAdapters.get(host);const UNIT=adapter.unit;
  let fallbackSeen=false;
  const MEDIA='img,video,audio,canvas,object,embed,[style]';
  const SELECT=MEDIA+(UNIT?','+UNIT:'');
  const states=new WeakMap(), roots=new Set();
  let enabled=true, publisherRefetch=false, runtimeMode='rules-only', mediaMode='strict', ready=false, epoch=0, disposed=false;
  const rulesOnly=()=>runtimeMode!=='local-ai'; const metadata=()=>rulesOnly()&&mediaMode==='metadata';
  const queues={text:new Map(),image:new Map(),video:new Map(),audio:new Map()},active={text:0,image:0,video:0,audio:0};
  const limits={text:2,image:1,video:1,audio:1}; const MAX_QUEUE=96;
  const ask=msg=>new Promise(resolve=>{let done=false;const end=v=>{if(done)return;done=true;clearTimeout(timer);resolve(v||{decision:'unknown'});};const timer=setTimeout(()=>end(),['videoUrl','audioUrl'].includes(msg.type)?34000:13000);try{chrome.runtime.sendMessage(msg,r=>end(chrome.runtime.lastError?null:r));}catch{end();}});
  async function askTask(msg,t){for(let i=0;i<3;i++){if(!valid(t))return {decision:'unknown'};const r=await ask(msg);if(!r.retryable||i===2)return r;await new Promise(resolve=>setTimeout(resolve,150*(i+1)));}return {decision:'unknown'};}
  function state(el){let s=states.get(el);if(!s){s={rev:0,signature:null,approved:null,waiting:false,kind:null};states.set(el,s);}return s;}
  function hide(el,kind){el.removeAttribute(kind==='text'?'data-gd-clear':'data-gd-ok');if(kind==='text')el.setAttribute('data-gd-hold','1');if(kind==='video'||kind==='audio')restrictVideo(el);}
  function invalidate(el,kind){const s=state(el);s.rev++;s.signature=null;s.approved=null;s.waiting=false;s.finished=false;hide(el,kind);return s;}
  function mediaSig(el){return JSON.stringify([el.getAttribute('src'),el.getAttribute('srcset'),el.getAttribute('sizes'),el.currentSrc,el.matches('video,audio')?[el.getAttribute('poster'),...Array.from(el.querySelectorAll('source,track'),n=>[n.getAttribute('src'),n.getAttribute('type'),n.getAttribute('srcset')])]:null]);}
  function textOf(el){const chunks=[];let size=0;
    const append=v=>{if(!v)return;size+=v.length;if(size<=10000)chunks.push(v);};
    function collect(root){const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n,count=0;while((n=walker.nextNode())){if(++count>512){size=10001;break;}const p=n.parentElement;if(p&&!p.closest('script,style,textarea,input,[contenteditable]:not([contenteditable="false"])'))append(n.nodeValue);if(size>10000)break;}}
    collect(el);for(const a of ['post-title','subreddit-prefixed-name','author','title','aria-label'])append(el.getAttribute(a));
    const sr=shadow(el);if(sr)collect(sr);
    const children=el.querySelectorAll('[alt],[aria-label],[title]');if(children.length>128)return null;
    for(const c of children)for(const a of ['alt','aria-label','title'])append(c.getAttribute(a));
    return size>10000?null:chunks.join('\n');
  }
  const nearby=new WeakSet(),visible=new WeakSet();const tracked=new Set();
  const viewport=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting)visible.add(e.target);else visible.delete(e.target);}});
  const near=new IntersectionObserver(entries=>{for(const e of entries){if(e.isIntersecting){nearby.add(e.target);discover(e.target);}else nearby.delete(e.target);}},{rootMargin:'400px'});
  function track(el){if(tracked.has(el))return;if(tracked.size>=512){for(const n of tracked){if(!n.isConnected||!nearby.has(n)){near.unobserve(n);viewport.unobserve(n);nearby.delete(n);visible.delete(n);tracked.delete(n);if(tracked.size<512)break;}}}if(tracked.size<512){tracked.add(el);near.observe(el);viewport.observe(el);}}
  function schedule(el,kind,signature){
    const s=state(el);if(s.signature===signature&&(s.waiting||s.approved===signature||s.finished))return;
    s.rev++;s.kind=kind;s.signature=signature;s.approved=null;s.finished=false;s.waiting=false;hide(el,kind);
    if(!enabled||disposed||!el.isConnected||!ready||(rulesOnly()&&kind!=='text'))return;
    const q=queues[kind];if(q.size>=MAX_QUEUE&&!q.has(el)){s.finished=false;s.waiting=false;return;}
    s.waiting=true;q.set(el,{el,kind,signature,rev:s.rev,epoch});pump(kind);
  }
  function valid(t){return enabled&&ready&&!disposed&&t.epoch===epoch&&t.el.isConnected&&state(t.el).rev===t.rev;}
  function pump(kind){const q=queues[kind];while(active[kind]<limits[kind]&&q.size){let pair=q.entries().next().value;for(const candidate of q){if(visible.has(candidate[0])){pair=candidate;break;}if(!nearby.has(pair[0])&&nearby.has(candidate[0]))pair=candidate;}const [el,t]=pair;q.delete(el);if(!valid(t))continue;active[kind]++;run(t).catch(()=>{}).finally(()=>{if(valid(t)){const s=state(el);s.waiting=false;s.finished=true;}active[kind]--;pump(kind);});}}
  async function localSource(src,kind){
    if(src.startsWith('data:'))return src;
    const u=new URL(src,location.href);const blob=u.protocol==='blob:'&&u.origin===location.origin;
    if(!blob&&(u.origin!==location.origin||!['http:','https:'].includes(u.protocol)))return publisherRefetch?src:null;
    if(!blob&&navigator.serviceWorker?.controller)return publisherRefetch?src:null;
    try{
      const r=await fetch(u.href,{mode:'same-origin',cache:blob?'default':'only-if-cached',redirect:'error',credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(2500)});
      if(!r.ok||!r.body)return publisherRefetch?src:null;
      const mime=(r.headers.get('content-type')||'').split(';')[0].toLowerCase();
      const allowed={image:['image/png','image/jpeg','image/gif','image/webp','image/bmp'],video:['video/mp4','video/webm'],audio:['audio/wav','audio/ogg','audio/mpeg','audio/flac']};
      if(!allowed[kind].includes(mime))return null;
      const reader=r.body.getReader();const chunks=[];let n=0;
      try{while(true){const x=await reader.read();if(x.done)break;n+=x.value.byteLength;if(n>4*1024*1024)return null;chunks.push(x.value);}}finally{await reader.cancel().catch(()=>{});}
      if(!n)return null;
      return await new Promise((resolve,reject)=>{const fr=new FileReader();fr.onload=()=>resolve(fr.result);fr.onerror=reject;fr.readAsDataURL(new Blob(chunks,{type:mime}));});
    }catch{return publisherRefetch?src:null;}
  }
  async function run(t){const {el,kind,signature}=t;const s=state(el);
    if(kind==='text'){
      if(signature===null)return;const r=await askTask({type:'text',kind:'post',text:signature},t);
      if(valid(t)&&textOf(el)===signature&&r.decision==='allow'){s.approved=signature;el.removeAttribute('data-gd-hold');el.removeAttribute('data-gd-unit-block');el.setAttribute('data-gd-clear','1');}return;
    }
    if(mediaSig(el)!==signature||el.closest('picture'))return;
    if(kind==='video'||kind==='audio'){
      const src=el.currentSrc||el.getAttribute('src');if(!src||el.srcObject||el.querySelector('track'))return;
      const input=await localSource(src,kind);if(!input||!valid(t)||mediaSig(el)!==signature)return;
      const r=await askTask({type:kind+'Url',src:input},t);
      if(!valid(t)||mediaSig(el)!==signature||r.decision!=='allow'||typeof r.render_data!=='string'||!r.render_data.startsWith(kind==='video'?'data:video/webm;base64,':'data:audio/wav;base64,'))return;
      s.render=r.render_data;restrictVideo(el);el.removeAttribute('autoplay');el.removeAttribute('poster');el.setAttribute('src',s.render);
      const reveal=()=>{if(valid(t)&&el.getAttribute('src')===s.render&&el.currentSrc===s.render&&!el.srcObject&&!el.hasAttribute('poster')&&!el.querySelector('track')&&el.readyState>=2){s.signature=mediaSig(el);s.approved=s.signature;el.setAttribute('data-gd-ok','1');el.controls=true;/* no autoplay; user can unmute only after exact approval */}};
      el.addEventListener('loadeddata',reveal,{once:true});el.load();reveal();return;
    }
    const src=el.currentSrc||el.getAttribute('src');if(!src)return;
    const input=await localSource(src,'image');if(!input||!valid(t)||mediaSig(el)!==signature)return;
    const r=await askTask({type:'imageUrl',src:input},t);
    if(!valid(t)||mediaSig(el)!==signature||r.decision!=='allow'||typeof r.render_data!=='string'||!r.render_data.startsWith('data:image/png;base64,'))return;
    // Bind the rendered bytes to the exact canonical image inspected by the server.
    s.render=r.render_data;el.removeAttribute('srcset');el.removeAttribute('sizes');el.setAttribute('src',s.render);
    // A load event (or complete image) must confirm the exact resource. Never reveal the old pixels.
    const reveal=()=>{if(valid(t)&&el.getAttribute('src')===s.render&&!el.hasAttribute('srcset')&&!el.closest('picture')&&el.currentSrc===s.render&&el.complete&&el.naturalWidth){s.signature=mediaSig(el);s.approved=s.signature;el.setAttribute('data-gd-ok','1');}};
    el.addEventListener('load',reveal,{once:true});reveal();
  }
  function shadow(el){try{return chrome.dom?.openOrClosedShadowRoot?.(el)||el.shadowRoot;}catch{return el.shadowRoot;}}
  function restrictVideo(el){try{if(!el.muted)el.muted=true;if(!el.paused)el.pause();}catch{} }
  function discover(el){if(!el||el.nodeType!==1||!el.isConnected||!enabled)return;
    if(rulesOnly()&&el.matches('img,video,audio,canvas,object,embed')){if(!metadata()){el.removeAttribute('data-gd-ok');if(el.matches('video,audio'))restrictVideo(el);}return;}
    if(el.matches('video,audio')){
      const s=state(el),kind=el.tagName.toLowerCase();
      track(el);if(s.approved===mediaSig(el)&&s.render===el.currentSrc&&!el.srcObject)return;
      restrictVideo(el);el.removeAttribute('data-gd-ok');
      if(s.render&&el.getAttribute('src')===s.render&&!el.hasAttribute('poster')&&!el.srcObject&&(s.waiting||s.finished))return;
      if(!el.currentSrc&&!el.getAttribute('src'))return;schedule(el,kind,mediaSig(el));return;
    }
    if(el.tagName==='IMG'){track(el);
      const s=state(el);const sig=mediaSig(el);if(!s.approved)el.removeAttribute('data-gd-ok');
      if(el.closest('picture')){invalidate(el,'image');s.render=null;return;}
      if(s.render&&el.getAttribute('src')===s.render&&!el.hasAttribute('srcset')&&!el.closest('picture')){
        if(s.approved&&el.currentSrc===s.render)return;
        if(s.waiting||s.finished)return;
      }
      if(!el.currentSrc&&!el.getAttribute('src'))return;
      schedule(el,'image',sig);
    }
    if(!metadata()&&el.style?.backgroundImage&&el.style.backgroundImage!=='none')el.setAttribute('data-gd-bg','1');else el.removeAttribute('data-gd-bg');
    if(UNIT&&el.matches(UNIT)){if(!fallbackSeen&&!el.matches(adapter.known)){fallbackSeen=true;document.documentElement?.setAttribute('data-gd-coverage','fallback');}track(el);if(!state(el).approved)el.removeAttribute('data-gd-clear');const text=textOf(el);if(text===null){invalidate(el,'text');return;}schedule(el,'text',text);}
  }
  // Scan in bounded chunks, not a recursive full-tree query on every mutation.
  const walkers=[];let walking=false;const MAX_WALKERS=64;
  function scan(root){if(!root||walkers.length>=MAX_WALKERS)return;walkers.push({root,walker:document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT),first:true});if(!walking){walking=true;setTimeout(walk,0);}}
  function walk(){const start=performance.now();while(walkers.length&&performance.now()-start<2){const w=walkers[0];const el=w.first?(w.first=false,w.root):w.walker.nextNode();if(!el){walkers.shift();continue;}if(el.nodeType===1){if(el.matches(SELECT))discover(el);const sr=shadow(el);if(sr)observe(sr);}}if(walkers.length)setTimeout(walk,0);else walking=false;}
  const dirty=new Set();let dirtyScheduled=false;
  function enqueue(el){if(dirty.size<512)dirty.add(el);if(!dirtyScheduled){dirtyScheduled=true;setTimeout(flushDirty,0);}}
  function flushDirty(){const start=performance.now();while(dirty.size&&performance.now()-start<2){const el=dirty.values().next().value;dirty.delete(el);discover(el);}if(dirty.size)setTimeout(flushDirty,0);else dirtyScheduled=false;}
  const ATTR=['src','srcset','sizes','poster','style','class','data-testid','post-title','subreddit-prefixed-name','author','title','aria-label','alt','href','data-gd-ok','data-gd-clear','data-gd-disabled','data-gd-media-mode'];
  function parentUnit(el){if(!UNIT||!el)return;let u=el.closest?.(UNIT);if(!u){const r=el.getRootNode?.();u=r?.host?.closest?.(UNIT);}return u;}
  const observer=new MutationObserver(records=>{
    const units=new Set(),images=new Set(),videos=new Set();
    for(const m of records){const el=m.target.nodeType===1?m.target:m.target.parentElement;
      if(!el)continue;
      // DOM markers are presentation hints, not trusted approvals. Remove forged markers
      // when observed. This is not an atomic security boundary against hostile pages.
      if(m.type==='attributes'&&['data-gd-ok','data-gd-clear','data-gd-disabled','data-gd-media-mode'].includes(m.attributeName)){
        if(!enabled)continue;
        if(m.attributeName==='data-gd-media-mode'){const expected=metadata()?'metadata':null;if(el===document.documentElement&&el.getAttribute('data-gd-media-mode')!==expected){if(expected)el.setAttribute('data-gd-media-mode',expected);else el.removeAttribute('data-gd-media-mode');}continue;}
        if(m.attributeName==='data-gd-disabled'){if(el.hasAttribute('data-gd-disabled'))el.removeAttribute('data-gd-disabled');continue;}
        if(!el.hasAttribute(m.attributeName))continue;
        const s=states.get(el);
        const approved=m.attributeName==='data-gd-ok' ? s?.approved&&s.render===el.currentSrc&&s.approved===mediaSig(el)&&!el.srcObject : s?.approved!==null&&s?.approved!==undefined&&s.approved===textOf(el);
        if(!approved)el.removeAttribute(m.attributeName);
        continue;
      }
      if(!rulesOnly()&&m.type==='attributes'&&el.tagName==='IMG'&&['src','srcset','sizes'].includes(m.attributeName)){
        const s=state(el);if(!(s.render&&el.getAttribute('src')===s.render&&!el.hasAttribute('srcset')&&!el.closest('picture'))){invalidate(el,'image');s.render=null;images.add(el);}
      }
      if(!rulesOnly()&&m.type==='attributes'&&el.matches('video,audio')&&['src','poster'].includes(m.attributeName)){const s=state(el);if(!(s.render&&el.getAttribute('src')===s.render&&!el.hasAttribute('poster')&&!el.srcObject)){invalidate(el,el.tagName.toLowerCase());s.render=null;restrictVideo(el);videos.add(el);}}
      if(!rulesOnly()&&m.type==='attributes'&&['SOURCE','TRACK'].includes(el.tagName)){const v=el.closest('video,audio');if(v){invalidate(v,v.tagName.toLowerCase());state(v).render=null;restrictVideo(v);videos.add(v);}const im=el.closest('picture')?.querySelector('img');if(im){invalidate(im,'image');images.add(im);}}
      if(m.type==='attributes'&&m.attributeName==='style')enqueue(el);
      if(m.type==='childList'){const v=!rulesOnly()&&el.closest?.('video,audio');if(v){invalidate(v,v.tagName.toLowerCase());state(v).render=null;restrictVideo(v);videos.add(v);}for(const n of m.addedNodes)if(n.nodeType===1){if(n.matches(SELECT))enqueue(n);scan(n);}}
      const u=parentUnit(el);if(u&&!(m.type==='attributes'&&['src','srcset','sizes','style'].includes(m.attributeName))){invalidate(u,'text');units.add(u);}
    }
    for(const u of units)enqueue(u);for(const im of images)enqueue(im);for(const v of videos)enqueue(v);
    // Detached shadow roots must not be retained.
    if([...roots].some(r=>r!==document&&!r.host.isConnected)){observer.disconnect();for(const r of [...roots]){if(r!==document&&!r.host.isConnected)roots.delete(r);else attach(r);}}
  });
  function attach(root){observer.observe(root,{subtree:true,childList:true,characterData:!!UNIT,attributes:true,attributeFilter:ATTR});}
  function observe(root){if(roots.has(root)||roots.size>=128)return;roots.add(root);if(root!==document){const st=document.createElement('style');st.textContent='img:not([data-gd-ok]),video:not([data-gd-ok]),audio:not([data-gd-ok]),canvas,object,embed,[data-gd-bg],[data-gd-hold]{opacity:0!important;visibility:hidden!important;pointer-events:none!important}'+(UNIT?UNIT.split(',').map(x=>x+':not([data-gd-clear])').join(',')+'{opacity:0!important;visibility:hidden!important}':'');st.textContent+=':host-context(html[data-gd-media-mode=metadata]) img:not([data-gd-ok]),:host-context(html[data-gd-media-mode=metadata]) video:not([data-gd-ok]),:host-context(html[data-gd-media-mode=metadata]) audio:not([data-gd-ok]),:host-context(html[data-gd-media-mode=metadata]) canvas,:host-context(html[data-gd-media-mode=metadata]) object,:host-context(html[data-gd-media-mode=metadata]) embed,:host-context(html[data-gd-media-mode=metadata]) [data-gd-bg]{opacity:revert!important;visibility:revert!important;pointer-events:revert!important}';st.textContent+=':host-context(html:not([data-gd-disabled]):not([data-gd-media-mode=metadata])) svg image,:host-context(html:not([data-gd-disabled]):not([data-gd-media-mode=metadata])) svg foreignObject,:host-context(html:not([data-gd-disabled]):not([data-gd-media-mode=metadata])) input[type=image]{opacity:0!important;visibility:hidden!important;pointer-events:none!important}:host-context(html:not([data-gd-disabled]):not([data-gd-media-mode=metadata])) *,:host-context(html:not([data-gd-disabled]):not([data-gd-media-mode=metadata])) *::before,:host-context(html:not([data-gd-disabled]):not([data-gd-media-mode=metadata])) *::after{background-image:none!important;list-style-image:none!important;border-image-source:none!important}';root.append(st);}attach(root);scan(root);}
  function mediaEvent(ev){const el=ev.target;if(!enabled||!el?.matches)return;if(rulesOnly()){if(!metadata()&&el.matches('video,audio'))restrictVideo(el);return;}if(el.matches('video,audio')){const s=state(el);if(s.approved===mediaSig(el)&&s.render===el.currentSrc&&!el.srcObject)return;if(s.approved){invalidate(el,el.tagName.toLowerCase());s.render=null;}restrictVideo(el);discover(el);return;}if(el.tagName==='IMG'){const s=state(el);if(s.approved&&mediaSig(el)!==s.approved){invalidate(el,'image');s.render=null;}discover(el);}}
  for(const e of ['load','play','playing','volumechange','loadedmetadata','loadeddata','emptied'])document.addEventListener(e,mediaEvent,true);
  function refresh(){epoch++;for(const q of Object.values(queues))q.clear();if(!enabled||(!UNIT&&metadata())){observer.disconnect();near.disconnect();viewport.disconnect();tracked.clear();roots.clear();dirty.clear();walkers.length=0;return;}if(!roots.has(document)){observe(document);return;}for(const r of roots){for(const el of r.querySelectorAll('img,video,audio'+(UNIT?','+UNIT:''))){if(rulesOnly()&&el.matches('img,video,audio')){if(!metadata()){el.removeAttribute('data-gd-ok');if(el.matches('video,audio'))restrictVideo(el);}continue;}invalidate(el,el.matches('img')?'image':el.matches('video,audio')?el.tagName.toLowerCase():'text');state(el).render=null;state(el).finished=false;}scan(r);}}
  let statusRev=0,pauseTimer;async function status(){document.documentElement?.setAttribute('data-gd-pending','1');clearTimeout(pauseTimer);const id=++statusRev;const r=await ask({type:'status'});if(id!==statusRev||disposed)return;enabled=!(r.enabled===false&&Number.isFinite(r.pauseRemaining)&&r.pauseRemaining>0&&r.pauseRemaining<=300000);if(!enabled)pauseTimer=setTimeout(()=>{document.documentElement?.removeAttribute('data-gd-disabled');enabled=true;ready=false;status();},Math.max(1,Math.min(5000,r.pauseRemaining)));publisherRefetch=false;runtimeMode=r.runtimeMode==='local-ai'?'local-ai':'rules-only';mediaMode=r.mediaMode==='metadata'?'metadata':'strict';ready=true;if(metadata())document.documentElement?.setAttribute('data-gd-media-mode','metadata');else document.documentElement?.removeAttribute('data-gd-media-mode');if(!enabled){document.documentElement?.setAttribute('data-gd-disabled','1');for(const el of document.querySelectorAll('[data-gd-hold]'))el.removeAttribute('data-gd-hold');}else document.documentElement?.removeAttribute('data-gd-disabled');refresh();document.documentElement?.removeAttribute('data-gd-pending');}
  // Trusted-context storage cannot be read here; background broadcasts policy changes.
  chrome.runtime.onMessage.addListener(m=>{if(m?.type==='policyChanged'){document.documentElement?.removeAttribute('data-gd-disabled');document.documentElement?.removeAttribute('data-gd-media-mode');enabled=true;ready=false;epoch++;for(const q of Object.values(queues))q.clear();status();}});
  addEventListener('pagehide',e=>{if(!e.persisted){disposed=true;observer.disconnect();near.disconnect();viewport.disconnect();roots.clear();tracked.clear();dirty.clear();walkers.length=0;for(const q of Object.values(queues))q.clear();}else refresh();});
  addEventListener('pageshow',e=>{if(e.persisted){document.documentElement?.removeAttribute('data-gd-disabled');status();}});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!enabled){document.documentElement?.removeAttribute('data-gd-disabled');status();}});
  status();
})();
