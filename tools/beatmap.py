"""beatmap.py <track> [bpm]: beat phase, bar phase and per-bar loudness of a music file (stdlib + ffmpeg).
Onset strength = rectified rise of 10 ms log energy (full band) and of the <150 Hz band (kick). The beat phase is where
onset strength folds strongest at the given tempo; the bar phase is where the kick folds strongest over 4 beats."""
import array, math, subprocess, sys
f = sys.argv[1]; bpm = float(sys.argv[2]) if len(sys.argv) > 2 else 121.0
SR, HOP = 11025, 110   # ~10 ms
def env(af):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-af", af, "-f", "s16le", "-"], capture_output=True).stdout
    a = array.array("h", raw)
    return [math.log10(1e-9 + sum(x * x for x in a[i:i + HOP]) / HOP) for i in range(0, len(a) - HOP, HOP)]
full, kick = env("anull"), env("lowpass=f=150,lowpass=f=150")
dt = HOP / SR
on = lambda e: [max(0.0, e[i] - e[i - 1]) for i in range(1, len(e))]
of, ok = on(full), on(kick)
P = 60 / bpm
def fold(o, period, nb=64, t0=0, t1=None):
    h = [0.0] * nb
    for i, v in enumerate(o):
        t = (i + 1) * dt
        if t < t0 or (t1 and t > t1): continue
        h[int((t % period) / period * nb) % nb] += v
    return h
h = fold(of, P); b = max(range(64), key=lambda i: h[i]); phase = b / 64 * P
hk = fold(ok, 4 * P, nb=64); bk = max(range(64), key=lambda i: hk[i]); bar = bk / 64 * 4 * P
print(f"tempo {bpm} BPM, beat {P:.4f} s; beat phase {phase:.3f} s; kick bar phase {bar:.3f} s (= beat {(bar - phase) / P:.2f} after a beat)")
# loudness per bar from the bar phase
dur = len(full) * dt
t = bar
rows = []
while t + 4 * P < dur:
    i0, i1 = int(t / dt), int((t + 4 * P) / dt)
    m = sum(10 ** full[i] for i in range(i0, i1)) / (i1 - i0)
    mk = sum(10 ** kick[i] for i in range(i0, i1)) / (i1 - i0)
    rows.append((t, 10 * math.log10(m + 1e-12), 10 * math.log10(mk + 1e-12)))
    t += 4 * P
mx = max(r[1] for r in rows)
for t, l, k in rows:
    print(f"bar at {t:7.3f} s  level {l - mx:6.1f} dB  kick {k - mx:6.1f} dB  {'#' * max(0, int((l - mx + 30)))}")
