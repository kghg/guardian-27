"""Generate a local, explicitly user-opened viewer for approved segment exports.
A digest protects each selected clip against accidental alteration, not a privileged editor.
"""
import json
from pathlib import Path
HTML='''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' file:; media-src blob:; style-src 'unsafe-inline'; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"><title>Guardian — المقاطع المفحوصة</title><style>body{font:16px system-ui;max-width:760px;margin:2rem auto;padding:1rem}video{display:block;width:100%;max-height:60vh;background:#000}button{padding:.7rem;margin:.4rem}</style></head><body><h1>Guardian — المقاطع المفحوصة</h1><p id="summary"></p><p>اختر مجلد المقاطع الناتج. يتم التحقق من بصمة كل مقطع قبل تشغيله. لا يوجد صوت أو اتصال بالشبكة.</p><input id="files" type="file" webkitdirectory multiple><video id="video" controls muted playsinline></video><button id="start" disabled>تشغيل المقاطع</button><button id="next" disabled>التالي</button><button id="stop">إيقاف</button><p id="status" role="status" aria-live="polite"></p><script src="player.js"></script></body></html>'''
JS=r'''
'use strict';
const $=id=>document.getElementById(id),v=$('video');let files=new Map(),idx=-1,uri=null,rev=0,playing=false;
$('summary').textContent=(manifest.status==='complete'?'اكتمل الفحص':'توقف الفحص؛ تعرض المقاطع الموافق عليها فقط')+' — '+manifest.clips.length+' مقطعًا صامتًا.';
function halt(){rev++;playing=false;v.pause();v.removeAttribute('src');v.load();if(uri)URL.revokeObjectURL(uri);uri=null;$('next').disabled=true;}
function message(text){$('status').textContent=text;}
$('files').addEventListener('change',()=>{halt();idx=-1;files=new Map();let duplicate=false;for(const f of $('files').files){if(/^clip-\d{6}\.webm$/.test(f.name)){if(files.has(f.name))duplicate=true;files.set(f.name,f);}}$('start').disabled=duplicate||!manifest.clips.length||!manifest.clips.every(c=>files.has(c.name));message($('start').disabled?'المجلد غير مطابق أو لا يحتوي مقاطع موافقًا عليها.':'المجلد جاهز للفحص قبل العرض.');});
async function play(i){halt();if(i>=manifest.clips.length){message('انتهت المقاطع الموافق عليها.');return;}const id=rev,c=manifest.clips[i],file=files.get(c.name);try{if(!file||file.size<=0||file.size>4194304||!crypto.subtle)throw Error('file');const bytes=await file.arrayBuffer();const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');if(id!==rev)return;if(hash!==c.sha256)throw Error('digest');uri=URL.createObjectURL(new Blob([bytes],{type:'video/webm'}));idx=i;v.src=uri;v.muted=true;playing=true;$('next').disabled=false;message(`المقطع ${i+1} / ${manifest.clips.length}`);try{await v.play();}catch{message('اضغط زر التشغيل في الفيديو.');}}catch{if(id===rev){halt();message('تعذر التحقق من المقطع. لم يُعرض أي محتوى غير مفحوص.');}}}
$('start').addEventListener('click',()=>play(0));$('next').addEventListener('click',()=>play(idx+1));$('stop').addEventListener('click',()=>{halt();message('تم الإيقاف.');});v.addEventListener('ended',()=>{if(playing)play(idx+1);});window.addEventListener('pagehide',halt);
'''
def write_viewer(destination, manifest):
    d=Path(destination)
    (d/'player.html').write_text(HTML,encoding='utf-8')
    # Serialize only controlled names/digests/counts, never source path or raw content.
    data={'status':manifest['status'],'clips':manifest['clips']}
    (d/'player.js').write_text('const manifest='+json.dumps(data,separators=(',',':'))+';\n'+JS,encoding='utf-8')
