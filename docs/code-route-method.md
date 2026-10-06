# Code-route motion: the method (copied in full)

> Copied 2026-10-06 from alex-workspace `modes/ts-motion/references/2026-09-30-code-route-motion-the-live-studio-loop-seek-t-page-studio-wi.md`.

---
mode: ts-motion
kind: reference
title: Code-route motion: the live studio loop (seek(t) page, studio with synced sound, renders only for cards)
recorded: 2026-09-30
---

# Code-route motion: the live studio loop (seek(t) page, studio with synced sound, renders only for cards)

How the launch-video worker ([aa8de4] and its successor, 2026-09-30) builds and reviews code-route motion with Alex live. Project:
~/Desktop/Projects/linqlabs-launch-video. Every piece below exists and is tested; copy the shape for any new code-route film.

THE SCENE PAGE (code/s1s2/s1s2.html is the worked example)
- One 1920x1080 HTML page exposing `window.seek(t)` that paints ANY frame from t alone (no state carried between calls, no
  CSS transitions, no requestAnimationFrame). `window.ready` resolves after fonts and images. That purity is what lets the
  same page be rendered, stilled and scrubbed live.
- Layers as "worlds": the S1 phone world, an S2 world div (`#s2`) the camera pans to, and screen-space elements on top
  (send button, the orb). A camera pan = translate the worlds per frame, never a cut. Z-order is DOM order: put the thing
  a line leaves "from behind" AFTER the line's layer.
- Timing helpers: P(t,t0,t1) clamp-ramp, inOut/outC/outBack, a closed-form damped spring, and hermite(p0,p1,m0,m1,u) for
  eased segments with a chosen start/end speed (use m=0 at a hand-over so the next beat starts from rest: no hitch).
- Extending a beat: do NOT edit every later constant. Add EXT frames and run everything after the beat on `T = t - f(EXT)`.
  Then shift the sound cues by the same EXT (tools/mix_preview.py has EXT) and remember the scene's end (the AE seam) moves.

TOOLS (all in tools/)
- `node tools/seek_stills.mjs <page> <dir> <frames...>`: single frames, prints page/console errors (a broken frame is loud).
- `node tools/seek_render.mjs <page> <out.mp4> <seconds> 30 8 0.5`: 8 sub-frames averaged = motion blur (AE 180-degree
  shutter). ~110-140 s for 6-8 s of film. No start offset: render from 0 and trim with ffmpeg
  (`trim=start_frame=A:end_frame=B,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=0.6` for a hold).
- Trace before rendering: a small playwright script that seeks frame by frame and prints the moving object's
  getBoundingClientRect centre, size and key opacities. This caught the orb leaving frame (x 2017) and a card arriving while
  the send button was still up, both invisible in 4 sparse stills. Numbers first, stills second, render last.
- Contact sheets without Pillow (this python has no PIL): `ffmpeg -pattern_type glob -i 'f*.png' -vf
  "scale=640:360,tile=4x3:padding=4:color=white" -frames:v 1 sheet.jpg`; filmstrip from a render:
  `select='between(n,A,B)*not(mod(n-A,8))',scale=480:270,tile=6x2`.
- Gate every render: `bash ~/Desktop/Projects/alex-workspace/scripts/render-gate.sh <mp4> <frames>`.

SOUND
- tools/synth_sfx.py makes original SFX from ffmpeg lavfi (ours outright, no licence): tick, pop, whoosh, whoosh_down,
  sub, riser, chime_soft, pan_air (2.4 s air swell for a slow pan), shimmer (quiet glassy chord under a colour change).
  Match a whoosh's LENGTH to the move: a 0.8 s whoosh under a 2.3 s pan reads wrong.
- tools/mix_preview.py: named cues A01.. on event frames, picture leads sound by one frame, cut list honoured.
  `--wav <out.wav> --until <sec>` writes the mix alone in seconds (no video): this feeds the studio.
- Higgsfield audio (checked 2026-09-30 with models_explore type=audio): speech/TTS engines are usable; the SFX model
  (Mirelo) and music model (Sonilo) are tagged "Game pipeline only". Generation spends credits: only on his word.

THE STUDIO (code/studio.html; open with: open -a "Google Chrome" <project>/code/studio.html)
- Tabs: Film (a render), and Live tabs that load the scene page in an iframe and drive it by postMessage({t}).
- Live tabs with `data-audio` play the --wav mix; while playing, t = audio.currentTime (the picture follows the sound's
  clock, so they cannot drift). `data-start`/`data-dur` make a clip tab (e.g. "Live: the pan" 0:03.00-0:06.27).
  Headless test: 47 paints/s, no errors. Cache-bust the iframe and audio src (?v=Date.now()) so a reload shows the edit.
- Alex clicks the picture to leave notes (MAIN timecode, beat, x,y) and pastes them in chat.

THE LOOP WITH HIM
1. He reviews in the Live tab (picture edits show on tab reload; sound edits need one --wav re-mix, seconds).
2. Code edit -> stills/trace -> Live tab. Render ONLY for the card you send him (short clip of the beat under review,
   not the whole film: he asked for scene-by-scene, "the video is too long to review").
3. Card = the clip (with sound when sound is in play) + a filmstrip; brief per A033 (what, why, where, next).
4. Commit by path in the launch repo (no remote; renders/ is gitignored). Log every ask; close with evidence.
