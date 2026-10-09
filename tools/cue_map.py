#!/usr/bin/env python3
"""cue_map.py <mix.wav> <cues.json> <out.html>: one-page map of the opus sound pass for Alex's listening pass.
The mix's waveform (10 ms peak envelope), the 16 scene cuts, and every cue at its time with its id. Shot to PNG with
alex-workspace scripts/shot.sh. Stdlib only."""
import array, json, subprocess, sys, html
wav, cues, out = sys.argv[1:4]
TITLE = sys.argv[4] if len(sys.argv) > 4 else "Card H sound pass v1: SFX only, 30 s at 60 fps"
SUB = sys.argv[5] if len(sys.argv) > 5 else "-16.0 LUFS integrated, -1.5 dBTP (ebur128, measured, not listened). Music and Cora VO empty. Library + synth only, nothing downloaded."
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", wav, "-ac", "1", "-ar", "6000", "-f", "s16le", "-"], capture_output=True).stdout
a = array.array("h", raw)
B = 60   # 10 ms bins
env = [max(abs(x) for x in a[i:i + B]) / 32768 for i in range(0, len(a) - B + 1, B)]
DUR, W, X0, Y0, H = 30.0, 1840, 40, 330, 150
x = lambda t: X0 + t / DUR * W
cuts = [0, 1, 2, 3, 5, 6.5, 8, 10, 11.5, 13.5, 15, 17, 19, 21, 23, 26, 30]
names = ["Files.", "Handoffs.", "Rebuilds.", "We hand you", "not files.", "Logo", "Brands", "Accent", "Products", "App flow",
         "Websites", "Montage", "One team", "Zero handoffs", "Book a call", "End card"]
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="760" font-family="Helvetica, Arial" font-size="13">',
     '<rect width="1920" height="760" fill="#0f1a24"/>',
     f'<text x="40" y="44" fill="#e8eef2" font-size="26" font-weight="700">{html.escape(TITLE)}</text>',
     f'<text x="40" y="72" fill="#9fb3c1" font-size="15">{html.escape(SUB)}</text>']
for i in range(16):
    s.append(f'<rect x="{x(cuts[i]):.1f}" y="100" width="{x(cuts[i+1]) - x(cuts[i]):.1f}" height="36" fill="{"#16283a" if i % 2 else "#1d3347"}"/>')
    s.append(f'<text x="{x(cuts[i]) + 4:.1f}" y="116" fill="#e8eef2" font-size="12">{i + 1}</text>')
    s.append(f'<text x="{x(cuts[i]) + 4:.1f}" y="131" fill="#9fb3c1" font-size="11">{html.escape(names[i][:12])}</text>')
for c in cuts:
    s.append(f'<line x1="{x(c):.1f}" y1="100" x2="{x(c):.1f}" y2="{Y0 + H + 10}" stroke="#2c4a63" stroke-width="1"/>')
pts = " ".join(f"{x(i * 0.01):.1f},{Y0 - e * H:.1f}" for i, e in enumerate(env)) + " " + " ".join(f"{x(i * 0.01):.1f},{Y0 + e * H:.1f}" for i, e in reversed(list(enumerate(env))))
s.append(f'<polygon points="{pts}" fill="#3fd6cd" opacity="0.85"/>')
for t in range(0, 31, 1):
    s.append(f'<text x="{x(t) - 6:.1f}" y="{Y0 + H + 28}" fill="#6f8798" font-size="11">{t}</text>')
rows = [0] * 6
for c in json.load(open(cues)):
    t = min(h["at_s"] for h in c["hits"])
    lane = min(range(6), key=lambda r: rows[r]) if all(rows[r] > x(t) for r in range(6)) else next(r for r in range(6) if rows[r] <= x(t))
    y = Y0 + H + 52 + lane * 34
    for h in c["hits"]:
        s.append(f'<line x1="{x(h["at_s"]):.1f}" y1="{Y0 + H + 34}" x2="{x(h["at_s"]):.1f}" y2="{y - 12}" stroke="#ffb454" stroke-width="1" opacity="0.6"/>')
    label = f'{c["id"]} {c["name"].split(":")[0].split(" (")[0]}'
    s.append(f'<text x="{x(t):.1f}" y="{y}" fill="#ffb454" font-size="12">{html.escape(label)}</text>')
    rows[lane] = x(t) + 7.2 * len(label) + 10
s.append('</svg>')
open(out, "w").write('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#0f1a24">' + "".join(s))
print(out)
