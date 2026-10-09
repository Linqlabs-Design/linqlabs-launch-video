"""grid.py out.png cols png [png ...]: a labelled grid of AE frames (label = file name), via headless Chrome.
Waits for the PNGs to settle first: render.frame returns before its file is written (sheet.py, 2026-09-28)."""
import os, subprocess, sys, time
out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
for _ in range(90):
    st = [os.path.getmtime(f) if os.path.exists(f) else None for f in files]
    if None not in st and time.time() - max(st) > 1.5:
        break
    time.sleep(1)
W = 480; H = W * 9 // 16
cells = "".join(f'<div><img src="file://{os.path.abspath(f)}?v={os.path.getmtime(f):.0f}"><p>{os.path.basename(f)[:-4]}</p></div>' for f in files)
rows = -(-len(files) // cols)
html = (f'<!doctype html><style>body{{margin:0;background:#111;display:grid;grid-template-columns:repeat({cols},{W}px);gap:6px;padding:6px;font:13px Helvetica;color:#ddd}}'
        f'img{{width:{W}px;height:{H}px;display:block}}p{{margin:2px 0 0}}</style>{cells}')
tmp = out + ".html"; open(tmp, "w").write(html)
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--hide-scrollbars", "--allow-file-access-from-files",
                f"--window-size={cols * (W + 6) + 6},{rows * (H + 24) + 12}", f"--screenshot={os.path.abspath(out)}", f"file://{os.path.abspath(tmp)}"],
               capture_output=True)
os.remove(tmp); print(out)
