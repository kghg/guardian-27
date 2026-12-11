"""Local trusted producer adapter for Guardian live.html; no external fetch.
Producer atomically writes live.json and independent numbered segments in segments/.
Run only on loopback; do not point at a directory containing private files.
"""
import argparse, http.server, os, re, stat, json
from pathlib import Path
MAX_BYTES=4*1024*1024
SEGMENT=re.compile(r"/segments/(0|[1-9][0-9]{0,4})\.(mp4|webm)\Z")
ORIGIN=re.compile(r"chrome-extension://[a-p]{32}\Z")

def bounded_file(root, path):
    match=SEGMENT.fullmatch(path)
    if path=="/live.json":
        name="live.json";limit=16384;mime="application/json";parts=[]
    elif match and int(match[1])<18000:
        name=match[1]+"."+match[2];limit=MAX_BYTES;mime="video/"+match[2];parts=["segments"]
    else:raise ValueError("path")
    flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
    fd=os.open(root,flags)
    try:
        for part in parts:
            sub=os.open(part,flags,dir_fd=fd);os.close(fd);fd=sub
        file=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        with os.fdopen(file,"rb") as f:
            before=os.fstat(f.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_nlink!=1 or not 0<before.st_size<=limit:raise ValueError("file")
            data=f.read(limit+1);after=os.fstat(f.fileno())
            if len(data)!=before.st_size or len(data)>limit or (before.st_size,before.st_mtime_ns,before.st_ctime_ns)!=(after.st_size,after.st_mtime_ns,after.st_ctime_ns):raise ValueError("changed file")
        return data,mime
    finally:os.close(fd)

class Publisher(http.server.HTTPServer):
    def __init__(self,root,port,origin):
        if not ORIGIN.fullmatch(origin):raise ValueError("exact extension origin required")
        self.root=Path(root).resolve(strict=True);self.origin=origin
        super().__init__(("127.0.0.1",port),Handler)
    def get_request(self):
        sock,address=super().get_request();sock.settimeout(5);return sock,address

class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        # No cross-origin wildcard, no paths from query, no directory listing.
        if self.headers.get("Origin") not in (None,self.server.origin) or self.headers.get("Host")!=f"127.0.0.1:{self.server.server_port}":
            self.send_error(403);return
        try:data,mime=bounded_file(self.server.root,self.path)
        except (OSError,ValueError):self.send_error(404);return
        self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)));self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff");self.send_header("Access-Control-Allow-Origin",self.server.origin);self.send_header("Vary","Origin");self.end_headers();self.wfile.write(data)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("directory",type=Path);p.add_argument("--port",type=int,default=8766);p.add_argument("--origin",required=True)
    a=p.parse_args()
    if not 1024<=a.port<=65535:p.error("port")
    with Publisher(a.directory,a.port,a.origin) as server:server.serve_forever()
if __name__=="__main__":main()
