#!/usr/bin/env python3
"""mix_opus.py <out.wav> [--video <in.mp4> <out.mp4>]

Card H (opus-rebuild) sound pass, Alex's "go" (9 Oct 2026, ORCH 371f9f): SFX only, on MAIN Opus 60 (30 s, 60 fps).
Every sound is the project's own: the Mixkit library in audio/sfx (Alex's yes A025, licences in audio/sfx/LICENSES.md) and
the code-built sounds in audio/synth (tools/synth_sfx.py). Nothing downloaded or generated.
Event times are read off ae/scripts/build_opus_motion.py (scene starts from its SCENES table, typing from typed()).
Rules carried from card B's mix (tools/mix_preview.py, A054/A058): a keystroke peaks ON the frame its text appears (a sync
point, no lead); every other hit sits one frame after its event (picture leads the sound); air on moves, a pop on a state
change, a riser into the payoff, a sub on it.
v2 (9 Oct ~02:4x): music bed = KingFizzy's pick, "What About Action?" (Diego Nava, Mixkit Stock Music Free License, no attribution;
his ORCH mail 76, relayed by Alex's ORCH 371f9f), conformed 121 -> 120 BPM so every cut (all on 0.5 s multiples) sits on a beat,
cut in so the track's drop (63.472 s, the first kick after the breakdown) lands on the logo reveal (film 6.5 s); ducked under the
SFX by a sidechain. The Cora VO stays empty; the bed sits at about -19 LUFS so the VO slot keeps room.
The mix is normalised to -16 LUFS integrated with the true peak at or under -1 dBTP (ebur128 measured, printed raw).
Measured, not listened: an agent cannot hear. Gains are starting points for Alex's listening pass.
"""
import json, math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SFX, SYN, DER = (os.path.join(ROOT, "audio", p) for p in ("sfx", "synth", os.path.join("sfx", "derived")))
FPS, DUR = 60, 30.0
LEAD = 1 / FPS
TARGET_I, CEIL_TP = -16.0, -1.0

# scene starts (film time), from build_opus_motion.SCENES
SCENES = [1.0, 1.0, 1.0, 2.0, 1.5, 1.5, 2.0, 1.5, 2.0, 1.5, 2.0, 2.0, 2.0, 2.0, 3.0, 4.0]
S = [sum(SCENES[:i]) for i in range(len(SCENES))]   # S[0] = scene 1 at 0.0 ... S[15] = scene 16 at 26.0

_tm = json.load(open(os.path.join(DER, "tap_map.json")))
TAPV = [(os.path.join(DER, v["file"]), v["peak_offset_s"]) for v in _tm["variants"]]

CUES = []   # {id, name, scene, hits: [(path, at, in, len, gain, fin, fout)]}


def C(cid, name, scene, *hits):
    CUES.append({"id": cid, "name": name, "scene": scene, "hits": list(hits)})


def lib(f, at, inp=0.0, length=None, gain=0.0, fin=0.0, fout=0.0):
    return (os.path.join(SFX, f), at + LEAD, inp, length, gain, fin, fout)


def syn(f, at, gain, length=None, inp=0.0, fout=0.0, lead=True):
    return (os.path.join(SYN, f), at + (LEAD if lead else 0.0), inp, length, gain, 0.0, fout)


_v = [0]


def tap(t_show, gain):
    """One key tap whose PEAK lands on the frame the text first shows (ceil to the 60 fps grid); rotates the 3 variants."""
    f, pk = TAPV[_v[0] % len(TAPV)]
    _v[0] += 1
    return (f, math.ceil(t_show * FPS - 1e-9) / FPS - pk, 0.0, None, gain, 0.0, 0.0)


def typed_chars(s0, text, t0=0.04, step=0.05):
    """Scenes 1 to 3 type one character per 50 ms (20 per second): a tap on every key would rattle, so one tap per two
    characters plus the last key, slightly louder (SFX-CHECK: 'one tap per 2 to 3 characters'). Assumed, Alex's to override."""
    n = len(text)
    idx = sorted(set(list(range(0, n - 1, 2)) + [n - 1]))
    if len(idx) > 1 and idx[-1] - idx[-2] < 2:
        idx.pop(-2)
    return [tap(s0 + t0 + i * step, (TAP_DB + 1.2 * math.sin(i * 2.3)) + (1 if i == n - 1 else 0)) for i in idx]


def typed_words(s0, text, step, t0=0.0):
    w = text.split(" ")
    return [tap(s0 + t0 + i * step, (TAP_DB + 1.2 * math.sin(i * 1.7)) + (1 if i == len(w) - 1 else 0)) for i in range(len(w))]


TAP_DB = -13   # the taps are the peaks of a sparse SFX mix: kept low so the -16 LUFS gain needs little limiting
AIR = "c04b-c12-air-whoosh_mixkit-1489.wav"

# ---- PROBLEM, PROMISE (scenes 1 to 5)
C("O01", "taps: Files.", "1", *typed_chars(S[0], "Files."))
C("O02", "air: the two threads slide in on the cut to dark (synth)", "2", syn("whoosh.wav", S[1] - 0.12, -19))
C("O03", "taps: Handoffs.", "2", *typed_chars(S[1], "Handoffs."))
C("O04", "taps: Rebuilds.", "3", *typed_chars(S[2], "Rebuilds."))
C("O05", "taps: one per word, We hand you products,", "4", *typed_words(S[3], "We hand you products,", 0.42))
C("O06", "taps: not files.", "5", *typed_words(S[4], "not files.", 0.35))
C("O07", "pop: the two heads meet, the join (synth)", "5", syn("pop.wav", S[4] + 0.5, -14))
# ---- REVEAL (scene 6): riser into the logo, sub + shimmer as it lands
C("O08", "riser into the logo reveal (synth, ends on the cut)", "5-6", syn("riser.wav", S[5] - 1.2, -15, lead=False))
C("O09", "sub: the logo lands (synth)", "6", syn("sub.wav", S[5], -13))
C("O10", "shimmer: the logo sharpens out of the teal light (synth)", "6", syn("shimmer.wav", S[5] - 0.12, -26))
# ---- FEATURES (scenes 7 to 12): air on the cuts that move, the ref-2 pushes, ticks on the montage cuts
C("O11", "air: the palette frame slides in", "7", lib(AIR, S[6] - 0.12, 0.55, 0.8, -12, 0.01, 0.25))
C("O12", "air: the push into the accent swatch (synth)", "8", syn("pan_air.wav", S[7], -14, length=1.5, fout=0.3))
C("O13", "air: the product frame slides in (synth)", "9", syn("whoosh.wav", S[8] - 0.12, -17))
C("O14", "air: the frame opens out to full bleed (synth)", "10", syn("pan_air.wav", S[9], -14, length=0.9, fout=0.3))
C("O14b", "swipe: the phone screen pushes to the next (synth)", "10", *[syn("whoosh.wav", S[9] + t - 0.1, -21) for t in (0.5, 1.0)])
C("O14c", "tick: each new screen lands (synth)", "10", *[syn("tick.wav", S[9] + t + 0.28, -22) for t in (0.5, 1.0)])
C("O15", "air: the websites frame slides in", "11", lib(AIR, S[10] - 0.12, 0.55, 0.8, -13, 0.01, 0.25))
C("O16", "tick: each of the three montage cuts (synth)", "12", *[syn("tick.wav", S[11] + t, -19 + (1 if t == 0 else 0)) for t in (0.0, 0.5, 1.0)])
# ---- PROOF (scenes 13, 14)
C("O17", "falling air: the cut to dark, the portraits rise (synth)", "13", syn("whoosh_down.wav", S[12] - 0.05, -19))
C("O18", "taps: Zero handoffs.", "14", *typed_words(S[13], "Zero handoffs.", 0.4))
C("O19", "pen on glass: the line draws through the four sites", "14", lib("c10-c11-line-sweep_mixkit-2638.wav", S[13] + 0.1, 0.37, 1.1, -18, 0.02, 0.25))
C("O20", "pop: each site as the line reaches it (synth)", "14", *[syn("pop.wav", S[13] + 0.19 + i * 0.26, -24) for i in range(3)])
# ---- CTA (scene 15): the push to the buttons, the press
C("O21", "air: the push from the whole hero to its buttons (synth)", "15", syn("pan_air.wav", S[14] + 0.3, -14, length=1.8, fout=0.4))
C("O22", "click: Book a call pressed (synth send_click, Alex's 30 Sep pick; release 0.12 s later)", "15",
  syn("send_click.wav", S[14] + 2.2, -9, lead=False))
# ---- END (scene 16): riser into the logo, sub + shimmer, a soft chime on the tagline
C("O23", "riser into the end card logo (synth, ends on the cut)", "15-16", syn("riser.wav", S[15] - 1.2, -16, lead=False))
C("O24", "sub: the end card logo lands (synth)", "16", syn("sub.wav", S[15], -13))
C("O25", "shimmer: the end card logo (synth)", "16", syn("shimmer.wav", S[15] - 0.12, -27))
C("O26", "chime: Connected by Design. (synth)", "16", syn("chime_soft.wav", S[15] + 0.4, -15))


def mix(hits, dst, extra_af=""):
    a = ["ffmpeg", "-v", "error", "-y"]
    parts = []
    for j, (f, at, inp, length, gain, fin, fout) in enumerate(hits):
        a += ["-ss", f"{inp:.4f}"] + (["-t", f"{length:.4f}"] if length else []) + ["-i", f]
        ch = f"[{j}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gain:.2f}dB"
        if fin: ch += f",afade=t=in:d={fin:.3f}"
        if fout and length: ch += f",afade=t=out:st={max(0, length - fout):.3f}:d={fout:.3f}"
        ch += f",adelay={int(round(max(0, at) * 48000))}S:all=1[c{j}]"
        parts.append(ch)
    parts.append("".join(f"[c{j}]" for j in range(len(hits))) +
                 f"amix=inputs={len(hits)}:normalize=0:dropout_transition=0,apad=whole_dur={DUR},atrim=0:{DUR}{extra_af}[aout]")
    a += ["-filter_complex", ";".join(parts), "-map", "[aout]", "-c:a", "pcm_s24le", "-ar", "48000", dst]
    subprocess.run(a, check=True)


def measure(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    summ = r[r.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
    TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1))
    return I, TP, summ


MUSIC = os.path.join(ROOT, "audio", "music", "mixkit-474-what-about-action.mp3")
TEMPO = 120 / 121.0          # measured 121.0 BPM (KF ORCH's estimator and tools/beatmap.py); the film's grid is 120
DROP_T, DROP_AT = 63.472, S[5]   # the drop's first kick in the track (5 ms kick-band onset) -> the logo reveal
M_IN = DROP_T - DROP_AT * TEMPO  # track second at film 0
MUSIC_LUFS, SFX_LUFS = -19.0, -20.0


def stems(out):
    """SFX stem and music stem, each gained to its target loudness, then the music ducked under the SFX and summed."""
    sfx, mus = out.replace(".wav", ".sfx.wav"), out.replace(".wav", ".music.wav")
    mix([h for c in CUES for h in c["hits"]], sfx)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{M_IN:.4f}", "-t", f"{DUR * TEMPO + 0.5:.4f}", "-i", MUSIC, "-af",
                    f"aformat=sample_rates=48000:channel_layouts=stereo,atempo={TEMPO:.6f},atrim=0:{DUR},asetpts=PTS-STARTPTS,"
                    f"afade=t=in:d=0.12,afade=t=out:st={DUR - 1.6}:d=1.6", "-c:a", "pcm_s24le", mus], check=True)
    gs = SFX_LUFS - measure(sfx)[0]
    gm = MUSIC_LUFS - measure(mus)[0]
    raw = out.replace(".wav", ".raw.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", sfx, "-i", mus, "-filter_complex",
                    f"[0:a]volume={gs:.2f}dB,asplit[s1][s2];[1:a]volume={gm:.2f}dB[m];"
                    f"[m][s1]sidechaincompress=threshold=0.06:ratio=3:attack=5:release=200:makeup=1[md];"
                    f"[md][s2]amix=inputs=2:normalize=0:duration=longest,atrim=0:{DUR}[a]",
                    "-map", "[a]", "-c:a", "pcm_s24le", raw], check=True)
    print(f"music in at track {M_IN:.3f} s (drop {DROP_T} s -> film {DROP_AT} s), atempo {TEMPO:.6f}; stems: sfx {gs:+.1f} dB, music {gm:+.1f} dB")
    return raw


if __name__ == "__main__":
    out = sys.argv[1]
    hits = [h for c in CUES for h in c["hits"]]
    if "--sfx-only" in sys.argv:
        raw = out.replace(".wav", ".raw.wav")
        mix(hits, raw)
    else:
        raw = stems(out)
    I0, TP0, _ = measure(raw)
    g = TARGET_I - I0
    print(f"raw mix: I {I0} LUFS, TP {TP0} dBTP; gain {g:+.2f} dB")
    # gain to target, then a true-peak-safe limiter (4x oversampled) if the gain would push peaks past the ceiling; re-measure
    # and trim the gain until I sits within 0.3 LU of the target with TP at or under the ceiling
    for it in range(6):
        lim = 10 ** ((CEIL_TP - 0.6) / 20)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        f"volume={g:.3f}dB,aresample=192000,alimiter=limit={lim:.4f}:attack=1:release=40:level=disabled,aresample=48000,apad=whole_dur={DUR},atrim=0:{DUR}",
                        "-c:a", "pcm_s24le", out], check=True)
        I, TP, summ = measure(out)
        print(f"pass {it + 1}: gain {g:+.2f} dB -> I {I} LUFS, TP {TP} dBTP (peak before the limiter {TP0 + g:+.1f}, so up to {max(0, TP0 + g - TP):.1f} dB of limiting)")
        if abs(I - TARGET_I) <= 0.3 and TP <= CEIL_TP:
            break
        g += TARGET_I - I
    os.remove(raw)
    print(summ)
    json.dump([{"id": c["id"], "name": c["name"], "scene": c["scene"],
                "hits": [{"file": os.path.relpath(h[0], ROOT), "at_s": round(h[1], 4), "in_s": h[2], "len_s": h[3], "gain_db": round(h[4], 2)}
                         for h in c["hits"]]} for c in CUES], open(out.replace(".wav", ".cues.json"), "w"), indent=1)
    print(f"{len(CUES)} cues, {len(hits)} hits -> {out}")
    if "--video" in sys.argv:
        vi, vo = sys.argv[sys.argv.index("--video") + 1:sys.argv.index("--video") + 3]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vi, "-i", out, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", vo], check=True)
        print("muxed (video stream copied, picture unchanged) ->", vo)
