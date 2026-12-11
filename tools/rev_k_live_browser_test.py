"""Real Chromium playback of synthetic clips; mock the extension broker.
No websites, no installed extension claim. Test user-facing player's gating."""
import base64, hashlib, json, subprocess, tempfile, pathlib, threading, http.server
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]/"extension"
def main():
 with tempfile.TemporaryDirectory() as d:
  d=pathlib.Path(d)
  def clip(color):
   p=d/(color+".webm")
   subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i",f"color={color}:size=64x64:rate=5:duration=1","-an","-c:v","libvpx-vp9","-threads","1",str(p)],check=True,timeout=10)
   return p.read_bytes()
  raw=clip("green"); canonical=clip("blue")
  class H(http.server.BaseHTTPRequestHandler):
   def log_message(self,*a):pass
   def do_GET(self):
    if self.path in ("/live.html","/live_protocol.js","/live.js"):
     data=(ROOT/self.path[1:]).read_bytes();mime="text/html" if self.path.endswith("html") else "text/javascript"
    elif self.path=="/live.json":
     data=json.dumps({"version":1,"session":"a"*32,"ended":True,"segments":[{"sequence":0,"sha256":hashlib.sha256(raw).hexdigest(),"mime":"video/webm"}]}).encode();mime="application/json"
    elif self.path=="/segments/0.webm":data=raw;mime="video/webm"
    else:self.send_error(404);return
    self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
  with http.server.HTTPServer(("127.0.0.1",0),H) as server:
   thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
   try:
    with sync_playwright() as pw:
     browser=pw.chromium.launch(executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
     for decision in ("allow","unknown"):
      page=browser.new_page()
      response={"decision":decision,"coverage":"all-decoded-frames","audio":"absent","frames":5,"policy_id":"fixture","render_data":"data:video/webm;base64,"+base64.b64encode(canonical).decode()}
      page.add_init_script("""(() => {const result=JSON.parse(%s); window.events=[];window.chrome={runtime:{sendMessage(m,cb){if(m.type==='guardianLiveStatus')cb({decision:'allow',policy_id:'fixture'});else{window.events.push('requested');setTimeout(()=>{window.events.push('reply');cb(result)},700);}}},storage:{onChanged:{addListener(){}}}};document.addEventListener('DOMContentLoaded',()=>{const v=document.querySelector('video');v.addEventListener('playing',()=>{window.events.push('playing');window.played=v.currentSrc;});v.addEventListener('loadeddata',()=>{window.events.push('loaded');});});})();""" % json.dumps(json.dumps(response)))
      url=f"http://127.0.0.1:{server.server_port}"
      page.goto(url+"/live.html");page.locator("#source").fill(url+"/live.json");page.locator("#start").click()
      page.wait_for_function("window.events.includes('requested')",timeout=6000)
      assert page.locator("video").get_attribute("src") is None
      if decision=="allow":
       page.wait_for_function("window.events.includes('loaded')",timeout=6000)
       assert page.evaluate("window.events.indexOf('reply')<window.events.indexOf('loaded')")
       page.wait_for_function("window.events.includes('playing')",timeout=6000)
       assert page.evaluate("window.played.startsWith('blob:')")
       page.wait_for_function("document.querySelector('#status').textContent.includes('انتهى')",timeout=8000)
       assert page.locator("video").get_attribute("src") is None
      else:
       page.wait_for_function("document.querySelector('#status').textContent.includes('توقف البث')",timeout=6000)
       assert page.locator("video").get_attribute("src") is None
       assert not page.evaluate("window.events.includes('loaded')")
      print(decision,"PASS")
      page.close()
     browser.close()
   finally:server.shutdown();thread.join()
if __name__=="__main__":main()
