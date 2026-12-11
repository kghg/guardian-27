const $=id=>document.getElementById(id);
const msg=t=>{$('msg').textContent=t;};
const admin=(action,extra={})=>chrome.runtime.sendMessage({type:'guardianAdmin',action,...extra});
const auth=()=>({password:$('password').value,kind:$('useRecovery').checked?'recovery':'password'});
let busy=false,timer;
function clearSecrets(){for(const id of ['password','newPassword','confirmPassword','token'])$(id).value='';}
function showReminders(r){$('reminders').replaceChildren(...(r.reminders||[]).map(t=>{const p=document.createElement('p');p.textContent=t;return p;}));$('reflection').hidden=!r.pending;$('confirmDisable').hidden=r.pendingKind==='settings';$('confirmDisable').disabled=!r.pending||r.waitMs>0||r.stage!==1;$('reflectDisable').disabled=!r.pending||r.waitMs>0||r.stage===1||r.pendingKind==='settings';$('secondReminder').hidden=r.stage!==1;clearTimeout(timer);if(!r.enabled){timer=setTimeout(()=>load(false),1000);}if(r.pending&&r.waitMs>0){$('countdown').textContent=`يمكنك إعادة النظر بعد ${Math.ceil(r.waitMs/1000)} ثانية.`;timer=setTimeout(()=>load(false),Math.min(r.waitMs,1000));}else $('countdown').textContent=r.pending?(r.pendingKind==='settings'?'يمكنك إبقاء الحماية أو إعادة الحفظ بكلمة مرور الإدارة.':'يمكنك إبقاء الحماية أو تأكيد الإيقاف بكلمة مرور الإدارة.') :'';}
async function load(fill=true){try{const r=await admin('status');if(!r.ok)return msg(r.error);$('status').textContent=r.enabled?'الحماية العامة مفعّلة':'الفحص الاختياري متوقف مؤقتًا؛ حماية البحث والنطاقات مستمرة';$('enroll').hidden=r.enrolled;$('rotate').hidden=!r.enrolled;$('legacyNote').hidden=!r.legacy;$('disable').hidden=!r.enabled;$('enable').hidden=r.enabled;$('save').disabled=!r.enrolled;$('test').disabled=!r.enrolled;if(fill){const s=r.settings;for(const k of ['serverUrl','runtimeMode','mediaMode'])$(k).value=s[k];$('publisherRefetch').checked=s.publisherRefetch;$('redirectTerms').value=s.redirectTerms.join('\n');$('token').placeholder=s.hasToken?'رمز محفوظ — اتركه فارغًا للإبقاء عليه':'من ملف الإعداد المحلي';}showReminders(r);}catch{msg('تعذر الاتصال بخدمة الإضافة.');}}
async function act(fn){if(busy)return;busy=true;try{await fn();}catch{msg('تعذر إكمال الإجراء.');}finally{clearSecrets();busy=false;}}
for(const action of ['enroll','rotate'])$(action).addEventListener('click',()=>act(async()=>{if($('newPassword').value!==$('confirmPassword').value)return msg('عبارتا المرور غير متطابقتين.');const r=await admin(action,{...auth(),newPassword:$('newPassword').value});if(r.ok){$('recoveryCode').textContent=r.recovery;$('recoveryBox').hidden=false;msg('تم حفظ التحقق. احفظ رمز الاستعادة خارج الجهاز في مكان آمن.');await load();}else msg(r.error);}));
$('hideRecovery').addEventListener('click',()=>{$('recoveryCode').textContent='';$('recoveryBox').hidden=true;});
$('save').addEventListener('click',()=>act(async()=>{const r=await admin('save',{...auth(),reflect:$('reflectSettings').checked,settings:{serverUrl:$('serverUrl').value.trim(),token:$('token').value.trim(),runtimeMode:$('runtimeMode').value,mediaMode:$('mediaMode').value,publisherRefetch:$('publisherRefetch').checked,redirectTerms:$('redirectTerms').value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean)}});msg(r.ok?'تم الحفظ. أعد تحميل التبويبات.':r.error);if(r.ok)await load();else await load(false);}));
$('disable').addEventListener('click',()=>act(async()=>{const r=await admin('beginDisable');msg(r.ok?(r.opened?'فُتح الفيديو. الحماية ما زالت مفعّلة.':'الحماية ما زالت مفعّلة؛ اقرأ التذكيرات.'):r.error);await load(false);}));
$('cancelDisable').addEventListener('click',()=>act(async()=>{await admin('cancelDisable');msg('بقيت الحماية مفعّلة.');await load(false);}));
$('reflectDisable').addEventListener('click',()=>act(async()=>{const r=await admin('reflectDisable',{phrase:$('reflectionPhrase').value});$('reflectionPhrase').value='';msg(r.ok?'راجع التذكير الثاني ثم أكد بكلمة المرور.':r.error);await load(false);}));
$('confirmDisable').addEventListener('click',()=>act(async()=>{const r=await admin('confirmDisable',{...auth(),confirm:true});msg(r.ok?'تم إيقاف الفحص الاختياري مؤقتًا لمدة خمس دقائق. حماية البحث والنطاقات مستمرة.':r.error);await load(false);}));
$('enable').addEventListener('click',()=>act(async()=>{await admin('enable');msg('تم تفعيل الحماية.');await load(false);}));
$('test').addEventListener('click',()=>act(async()=>{const u=new URL($('serverUrl').value.trim());if(u.protocol!=='http:'||u.hostname!=='127.0.0.1'||u.username||u.password||u.pathname!=='/'||u.search||u.hash)return msg('يسمح فقط بالخادم المحلي.');const token=$('token').value.trim();if(!token)return msg('أدخل رمز الخادم المحلي لاختبار الاتصال؛ لن يتم عرضه من التخزين.');const h=await GuardianIPC.request(u.origin,token,'/capabilities');msg(`متصل | حماية: ${h.coverage||'غير متحققة'} | الصور: ${h.visual?'متاحة':'غير متاحة'}`);}));
$('lockedInfo').textContent=`${GuardianLockedData.record_count} سجلًا محفوظًا | ${GuardianLockedData.terms.length} عبارة مختلفة | سياسة ثابتة`;
$('redirectVideo').value=GuardianLockedData.video;
load();

// Optional host access is requested only following an explicit owner click.
const gateOrigins = ['http://*/*', 'https://*/*'];
async function showGatePermission() {
  try {
    const granted = await chrome.permissions.contains({origins:gateOrigins});
    $('gatePermission').textContent = granted ? 'الإذن ممنوح؛ أعد تحميل الصفحات لاختبار التحصين.' : 'الإذن غير ممنوح لجميع المواقع؛ يبقى الحجب الأساسي فعالًا.';
    $('grantGate').disabled = granted;
  } catch { $('gatePermission').textContent = 'لا يمكن التحقق من إذن التحصين.'; }
}
$('grantGate').addEventListener('click', async () => {
  try { await chrome.permissions.request({origins:gateOrigins}); } catch { /* No fallback to broad automatic permission. */ }
  await showGatePermission();
});
showGatePermission();
