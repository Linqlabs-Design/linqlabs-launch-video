#!/usr/bin/env python3
"""av_sync.py <video> <out.jpg> [--title T] [--fps 30]

Reads how a video's sound and picture line up (A054, 2026-09-30), so the film's sound can be cut the same way.
Per video frame (at --fps):
  audio  RMS in three bands: bass (<150 Hz, kicks, drops, booms), mid (150 Hz-3 kHz, body, voice, whooshes),
         air (>3 kHz, clicks, ticks, hi-hats). An ONSET is a frame where full-band energy jumps >= 6 dB over the
         previous 3-frame mean (a hit you would cut on).
  video  scene score from ffmpeg (0-1, how much the frame changed); a VISUAL EVENT is a local peak >= 0.02 (a cut,
         a snap, a big move landing). Pure-motion frames score low, so this finds accents, not every move.
Sync = for each visual event, the distance in frames to the nearest onset. <= 2 f reads as "on the beat".
Draws a sheet (headless Chrome, no Pillow here): thumbnails every 0.5 s on the time axis, the three band curves,
the scene-score curve, onsets (teal ticks) and visual events (orange ticks), and prints the numbers.
No numpy on this Mac: ffmpeg does all the DSP; this file reads its numbers.
"""
import argparse, json, math, os, subprocess, sys, tempfile

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out"); ap.add_argument("--title", default="")
ap.add_argument("--fps", type=float, default=30)
a = ap.parse_args()
FPS, SR = a.fps, 48000
N = int(round(SR / FPS))


def band(af):
    cmd = ["ffmpeg", "-v", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", str(SR), "-af",
           f"{af}asetnsamples=n={N}:p=0,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-",
           "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    v = []
    for line in out.splitlines():
        if "RMS_level=" in line:
            x = line.split("=", 1)[1].strip()
            v.append(-90.0 if x in ("-inf", "inf", "nan") else max(float(x), -90.0))
    return v


full = band("")
bass = band("lowpass=f=150,lowpass=f=150,")
mid = band("highpass=f=150,lowpass=f=3000,")
air = band("highpass=f=3000,highpass=f=3000,")
if not full:
    sys.exit("av_sync: no audio stream")

# scene score per frame, resampled to FPS
sc_out = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf",
                         f"fps={FPS},select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=-", "-an", "-f", "null", "-"],
                        capture_output=True, text=True).stdout
scene = [float(l.split("=", 1)[1]) for l in sc_out.splitlines() if "scene_score=" in l]
n = min(len(full), len(scene)) if scene else len(full)
full, bass, mid, air, scene = full[:n], bass[:n], mid[:n], air[:n], (scene[:n] if scene else [0] * n)

onsets = [i for i in range(3, n) if full[i] - sum(full[i - 3:i]) / 3 >= 6 and full[i] > -50]
onsets = [o for j, o in enumerate(onsets) if j == 0 or o - onsets[j - 1] > 2]          # one per hit
srt = sorted(scene); thr = max(0.004, 0.5 * srt[int(0.99 * (len(srt) - 1))])   # adapts: dark UI on black scores tiny
events = [i for i in range(1, n - 1) if scene[i] >= thr and scene[i] >= scene[i - 1] and scene[i] > scene[i + 1]]
events = [e for j, e in enumerate(events) if j == 0 or e - events[j - 1] > 2]
sdist = [min((e - o for o in onsets), key=abs, default=99) for e in events]      # + = picture after the sound
dist = [abs(d) for d in sdist]
WIN = max(1, round(0.050 * FPS))                                                    # +-50 ms reads as in sync
on_beat = sum(1 for d in dist if d <= WIN)

mean = lambda v: sum(v) / len(v)
print(f"{os.path.basename(a.video)}: {n / FPS:.2f} s, {n} frames at {FPS:g} fps")
print(f"  loudness (mean RMS dB): full {mean(full):.1f}, bass {mean(bass):.1f}, mid {mean(mid):.1f}, air {mean(air):.1f}")
print(f"  onsets: {len(onsets)} ({len(onsets) / (n / FPS):.2f}/s)  at s: {', '.join(f'{o / FPS:.2f}' for o in onsets)}")
print(f"  visual events: {len(events)}  at s: {', '.join(f'{e / FPS:.2f}' for e in events)}")
print(f"  picture threshold {thr:.4f}; in sync (within +-50 ms of a hit): {on_beat}/{len(events)}"
      + (f" = {100 * on_beat / len(events):.0f} %" if events else ""))
near = sorted(d for d in sdist if abs(d) <= 3 * WIN)
if near:
    print(f"  offset of picture vs nearest hit (events within 150 ms): median {1000 * near[len(near) // 2] / FPS:+.0f} ms "
          f"(- = picture leads the sound), n={len(near)}")
if len(onsets) > 3:
    gaps = sorted(onsets[i + 1] - onsets[i] for i in range(len(onsets) - 1))
    g = gaps[len(gaps) // 2]
    print(f"  median gap between hits: {g} f = {g / FPS:.3f} s (~{60 * FPS / g:.0f} BPM if they are beats)")

# ---- the sheet
tmp = tempfile.mkdtemp()
step = 0.5
thumbs = []
k = 0
t = 0.0
while t < n / FPS:
    p = os.path.join(tmp, f"t{k:03d}.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1", "-vf", "scale=240:-2", "-q:v", "4", p])
    thumbs.append((t, p)); t += step; k += 1
W = 1900
xs = lambda i: 60 + (W - 80) * i / max(1, n - 1)
def curve(v, lo, hi, y0, h, col):
    pts = " ".join(f"{xs(i):.1f},{y0 + h - h * min(1, max(0, (x - lo) / (hi - lo))):.1f}" for i, x in enumerate(v))
    return f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.6"/>'
th = 240 * 9 / 16
tw = (W - 80) * step * FPS / max(1, n - 1)
imgs = "".join(f'<img src="file://{p}" style="position:absolute;left:{xs(t * FPS):.1f}px;top:40px;width:{tw - 2:.1f}px;height:{th * (tw - 2) / 240:.1f}px;object-fit:cover">' for t, p in thumbs)
ih = th * (tw - 2) / 240
y0 = 60 + ih
rows = [("bass <150 Hz", bass, "#1E8D86"), ("mid 150 Hz-3 kHz", mid, "#527288"), ("air >3 kHz", air, "#9AA9B5")]
svg = [f'<svg width="{W}" height="520" style="position:absolute;left:0;top:{y0:.0f}px">']
for j, (lab, v, col) in enumerate(rows):
    yy = 20 + j * 110
    svg.append(f'<text x="4" y="{yy + 14}" font-size="13" fill="{col}" font-family="Helvetica">{lab}</text>')
    svg.append(curve(v, -70, -5, yy + 20, 80, col))
yy = 20 + 3 * 110
svg.append(f'<text x="4" y="{yy + 14}" font-size="13" fill="#E4572E" font-family="Helvetica">picture change</text>')
svg.append(curve(scene, 0, 0.25, yy + 20, 80, "#E4572E"))
for o in onsets:
    svg.append(f'<line x1="{xs(o):.1f}" x2="{xs(o):.1f}" y1="0" y2="{yy + 100}" stroke="#1E8D86" stroke-width="1.2" opacity="0.55"/>')
for e in events:
    svg.append(f'<line x1="{xs(e):.1f}" x2="{xs(e):.1f}" y1="{yy + 10}" y2="{yy + 104}" stroke="#E4572E" stroke-width="2.4"/>')
for s in range(int(n / FPS) + 1):
    svg.append(f'<text x="{xs(s * FPS) - 4:.1f}" y="{yy + 122}" font-size="12" fill="#1A293E" font-family="Helvetica">{s}s</text>')
svg.append("</svg>")
H = int(y0 + 470)
head = (f'<div style="position:absolute;left:60px;top:8px;font:600 18px Helvetica;color:#1A293E">{a.title or os.path.basename(a.video)} '
        f'<span style="font-weight:400;color:#527288">teal = sound hits ({len(onsets)}), orange = picture events ({len(events)}), '
        f'{on_beat}/{len(events)} picture events within 50 ms of a hit</span></div>')
page = os.path.join(tmp, "p.html"); png = os.path.join(tmp, "p.png")
open(page, "w").write(f'<html><body style="margin:0;background:#fff;position:relative;width:{W}px;height:{H}px">{head}{imgs}{"".join(svg)}</body></html>')
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--allow-file-access-from-files", f"--window-size={W},{H}", f"--screenshot={png}", f"file://{page}"], check=True, capture_output=True)
subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", png, "--out", os.path.abspath(a.out)], check=True, capture_output=True)
json.dump({"fps": FPS, "onsets": onsets, "events": events, "dist": dist}, open(os.path.splitext(a.out)[0] + ".json", "w"))
print(a.out)
