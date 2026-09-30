#!/usr/bin/env python3
"""tap_map.py <in.wav> <out_dir>  (Alex, 2026-09-30: "look at the energy map of the tap sound, cut a single tap, and map
it to the text typing speed")

Energy map of a typing recording without numpy: RMS in 2 ms hops (dBFS), onsets = rises of >= 12 dB over the previous
10 ms that reach -40 dBFS, each scored on how usable it is as ONE tap:
  isolation  gap to the previous and next onset (a clean tail needs room),
  punch      peak over the 20 ms of floor before it,
  decay      time from the peak until the envelope has fallen 30 dB (short = a tap, long = a ring or a double hit).
Writes <out_dir>/tap_map.json (every onset, its scores, the pick), <out_dir>/tap_map.svg (the map, onsets numbered, the
pick highlighted) and <out_dir>/tap_single.wav (the pick, cut 3 ms before its onset to the floor, 1 ms fade in, 6 ms
fade out; the cut runs to the noise floor: 30 dB down fell at 8 ms, mid-body; the click itself is ~24 ms). The pick's `peak_offset` (cut start -> transient peak) lets the mix land the PEAK on the keystroke frame."""
import array, json, math, os, subprocess, sys, wave

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
w = wave.open(src)
sr, ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
assert sw == 2, "16-bit PCM expected"
raw = array.array("h", w.readframes(n))
mono = [sum(raw[i + c] for c in range(ch)) / ch for i in range(0, len(raw), ch)]

HOP = int(sr * 0.002)
env = []
for i in range(0, len(mono) - HOP, HOP):
    s = sum(x * x for x in mono[i:i + HOP]) / HOP
    env.append(20 * math.log10(math.sqrt(s) / 32768 + 1e-9))
T = lambda k: k * HOP / sr

# onsets: a rise of >= 12 dB against the minimum of the previous 5 hops (10 ms), reaching -40 dBFS; one per 30 ms
ons = []
for k in range(5, len(env)):
    if env[k] > -40 and env[k] - min(env[k - 5:k]) >= 12 and (not ons or k - ons[-1] > 15):
        ons.append(k)

rows = []
for j, k in enumerate(ons):
    pk = max(range(k, min(k + 10, len(env))), key=lambda q: env[q])          # peak within 20 ms of the onset
    floor = sum(env[max(0, k - 10):k]) / max(1, k - max(0, k - 10))
    d = pk
    while d < len(env) - 1 and env[d] > env[pk] - 30 and d - pk < 100:    # until 30 dB down (cap 200 ms)
        d += 1
    prev_gap = (k - ons[j - 1]) * 2 if j else 999
    next_gap = (ons[j + 1] - k) * 2 if j + 1 < len(ons) else 999
    decay_ms = (d - pk) * 2
    e = pk                                                                  # the cut ends where the tap reaches the floor
    while e < len(env) - 1 and env[e] > max(floor + 6, env[pk] - 70) and e - pk < 100:
        e += 1
    clean_tail = next_gap > decay_ms + 10
    score = (env[pk] - floor) + 0.08 * min(prev_gap, 200) + 0.12 * min(next_gap, 250) - 0.25 * decay_ms - (0 if clean_tail else 40)
    rows.append({"n": j + 1, "onset_s": round(T(k), 4), "peak_s": round(T(pk), 4), "peak_db": round(env[pk], 1),
                 "punch_db": round(env[pk] - floor, 1), "decay30_ms": decay_ms, "prev_gap_ms": prev_gap,
                 "next_gap_ms": next_gap, "clean_tail": clean_tail, "score": round(score, 1), "_end": e})

best = max(rows, key=lambda r: r["score"])
start = best["onset_s"] - 0.003
end = T(best["_end"]) + 0.004
length = end - start
# cut INSIDE the filter chain (atrim + asetpts): with -ss/-t after -i, filters still run on the source clock, so the
# fades silenced everything past 0.029 s of the SOURCE and the cut came out at -91 dB (2026-09-30)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src,
                "-af", f"atrim=start={start:.5f}:duration={length:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.001,afade=t=out:st={max(0, length - 0.006):.4f}:d=0.006,aformat=sample_rates=48000:channel_layouts=stereo",
                "-c:a", "pcm_s16le", os.path.join(out, "tap_single.wav")], check=True)
# the transient peak, measured on the CUT's samples (the 2 ms RMS map put it 8 ms late: every tap landed 8.0 ms early)
cw = wave.open(os.path.join(out, "tap_single.wav")); craw = array.array("h", cw.readframes(cw.getnframes())); cc = cw.getnchannels()
cpk = max(range(0, len(craw), cc), key=lambda q: abs(craw[q])) // cc
pick = {k: v for k, v in best.items() if not k.startswith("_")}
pick.update({"cut_start_s": round(start, 4), "cut_len_ms": round(length * 1000, 1), "peak_offset_s": round(cpk / cw.getframerate(), 5)})
json.dump({"source": os.path.relpath(src), "hop_ms": 2, "onsets": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows],
           "pick": pick}, open(os.path.join(out, "tap_map.json"), "w"), indent=1)

# the map: 1600 x 520 SVG, dB -70..0 on y, time on x; onsets numbered; the pick's cut in teal
W, H, L, R_, TOP, BOT = 1600, 520, 60, 20, 40, 440
X = lambda t: L + (W - L - R_) * t / T(len(env))
Y = lambda db: TOP + (BOT - TOP) * (0 - max(-70, db)) / 70
pts = " ".join(f"{X(T(k)):.1f},{Y(v):.1f}" for k, v in enumerate(env))
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Helvetica" font-size="13">',
       f'<rect width="{W}" height="{H}" fill="#0F151B"/>',
       f'<text x="{L}" y="24" fill="#E8EEF2" font-size="16" font-weight="700">Energy map: {os.path.basename(src)} (RMS, 2 ms hops, dBFS)</text>']
for db in (0, -20, -40, -60):
    svg.append(f'<line x1="{L}" x2="{W - R_}" y1="{Y(db):.1f}" y2="{Y(db):.1f}" stroke="#23303B"/><text x="12" y="{Y(db) + 4:.1f}" fill="#8FA3B2">{db}</text>')
for s in range(0, int(T(len(env))) + 1):
    svg.append(f'<text x="{X(s):.1f}" y="{BOT + 20}" fill="#8FA3B2" text-anchor="middle">{s}s</text>')
svg.append(f'<rect x="{X(start):.1f}" y="{TOP}" width="{max(2, X(end) - X(start)):.1f}" height="{BOT - TOP}" fill="#3FD6CD" opacity="0.28"/>')
svg.append(f'<polyline points="{pts}" fill="none" stroke="#9FB8C9" stroke-width="1.2"/>')
for r in rows:
    col = "#3FD6CD" if r is best else ("#E8EEF2" if r["clean_tail"] else "#7A8A96")
    svg.append(f'<line x1="{X(r["onset_s"]):.1f}" x2="{X(r["onset_s"]):.1f}" y1="{Y(r["peak_db"]) - 6:.1f}" y2="{BOT}" stroke="{col}" stroke-width="{2 if r is best else 0.8}" opacity="0.8"/>'
               f'<text x="{X(r["onset_s"]):.1f}" y="{Y(r["peak_db"]) - 10:.1f}" fill="{col}" text-anchor="middle" font-size="11">{r["n"]}</text>')
svg.append(f'<text x="{L}" y="{H - 30}" fill="#3FD6CD" font-size="14">Pick: tap {best["n"]} at {best["onset_s"]:.3f} s: punch {best["punch_db"]} dB, '
           f'30 dB decay {best["decay30_ms"]} ms, gaps {best["prev_gap_ms"]} / {best["next_gap_ms"]} ms; cut {length * 1000:.0f} ms, peak {pick["peak_offset_s"] * 1000:.0f} ms in</text>')
svg.append(f'<text x="{L}" y="{H - 10}" fill="#8FA3B2" font-size="12">{len(rows)} onsets. White = clean tail (next tap after it has decayed), grey = overlapped by the next tap.</text></svg>')
open(os.path.join(out, "tap_map.svg"), "w").write("\n".join(svg))
print(json.dumps(pick))
print(f"{len(rows)} onsets; clean-tail candidates: {sum(r['clean_tail'] for r in rows)}")
