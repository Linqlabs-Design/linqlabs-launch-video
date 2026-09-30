#!/usr/bin/env python3
"""find_drop.py <audio> [--bass HZ] [--coarse S]

Finds the music drop by bass energy, never by an automatic beat grid (idea from
Raphael Aubry's pipeline article, 2026-09-28; applied to the launch film on Alex's ask A045).

1. ffmpeg low-passes the track (default 150 Hz) and reports RMS every 20 ms.
2. Coarse pass: mean energy per window (default 0.5 s); the drop is the biggest rise
   from one window to the next.
3. Fine pass: inside +-0.3 s of that boundary, the first 20 ms step that climbs past
   the midpoint between the quiet level before and the loud level after.

Prints the drop time in the track. To land it on a film moment:
    track offset = drop_in_track - drop_in_film   (CTRL Timing "Track offset (s)").

No numpy on this Mac: ffmpeg does the DSP, this file only reads its numbers.
"""
import argparse, math, subprocess, sys

WIN = 0.02  # 20 ms analysis step


def bass_rms(path, bass):
    sr = 48000
    n = int(sr * WIN)
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-af",
           f"lowpass=f={bass},lowpass=f={bass},asetnsamples=n={n}:p=0,"
           "astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-",
           "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    vals = []
    for line in out.splitlines():
        if "RMS_level=" in line:
            v = line.split("=", 1)[1].strip()
            db = -120.0 if v in ("-inf", "inf", "nan") else max(float(v), -120.0)
            vals.append(10 ** (db / 20))  # back to linear amplitude
    return vals


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--bass", type=float, default=150)
    ap.add_argument("--coarse", type=float, default=0.5)
    ap.add_argument("--min-rise", type=float, default=6.0, help="dB; smaller rises are not a drop")
    a = ap.parse_args()

    rms = bass_rms(a.audio, a.bass)
    if len(rms) < 10:
        sys.exit("find_drop: too little audio")
    per = max(1, int(round(a.coarse / WIN)))
    blocks = [sum(rms[i:i + per]) / len(rms[i:i + per]) for i in range(0, len(rms), per)]
    jumps = [(blocks[i + 1] - blocks[i], i) for i in range(len(blocks) - 1)]
    rise, i = max(jumps)
    edge = (i + 1) * per  # first step of the louder window

    lo = max(0, edge - int(0.3 / WIN))
    hi = min(len(rms), edge + int(0.3 / WIN))
    quiet = sum(rms[lo:edge]) / max(1, edge - lo)
    loud = sum(rms[edge:hi]) / max(1, hi - edge)
    mid = (quiet + loud) / 2
    k = next((j for j in range(lo, hi) if rms[j] >= mid), edge)

    db = lambda x: 20 * math.log10(x) if x > 0 else -120
    if db(loud) - db(quiet) < a.min_rise:
        print(f"no drop: the biggest bass rise is {db(loud) - db(quiet):.1f} dB near "
              f"{edge * WIN:.2f} s, under the {a.min_rise:g} dB floor")
        sys.exit(1)
    print(f"drop at {k * WIN:.2f} s  (coarse window {edge * WIN:.2f} s, "
          f"bass {db(quiet):.1f} -> {db(loud):.1f} dB, low-pass {a.bass:g} Hz)")
    print("20 ms steps around it:")
    for j in range(max(lo, k - 5), min(hi, k + 6)):
        mark = "  <-- drop" if j == k else ""
        print(f"  {j * WIN:6.2f}  {db(rms[j]):7.1f} dB{mark}")


if __name__ == "__main__":
    main()
