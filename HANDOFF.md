# HANDOFF: LinqLabs launch film, build 1 (AE)

> Updated 2026-09-28 by the build-1 worker (Opus 5.5 high, session "Launch video build" [743651]) at a
> scheduled PC from ORCH b3d4a3. Status of everything visual: rule-compliant, visual QA pending.

## Where it stands

| Step (card `prompts/coldstart/2026-09-28-launch-video-build.md`) | State | Evidence |
|---|---|---|
| 1 Project home | done | commit 985ad0d, 6fae22c (ae/prebuild, ae/scripts) |
| 2 BUILD-SPEC | done, 17 keyframe rows; R1-R4 now CONFIRMED | `BUILD-SPEC.md`, 6a3f6fe + this checkpoint |
| 3 AE project and style frame | **partial**: `ae/linqlabs-launch.aep` saved with MAIN (1920x1080, 30 fps, 55 s, bg PAPER), `CTRL Look` (Grad Low/Mid/High, Glow Colour), `CTRL Timing` (S1/S2 split 4.3), `P_Wordmark` (approved end-card paths, Letters + Teal layers). Not yet: thread rig, P_ThreadHead, P_Orb, P_SendButton, P_Card, P_Phone, P_Pill, P_Glow, style-frame still | c3c6c77; `stills/checks/p_wordmark.png` (looked at: matches the storyboard mark) |
| 4 Columns s1, s2, s3, s3b | **on hold**: Alex is editing the storyboard canvas first ("make all changes to the designs before compositing in the AE") | his chat, 2026-09-28 |
| 5 Polish, 6 checkpoint | not started | |

## Decisions and facts a successor must not re-derive

- **Canonical canvas: https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH** (published from this Mac's account,
  capabilities self + downloads, contract 0.2.61). **Not ByB2x**: ByB2x (`58d338a0-...`) is on Alex's other
  design@makiti account and this Mac's Claude account cannot read it. The copy is v5 byte-identical minus the
  viewer wrapper; its 1.99 MB editor code equals this account's HbCuu page. Publish base:
  `storyboard/publish/linqlabs-launch-storyboard.html` (gitignored). Alex saves edits in the page itself.
- **Before building any scene: read 2XcJk with the Artifact tool** (the page holds every `.dc.html` in the
  `appifact-doc` JSON block), diff against `storyboard/opening-scenes/v3-*.dc.html`, and update BUILD-SPEC rows
  for every changed frame. Wait for Alex's "canvas edits done" (relayed by the ORCH).
- **R1-R4 confirmed by KingFizzy (A172)**: S1/S2 retime, point-at-lens, teal-only gradient, S5.1 trace frame.
  Still built as single controls (`CTRL Timing` split slider, `CTRL Look` colours), so a change is one value.
- **Bridge: Higgsfield AE (`higgsfield-use-after-effects`)**, assumed, Alex to override. AfterEffectsMCP
  (Bridge A) did not answer: 3 real `execute-script` calls timed out, `~/Documents/ae-mcp-bridge/ae_command.json`
  stuck "pending"; running the Window menu command `mcp-bridge-auto.jsx` (id -524333) twice via Higgsfield did
  not revive it. Fix if wanted: Alex opens Window > mcp-bridge-auto.jsx, ticks Auto-run, clicks "Check for
  Commands Now".
- **Higgsfield notes for the A/B comparison (so far):** no arbitrary script (`eval.run` disabled), 197 atomic
  ops; batches of 16 and 26 ops ran with 0 failures; shape paths via `shape.add_path` take AE vertices and
  tangents directly (`ae/scripts/svg2ae.py` converts storyboard SVG `d`, calibrated: ring radial error 0.05 px);
  **gradient colour stops are not scriptable** (true of AE itself), so gradients are greyscale ramps recoloured
  by Tritone (`ADBE Tritone`) linked to `CTRL Look` (planned, not yet rendered or calibrated); `render.frame`
  output is trustworthy (the wordmark render matched the source SVG). Read-back matched intent on every op.
- **Fonts:** Arial Rounded MT Bold installed. Atkinson Hyperlegible NOT installed; Helvetica Neue stands in,
  labelled. Requested in mailbox 05.
- **Assets owed by KingFizzy's side** (mailbox 04 and 05): Matoa dashboard, traveller app, Sweep captures
  (build 2); full-res RDAS/TAK originals; Atkinson Hyperlegible or the canonical body face; the Fucak Gemini
  ad video; the Fela "Let's Start" file (09-30).
- **Mailbox:** 05 and 06 were written by this worker at Alex's direct ask; **the next number is 07 and belongs to
  the ORCH**. The ORCH runs the mailbox monitor (task bymnbxsfs); this worker's monitor was stopped at its request.
- `ps -eo command | grep -c "remotion render"` prints 3 on this Mac from self-matches; use `pgrep -fl remotion`.

## Update at PC #2 (2026-09-28, afternoon): what changed since the first PC

- **Canvas 2XcJk is at version 3.** It carries Alex's notes A023 and A024: S1.1 disabled send button with an
  arrow; S1.2 heading in frame and the full query; the S1 send buttons concentric in the pill (equal
  padding); S2 Location card removed; Lagos, Nigeria removed from S3.1, S3.2 and S5.2; music test A at S2.1
  (0:04.3) and test B at S3c.2 (0:25.4). BUILD-SPEC rows are updated to match.
- **Sound:** `audio/SOUND-PLAN.md` has the cue sheet (15 cues). **15 Mixkit SFX were downloaded on Alex's yes
  (A025)** into `audio/sfx/`, with a licence record in `audio/sfx/LICENSES.md`. They have not been auditioned
  by ear. `CTRL Timing` has "Music in (s)" and "Track offset (s)" sliders. The Fela file and its licence are
  still owed by KingFizzy's side (mailbox 08).
- **A026 done:** a GS of Alex's reference `~/Downloads/ScreenRecording_09-28-2026 14-50-19_1.mov` (17.7 s).
  - Polaroid moment, 7.3 to 8.6 s: the web page drops out downward, then a new card lands on the stack about
    every 0.3 s with its own small tilt (a few degrees either way), and the stack slides off left as the
    web pages slide in from the right.
  - Web pages in the reference: tilted browser cards, each on screen about 0.8 to 1 s. The next card drops
    in from the top while the old one falls out the bottom with motion blur.
- **A027 OPEN, the next task: add the new S4 layout to the storyboard.** Alex's words: "Use the placeholder
  mobile screen you have and duplicate as many times as needed to populate the story board. Same for web."
  Not started (no edit made). The plan, designed and announced to him:
  - Replace the `# ===== S4 WORKS` block in `storyboard/opening-scenes/gen.py` (lines ~348-402, keep `mini()`).
  - Web first. Five video browser cards, each held for its hero animation (placeholder hold 3.0 s), each with
    a small "VIDEO, loops" badge. RDAS and TAK keep their real captures; the other three are the duplicated
    dashed web placeholder. Between cards, the reference drop transition.
  - Then mobile. The polaroid stack: the duplicated phone placeholder (light #E9EEF2 bezel) x6, landing about
    every 0.3 s with a small random tilt.
  - End with all-connected: the stack slides off left and the line pulls back past every work.
  - Keyframes and times:
    - s4-1 0:26.0-0:26.8, the line draws to the first card
    - s4-2 0:26.8-0:29.8, web 1 RDAS held
    - s4-3 0:29.8-0:30.2, drop transition
    - s4-4 0:30.2-0:33.2, web 2 TAK
    - s4-5 0:33.2-0:36.6, web 3 placeholder
    - s4-6 0:36.6-0:40.0, web 4 placeholder
    - s4-7 0:40.0-0:43.4, web 5 placeholder
    - s4-8 0:43.4-0:44.0, the last web card falls and the first phone lands
    - s4-9 0:44.0-0:45.2, the stack builds
    - s4-10 0:45.2-0:46.0, the full stack of 6
    - s4-11 0:46.0-0:47.6, all connected
  - **S4 becomes 0:26.0-0:47.6.** Shift S4b to 0:47.6-0:53.6 (s4b-1 0:47.6-0:50.0, s4b-2 0:50.0-0:53.6) and S5
    to 0:53.6-0:58.6 (s5-1 0:53.6-0:54.8, s5-2 0:54.8-0:58.6). **The film becomes 58.6 s (1758 f).** Update
    the column headers, the board header "55.0 s", BUILD-SPEC section 0, and MAIN's duration in AE. The VO
    is untouched (it all sits before 0:25.4).
  - Then run `python3 gen.py`, render the S4 frames headless (`file://`, Chrome), look at them, rebuild the
    publish page (the swap script from the session log: replace changed doc files in
    `storyboard/publish/linqlabs-launch-storyboard.html`), and republish 2XcJk. Republishing from a new
    session needs `url=` https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH. Read it first and diff against
    the local doc, in case Alex saved edits in the page.
  - Answers already given to him: looping card media is possible (a clean loop, 30 fps, at least display
    size, MP4 or ProRes); web heroes held as video lengthen S4; a Figma-only design has no hero animation to
    record without a prototype. Still owed by him: the web project list with hero recordings, and 3-4 phone
    screens per app.

## Update after PC #2 (2026-09-28, session "Linqlabs launch video handoff" [f598aa], Opus 5.5 high): A027 DONE

- **Canvas 2XcJk is at version 4** with the new S4. Before building it, the live page was read and its doc diffed
  against the local publish base: 3 of 3 records identical (Alex had saved no edits in the page).
- `gen.py` S4 block rewritten as planned: 11 frames, s4-1 to s4-11, 0:26.0 to 0:47.6. **Every S4, S4b and S5
  timecode derives from constants** at the top of the block (`S4_START`, `LINE_IN`, `WEB_HOLD`, `DROP`,
  `PHONE_EVERY`, `N_PHONE`, `HANDOVER`, `STACK_HOLD`, `ALL_CONNECTED`), so a retime is one number. S4b 0:47.6 to
  0:53.6, S5 0:53.6 to 0:58.6, **film 58.6 s = 1758 f**. Column headers, board header and legend updated.
  The old seven-frame S4 is recoverable from c6b868e (the ORCH asked for this: KingFizzy's side was told in
  mailbox 11 and may object to the length).
- Web cards: tilted browsers, alternating left and right, each labelled with a "VIDEO, LOOPS" pill in the label
  (first placed on the screen, where it covered the RDAS and TAK logos; moved after looking). Web 3 to 5 are
  the duplicated dashed placeholder ("Web work N, name and hero recording owed"). Mobile: 6 placeholder phones,
  light #E9EEF2 bezel, tilts -4/3/-2/5/-3/2 deg, the one in flight is bigger, higher and blurred.
- Evidence: `stills/storyboard-a027/` (11 frames + `s4-contact-sheet.jpg`), all looked at. Visual status:
  rule-compliant, visual QA pending (Alex).
- `build_publish.py` now points at this repo (`SRC` = opening-scenes, `PAGE` = `storyboard/publish/...`).
- AE: MAIN duration 58.6 s, work area 0 to 58.6, CTRL Timing / CTRL Look out points 58.6; saved.
- BUILD-SPEC section 0 and section 2 carry the new length.
- Known and not acted on (Alex's instruction was placeholders): the ORCH reports real captures arrived
  (alex-workspace `mailbox/attachments/2026-09-28/`: two Matoa traveller-app screens 1080x1920, and
  `sweep-lawma-1440.png`, which R11 ruled out as LAWMA-branded). Swapping the traveller screens into two phone
  placeholders is his call.

## Update at PC #3 (2026-09-28, evening, same session [f598aa]): GO received, rig calibrated, PC

- A028 SFX check done (audio/SFX-CHECK.md, launch e35dece).
- **A029: Alex, "canvas edits done"** (in the ORCH chat, relayed, ledger-verified). Canvas 2XcJk re-read: version
  1790605400-1908 is my own v4 publish, doc identical to the local base. No re-spec needed except the stale
  s1-4 row, now corrected from gen.py.
- Backup before build-1 scene work: ae/prebuild/linqlabs-launch_before-build1-scenes.aep.
- Thread rig calibrated in a throwaway comp (deleted after): Tritone reproduces CTRL Look within ~2/255 at tail,
  middle and head (`stills/checks/tritone_thread_cal.png`). The tail fade to 15 % is still to do.
- Atkinson Hyperlegible is still not installed (checked): Helvetica Neue stands in, per BUILD-SPEC.
- PC scheduled by the ORCH (434k tokens) before any scene column was started, so nothing is half-built.

## Update, session "Launch video resume card" [ce3f4f] (Opus 5.5 high, 2026-09-28 evening): S3 built

- Canvas 2XcJk re-read at start: still version 1790605400-1908 (v4), so the local frames are the source.
- **New build route** (BUILD-SPEC 2b): comps are written as import documents by `ae/scripts/aejson.py` and imported in
  one call; the importer's gaps (easing, mattes, parents, links to existing comps, repeated shape groups) are
  handled by a short post-op list. Geometry comes from `tools/measure.py` (live storyboard DOM in headless Chrome).
- **Shared precomps done:** P_Glow, P_ThreadHead, P_Orb, P_SendButton, P_Phone, P_Pill, P_Card, 10 x P_Icon_*,
  all rendered and looked at. Project tidied into folders Scenes / Shared precomps / Icons.
- **S3 column done:** `S3_Reveal` (4.0 s), nested in MAIN at 0:08.0, comp markers s3-1..s3-3. Contact sheet
  `stills/s3-vs-storyboard.jpg`, filmstrip `stills/checks/s3-filmstrip.jpg` (three motion faults found there and
  fixed: gradient visible in the small card at f0, line 2 crossing line 1 while stacking, text ghosting over the
  mark in the dive). Style frame beside the baseline: `stills/style-frame-vs-baseline.jpg`.
- Open on S3, his call: a 3 to 5 frame double image as the s2-4 card hands over to the growing answer card (a
  crossfade). Body text is Helvetica Neue until Atkinson Hyperlegible is installed.
- Next: the thread's tail fade (Stroke Taper or a luma-matte twin; see BUILD-SPEC 2), then S3b, S1, S2.

## Resume card, PC #5 (SUPERSEDED by the PC #6 card at the end of this file)

```
START TS:MOTION
Model: Opus 5.5 (claude-opus-5-5) · Effort: high. Why: taste-critical creative (the launch film in AE
against the Fucak/Gemini baseline). Set both before pasting.

DELIVERABLE HE READS: the AE project ~/Desktop/Projects/linqlabs-launch-video/ae/linqlabs-launch.aep with
build 1 comps (S3 and S3b done; S1, S2 to build) to canvas v4, plus stills/<column>-vs-storyboard.jpg contact
sheets; reaches him through the ORCH.

BRIEF ALEX ON EVERY CHANGE (his rule, 2026-09-29, ask A033). His words: "I had to open AE to see the first render.
I did not get express instructions from the worker to go check my AE." So, in THIS chat, after every change that
touches the film (a comp built or edited, a colour or timing value, a font, a fix, a render):
  1. What changed, in plain words, and why (one short paragraph, no jargon).
  2. Where to look, exactly: "In AE: Project panel > Scenes > S1_Ask, double-click, go to 0:01.10 (marker s1-2)"
     or "MAIN at 0:08.0", and say if AE needs File > Revert to show the saved version.
  3. The stills as cards in the same turn (SendUserFile, display render): the new frame beside the storyboard
     frame, and the filmstrip for motion. A path in prose is not a briefing.
  4. What is next and roughly when.
This is being carried along, NOT asking permission: keep working after each briefing; questions still go to the
ORCH. Also brief him at session start (state found, plan) and before any PC. The ORCH still gets every submission.

You resume the launch-video build-1 worker (PC #5, 2026-09-29, called by ORCH 36d57d at 544k context, clean
boundary: S3b built, committed and submitted; S1 not started).
Log every request he makes: bash scripts/ask.sh new "<ask>" --to ts-motion --source chat.
Close through bash scripts/orch.sh submit ts-motion "<title>" at every column, then WIRE: SendMessage the ORCH
(the name orch.sh status gives) with the submission path and commit hashes.
Orientation: prompts/coldstart/_ORIENTATION.md, then the card prompts/coldstart/2026-09-28-launch-video-build.md
(its rules bind: worker in an orchestrated run, no mailbox writes, questions to the ORCH), then this HANDOFF.md
(the "S3b built" update first) and BUILD-SPEC.md sections 2 and 2b before touching AE.

Facts, settled:
- Source = canvas https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH version 1790605400-1908 (v4) = the local
  storyboard/opening-scenes/v3-*.dc.html. Re-read once at start; if the version changed, diff and re-spec first.
- Build route: ae/scripts/build_<col>.py on aejson.py + shared.py; COPY build_s3b.py's shape (A.EASE_EXPR = True:
  easing rides an expression, no set_easing posts). python3 it -> ae_project_import_json(inPath) -> run its
  .post.json in ONE batch.run (parents first; rename copied layers by name) -> render stills -> tools/sheet.py and
  tools/strip.py (they wait for renders; render.frame returns before the PNG exists).
- Thread: shared.thread() (single subpath) or build_s3b.line_layer + fade_layer (keyed / multi-subpath). A fade
  matte under a scaled parent must cover the frame (fade_layer cover=). Colours: Thread High on CTRL Look.
- Traps paid for: ramp points on text layers need toComp; AE 3D rotation signs are opposite to CSS and a camera
  projects its axis to comp centre (tilt in a centred precomp, P_CardTilt); .rnd text = faux bold, tracking -0.039
  em; precomps scaled up need Collapse Transformations; CSS radial-gradient(circle) runs to the farthest corner.
- Done: CTRL Look/Timing, P_* shared precomps, S3_Reveal (MAIN 0:08.0), S3b_WhatWeDo (MAIN 0:12.0, P_Browser,
  P_CardTilt, P_LensPoint), seam S3 -> S3b pixel-identical. Launch commits 6f6c0c0, 473c071, 7f57094 and the
  PC #5 close commit.
- Remaining, in order: S1 (s1-1..4: phone rise, camera push into the pill as the query types, send press, orb lifts
  out), then S2 (s2-1..4: orb unspools into the line, evidence cards rack focus, loop to a point, small answer card
  P_Card), R1 through CTRL Timing's S1/S2 split. Each: stills at start + 80 %, contact sheet, filmstrip of
  in-betweens, nest in MAIN, check the seam into the next column with a full-frame diff, save, commit, submit, WIRE.
  Then board item 5 (glyph rise, corner polish).
- Open, HIS CALL (not blocking): the 3-5 frame double image as s2-4's card crossfades into S3's answer card.
- Bridge = Higgsfield AE (no eval). R1-R4 confirmed. Body face Atkinson Hyperlegible (installed).
- SFX: audio/SFX-CHECK.md section 2; cue 15b pending Alex's yes. Mailbox numbers belong to the ORCH. No full
  render, no generation.
```

## Update, S3b built (session after [ce3f4f], Opus 5.5 high, 2026-09-28 night): usage limit hit before submit

- Thread tail fade DONE and calibrated (BUILD-SPEC 2, launch 6f6c0c0/473c071); body face swapped to Atkinson.
- **S3b_WhatWeDo built** (`ae/scripts/build_s3b.py`), nested in MAIN at 0:12.0 with markers s3b-1..6; new precomps
  P_Browser, P_CardTilt (3D card, camera centred), P_LensPoint (R2). Contact sheet `stills/s3b-vs-storyboard.jpg`,
  filmstrip `stills/checks/s3b-filmstrip.jpg`, seam `stills/checks/s3-s3b-seam.jpg` (pixel-identical). Visual status:
  rule-compliant, visual QA pending.
- S3 fixed in passing: its Wordmark layers now Collapse Transformations (were upscaled rasters); S3 re-stilled.
- Build route traps found this session (all handled in the generators): easing now rides an expression
  (`aejson.EASE_EXPR`), no set_easing posts; copy_to_comp renames by name, never index; ramp points on text need
  toComp; a luma-matte solid under a scaled parent must cover the frame; AE rotation signs are opposite to CSS;
  `ae_render_frame` returns before the PNG is written (tools/sheet.py and strip.py now wait); `.rnd` text is faux bold
  with tracking -0.039 em.
- S3b submitted and WIREd at PC #5 (see the submission in alex-workspace). Next: S1, S2 (resume card above).

## Update, session "Launch video visual pass" [aa8de4] (Opus 5.5 high, 2026-09-30): code route, S1+S2, sound; PC #6

- **Visual pass rendered** (A038): MAIN 0:08.0-0:22.5, gate 435/435; **his notes on the 5 open calls are still owed**
  (card double image at 0:08.0, Thread High, faux bold, 4-frame caption gap, 4-frame bloom).
- **AE motion blur ON** (launch 90bca31): comp + layer blur in MAIN, S3_Reveal, S3b_WhatWeDo, P_CardTilt, P_LensPoint.
  Render `renders/2026-09-30-build1-S3-S3b-motionblur.mp4`. **Known seam fault:** blur smears S3's first frame (the
  card starts growing at full speed); fix = ease the start of CARD's grow in S3_Reveal (f 240-258) from rest.
- **HIS DECISION: S1 and S2 are built in CODE, AE is the assembly** (A051). `code/s1s2/s1s2.html` = MAIN 0:00-0:08.0,
  one `seek(t)` page; render `node tools/seek_render.mjs code/s1s2/s1s2.html <out.mp4> 8.0 30 8 0.5` (8 sub-frames =
  motion blur, ~4 min), stills `node tools/seek_stills.mjs <page> <dir> <frames...>`. Render
  `renders/s1s2/2026-09-30-S1-S2-code.mp4`, gate 240/240. NOT yet placed in AE MAIN (import the MP4/PNG sequence as
  footage at 0:00; S1/S2 split stays 4.3 s as `SPLIT` in the page).
  - **S1.1-1.3 are Gemini-style, separate from the film's look** (A056): Google Sans Flex (OFL, loaded from Google
    Fonts), Gemini blue-led palette, detailed phone (rim, bezel, side buttons, status bar, island), composer grows to
    two rows, letters land Gemini blue then settle. **No Gemini name or logo** (Google trademark; reads as an
    endorsement), his to override. s1.4: the tether runs from the arrow tip to the teal orb (A057).
  - S2 matches storyboard s2-1..s2-4; UI type stays Atkinson so the s2-4 card matches S3's card at the seam.
- **Fonts** (A047-A053): Inter 4.1 + Inter Display + Instrument Serif installed in ~/Library/Fonts. Big text =
  **Inter Display Medium 500** (his pick), lead-ins = Instrument Serif Italic. Applied in the code trial
  (`code/seek-trial/s3b-trial.html`) only. **AE S3b captions are still Arial Rounded / Atkinson (A052 open):** the swap
  needs the gradient full stops re-placed (dot_x in build_s3b.py), so do it via the generator, not replace_font.
- **Sound** (A054-A062): `tools/mix_preview.py` = 21 named cues A01-A21 (15 Mixkit + original synth from
  `tools/synth_sfx.py`), one frame after picture; reads `audio/preview-cues/cut.txt` (his cuts);
  `--export audio/review/cues` then `python3 tools/review_folder.py` rebuilds `audio/review/` (6 groups incl. UNUSED
  sounds) and `audio/review/index.html` (players, "in film", keep/cut/swap, Copy my picks). Preview with sound:
  `renders/preview/2026-09-30-build1-0-22-with-sound.mp4` (675/675). He liked: typing, swooshes. **His picks pending.**
  The posts' own audio is not used (creators'). Higgsfield audio = speech only. `tools/find_drop.py` waits on Fela.
- **Studio for his visual notes** (A060): `code/studio.html`, open in Chrome: Film tab (render with sound) and Live
  tabs (code scenes via postMessage); click the picture to note, Copy notes. Tested headless. **Fallback if it is
  too buggy (his words): he makes changes on the canvas artifact 2XcJk and the worker translates them.**
- Reference analysis: `tools/av_sync.py` (calibrated 100/0 %), sheets `renders/av/*.jpg`.

## Resume card (paste into a fresh session), PC #6, supersedes PC #5

```
START TS:MOTION
Model: Opus 5.5 (claude-opus-5-5) · Effort: high. Why: taste-critical creative (the launch film, code + AE), live
with Alex in the studio. Set both before pasting.

DELIVERABLE HE READS: the build-1 preview 0:00-0:22.5 with sound, as cards, after each round of his studio notes and
sound picks; then S1+S2 placed in AE MAIN.

BRIEF ALEX ON EVERY CHANGE (A033): what changed and why, where to look (studio tab + MAIN timecode, or AE comp +
timecode, File > Revert if needed), the stills/video as cards in the same turn, what is next. Carried along, not
asking permission. Questions go to the ORCH (A087); his notes in this chat are taken as given.

You resume the launch-video worker at PC #6 (2026-09-30, [aa8de4], clean boundary: everything committed, launch
94d3294). Orientation: prompts/coldstart/_ORIENTATION.md, bash scripts/orch.sh status (worker), this HANDOFF.md
("PC #6" update first), BUILD-SPEC.md 2/2b. Log every ask (bash scripts/ask.sh new ... --to ts-motion --source chat);
open ones carried: A033, A038, A052.

He is at the machine and will work WITH you in the studio (code/studio.html, open in Chrome; reopen with
open -a "Google Chrome" ~/Desktop/Projects/linqlabs-launch-video/code/studio.html). Loop:
  1. He pastes "Studio notes" (MAIN timecode, beat, x,y) and/or "Sound picks" (A01..: keep/cut/swap).
  2. Code notes: edit code/s1s2/s1s2.html (or the trial), check with tools/seek_stills.mjs, re-render
     (tools/seek_render.mjs ... 8.0 30 8 0.5), gate (scripts/render-gate.sh <mp4> 240). AE notes (0:08-0:22.5): edit
     in AE via Higgsfield, save, aerender MAIN -s 240 -e 674 -OMtemplate "Lossless", ffmpeg -map 0:v:0 to H.264, gate 435.
  3. Sound picks: write cuts to audio/preview-cues/cut.txt, apply swaps in tools/mix_preview.py, then concat
     S1S2 + S3/S3b (ffmpeg concat) -> tools/mix_preview.py <video> renders/preview/<new>.mp4 --export audio/review/cues
     -> python3 tools/review_folder.py (refreshes the folder and the review page) -> gate 675.
  4. Send the new preview as a card with a before/after line per note. Commit by path.
FALLBACK (his words): if the studio is too buggy, he makes changes on the canvas artifact
https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH (read it with the Artifact tool, diff against
storyboard/opening-scenes/v3-*.dc.html) and you translate them into code/AE.

Then, in order: fix the S2->S3 seam smear (ease S3's CARD grow from rest); place the S1+S2 render in AE MAIN at 0:00;
A052 (S3b captions to Inter Display 500 + Instrument Serif Italic via build_s3b.py, dots re-placed) on his go; his
visual-pass notes (A038). At each checkpoint: bash scripts/orch.sh submit ts-motion "<title>", then WIRE:
SendMessage the orchestrator (the name orch.sh status gives under HELD BY) with the submission path and commit hashes.
Out of scope without his word: build 2, music/VO placement, generation, any publish, downloads.
```

## Update, 2026-09-30 evening (successor to [aa8de4], Opus 5.5 high): the pan approved, sound, live studio with sound

- Studio notes 1-3 (6b306d5), pan passes 2-3 (07041c9, c0d9c38): **the S1->S2 pan is APPROVED**. Pan sound + live studio
  with synced sound (86e30cb). Later S2 beats run 35 frames later (EXT in s1s2.html and mix_preview.py): **S2 now ends at
  f275, so S3/S3b in AE MAIN must move +35 f** before the S1+S2 render goes in at 0:00. The Film tab is pre-pan.
- Review scene by scene in the studio's Live tabs (no render); render only the short clip for his card.
- **Keep learning (his instruction):** after every round of his notes, add what they taught to
  alex-workspace modes/ts-motion (bash scripts/mode-note.sh ts-motion lesson ...). Read first: the reference
  "Code-route motion: the live studio loop" and the lesson "Alex's motion direction" in modes/ts-motion.
- Next: his listening notes (A06 pan_air, A22 shimmer), then s2-2 (cards arrive) in the live tab.
