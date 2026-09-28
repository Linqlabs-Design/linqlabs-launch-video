"""Rebuild the storyboard canvas page from the source folder.

Takes the last published page (the canvas at 2XcJk; read it and diff before trusting the local copy),
swaps only the appifact-doc content block for the current sources, and writes it back to the same
path for republish. Every artboard in canvas.json, canvas.json itself, and every image an artboard
references is embedded, and nothing else: files no artboard uses are dropped from the doc.
"""
import base64, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = HERE
PAGE = os.path.join(HERE, "..", "publish", "linqlabs-launch-storyboard.html")

page = open(PAGE, encoding="utf-8").read()
m = re.search(r'<script type="application/json" id="appifact-doc">', page)
end = page.find("</script>", m.end())
doc = json.loads(page[m.end():end])
files = doc["content"]["files"]

canvas = json.load(open(os.path.join(SRC, "canvas.json"), encoding="utf-8"))
wanted = ["canvas.json"] + [a["file"] for a in canvas["artboards"]]
for a in canvas["artboards"]:
    html = open(os.path.join(SRC, a["file"]), encoding="utf-8").read()
    wanted += [s for s in re.findall(r'src="([^"]+)"', html) if not s.startswith(("./support.js", "http", "data:"))]

changed = [k for k in files if k not in dict.fromkeys(wanted)]
for k in changed:
    del files[k]
for name in dict.fromkeys(wanted):
    path = os.path.join(SRC, name)
    if name.endswith((".jpg", ".jpeg", ".png", ".webp")):
        val = base64.b64encode(open(path, "rb").read()).decode()
    else:
        val = open(path, encoding="utf-8").read()
    if files.get(name) != val:
        changed.append(name)
    files[name] = val

doc["title"] = "LinqLabs Launch Storyboard v3"
raw = json.dumps(doc, ensure_ascii=False).replace("<", "\\u003c")  # same escaping the editor wrote
page = page[:m.end()] + raw + page[end:]
open(PAGE, "w", encoding="utf-8").write(page)
print("changed or dropped:", changed or "nothing", "| files:", len(files), "| page bytes:", len(page.encode()))
