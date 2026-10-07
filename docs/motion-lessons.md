# Launch-film motion lessons (copied in full)

> Copied 2026-10-06 from alex-workspace `modes/ts-motion/lessons.md` (lines 186 to 341: every lesson from the launch
> film, 2026-09-30), so a cloud session that cannot see alex-workspace has them. The first three are the ones
> KingFizzy's ORCH asked for by name; the rest came from the same sessions. Paths inside them that start with
> `scripts/` or `modes/` are alex-workspace paths; this repo's copies are under `tools/` and `docs/`.

## 2026-09-30  Alex's motion direction (launch pan, 2026-09-30): first passes were twice too fast; one continuous object, no cuts, never three things on screen

What happened: three rounds of his studio notes on the S1->S2 hand-over of the launch film (launch commits 6b306d5, 07041c9,
c0d9c38, then sound 86e30cb). Each round corrected a default the worker had chosen. These are his standing tastes for
motion; start from them instead of learning them again.

- SPEED: the worker's first timings were about twice too fast. The ball drawing its line: 1.17 s was "too fast", 2.33 s was
  right. A colour change (Gemini gradient -> LinqLabs teal): 0.67 s too fast; he set 1.5 s. Default slower than feels right.
- CONTINUITY: one continuous object carries the story. The send orb IS the line's head; no second ball, no swap, no cut.
  Scene changes are camera moves (a smooth pan), never cuts.
- DIRECTION: things leave in the direction of travel (the orb exits the send button heading RIGHT, toward where the story goes).
- FOCUS: never three elements on screen at once (he flagged a faded button + a card + the orb as "a blunder").
  During a move: the moving object and its tail, plus at most the thing it is leaving.
- LAYERING: a line leaving a button comes from BEHIND it, not drawn over it.
- CARDS: appear one after the other, beneath the moving object, and only when the move has earned them; during the pan
  itself, none. They leave only after the object has reached its position.
- DON'T SOLVE YOUR OWN CONCERN BY REMOVING HIS CONTENT: the worker dissolved the phone mid-pan to hide its dark rim; he
  asked for the phone to stay visible and slide off left. If something looks off, keep it and ask, or fix it without
  deleting what he built.
- REVIEW SCOPE: scene by scene. A 22 s preview is "too long to review"; send a short clip of the beat under review, and keep
  everything after it out of the review until he approves.
- SOUND: he likes typing and swooshes; wants sound under each approved beat. Match cue length to the move.
How to apply: read this before choosing any timing, transition or layout on his films; quote the rule you are applying.

## 2026-09-30  A camera locked to the moving object reads as the world rushing; trace the object's screen path before rendering

What happened (launch pan, 2026-09-30): first the camera pan ran on its own ease while the ball drew its line faster: the
ball left frame (screen x 2017 of 1920) at f128-f137. The fix made the camera follow the ball exactly (pan = f(ball x)):
in frame, but the ball then sat still horizontally while the world rushed under it, and Alex called the move "neither
gentle nor smooth, very fast".
What works: camera and object on SEPARATE smooth curves over the same span, the camera starting with a small speed
(hermite m0 ~0.35) so it leads just enough: the ball drifts gently right (max x 1664), then settles to its mark with no
back-and-forth; both end with zero speed so the next beat starts from rest.
Foreground parallax: a zoomed foreground (the phone at 4.46x) must move faster than the pan to leave frame
(PAR 1.85: its right edge starts at x 2243). Anything attached to it (the thread from the arrow tip) then detaches from the
background layer: bridge it with a lead segment whose end tangent matches the line's start, rebuilt every frame.
How to apply: before any render, print the object's screen centre per 3-4 frames across the move (trace script in the
code-route studio reference) and check: inside ~[200, 1720] x, monotone or one gentle turn, zero speed at hand-overs.

## 2026-09-30  Stretching one beat moves everything after it: shift by a clock offset, and move the sound and the AE seam too

What happened (2026-09-30): Alex made the pan twice as long (+35 frames). Editing each later f(n) by hand would have touched
~20 constants in the page. Instead: EXT = 35, and every beat after the pan runs on T = t - f(EXT). The same EXT went into
tools/mix_preview.py (every cue from the card ticks on, and DUR 22.5 -> 23.67) and the studio's beat labels.
The consequence to carry: the S2 -> S3 seam moved from MAIN 0:08.0 to 0:09.05, so S3/S3b in AE MAIN must move +35 frames
before the S1+S2 render is placed there, or the film jumps.
How to apply: when a beat's length changes, change one offset, then list every downstream consumer of the timeline (later
beats, sound cues, AE seam, studio labels, render durations) and update each in the same commit.

## 2026-09-30  The review surface shows only what he approved, and preview sound is normalised

What happened (launch studio, 2026-09-30): after approving the pan, Alex scrubbed the "Live: S1 + S2" tab and saw 0.5 s past
the pan (f191 -> f201): the unapproved s2-2 line morph jumping and the Shipped card he had asked to be rid of. The tab ran the
whole page to 9.2 s, and three other tabs (an old pre-pan render, a pan clip, an s3b trial) sat beside it. He also could
not hear the sound: playback worked (headless check: not paused, clock advancing, no error), but the raw mix sat at
-24 dB mean in the pan and -32 dB in the typing, too quiet on laptop speakers, and nothing on screen said what the audio
was doing.
Fix: ONE studio tab, bounded by code/approved.js (end = last approved frame, hold 0.5 s; one number to extend per approval);
the studio clamps seek(t) to it, and `mix_preview.py --wav ... --approved` drops cues after it, fades over the hold and
loudness-normalises to -16 LUFS. Everything else is quarantined (commented out, restorable). A "sound: ready / playing /
BLOCKED / ERROR" line in the header so a silent studio is never a guess. Content he rejected is switched OFF in the
page, not just kept out of the clip.
How to apply: a review surface shows exactly the approved span, never more, and grows only on his word. Preview audio is
normalised to a listening level and its state is visible. When he says "I don't want X", remove X from the source, not
only from the current view.

## 2026-09-30  Sync SFX from an energy map, and check a cut is audible before timing it (ffmpeg fades run on the source clock)

What happened (launch typing, 2026-09-30): Alex said the typing sound was "not in sync at all". The energy map
(tools/tap_map.py: RMS in 2 ms hops, onsets = 12 dB rises) showed the Mixkit file is 16 clean taps on a 125 ms grid, ~24 ms
clicks with 80 dB of punch. The old cue had cut its taps at hand-picked in-points 10-80 ms BEFORE the real onsets, so each
landed that much late (varying per key) and some were clipped by the 100 ms window, and it played only every 2nd key.
Second failure, mine: the new single-tap cut came out SILENT (-91 dB). `ffmpeg -i src -ss X -t L -af afade=...` runs the
filters on the SOURCE clock, so "fade out by 0.029 s" muted everything after 0.029 s of the source, including the tap at 1.0 s.
Two "sync" measurements then read silence and returned the edge of the search window (-8.0 ms on every key, then -12.0):
a suspiciously perfect constant was the tell.
Fix: cut inside the filter chain (atrim=start:duration,asetpts=PTS-STARTPTS, then fades); measure the transient peak on
the cut's samples (the 2 ms map was 2-3 ms off); put the PEAK on the frame the letter first appears (ceil(keyT*30)), every
key, no one-frame lead (a keystroke is a sync point). Verified: page letter frames == tap frames for 50/50 keys; every tap
-10..-5 dBFS; peaks +4.5..6 ms after the frame (below one frame, below the ~45 ms threshold at which late sound is noticed).
How to apply: for any sync SFX, map the source's energy, cut one clean hit at its onset, place it on the event frames the
PAGE itself reports (seek frame by frame and read the DOM), and measure the result with a level check first: a timing
number from a silent file means nothing. Tools: tools/tap_map.py, mix_preview.py --only <cue> (solo), --wav.

## 2026-09-30  Keystroke sound needs 2-3 tap variations, never the same one twice in a row

What happened (launch typing, 2026-09-30): after the single-tap sync fix, Alex: "real keytaps have 2/3 tap variations".
One sample repeated 41 times reads as a machine even when every hit is on its frame.
Fix: tools/tap_map.py scores every tap in the source (zero-crossing rate over the first 20 ms = brightness, ring length,
level), keeps the clean ones within 15 points of the best, and picks the three that differ most (greedy farthest-point):
taps 5/11/6 at 2.5/3.1/2.0 kHz. The space bar is the dullest clean tap left, pitched down 10 %. mix_preview.py rotates the
three so no letter repeats the previous tap (deterministic, 15/11/15 + 9 spaces over the 50-key query), with +/-1.5 dB
level wobble, and lands EACH variant's own measured peak on the letter's frame (verified 50/50, +4.5..5.4 ms).
How to apply: any repeated SFX (keys, clicks, footsteps, ticks) gets 2-3 variants from the same source plus a distinct
variant for the "special" key, rotated without repeats; level-check every cut (tap_map.py cut() asserts > -30 dBFS).

## 2026-09-30  Show a tap, don't imply it; audition sound options live in the studio, not by render

What happened (launch send button, 2026-09-30): the send press was a 10 % scale dip, which Alex did not read as a tap
("I want a more visual cue to indicate tapping send"). He also disliked the send SFX and said: "No need to render, I am
monitoring in studio."
Tap cue that reads (s1s2.html): a translucent fingertip disc (78 % of the button) lands 7 frames before contact and presses
WITH the button; a white flash on the button at contact (0.38, 1 frame up, 6 down); a deeper press (0.86) with a spring
back; a ring ripples out from the button over 15 frames in screen space (so it does not shrink with the press).
Sound options: made four original send sounds in tools/synth_sfx.py (thock, glass, whoop, click), put each hit ON the
contact frame, pre-mixed one live file per option (mix_preview.py --send NAME) and gave the studio a "Send sound" menu that
swaps the file in place without losing the playhead. Measuring also showed the old Mixkit tap peaked 46 ms late (a one-frame
lead plus its own attack): late sound past ~45 ms reads as off.
How to apply: when he is monitoring in the studio, deliver changes there and never render for a card unless asked. For any
"find another sound", offer 3-5 options he can switch between live, each placed on its sync frame, and measure every
option's onset against the frame.

## 2026-09-30  Shape a motion SFX from the motion's own speed curve; guard synth expressions against NaN

What happened (launch film start, 2026-09-30): Alex asked for a sound as the phone rises into frame. The rise is a damped
spring (260 * (1 - spring(t, 1.9 Hz, zeta 0.8))), so its speed is known exactly: exp(-9.55 t) * sin(7.163 t), peak at
0.090 s, at rest by 0.439 s. The new SFX (audio/synth/rise.wav, cue A23) uses that curve as its loudness: air plus a low
tone gliding up, loudest when the phone is fastest, gone when it lands. Sync by construction, no nudging.
Trap paid for: the curve dips a hair below zero just before 0.439 s (7.163 * 0.4389 > pi); pow(negative, 0.7) = NaN, and
one NaN sample poisoned ffmpeg's highpass/lowpass state into a constant -5 dBFS offset for the rest of the file (read
as "-16 dB from 0.42 s on" in the mix). Found by printing the file's level per 30 ms, not by listening.
How to apply: for any motion sound (rise, slide, pan, drop), derive its envelope from the motion's easing/spring in the
page and generate it with that curve. In aevalsrc, wrap anything under a fractional pow or log in max(0, .), and print
every generated file's level per 30 ms before mixing (a flat line where silence belongs is a NaN or DC fault).

## 2026-09-30  Do not reopen the studio after a pass: he has it open and switches to it himself

What happened (2026-09-30): the worker ran `open -a "Google Chrome" code/studio.html` after most edits, which opened a
new tab each time. Alex: "I have the studio opened, so do not relaunch the tab after every pass. I can switch to the tab
myself."
How to apply: after a change, rebuild what the studio loads (the page, audio/live/*.wav, code/approved.js) and tell him
to reload (Cmd+R). Open the studio only if he asks, or once at the start of a session when it is not open. The one
exception is a change to studio.html itself that he cannot see without a reload; then say "reload the studio", never
open a new tab.
Also from this pass: the send-tap ripple read as too big at 2.5x the button; 1.5x (40 % smaller) is right. Keep
touch/feedback accents close to the thing touched.

## 2026-09-30  Apple status bar without a download; and retiming the opening on two clocks

What happened (launch S1, 2026-09-30): Alex asked for Apple's official status bar and font, then a springier zoom, human
typing speed and a slower rise.
Status bar: Apple's sources are developer.apple.com/fonts (SF Pro; licence: UI mock-ups for Apple platforms only,
registered developers, no redistribution) and developer.apple.com/design/resources (iOS UI kits with the status bar,
Figma). No download needed here: Chrome on this Mac renders `font-family: system-ui` as ".SF NS" (San Francisco, checked
with CDP CSS.getPlatformFontsForNode; `-apple-system` fell back to Times in a setContent page). The bar is drawn in iOS
points (iPhone 16 Pro, 402 pt wide; 54 pt bar; Dynamic Island 125 x 37 pt at 11 pt) scaled to the phone's screen: 9:41 in
SF Semibold 17 pt, tracking -0.41 pt, centred in the left ear; signal / Wi-Fi / battery with EVEN 5.5 pt gaps (he caught an
uneven first placement), the group a little left of the right ear's centre.
Retime: slowing the typing (x2, f40-f210, 8.6 chars/s) pushed everything after it 110 frames. Instead of editing ~30
constants, seek(tn) runs S1's opening (rise, zoom, typing, caret, send-on) on the film clock tn and everything after the
typing on t = tn - S1X; the mix has frS() for the same shift; approved.js end and the studio beat labels move with it.
Springs: rise 1.0 Hz / zeta 0.8 (lands ~0.7 s), zoom 1.5 Hz / zeta 0.55 (9 % overshoot, settles as typing starts), punch
2.0 Hz / zeta 0.62 (settled at the press). The rise SFX is regenerated from the new spring's speed curve.
How to apply: when he asks for "official" OS chrome, check what the machine already renders before downloading, state the
licence, and draw from the platform's point geometry. When a beat's length changes, move everything after it with one
offset (two clocks), then re-verify sync against the page (letters vs taps, press vs send sound).

## 2026-10-07  A spring morph between two drawn line shapes sends the head along a path nobody drew

s2-2: a spring blending two line shapes while the drawn fraction shrank sent the head 2250 px/s to x 1803 and back
(Alex's "jumping", 30 Sep). Stills hid it. Fix: one inOut ease from rest to rest for shape and draw together, the beat
given time (+30 f, EXT2), cards only after the head settles. Trace the head per 3 frames (`tools/trace_orb.mjs`) before
review: monotone x, zero speed at both ends, inside the frame guard. When adding a clock offset, grep every cue for it
(A16/A18 had missed EXT).
