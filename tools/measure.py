"""Measure a storyboard frame's live DOM in headless Chrome: every element's box, own text, computed
style bits and the text baseline, so AE layers are placed from measurement, not from reading CSS by eye.
Usage: python3 tools/measure.py s3-1 [s3-2 ...]  -> storyboard/measure/<id>.json"""
import json, os, re, subprocess, sys, tempfile, threading, http.server, functools
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "storyboard/opening-scenes")
OUT = os.path.join(ROOT, "storyboard/measure")
JS = r"""
<script>
setTimeout(function(){
  var out=[], c=document.createElement('canvas').getContext('2d');
  var root=document.querySelector('x-dc')||document.body;
  var all=root.querySelectorAll('*'), i=0;
  all.forEach(function(el){
    var r=el.getBoundingClientRect(), s=getComputedStyle(el); if(!r.width&&!r.height) return;
    var own=''; el.childNodes.forEach(function(n){ if(n.nodeType==3) own+=n.textContent; });
    own=own.replace(/\s+/g,' ').trim();
    var e={i:i++, tag:el.tagName.toLowerCase(), x:+r.left.toFixed(1), y:+r.top.toFixed(1), w:+r.width.toFixed(1), h:+r.height.toFixed(1)};
    var par=el.parentElement; if(par&&par._mi!==undefined) e.p=par._mi; el._mi=e.i;
    if(own){ e.text=own; e.font=s.fontFamily; e.size=parseFloat(s.fontSize); e.weight=s.fontWeight; e.color=s.color; e.ls=s.letterSpacing;
      c.font=s.fontWeight+' '+s.fontSize+' '+s.fontFamily; var m=c.measureText(own);
      var lh=s.lineHeight=='normal'? (m.fontBoundingBoxAscent+m.fontBoundingBoxDescent) : parseFloat(s.lineHeight);
      e.lh=+lh.toFixed(1);
      var rg=document.createRange(); var tn=[].find.call(el.childNodes,function(n){return n.nodeType==3&&n.textContent.trim();});
      if(tn){ rg.selectNodeContents(tn); var rs=rg.getClientRects(); if(rs.length){ var q=rs[0];
        e.tx=+q.left.toFixed(1); e.tw=+q.width.toFixed(1);
        e.base=+(q.top+(q.height-(m.fontBoundingBoxAscent+m.fontBoundingBoxDescent))/2+m.fontBoundingBoxAscent).toFixed(1); } }
      e.bgclip=s.webkitBackgroundClip; }
    ['backgroundColor','backgroundImage','borderRadius','boxShadow','opacity','filter','transform','border','overflow'].forEach(function(k){
      var v=s[k]; if(v&&v!='none'&&v!='rgba(0, 0, 0, 0)'&&v!='0px'&&v!='1'&&v!='visible'&&!(k=='border'&&/^0px/.test(v))) e[k]=v; });
    if(el.tagName.toLowerCase()=='img') e.src=el.getAttribute('src');
    if(el instanceof SVGElement){ ['d','cx','cy','r','x','y','width','height','rx','viewBox','stroke','stroke-width','fill'].forEach(function(a){
      var v=el.getAttribute(a); if(v!==null) e['@'+a]=v; }); }
    out.push(e);
  });
  var pre=document.createElement('pre'); pre.id='__m'; pre.textContent=JSON.stringify(out); document.body.appendChild(pre);
},2500);
</script>"""
os.makedirs(OUT, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SRC)
class Q(H.func):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8766), functools.partial(Q, directory=SRC))
threading.Thread(target=srv.serve_forever, daemon=True).start()
for fid in sys.argv[1:]:
    html = open(os.path.join(SRC, f"v3-{fid}.dc.html"), encoding="utf-8").read().replace("</body>", JS + "</body>")
    tmpname = f"__measure_{fid}.html"
    open(os.path.join(SRC, tmpname), "w", encoding="utf-8").write(html)
    try:
        dom = subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                              "--hide-scrollbars", "--virtual-time-budget=8000", "--window-size=1920,1080", "--dump-dom",
                              f"http://127.0.0.1:8766/{tmpname}"], capture_output=True, text=True, timeout=120).stdout
    finally:
        os.remove(os.path.join(SRC, tmpname))
    m = re.search(r'<pre id="__m">(.*?)</pre>', dom, re.S)
    data = json.loads(m.group(1).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')) if m else None
    json.dump(data, open(os.path.join(OUT, f"{fid}.json"), "w"), indent=0)
    print(fid, "elements:", len(data) if data else "FAILED")
srv.shutdown()
