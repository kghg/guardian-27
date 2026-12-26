"""Bounded, local-only, sequential silent-video export. No source bytes are released.
Each independent WebM clip is decoded and checked *after* encoding. No frame sampling.
Not an HLS/DASH/DRM interceptor. Input must be a local regular MP4/WebM file.
"""
import hashlib, hmac, json, math, os, queue, secrets, stat, subprocess, tempfile, threading, time
from collections import OrderedDict
from fractions import Fraction
from pathlib import Path
from runtime_privacy import disable_ort_telemetry
import numpy as np
from temporal import Unsupported, sniff, tool, probe, video_frames, MAX_BYTES, MAX_PIXELS

MAX_INPUT = 2 * 1024**3
MAX_INPUT_SECONDS = 2*60*60
CHUNK_FRAMES = 12
MAX_CHUNK_SECONDS = 4
MAX_OUTPUT = 512*1024**2
MAX_SEGMENTS = 18000


def source_info(path):
    p=Path(path)
    st=p.stat()
    if not stat.S_ISREG(st.st_mode) or not 0<st.st_size<=MAX_INPUT: raise Unsupported('local input size')
    fmt=sniff(p)
    if fmt not in ('mov','matroska'):raise Unsupported('local video container')
    info=json.loads(tool(['ffprobe','-v','error','-protocol_whitelist','file,pipe','-f',fmt,'-show_streams','-show_format','-of','json',str(p)],timeout=12))
    streams=info['streams']; vs=[s for s in streams if s['codec_type']=='video']
    if len(vs)!=1 or any(s['codec_type'] not in ('video','audio') for s in streams) or len(streams)>2:raise Unsupported('source streams')
    v=vs[0];w,h=int(v['width']),int(v['height']);rate=Fraction(v['avg_frame_rate'])
    duration=float(info['format']['duration'])
    if not math.isfinite(duration) or not 0<duration<=MAX_INPUT_SECONDS:raise Unsupported('source duration')
    if not 0<w*h<=MAX_PIXELS or max(w,h)>1280 or v.get('side_data_list') or v.get('tags',{}).get('rotate'):raise Unsupported('source raster')
    if not 1<=rate<=60 or rate!=Fraction(v['r_frame_rate']):raise Unsupported('source frame rate')
    if v['codec_name'] not in ('h264','vp8','vp9','av1','mpeg4'):raise Unsupported('source codec')
    return fmt,w,h,rate


def frame_chunks(path, *, chunk_frames=CHUNK_FRAMES):
    """At most one chunk and two queued frames. Deadline per read; child is always reaped."""
    fmt,w,h,rate=source_info(path); frame_size=w*h*3
    count=min(chunk_frames,max(1,int(rate*MAX_CHUNK_SECONDS)),max(1,(32*1024**2)//frame_size))
    if not 1<=count<=90:raise ValueError('chunk budget')
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-protocol_whitelist','file,pipe','-threads','1','-noautorotate','-f',fmt,'-i',str(path),'-map','0:v:0','-an','-sn','-dn','-fps_mode','passthrough','-threads','1','-pix_fmt','bgr24','-f','rawvideo','pipe:1']
    if fmt=='mov':
        i=cmd.index('-f');cmd[i:i]=['-enable_drefs','0','-use_absolute_path','0']
    from decoder_sandbox import decoder_command
    cmd = decoder_command(cmd, str(path))
    disable_ort_telemetry()
    proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    q=queue.Queue(maxsize=2);stop=threading.Event()
    def put(item):
        while not stop.is_set():
            try:q.put(item,timeout=.1);return
            except queue.Full:pass
    def read():
        try:
            while not stop.is_set():
                data=proc.stdout.read(frame_size)
                if not data:put(None);return
                if len(data)!=frame_size:raise Unsupported('truncated frame')
                put(data)
        except Exception as e:put(e)
    thread=threading.Thread(target=read,daemon=True);thread.start();batch=[];total=0
    try:
        while True:
            try:item=q.get(timeout=12)
            except queue.Empty:raise Unsupported('decoder timeout')
            if isinstance(item,Exception):raise item
            if item is None:
                if proc.wait(timeout=5)!=0:raise Unsupported('decode failure')
                if batch:yield w,h,rate,batch
                if not total:raise Unsupported('empty video')
                return
            total+=1
            if total>MAX_INPUT_SECONDS*60:raise Unsupported('total frames')
            batch.append(item)
            if len(batch)==count:
                yield w,h,rate,batch;batch=[]
    finally:
        stop.set()
        if proc.poll() is None:proc.kill()
        proc.wait(timeout=5);thread.join(timeout=2);proc.stdout.close()


class FrameCache:
    """Per-export ephemeral, exact decoded bytes only; never persists pixels or transcripts."""
    def __init__(self):self.secret=secrets.token_bytes(32);self.data=OrderedDict()
    def get(self,digest):
        key=hmac.digest(self.secret,digest,'sha256');value=self.data.get(key)
        if value is not None:self.data.move_to_end(key)
        return value
    def put(self,digest,value):
        key=hmac.digest(self.secret,digest,'sha256');self.data[key]=value;self.data.move_to_end(key)
        while len(self.data)>256:self.data.popitem(last=False)


def checked_clip(scanner, w,h,rate,frames,cache=None):
    """Return only independently checked, silent canonical bytes, or no bytes."""
    if (not scanner or scanner.detector is None or type(w) is not int or type(h) is not int
        or not 1<=w<=1280 or not 1<=h<=1280 or w*h>MAX_PIXELS
        or not isinstance(rate,Fraction) or not 1<=rate<=60
        or not isinstance(frames,(list,tuple)) or not 1<=len(frames)<=min(90,4*rate)
        or len(frames)*w*h*3>32*1024**2
        or any(type(f) is not bytes or len(f)!=w*h*3 for f in frames)):
        return {'decision':'unknown'},None
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/'clip.webm'
        cmd=['ffmpeg','-nostdin','-v','error','-xerror','-protocol_whitelist','file,pipe','-max_alloc','67108864','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{w}x{h}','-framerate',str(rate),'-i','pipe:0','-map','0:v:0','-an','-sn','-dn','-map_metadata','-1','-map_chapters','-1','-c:v','libvpx-vp9','-lossless','1','-threads','1','-pix_fmt','yuv444p','-f','webm','-fs',str(MAX_BYTES+1),str(out)]
        try:
            from decoder_sandbox import encoder_command
            disable_ort_telemetry()
            r=subprocess.run(encoder_command(cmd,out),input=b''.join(frames),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=12)
            if r.returncode or not out.is_file() or not 0<out.stat().st_size<=MAX_BYTES:raise Unsupported('encode')
            _,streams=probe(out)
            if len(streams)!=1 or streams[0]['codec_type']!='video':raise Unsupported('output stream')
            decoded=video_frames(out,streams[0])
            if len(decoded)!=len(frames):raise Unsupported('frame coverage')
            result=scanner.scan_frames(decoded,'video',deadline=time.monotonic()+20,session_cache=cache)
            if result.get('decision')=='allow' and result.get('frames')==len(frames) and result.get('coverage')=='all-decoded-frames':return result,out.read_bytes()
            return result,None
        except Exception as e:return {'decision':'unknown','error':type(e).__name__},None


def export(source,destination,scanner):
    """Explicit export, private directory, stops at the first non-allow. No original bytes.
    Approved prefix may remain on failure, clearly marked incomplete. No autoplay.
    """
    dest=Path(destination);dest.mkdir(mode=0o700,parents=False,exist_ok=False)
    items=[];size=0;status='incomplete';reason='interrupted';cache=FrameCache()
    def manifest():
        tmp=dest/'manifest.tmp';tmp.write_text(json.dumps({'schema':1,'status':status,'reason':reason,'audio':'removed','clips':items},indent=2));os.replace(tmp,dest/'manifest.json')
    manifest()
    chunks=frame_chunks(Path(source).resolve())
    try:
        for w,h,rate,batch in chunks:
            if len(items)>=MAX_SEGMENTS:reason='segment budget';break
            result,data=checked_clip(scanner,w,h,rate,batch,cache)
            if data is None:reason='segment '+result.get('decision','unknown');break
            if size+len(data)>MAX_OUTPUT:reason='output budget';break
            name=f'clip-{len(items):06d}.webm';p=dest/name
            fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'wb') as f:f.write(data)
            items.append({'name':name,'sha256':hashlib.sha256(data).hexdigest(),'frames':len(batch),'seconds':len(batch)/float(rate)});size+=len(data)
            manifest()
        else:status='complete';reason='all decoded frames checked'
    except Exception as e:reason=type(e).__name__
    finally:
        chunks.close();manifest()
        from local_player import write_viewer
        write_viewer(dest,{'status':status,'clips':items})
    return {'status':status,'reason':reason,'segments':len(items),'bytes':size}
