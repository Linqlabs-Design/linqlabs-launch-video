"""Filmstrip: tile frames 4 across at 480x270 with frame labels, via headless Chrome.
Usage: python3 tools/strip.py out.jpg frame1.png [frame2.png ...]  (label = file name)"""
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
out, files = os.path.abspath(sys.argv[1]), sys.argv[2:]
_settle(files)
cells = "".join(f'<div><img src="{_bust(p)}" style="width:480px;height:270px;display:block;border:1px solid #D5DEE5">'
                f'<div style="font:600 14px Helvetica;color:#1A293E;height:20px">{os.path.splitext(os.path.basename(p))[0]}</div></div>' for p in files)
rows = (len(files) + 3) // 4
tmp = tempfile.mkdtemp(); page, png = os.path.join(tmp, "s.html"), os.path.join(tmp, "s.png")
open(page, "w").write(f'<html><body style="margin:0;padding:10px;background:#fff;display:grid;grid-template-columns:repeat(4,480px);gap:6px 8px">{cells}</body></html>')
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--allow-file-access-from-files", f"--window-size={20 + 4 * 480 + 3 * 8},{20 + rows * 300}", f"--screenshot={png}",
                f"file://{page}"], check=True, capture_output=True)
subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", png, "--out", out], check=True, capture_output=True)
print(out)
