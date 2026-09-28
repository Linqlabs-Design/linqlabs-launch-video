"""Contact sheet via headless Chrome (no Pillow, and this ffmpeg has no drawtext): rows of
[AE still | storyboard frame] at 640x360 each, labelled. Usage:
  python3 tools/sheet.py out.jpg "label1" ae1.png sb1.png ["label2" ae2.png sb2.png ...]
Writes out.jpg (via a PNG screenshot converted with sips)."""
import os, subprocess, sys, tempfile
_bust = lambda p: f"file://{os.path.abspath(p)}?v={os.path.getmtime(p):.0f}"   # Chrome caches file:// images between runs (a stale sheet was read as current, 2026-09-28)


def _settle(paths, quiet=1.5, cap=90):
    """ae_render_frame returns before its PNG is written (seen 2026-09-28: 22 renders "written" in 0.5 s, files
    landed over the next ~12 s, and a sheet built in between showed the previous renders). Wait until every input
    exists and none has changed for `quiet` seconds."""
    import time
    t0 = time.time()
    while time.time() - t0 < cap:
        if all(os.path.exists(p) for p in paths) and time.time() - max(os.path.getmtime(p) for p in paths) > quiet:
            return
        time.sleep(0.5)
    sys.exit(f"inputs did not settle in {cap}s: {[p for p in paths if not os.path.exists(p)]}")
out, args = os.path.abspath(sys.argv[1]), sys.argv[2:]
rows = [args[i:i + 3] for i in range(0, len(args), 3)]
cell = ('<div style="width:640px"><img src="{p}" style="width:640px;height:360px;display:block;'
        'border:1px solid #D5DEE5;box-sizing:border-box"><div style="height:30px;line-height:30px;font:600 17px Helvetica;'
        'color:#1A293E">{t}</div></div>')
html = ['<html><body style="margin:0;padding:16px;background:#fff;display:grid;grid-template-columns:640px 640px;gap:8px 16px">']
_settle([x for r in rows for x in r[1:]])
for label, a, b in rows:
    # "left|right" labels each side; a plain label reads "<label> · AE" and "<label> · storyboard v4"
    l, r = label.split("|", 1) if "|" in label else (f"{label} &middot; AE", f"{label} &middot; storyboard v4")
    html.append(cell.format(p=_bust(a), t=l))
    html.append(cell.format(p=_bust(b), t=r))
html.append("</body></html>")
h = 16 * 2 + len(rows) * (392 + 8)
tmp = tempfile.mkdtemp()
page, png = os.path.join(tmp, "sheet.html"), os.path.join(tmp, "sheet.png")
open(page, "w").write("".join(html))
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                "--hide-scrollbars", "--allow-file-access-from-files", f"--window-size={16*2+640*2+16},{h}",
                f"--screenshot={png}", f"file://{page}"], check=True, capture_output=True)
if out.endswith(".png"):
    os.replace(png, out)
else:
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "85", png, "--out", out], check=True, capture_output=True)
print(out)
