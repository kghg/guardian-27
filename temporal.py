"""Local bounded decoding: every decoded frame or no allow. No network playlists.
Audio recognition alone never establishes nonverbal safety.
"""
import io,json,math,subprocess,time
from pathlib import Path
from runtime_privacy import disable_ort_telemetry
from PIL import Image
import numpy as np
import cv2
MAX_BYTES=4*1024*1024
MAX_PIXELS=640*480
MAX_FRAMES=90
MAX_SECONDS=10
class Unsupported(ValueError): pass

def sniff(path):
    with open(path,'rb') as f: h=f.read(16)
    if h[4:8]==b'ftyp':return 'mov'
    if h.startswith(b'\x1a\x45\xdf\xa3'):return 'matroska'
    if h[:4]==b'RIFF' and h[8:12]==b'WAVE':return 'wav'
    if h.startswith(b'OggS'):return 'ogg'
    if h.startswith(b'fLaC'):return 'flac'
    if h.startswith(b'ID3'):return 'mp3'
    raise Unsupported('container')

def tool(args, timeout=8):
    import threading
    # ffprobe is JSON; raw video bounded by frame budget plus one frame.
    limit = 8*1024*1024 if args[0]=='ffprobe' else (MAX_FRAMES+1)*MAX_PIXELS*3
    if args[0]=='ffmpeg' and args[-3:]==['-f','s16le','pipe:1']:
        limit=320000
    args=list(args);args[1:1]=['-max_alloc','67108864']
    if '-f' in args and args[args.index('-f')+1]=='mov':
        i=args.index('-f');args[i:i]=['-enable_drefs','0','-use_absolute_path','0']
    # Existing callers use the last path as input. Required sandbox mode must not fall back.
    from decoder_sandbox import decoder_command
    source = args[args.index('-i') + 1] if '-i' in args else args[-1]
    args = decoder_command(args, source)
    disable_ort_telemetry()
    proc=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    chunks=[];size=0;failure=[]
    def read():
        nonlocal size
        try:
            while True:
                b=proc.stdout.read(65536)
                if not b:break
                size+=len(b)
                if size>limit:failure.append('decoder output budget');proc.kill();break
                chunks.append(b)
        except (OSError,ValueError):failure.append('decoder read')
    thread=threading.Thread(target=read,daemon=True);thread.start()
    try:
        proc.wait(timeout=timeout);thread.join(timeout=1)
        if thread.is_alive() or proc.returncode or failure:raise Unsupported('decode or output budget')
        return b''.join(chunks)
    except subprocess.TimeoutExpired as e:raise Unsupported('decoder timeout') from e
    finally:
        if proc.poll() is None:proc.kill()
        proc.wait();thread.join(timeout=1);proc.stdout.close()

def probe(path):
    if not 0<Path(path).stat().st_size<=MAX_BYTES:raise Unsupported('size')
    fmt=sniff(path)
    p=json.loads(tool(['ffprobe','-v','error','-protocol_whitelist','file,pipe','-f',fmt,'-show_streams','-show_format','-of','json',str(path)]))
    d=float(p['format']['duration']);s=p['streams']
    if not math.isfinite(d) or not 0<d<=MAX_SECONDS:raise Unsupported('duration')
    if not 1<=len(s)<=2 or any(x['codec_type'] not in ('audio','video') for x in s) or len({x['codec_type'] for x in s})!=len(s):raise Unsupported('streams')
    return fmt,s

def decode(path, extra):
    return tool(['ffmpeg','-nostdin','-v','error','-xerror','-protocol_whitelist','file,pipe','-threads','1','-noautorotate','-f',sniff(path),'-i',str(path)]+extra)

def video_frames(path,s):
    w,h=int(s['width']),int(s['height'])
    if not 0<w*h<=MAX_PIXELS or max(w,h)>1280 or s.get('side_data_list') or s.get('tags',{}).get('rotate'):raise Unsupported('raster')
    if s.get('codec_name') not in ('h264','vp8','vp9','av1','mpeg4'):raise Unsupported('codec')
    b=decode(path,['-map','0:v:0','-an','-sn','-dn','-fps_mode','passthrough','-frames:v',str(MAX_FRAMES+1),'-threads','1','-pix_fmt','bgr24','-f','rawvideo','pipe:1'])
    size=w*h*3
    if not b or len(b)%size or len(b)//size>MAX_FRAMES:raise Unsupported('frames')
    return np.frombuffer(b,dtype=np.uint8).reshape((-1,h,w,3))

def animation(data):
    with Image.open(io.BytesIO(data)) as im:
        n=im.n_frames
        if not 1<n<=40 or im.width*im.height>MAX_PIXELS:raise Unsupported('animation budget')
        frames=[];dur=[]
        for i in range(n):
            im.seek(i);frames.append(im.convert('RGB'));dur.append(max(10,min(10000,int(im.info.get('duration',100)))))
        if sum(dur)>MAX_SECONDS*1000:raise Unsupported('animation duration')
        b=io.BytesIO();frames[0].save(b,format='PNG',save_all=True,append_images=frames[1:],duration=dur,loop=0,disposal=0,blend=0);data=b.getvalue()
    if len(data)>MAX_BYTES:raise Unsupported('render size')
    with Image.open(io.BytesIO(data)) as im:
        frames=[]
        for i in range(im.n_frames):im.seek(i);frames.append(cv2.cvtColor(np.asarray(im.convert('RGB')),cv2.COLOR_RGB2BGR))
    return data,frames

def inspect(path,scanner,text_check,speech=None,acoustic=None,*,signals=None):
    start=time.monotonic();fmt,streams=probe(path)
    v=next((s for s in streams if s['codec_type']=='video'),None);a=next((s for s in streams if s['codec_type']=='audio'),None)
    if v:
        if scanner is None or scanner.detector is None:return {'decision':'unknown','reasons':['detector-unavailable']}
        r=scanner.scan_frames(video_frames(path,v),deadline=start+20)
        if r['decision']!='allow':return r
    else:r={'decision':'allow','frames':0,'coverage':'no-video'}
    if a:
        pcm=decode(path,['-map','0:a:0','-t','10.1','-ac','1','-ar','16000','-f','s16le','pipe:1'])
        if not pcm or len(pcm)>320000 or len(pcm)%2:raise Unsupported('audio budget')
        audio=assess_audio(pcm,text_check,speech,acoustic,signals=signals)
        from evidence import fuse
        r.update(decision=fuse({'visual','audio'},{'visual':r['decision'],'audio':audio['decision']}),audio=audio['audio'])
    else:r['audio']='absent'
    if time.monotonic()-start>20:raise Unsupported('deadline')
    return r


def canonical_video(path, *, strip_audio=False):
    """Create a video with no alternate streams or metadata; optional mono audio.
    Only bounded constant-frame-rate files, preserving frame count and duration approximately.
    Caller MUST inspect the returned canonical bytes before returning them to a renderer.
    """
    from fractions import Fraction
    fmt,streams=probe(path)
    v=next((s for s in streams if s['codec_type']=='video'),None)
    if v is None:raise Unsupported('no video')
    audio=None if strip_audio else next((s for s in streams if s['codec_type']=='audio'),None)
    rate=Fraction(v.get('avg_frame_rate','0/1'))
    if not 1<=rate<=60 or rate!=Fraction(v.get('r_frame_rate','0/1')):raise Unsupported('frame rate')
    frames=video_frames(path,v);h,w=frames.shape[1:3]
    # Require constant presentation intervals; no implicit frame duplication/drop.
    timestamps=json.loads(tool(['ffprobe','-v','error','-protocol_whitelist','file,pipe','-f',fmt,'-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(path)]))['frames']
    ts=[float(x['best_effort_timestamp_time']) for x in timestamps]
    if len(ts)!=len(frames) or any(not math.isfinite(t) for t in ts) or any(abs((b-a)-float(1/rate))>.003 for a,b in zip(ts,ts[1:])):raise Unsupported('variable frame rate')
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-protocol_whitelist','file,pipe','-max_alloc','67108864','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{w}x{h}','-framerate',str(rate),'-i','pipe:0']
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'canonical.webm'
        if audio:
            pcm=decode(path,['-map','0:a:0','-t','10.1','-ac','1','-ar','16000','-f','s16le','pipe:1'])
            if not 0<len(pcm)<=320000 or len(pcm)%2 or abs(len(pcm)/32000-len(frames)/float(rate))>.25:raise Unsupported('audio duration')
            pcm_path=Path(tmp)/'audio.pcm';pcm_path.write_bytes(pcm)
            cmd+=['-f','s16le','-ar','16000','-ac','1','-i',str(pcm_path)]
        cmd+=['-map','0:v:0']+(['-map','1:a:0','-c:a','libopus','-b:a','32k'] if audio else ['-an'])
        cmd+=['-map_metadata','-1','-map_chapters','-1','-c:v','libvpx-vp9','-lossless','1','-threads','1','-pix_fmt','yuv444p','-f','webm']
        from decoder_sandbox import encoder_command
        disable_ort_telemetry()
        r=subprocess.run(encoder_command(cmd+['-fs',str(MAX_BYTES+1),str(target)],target,pcm_path if audio else None),input=frames.tobytes(),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=12)
        if r.returncode or not target.is_file() or not 0<target.stat().st_size<=MAX_BYTES:raise Unsupported('canonical encode')
        # Reject truncated encodes or altered stream topology. Canonical content is independently scanned by caller.
        _,output_streams=probe(target)
        if any(x['codec_type']=='audio' for x in output_streams)!=bool(audio):raise Unsupported('audio coverage')
        return target.read_bytes(),len(frames)


def assess_audio(pcm,text_check,speech=None,acoustic=None,*,signals=None):
    from evidence import fuse
    if type(pcm) is not bytes or not 0<len(pcm)<=320000 or len(pcm)%2:raise Unsupported('audio budget')
    # Only the canonical PCM output is cleared by this branch, never source audio.
    if pcm.count(0)==len(pcm):return {'decision':'allow','audio':'canonical-silence'}
    if speech is None:return {'decision':'unknown','audio':'speech-model-unavailable'}
    transcript=speech.transcribe(pcm)
    text=text_check(transcript,kind='post')['decision'] if transcript.strip() else 'unknown'
    if text=='block':return {'decision':'block','audio':'speech-flagged'}
    if signals is not None and not signals.check(pcm):return {'decision':'unknown','audio':'signal-unavailable'}
    if acoustic is None:return {'decision':'unknown','audio':'nonverbal-unverified'}
    sound=acoustic.classify(pcm)
    decision=fuse({'speech','acoustic'},{'speech':text,'acoustic':sound})
    return {'decision':decision,'audio':'speech+acoustic' if decision=='allow' else 'audio-restricted'}

def canonical_audio(path):
    import wave
    fmt,streams=probe(path)
    if len(streams)!=1 or streams[0]['codec_type']!='audio':raise Unsupported('standalone audio only')
    pcm=decode(path,['-map','0:a:0','-t','10.1','-ac','1','-ar','16000','-f','s16le','pipe:1'])
    if not 0<len(pcm)<=320000 or len(pcm)%2:raise Unsupported('audio budget')
    b=io.BytesIO()
    with wave.open(b,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(pcm)
    return b.getvalue(),pcm
