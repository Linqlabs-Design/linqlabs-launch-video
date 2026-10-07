#!/usr/bin/env python3
"""mix_preview.py <video.mp4> <out.mp4> [--export DIR]

Build-1 preview soundtrack (A058, 2026-09-30): the 15 licensed Mixkit SFX (audio/sfx, A025) plus original synth SFX
(audio/synth, tools/synth_sfx.py) placed on the film's event frames, MAIN 0:00.0 to 0:22.5. Anchors, gains and
in-points are audio/SFX-CHECK.md section 2 (measured 09-28); S1/S2 event times come from code/s1s2/s1s2.html (the
typing schedule is recomputed here with the page's own formula). Lessons from the reference posts (renders/av, A054):
every state change gets a sound; clicks on micro-steps, air on moves, a thump on the payoff; picture leads the sound.

Every sound belongs to a named cue (A01..). Cues listed in audio/preview-cues/cut.txt (one id per line, # comments)
are left out of the mix: that file is Alex's keep/cut list from the review page.
--export DIR writes each cue alone as DIR/<id>_<time>_<name>.wav (its hits in their relative timing) plus cues.json.
No music (the Fela track is owed), no VO: levels are starting points for his listening pass.
"""
import json, math, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SFX, SYN = os.path.join(ROOT, "audio", "sfx"), os.path.join(ROOT, "audio", "synth")
args_in = sys.argv[1:]
EXPORT = args_in[args_in.index("--export") + 1] if "--export" in args_in else None
fr = lambda n: n / FPS
FPS = 30
# the pan pass (A083, 2026-09-30) made S2 35 frames longer: every beat after the pan, and the S3 seam, is EXT later
EXT = 35 / FPS
# the S1 retime (Alex, 2026-09-30: human typing speed, slower rise, spring zoom): typing now f40-f210 (was f15-f100), so
# every cue after the typing runs S1X later (s1s2.html: S1X = TYPE1 - 100); frS() is fr() on that later clock
TYPE0, TYPE1 = 40, 210
S1X = (TYPE1 - 100) / FPS
frS = lambda n: n / FPS + S1X
# the s2-2 pass (card B, 2026-10-07): s2-2 is 30 frames longer, so every cue from s2-3 on is EXT2 later (s1s2.html EXT2)
EXT2 = 30 / FPS
DUR = 22.5 + EXT + S1X + EXT2
# --wav <out.wav> [--until SEC]: the mix alone, for the studio's live tabs (sound with the code, no render)
WAV = args_in[args_in.index("--wav") + 1] if "--wav" in args_in else None
UNTIL = float(args_in[args_in.index("--until") + 1]) if "--until" in args_in else DUR
video, out = (None, WAV) if WAV else (args_in[0], args_in[1])
# --approved (with --wav): only what Alex has approved, read from code/approved.js (end = f/30, hold s): cues that start
# after the approved end are left out, the mix fades out over the hold, and it is loudness-normalised (-16 LUFS) so the
# studio plays at a normal listening level (the raw mix sat at -24 to -32 dB mean: too quiet on laptop speakers)
APPROVED = None
if "--approved" in args_in:
    import re as _re
    _js = open(os.path.join(ROOT, "code", "approved.js")).read()
    _m = _re.search(r"end:\s*(\d+)\s*/\s*30", _js); _h = _re.search(r"hold:\s*([\d.]+)", _js)
    APPROVED = (int(_m.group(1)) / FPS, float(_h.group(1)))
    # --review: mix to the end of the beat under review instead (window.REVIEW in approved.js), for the studio's review tab
    if "--review" in args_in:
        _r = _re.search(r"REVIEW\s*=\s*\{[^}]*?end:\s*(\d+)\s*/\s*30", _js)
        APPROVED = (int(_r.group(1)) / FPS, APPROVED[1])
    UNTIL = APPROVED[0] + APPROVED[1]
LEAD = 1 / FPS   # picture leads the sound: every hit sits one frame after its event frame (renders/av, A054)

# typing schedule, identical to s1s2.html's keyT
T, t = [], 15.0
for i in range(50):
    T.append(t); t += 1.28 + 0.35 * math.sin(i * 12.9898) + (7 if i in (15, 29) else 0)
k = (TYPE1 - TYPE0) / (T[-1] - 15)
keyT = [fr(TYPE0 + (x - 15) * k) for x in T]
TAPS = [0.115, 0.345, 0.575, 0.69, 0.92, 1.265, 1.72, 1.95, 2.065, 2.295, 2.525, 2.64, 2.985, 3.33, 3.445, 3.56]  # onsets in c02

CUES = []   # {id, name, scene, source, hits: [(path, at, in, len, gain, fin, fout)]}
def C(cid, name, scene, *hits):
    CUES.append({"id": cid, "name": name, "scene": scene, "hits": list(hits)})
def lib(f, at, inp=0.0, length=None, gain=0.0, fin=0.0, fout=0.0):
    return (os.path.join(SFX, f), at + LEAD, inp, length, gain, fin, fout)
def syn(f, at, gain, length=None, inp=0.0):
    return (os.path.join(SYN, f), at + LEAD, inp, length, gain, 0.0, 0.0)

TYPE = "c02-c03-phone-typing_mixkit-1393.wav"
C("A01", "room tone bed under S1", "S1", lib("c01-room-tone_mixkit-3199.wav", 0.0 - LEAD, 0.0, frS(138), -22, 0.25, fr(9)))
# A02 (Alex, 2026-09-30: "cut a single tap, and map it to the text typing speed"): ONE tap, cut from the energy map
# (tools/tap_map.py -> audio/sfx/derived/tap_map.json: tap 5, 29 ms, peak 5 ms in), on EVERY key, its PEAK on the frame the
# letter first appears (ceil(keyT * 30)), no one-frame lead: a keystroke is a sync point. Now 3 variations (below). The old cue cut its taps at
# hand-picked in-points 10-80 ms BEFORE the real onsets (0.115 vs 0.125, 0.92 vs 1.0 s...), so each landed that much late
# and some were clipped, and it only played every second key. Spaces use a slightly lower, softer tap (tap_space.wav).
QUERY = "Show me the best design agency out there right now"
_tm = json.load(open(os.path.join(ROOT, "audio", "sfx", "derived", "tap_map.json")))
DER = lambda f: os.path.join(ROOT, "audio", "sfx", "derived", f)
# three tap variations (Alex, 2026-09-30: "real keytaps have 2/3 tap variations"): the three most different clean taps
# (tap_map.json "variants": brightness 2.0 / 2.5 / 3.1 kHz zero-crossing), rotated so the same one never plays twice
# in a row; spaces use the space tap (a duller tap, pitched down 10 %). Each lands its own measured peak on the frame.
TAPV = [(DER(v["file"]), v["peak_offset_s"]) for v in _tm["variants"]]
TAPSP = (DER(_tm["space"]["file"]), _tm["space"]["peak_offset_s"])
key_frame = lambda i: math.ceil(keyT[i] * FPS - 1e-9)          # the page shows letter i from this frame on
def _tap_seq():
    seq, prev = [], -1
    for i, ch in enumerate(QUERY):
        if ch == " ": seq.append(TAPSP); continue
        v = (prev + 1 + (int(abs(math.sin(i * 7.31)) * 1000) % (len(TAPV) - 1))) % len(TAPV)   # never the previous one
        seq.append(TAPV[v]); prev = v
    return seq
TAPSEQ = _tap_seq()
C("A23", "rise: the phone lifts into frame, loudness follows its speed (synth)", "S1.1", syn("rise.wav", 0.0 - LEAD, -12))
C("A02", "typing: 3 tap variations + space, one per key, on the frame each letter appears", "S1.2",
  *[(TAPSEQ[i][0], key_frame(i) / FPS - TAPSEQ[i][1], 0.0, None,
     (-7 if QUERY[i] == " " else -6 + 1.5 * math.sin(i * 2.3)) + (2 if i == len(QUERY) - 1 else 0), 0.0, 0.0)
    for i in range(len(QUERY))])
C("A03", "pop: send turns live on the first key (synth)", "S1.2", syn("pop.wav", keyT[0], -16))
# --send NAME picks the send sound (Alex, 2026-09-30: "I don't like the one used"): original = the Mixkit tap; thock / glass /
# whoop / click = audio/synth/send_<name>.wav, hit on sample 0 landing ON the contact frame f120 (a sync point, no lead)
SEND = args_in[args_in.index("--send") + 1] if "--send" in args_in else "click"   # his pick, 2026-09-30
SEND_GAIN = {"thock": -7, "glass": -12, "whoop": -10, "click": -6}
if SEND == "original":
    C("A04", "send button tap", "S1.4", lib("c04a-button-tap_mixkit-2577.wav", frS(120), 0.0, 0.3, -6, 0, 0.05))
else:
    C("A04", f"send button: {SEND} (synth)", "S1.4", syn(f"send_{SEND}.wav", frS(120) - LEAD, SEND_GAIN[SEND]))
C("A05", "whoosh: the orb lifts out of the arrow", "S1.4", lib("c04b-c12-air-whoosh_mixkit-1489.wav", frS(121), 0.55, 0.9, -8, 0.01, 0.2))
C("A06", "air: the long, gentle pan with the ball (synth)", "S2.1", syn("pan_air.wav", frS(122), -15))
C("A22", "shimmer: the ball turns from Gemini to teal (synth)", "S2.1", syn("shimmer.wav", frS(128), -27))
C("A07", "processing hum bed", "S2", lib("c05-c07-hum_mixkit-2133.wav", frS(129) - 0.20, 0.0, 4.1 + EXT2, -12, 0.15, 0.6))   # + EXT2: runs on to the answer
# Shipped work is OFF (Alex, 2026-09-30), so its tick is out too; Craft now arrives after the line settles (T f188)
C("A08", "card tick as Craft arrives", "S2.2", lib("c06-card-tick_mixkit-2568.wav", frS(188) + EXT, 0.0, 0.2, -9))
C("A09", "falling air: the line travels into s2-3 (synth)", "S2.3", syn("whoosh_down.wav", (frS(192) + EXT + EXT2), -19))
C("A10", "riser into the answer (synth)", "S2.3-4", syn("riser.wav", (frS(222) + EXT + EXT2) - 1.2, -18))
C("A11", "answer chime", "S2.4", lib("c08-answer-chime_mixkit-3109.wav", (frS(222) + EXT + EXT2) - 0.04, 0.0, 1.68, -6, 0, 0.3))
C("A12", "sub thump under the answer (synth)", "S2.4", syn("sub.wav", (frS(222) + EXT + EXT2), -11))
C("A13", "whoosh: the card grows into the answer (synth)", "S3.1", syn("whoosh.wav", (frS(240) + EXT + EXT2) - 0.10, -18))
C("A14", "dive whoosh through the thumbnail", "S3.3", lib("c09a-dive-whoosh_mixkit-1492.wav", (frS(324) + EXT + EXT2), 0.60, 0.73, -10, 0.01, 0.1))
C("A15", "shimmer: the teal stroke lights", "S3.3", lib("c09b-shimmer_mixkit-871.wav", (frS(336) + EXT + EXT2) - 0.19, 0.0, 1.3, -12, 0, 0.3))
C("A16", "pen-on-glass swish per drawing (phone, browser, ring)", "S3b.1-3",
  *[lib("c10-c11-line-sweep_mixkit-2638.wav", frS(n) + EXT + EXT2, 0.37, 1.30, -18, 0.02, 0.25) for n in (360, 414, 456)])
C("A17", "long line swish", "S3b.4", lib("c10-c11-line-sweep_mixkit-2638.wav", (frS(504) + EXT + EXT2), 0.37, 2.4, -16, 0.02, 0.4))
C("A18", "soft tick on each caption change (synth)", "S3b", *[syn("tick.wav", frS(n) + EXT + EXT2, -20) for n in (414, 456, 510, 582, 643)])
C("A19", "air: the finished product tilts to camera", "S3b.5", lib("c04b-c12-air-whoosh_mixkit-1489.wav", (frS(582) + EXT + EXT2) - 0.09, 0.0, 1.5, -12, 0, 0.3))
C("A20", "the point flies at the lens", "S3b.6", lib("c13-point-to-lens_mixkit-2589.wav", (frS(639) + EXT + EXT2), 0.84, DUR - (frS(639) + EXT + EXT2), -8, 0.05, 0.35))
C("A21", "sub: the lens bloom lands (synth)", "S3b.6", syn("sub.wav", (frS(671) + EXT + EXT2), -14))

cutf = os.path.join(ROOT, "audio", "preview-cues", "cut.txt")
CUT = set()
if os.path.exists(cutf):
    CUT = {l.split("#")[0].strip().upper() for l in open(cutf) if l.split("#")[0].strip()}


def render(hits, dst, offset=0.0, dur=None, video_in=None):
    a = ["ffmpeg", "-v", "error", "-y"] + (["-i", video_in] if video_in else [])
    base = 1 if video_in else 0
    parts = []
    for j, (f, at, inp, length, gain, fin, fout) in enumerate(hits):
        a += ["-ss", f"{inp:.3f}"] + (["-t", f"{length:.3f}"] if length else []) + ["-i", f]
        ch = f"[{base + j}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gain:.2f}dB"
        if fin: ch += f",afade=t=in:d={fin:.3f}"
        if fout and length: ch += f",afade=t=out:st={max(0, length - fout):.3f}:d={fout:.3f}"
        ch += f",adelay={int(round(max(0, at - offset) * 1000))}:all=1[c{j}]"
        parts.append(ch)
    tail = f"atrim=0:{dur}," if dur else ""
    parts.append("".join(f"[c{j}]" for j in range(len(hits))) + f"amix=inputs={len(hits)}:normalize=0:dropout_transition=0,{tail}alimiter=limit=0.89[aout]")
    a += ["-filter_complex", ";".join(parts)]
    if video_in:
        a += ["-map", "0:v:0", "-map", "[aout]", "-map_metadata", "-1", "-dn", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
              "-shortest", "-movflags", "+faststart", dst]
    else:
        a += ["-map", "[aout]", "-c:a", "pcm_s16le", dst]
    subprocess.run(a, check=True)


# --only A02,A05: solo those cues (sync checks, auditioning one cue in the studio)
ONLY = set(args_in[args_in.index("--only") + 1].upper().split(",")) if "--only" in args_in else None
kept = [c for c in CUES if c["id"] not in CUT and (ONLY is None or c["id"] in ONLY)]
hits = [h for c in kept for h in c["hits"]]
if APPROVED:
    hits = [h for h in hits if h[1] <= APPROVED[0]]
render(hits, out, dur=UNTIL if WAV else DUR, video_in=video)
if WAV and APPROVED:
    tmp = out + ".tmp.wav"; os.replace(out, tmp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af",
                    f"loudnorm=I=-16:TP=-1.5:LRA=11:linear=true,aformat=sample_rates=48000,afade=t=out:st={UNTIL - APPROVED[1]:.3f}:d={APPROVED[1]:.3f}",
                    "-t", f"{UNTIL:.3f}", "-c:a", "pcm_s16le", out], check=True)
    os.remove(tmp)
    print(f"approved only: to {APPROVED[0]:.3f} s + {APPROVED[1]} s hold, {len(hits)} hits, loudness -16 LUFS")
print(f"{len(kept)} of {len(CUES)} cues ({len(hits)} hits mixed) -> {out}" + (f"; cut: {', '.join(sorted(CUT))}" if CUT else ""))

if EXPORT:
    os.makedirs(EXPORT, exist_ok=True)
    meta = []
    for c in CUES:
        t0 = min(h[1] for h in c["hits"])
        end = max(h[1] + (h[3] if h[3] else 1.5) for h in c["hits"])
        stem = f"{c['id']}_{int(t0 // 60)}-{t0 % 60:05.2f}_" + "".join(ch if ch.isalnum() else "-" for ch in c["name"].split(" (")[0].split(":")[0]).strip("-")[:40]
        render(c["hits"], os.path.join(EXPORT, stem + ".wav"), offset=t0, dur=end - t0 + 0.05)
        srcs = sorted({os.path.relpath(h[0], ROOT) for h in c["hits"]})
        meta.append({"id": c["id"], "name": c["name"], "scene": c["scene"], "t": round(t0, 3), "hits": len(c["hits"]),
                     "file": stem + ".wav", "sources": srcs, "cut": c["id"] in CUT})
    json.dump(meta, open(os.path.join(EXPORT, "cues.json"), "w"), indent=1)
    print(f"exported {len(meta)} cues -> {EXPORT}")
