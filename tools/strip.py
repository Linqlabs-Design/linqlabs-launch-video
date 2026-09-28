"""Filmstrip: tile frames 4 across at 480x270 with frame labels, via headless Chrome.
Usage: python3 tools/strip.py out.jpg frame1.png [frame2.png ...]  (label = file name)"""
import os, subprocess, sys, tempfile
out, files = os.path.abspath(sys.argv[1]), sys.argv[2:]
cells = "".join(f'<div><img src="file://{os.path.abspath(p)}" style="width:480px;height:270px;display:block;border:1px solid #D5DEE5">'
                f'<div style="font:600 14px Helvetica;color:#1A293E;height:20px">{os.path.splitext(os.path.basename(p))[0]}</div></div>' for p in files)
rows = (len(files) + 3) // 4
tmp = tempfile.mkdtemp(); page, png = os.path.join(tmp, "s.html"), os.path.join(tmp, "s.png")
open(page, "w").write(f'<html><body style="margin:0;padding:10px;background:#fff;display:grid;grid-template-columns:repeat(4,480px);gap:6px 8px">{cells}</body></html>')
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--allow-file-access-from-files", f"--window-size={20 + 4 * 480 + 3 * 8},{20 + rows * 300}", f"--screenshot={png}",
                f"file://{page}"], check=True, capture_output=True)
subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", png, "--out", out], check=True, capture_output=True)
print(out)
