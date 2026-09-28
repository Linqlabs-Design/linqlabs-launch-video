# SFX check: the 15 Mixkit files against the cue sheet

> 2026-09-28, Alex's ask A028, session [f598aa] (Opus 5.5 high). **Measured, not listened to**: an agent cannot
> hear. Everything below is a measurement or a reading of a spectrogram; the listening pass stays with Alex.
> Method: ffmpeg decode to mono 44.1 kHz, 10 ms RMS envelope, EBU R128 loudness with true peak, spectrograms
> for the three beds (`audio/checks/spec-*.png`, looked at). The onset and transient checks were calibrated
> first on synthetic files with known answers (a beep at exactly 0.50 s; five clicks every 0.3 s). The first
> calibration caught a bug in the transient counter (it missed a hit in the first 50 ms), fixed before any
> real file was read.

## 1. Measurements

"On" and "end" are where the sound rises above and falls below 40 dB under its own peak. "Peak at" is the loudest
10 ms, the sync point for anything that hits.

| File | Length | LUFS-I | True peak | On | End | Silent tail | Peak at | Verdict for its cue |
|---|---|---|---|---|---|---|---|---|
| c01 room tone (3199) | 12.38 s | -17.9 | -6.7 | 0.00 | 12.38 | 0 | 8.99 | **Keep, at low gain.** Spectrogram: all energy under 2.7 kHz, mostly under 200 Hz: a low rumble, no hiss (the cue's "no hiss" holds). Far too loud for "near-silent air" as delivered: bring it down about 22 dB. Two faint broadband ticks near 1.4 s and 7.4 s: **listen for them**. Head and tail levels match (-25 / -26 dB), so it loops cleanly if ever needed |
| c02-c03 typing (1393) | 4.50 s | -22.0 | -1.9 | 0.00 | 3.90 | 0.60 | 3.75 | **Keep the sound, not the timing.** 17 taps, and every gap is a multiple of 0.125 s (0.12, 0.25, 0.37, 0.5): a quantised pattern that will read as programmed, not human. The query is 50 characters typed in 2.9 s. Recommended: cut 5 or 6 single taps from this file and place them on the S1 typing reveal, about one tap per 2 to 3 characters with ±20 ms jitter and small gain changes. The loudest tap (3.75 s) is cue 3's "last tap, slightly louder" at f 105 |
| c04a button tap (2577) | 1.05 s | -15.8 | -1.3 | 0.00 | 0.11 | 0.94 | 0.00 | **Keep.** A clean 0.11 s tap that starts on sample 0, so it syncs to f 120 exactly |
| c04b air whoosh (1489) | 2.32 s | -18.0 | -1.5 | 0.09 | 1.41 | 0.91 | 0.71 | **Keep for cue 12; trim for cue 4.** The whoosh is 1.3 s, not the 0.3 s cue 4 wants: use it from an in-point of 0.55 s so it rises into its peak about 5 frames after the tap |
| c05-c07 hum (2133) | 6.00 s | -19.3 | -3.7 | 0.20 | 4.40 | 1.60 | 0.61 | **Keep: the cue 5 pick.** Spectrogram: warm low drone (energy under 200 Hz, harmonics above) with a slow pulse and its own fade from about 3.6 s. Audible 4.2 s against a 3.1 s bed (f 129 to 222), and the fade lands just after the chime. Cue 7's "rises and thins" is the opposite of its own fade: build it with a high-pass sweep f 192 to 222 |
| c05-alt hum (2132) | 19.20 s | -24.4 | -3.3 | 0.00 | 17.28 | 1.92 | 0.01 | **Reject for cue 5.** Spectrogram: a mid-band electric buzz (600 Hz to 1.5 kHz) with a hiss band up to 15 kHz and almost no low end: not a "warm low drone" |
| c06 card tick (2568) | 0.20 s | n/a (too short for R128) | -6.0 | 0.00 | 0.05 | 0.15 | 0.00 | **Keep.** A 50 ms tick on sample 0; two instances, one as the thread head passes each card in S2.2 (frames set when S2 is built) |
| c08 answer chime (3109) | 1.68 s | -22.2 | -6.6 | 0.00 | 1.28 | 0.40 | 0.06 | **Keep: the cue 8 pick.** One strike at 0.04 s, 1.2 s ring: "short tail" |
| c08-alt chime (2870) | 1.96 s | -17.5 | -1.9 | 0.00 | 0.71 | 1.25 | 0.02 | Spare. Starts at full level on sample 0 and is titled "Correct answer tone": listen for a game-show feel before using it |
| c09a dive whoosh (1492) | 1.33 s | -13.0 | -0.5 | 0.00 | 1.29 | 0.04 | 1.07 | **Keep, trimmed.** A smooth build (no transients) to a peak at 1.07 s. From an in-point of 0.6 s it starts on f 324 and peaks on f 338. Hot: -0.5 dBTP, and it sits under the VO |
| c09b shimmer (871) | 1.30 s | -11.2 | -1.7 | 0.19 | 0.94 | 0.36 | 0.31 | **Keep.** Starts 0.19 s in; the loudest file in the set, under the VO, so it needs about -12 dB |
| c10-c11 line sweep (2638) | 3.94 s | -16.4 | -2.6 | 0.37 | 2.89 | 1.05 | 1.30 | **Keep: cues 10 and 11.** Smooth, no transients (right for "pen on glass"). Audible 2.52 s against cue 11's 2.6 s window (f 504 to 582): a near-exact fit. For cue 10's three drawings (1.8 s and 1.4 s apart), use it trimmed to 1.3 s each with a 0.25 s fade out |
| c10-alt line sweep (2583) | 5.06 s | -15.1 | -2.2 | 0.31 | 4.40 | 0.66 | 2.65 | Spare. 4.1 s audible, too long for either window |
| c13 point to lens (2589) | 7.41 s | -12.9 | -0.8 | 0.63 | 3.94 | 3.47 | 1.90 | **Keep.** With its peak on f 670 its audible build starts on f 632, 7 frames before the cue's f 639 (in-point 0.84 s makes it f 639 exactly). A secondary hit at 2.23 s lands on f 680, just after S3b.6 ends (f 675): **listen whether that is the bloom**; if so, align that hit to f 672 instead. Its tail runs 1.6 s into the S3c VO: fade it out by about 0:23.2 |
| c14 lights-down impact (1143) | 4.08 s | -13.2 | -0.4 | 0.20 | 1.73 | 2.35 | 0.64 | **Keep.** A short whoosh lead (0.2 to 0.53 s) into the hit at 0.64 s. Hottest file in the set (-0.4 dBTP): about -6 dB. The cue says "no crash": **listen for one**. Converted once to WAV (`c14-...-1143.wav`, measures identically) so the sync is sample-exact in AE; the MP3 stays as the original |

## 2. Placement (film time, for the AE build; build 1 covers cues 1 to 13)

Layer start = the sync frame minus the file's measured anchor. In-point is a trim of the layer's start.

| Cue | File | Anchor in file | Sync | Layer start | In-point | Gain (starting point, by ear after) |
|---|---|---|---|---|---|---|
| 1 | c01 | start | f 0 | 0.000 s (f 0) | none | about -22 dB; fade out f 129 to 138 under the hum |
| 2, 3 | c02 (cut taps) | each tap's onset | each typing reveal; last tap f 105 | per tap | per tap | about -8 dB, ±2 dB per tap |
| 4 tap | c04a | 0.00 | f 120 | 4.000 s (f 120) | none | about -6 dB |
| 4 whoosh | c04b | 0.55 (in-point) | f 121 | 3.483 s | 0.55 s | about -8 dB |
| 5 | c05-c07 | 0.20 (onset) | f 129 | 4.100 s (f 123) | none | about -12 dB under music test A |
| 7 | (cue 5 layer) | | f 192 to 222 | | | high-pass sweep up |
| 8 | c08 | 0.04 (strike) | f 222 | 7.360 s | none | about -6 dB |
| 9 dive | c09a | 0.60 (in-point) | f 324 (peak f 338) | 10.200 s (f 306) | 0.60 s | about -10 dB (under VO) |
| 9 shimmer | c09b | 0.19 (onset) | f 336 | 11.010 s | none | about -12 dB (under VO) |
| 10a / 10b / 10c | c10-c11 | 0.37 (onset) | f 360 / 414 / 456 | 11.630 / 13.430 / 14.830 s | 0.37 s, out 1.67 s, 0.25 s fade | about -18 dB (very subtle, under VO) |
| 11 | c10-c11 | 0.37 (onset) | f 504 | 16.430 s | 0.37 s | about -16 dB |
| 12 | c04b | 0.09 (onset) | f 582 | 19.310 s | none | about -12 dB |
| 13 | c13 | 1.90 (peak) | peak f 670 | 20.433 s (f 613) | 0.84 s (starts f 639) | about -8 dB, fade out to 0:23.2 |
| 14 | c14 (WAV) | 0.64 (peak) | f 762 | 24.760 s | none | about -6 dB |

## 3. Gaps the new S4 opened (A027)

The cue sheet predates the new S4 (0:26.0 to 0:47.6). Its captions now call for sounds none of the 15 files
covers well:

| New cue | Where | Sound | From the 15? |
|---|---|---|---|
| 15a | each web-card drop: 0:29.8, 0:33.2, 0:36.6, 0:40.0, 0:43.4 | soft whoosh down | c04b (air whoosh) or c09a can stand in; a downward-pitched whoosh would be better |
| 15b | each phone landing on the stack, about every 0.3 s from 0:43.7 to 0:45.2 (6 hits) | soft card or photo slap on a table | **none**: needs sourcing (Mixkit or Pixabay "paper drop", "photo drop", "card slap"), 2 or 3 variants so six hits do not repeat |
| 15c | "Let's start." on the S5.2 end card | final soft ping | c08 chime at low gain could serve; a dedicated soft ping would be cleaner |

Sourcing 15b (and optionally better 15a/15c) is a download: it needs Alex's yes, as A025 did.

## 4. For the listening pass (Alex)

1. c01 room tone: the two faint ticks near 1.4 s and 7.4 s.
2. c02 typing: does the rhythm read as a machine? (Measured: yes, a strict 0.125 s grid.)
3. c08-alt: game-show feel?
4. c13: is the hit at 2.23 s the bloom?
5. c14: any crash in the impact?
6. Everything: the character calls above are from titles, lengths and spectra, not ears.
