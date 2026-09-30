#!/usr/bin/env python3
"""review_folder.py  (after mix_preview.py --export audio/review/cues)

Builds audio/review/ for Alex's listening pass (A061, 2026-09-30): one folder per kind of sound, each holding
  - the cues used in the preview, exported alone (A01..), and
  - every library sound of that kind, used or not, as a Finder-visible link to the original in audio/sfx or
    audio/synth ("UNUSED" in the name when no cue uses it). Links, not copies: nothing is stored twice.
Also writes audio/review/index.html: every sound with a player, "play in film" for used cues, keep/cut, a note, and
a Copy button that turns his picks into text to paste back. Cuts go into audio/preview-cues/cut.txt.
"""
import json, os, shutil

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
REV = os.path.join(ROOT, "audio", "review")
CUES = os.path.join(REV, "cues")
meta = json.load(open(os.path.join(CUES, "cues.json")))
LIKED = {"A02", "A05", "A06", "A09", "A13", "A14", "A19"}   # his words: "Liked typing, swoosh" (A062)

GROUPS = [("01-typing-taps-pops", "Typing, taps and pops"), ("02-swooshes", "Swooshes"), ("03-ticks", "Ticks"),
          ("04-beds-hums", "Beds and hums"), ("05-risers-hits-chimes", "Risers, hits and chimes"), ("06-line-swishes", "Line swishes")]
CUE_GROUP = {"A01": 3, "A02": 0, "A03": 0, "A04": 0, "A05": 1, "A06": 1, "A07": 3, "A08": 2, "A09": 1, "A10": 4, "A11": 4,
             "A12": 4, "A13": 1, "A14": 1, "A15": 4, "A16": 5, "A17": 5, "A18": 2, "A19": 1, "A20": 4, "A21": 4}
LIB_GROUP = {"c01-room-tone": 3, "c02-c03-phone-typing": 0, "c04a-button-tap": 0, "c04b-c12-air-whoosh": 1, "c05-alt-hum": 3,
             "c05-c07-hum": 3, "c06-card-tick": 2, "c08-alt-chime": 4, "c08-answer-chime": 4, "c09a-dive-whoosh": 1,
             "c09b-shimmer": 4, "c10-alt-line-sweep": 5, "c10-c11-line-sweep": 5, "c13-point-to-lens": 4,
             "c14-lights-down-impact": 4, "tick": 2, "pop": 0, "whoosh": 1, "whoosh_down": 1, "sub": 4, "riser": 4, "chime_soft": 4}

for g, _ in GROUPS:
    d = os.path.join(REV, g)
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d)
used_src = {s for m in meta for s in m["sources"]}
items = {g: [] for g, _ in GROUPS}
for m in meta:
    g = GROUPS[CUE_GROUP[m["id"]]][0]
    os.link(os.path.join(CUES, m["file"]), os.path.join(REV, g, m["file"]))          # hard link: same file, no copy
    items[g].append({"kind": "cue", "id": m["id"], "label": m["name"], "scene": m["scene"], "t": m["t"], "file": f"{g}/{m['file']}",
                     "src": ", ".join(os.path.basename(s) for s in m["sources"]), "liked": m["id"] in LIKED})
for sub, tag in (("sfx", "Mixkit"), ("synth", "synth")):
    for f in sorted(os.listdir(os.path.join(ROOT, "audio", sub))):
        if not f.endswith(".wav"): continue
        key = f.split("_mixkit")[0].replace(".wav", "")
        g = GROUPS[LIB_GROUP[key]][0]
        rel = f"audio/{sub}/{f}"
        name = ("" if rel in used_src else "UNUSED ") + f"lib {tag} {f}"
        os.symlink(os.path.relpath(os.path.join(ROOT, rel), os.path.join(REV, g)), os.path.join(REV, g, name))
        items[g].append({"kind": "lib", "id": key, "label": f, "used": rel in used_src, "file": f"{g}/{name}", "src": tag})

def row(it):
    if it["kind"] == "cue":
        mm = f"{int(it['t'] // 60)}:{it['t'] % 60:05.2f}"
        return (f'<div class="row{" liked" if it["liked"] else ""}" data-id="{it["id"]}"><div class="id">{it["id"]}</div>'
                f'<div class="lab"><b>{it["label"]}</b><span>{it["scene"]} · {mm} · {it["src"]}{" · <em>liked</em>" if it["liked"] else ""}</span></div>'
                f'<audio controls preload="none" src="{it["file"]}"></audio><button onclick="film({it["t"]})">▶ in film</button>'
                f'<select><option>keep</option><option>cut</option><option>swap</option></select><input placeholder="note (softer, later, swap for…)"></div>')
    return (f'<div class="row lib{"" if it["used"] else " unused"}" data-id="{it["label"]}"><div class="id">{"lib" if it["used"] else "new"}</div>'
            f'<div class="lab"><b>{it["label"]}</b><span>{it["src"]} library · {"used in a cue above" if it["used"] else "UNUSED so far"}</span></div>'
            f'<audio controls preload="none" src="{it["file"]}"></audio><span></span>'
            f'<select><option>-</option><option>try it</option></select><input placeholder="where to try it"></div>')

sections = "".join(f'<h2>{title}</h2>' + "".join(row(i) for i in items[g]) for g, title in GROUPS)
html = f"""<!doctype html><html><head><meta charset="utf-8"><title>Build 1 sounds</title><style>
body{{margin:0;padding:24px 28px 80px;background:#FBFCFD;color:#1A293E;font:15px -apple-system,Helvetica,sans-serif}}
h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:16px;margin:26px 0 8px;color:#1E8D86;text-transform:uppercase;letter-spacing:.06em}}
.top{{display:flex;gap:24px;align-items:flex-start}} video{{width:640px;border-radius:10px;background:#000}}
.row{{display:grid;grid-template-columns:56px 1fr 300px 96px 92px 260px;gap:12px;align-items:center;padding:8px 10px;border-radius:10px;background:#fff;margin:6px 0;box-shadow:0 1px 3px rgba(26,41,62,.08)}}
.row.liked{{box-shadow:0 0 0 2px #3FD6CD}} .row.unused{{background:#F3F6F8}}
.id{{font-weight:700;color:#527288}} .lab span{{display:block;color:#6B7F8E;font-size:13px}} audio{{width:300px}}
button,select,input{{font:inherit;padding:6px 8px;border-radius:8px;border:1px solid #D5DEE5;background:#fff}}
#copy{{position:fixed;right:28px;bottom:22px;background:#1E8D86;color:#fff;border:0;padding:12px 18px;font-weight:600}}
#out{{white-space:pre-wrap;background:#fff;border-radius:10px;padding:12px;margin-top:16px;display:none}}
</style></head><body>
<div class="top"><div><h1>Build 1 sounds, grouped</h1><p>Play any sound alone, or ▶ in film to hear it in place.<br>
Set keep / cut / swap and add a note, then press <b>Copy my picks</b> and paste the text to Claude.<br>
Teal outline = you said you like it. Grey rows = sounds we have but have not used yet.</p></div>
<video id="v" controls src="../../renders/preview/2026-09-30-build1-0-22-with-sound.mp4"></video></div>
{sections}
<pre id="out"></pre><button id="copy" onclick="copyPicks()">Copy my picks</button>
<script>
function film(t){{const v=document.getElementById('v');v.currentTime=Math.max(0,t-1.0);v.play();window.scrollTo({{top:0,behavior:'smooth'}});}}
function copyPicks(){{const L=[];document.querySelectorAll('.row').forEach(r=>{{const s=r.querySelector('select').value,n=r.querySelector('input').value.trim();
 if((s!=='keep'&&s!=='-')||n)L.push(r.dataset.id+': '+s+(n?' ('+n+')':''));}});
 const txt='Sound picks, build 1:\\n'+(L.length?L.join('\\n'):'keep everything');const o=document.getElementById('out');o.textContent=txt;o.style.display='block';
 navigator.clipboard&&navigator.clipboard.writeText(txt).then(()=>{{document.getElementById('copy').textContent='Copied';}},()=>{{}});}}
</script></body></html>"""
open(os.path.join(REV, "index.html"), "w").write(html)
print({g: len(v) for g, v in items.items()}, "->", os.path.join(REV, "index.html"))
