# HANDOFF: LinqLabs launch film (read this first, every session)

> Written 2026-10-06 for a session that knows nothing, including a cloud session that sees only this repo.
> The history of every earlier session (PC #1 to #6, AE build route, traps) is in `docs/handoff-history.md`.
> Repo: `Linqlabs-Design/linqlabs-launch-video` (private). Update **State** and **Open** at every PC.

## 0. Read first, in this order

1. This file.
2. `docs/motion-lessons.md`, at least the first three lessons ("Alex's motion direction"; the camera locked to the
   moving object; stretching one beat moves everything after it). They are his standing tastes. Start from them.
3. `docs/code-route-method.md`: the method (a `seek(t)` page, the studio with sound on the audio clock, renders only
   for what is sent).
4. The header comments of `code/s1s2/s1s2.html` and `code/approved.js`.
5. `BUILD-SPEC.md` only when a beat's storyboard geometry is in question.

## 1a. State checked on disk (2026-10-07, card B worker [4644c8], Alex's Mac)

- `git log -3`: 3dfd537 (read-time + LinqLabs-token rules), 120a438 (this file rewritten), 89040f8 (cloud portability).
  **HEAD 3dfd537**, not fb45626 (the 30 Sep note in the card is stale; 64ea706, de9d3f4, 89040f8, 120a438, 3dfd537 came
  after it). `origin/main` = 3dfd537 (`git ls-remote`). Working tree clean, nothing uncommitted.
- Org: `Linqlabs-Design/linqlabs-launch-video`, private; team `projects` has role `write` (push) on it (gh api, 7 Oct).
  Task 1 of card B was done on 6 Oct and is not redone.
- Scenes: S1 + S2 are **code** (`code/s1s2/s1s2.html`); S1 and the pan **approved** (`approved.js` end f301);
  s2-2 to s2-4 built in code, **not approved**. S3 + S3b are **AE** (`S3_Reveal`, `S3b_WhatWeDo`), visual QA pending.
  S3c, S4, S4b, S5: storyboard only.
- Seams: S2 ends **f385 (0:12.83)**; S3/S3b still sit at the old seam 0:08.0 (f240) in AE MAIN and must move **+145 f**.
  The card's "+35 f, S3 at 0:09.05" is superseded (it predates the S1 retime).
- Heavy media on this Mac only (ignored by git): `renders/` 364 MB, incl. `renders/tmp-mb/build1-mb-lossless.mov` 178 MB and
  `renders/tmp-build1-vp/build1-S3-S3b-lossless.mov` 166 MB. `ae/linqlabs-launch.aep` 3.3 MB (tracked). Free disk: 83 GiB.
- After Effects 2026 is running (pid 93331). Alex's "Go" for the first AE steps came through Alex's ORCH (d24ea8),
  7 Oct about 10:00 WAT. AE had card A's `linqlabs-brand.aep` open with unsaved changes: its open state was saved as a copy
  to `ae/build/cardA-linqlabs-brand-unsaved-state-2026-10-07.aep` (ignored by git), card A's own file left untouched, then
  the launch project opened (assumed, reversible).
- **AE MAIN, 7 Oct:** `S3_Reveal` moved f240 to **f385** (out f505), `S3b_WhatWeDo` f360 to **f505** (out f820), MAIN
  1758 to **1903 f (63.43 s)**, CTRL layers extended. Expressions inside S3/S3b run on comp time and only read colours
  from MAIN, so nothing else moved. CTRL Timing's sliders are not wired to anything; "Music in" 4.3 s (test A at S2.1) is
  **7.70 s** on today's clock (4.03 + S1X), to set when the music is placed.
- **s2-2 pass, UNDER REVIEW (7 Oct, assumed, his to override):** the s2-2 morph was a spring: the orb hit 75 px/f
  (2250 px/s), overshot to x 1803 and came back (traced with `tools/trace_orb.mjs`). Now a 36 f ease from rest to rest
  (peak 21 px/f, x monotone, one 48 px rise, at rest by f336), and s2-2 is **EXT2 = 30 f longer** (f301 to f366) so the
  Craft card arrives after the line settles (f333) and reads for 2.3 s; the light sits under the ball. Everything from
  s2-3 on runs on `T3 = T - EXT2`; `mix_preview.py` moves every later cue by EXT2 (and A16/A18, which were missing EXT,
  35 f early, now carry it). S2 ends at f415; S3/S3b in AE MAIN were moved +30 f for the WIP master (S3 at f415). Studio: second tab "Under review (not approved)", bounded by `window.REVIEW` in `approved.js`, sound
  `audio/live/review.wav` (`--approved --review`). The approved mix rebuilt byte-identical. s2-3's morph is now an ease
  over its 30 f too (peak 29 px/f, x monotone LEFTWARD, at rest at both ends; the approved pan peaks at 23.6): outside the
  review window until s2-2 is approved. For Alex then: +8 f would match the pan's speed, and the leftward travel goes
  against his "leave in the direction of travel" (the storyboard puts the s2-3 point left of s2-2's).
- **Seam smear fixed:** `CARD` in `S3_Reveal` now starts its grow from rest (Position and Scale key 1 out ease speed 0,
  influence 50 %, was 1496 px/s and 234 %/s); first-frame step 1.8 px. Seam: code f384 against AE f385 PSNR 43.6 dB;
  the largest residue is the TOP MATCH pill's antialiasing and a 3/255 edge shade in the code. Evidence
  `stills/checks/card-b/2026-10-07-seam-s2-s3.jpg`. The crossfade double image at f385+3 stays Alex's open call 5.

## 1. State (2026-10-06, HEAD after this file's commit)

**The film:** 1920x1080, 30 fps. AE MAIN is set to 58.6 s (1758 f), but the S1 retime and the pan added 145 f before
S3, so the film now runs about 63.4 s unless later scenes are tightened (the length is Open item 9). Two build routes,
one assembly:

| Part | Route | Where it lives | Status |
|---|---|---|---|
| S1 (the ask) + S2 (the answer) | **Code** | `code/s1s2/s1s2.html`, one `seek(t)` page | S1 and the S1 to S2 pan **approved by Alex** (to f301). S2 beats s2-2 to s2-4 built, **not yet approved**. |
| S3 (reveal) + S3b (what we do) | **After Effects**, stays on Alex's Mac (Alex, 2026-10-06) | `ae/linqlabs-launch.aep`, comps `S3_Reveal`, `S3b_WhatWeDo`, generators `ae/scripts/build_s3*.py` | Built, motion blur on, visual QA pending (his 5 open calls, section 2). |
| S4, S4b, S5 | Not built | Storyboard only (`storyboard/opening-scenes/`, canvas https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH) | Build 2. |
| Assembly | **AE MAIN** on Alex's Mac | `ae/linqlabs-launch.aep`, comp MAIN | S1+S2 render not yet placed. |

**Timeline and seams (frames at 30 fps):**
- S1/S2 split `SPLIT = 4.3 s` on the storyboard clock. The S1 retime (typing at a human pace, f40 to f210) put every
  beat after the typing on a later clock: `S1X = TYPE1 - 100 = 110 f`. The pan pass made S2 35 f longer (`EXT`).
- **S2 now ends at f385 (MAIN 0:12.83).** In AE MAIN, S3 and S3b still sit at the old seam, 0:08.0 (f240), so they must
  move **+145 f** (35 + 110) before the S1+S2 render goes in at 0:00. Not done yet.
- `code/approved.js`: `end = 301/30` (f301, MAIN 0:10.03), `hold 0.5 s`, scenes "S1, the pan". The studio shows and
  plays nothing past it.

**Sound:** 23 cues, 15 Mixkit SFX (`audio/sfx/`, licences in `audio/sfx/LICENSES.md`) plus original synth
(`tools/synth_sfx.py`, `tools/tap_map.py`). `tools/mix_preview.py` is the mixer. The studio's sound is
`audio/live/s1s2-live.wav`, rebuilt with `python3 tools/mix_preview.py --wav audio/live/s1s2-live.wav --approved`
(checked 2026-10-06: byte-identical to the committed file). Send sound = click (his pick). Typing = 3 tap variations, no
repeat.

**Type:** UI type Atkinson Hyperlegible (bundled, `code/assets/fonts`, OFL). S1.1 to 1.3 assistant UI: Google Sans Flex
(Google Fonts, needs network). iOS status bar: San Francisco through `system-ui`, which exists only on a Mac (Apple's
licence: cannot be bundled). Big text in the S3b code trial: Inter Display 500 + Instrument Serif Italic (installed
on Alex's Mac only; the trial is not on the approved route).

## 2. Open, in order

**RESUME HERE (PC, card B worker [4644c8], 2026-10-07 about 11:2x WAT).** Waiting on Alex for three things, cards in the
card B chat: (1) **s2-2** yes or notes in the studio's "Under review" tab (`code/approved.js` window.REVIEW); on his yes,
move `approved.js` `end` to f366, set REVIEW to the next beat (s2-3, offer +8 f to match the pan's speed and flag its
leftward travel), rebuild both live mixes; (2) **S3c storyboard notes** (`stills/storyboard-v5/s3c-storyboard.jpg`, plan in
the S3c block below), then build S3c in AE one beat per call; (3) **the ending** of the WIP film: keep the lens bloom over
"you." or cut just before it. Owed by KingFizzy: the Pinterest slot (mailbox 33). WIP films in Downloads: 1080 v3
(-16.4 LUFS) and 4K. AE MAIN now has S3 at f415 (matches the under-review s2-2). Renders are pre-approved (Alex's on-sight
SR, 714140c); generation and spend are not.


**KingFizzy's two ledger asks, reconciled (7 Oct, card B worker [4644c8]; never re-asked):**
- **A098** "Launch video v2: script v2 + storyboard v2 per his Q27/Q28 answers (S3 Meet LinqLabs, S3b we design/build/shape,
  S3c featured-works bridge, S4 web+mobile apps with Pinterest slot, CTA contacts, S5 end card), republish canvas".
  **Mostly reflected.** The storyboard (`storyboard/opening-scenes/gen.py`, canvas 2XcJk v4) has S3.1-3.3 "Meet LinqLabs,
  your design and build studio.", S3b.1-6 (design products / build websites / shape brands / one team, zero handoffs /
  finished product / to you.), S3c.1-2 "Here are some of our featured works...", S4.1-4.11 (5 web cards: RDAS, TAK +
  3 placeholders; 6 mobile polaroids; overview, A027), S4b.1-2 CTA with contacts (email, linqlabs.design, @linqlabs,
  linqlabsstudio), S5.1-5.2 end card. The VO copy (script v2) lives in those frames and BUILD-SPEC. Built so far: S3
  and S3b in AE. **Left:** (a) **the Pinterest slot is not in S4** (no frame names it): what it is and its asset are
  KingFizzy's (asked through Alex's ORCH); (b) S3c, S4, S4b, S5 not built; (c) ~~linqlabs.design to be checked live~~ **checked 7 Oct: resolves (200; www 301s
  to it), and the site links exactly S4b.2's contacts** (mailto contact.linqlabs@gmail.com, x.com/linqlabs,
  instagram.com/linqlabs, linkedin.com/company/linqlabsstudio; no Pinterest link on the site).
- **A099** "generate one VO take, Higgsfield Cora, his approved Q28 copy; accent check + listen; card to him before any
  cut". **Not done**: BUILD-SPEC still reads "VO (Cora) is approved but not generated". **Left:** the cost shown first
  (under 100 credits), a typed yes, one take of the copy above, accent check and a listen, a card to him before any cut.
  The VO window is 0:08.6 to about 0:25.4 on the OLD clock; on today's clock it starts +145 f later (about 0:13.4),
  so the take is placed after S3/S3b move.

**The method for every scene from here (Alex, 7 Oct; mailbox 14 section 4):** references first (ref-1..3 from
whatships.com, each with its job), the film's prompt in `docs/FILM-PROMPT.md` (BRIEF, REFERENCES, REAL UI ONLY, BRAND,
THE FLOW, WHEN YOU RENDER), one storyboard still per scene and notes before building, AE through the bridge for new
scenes (route B, one beat per call), frame-by-frame check after any render (overlaps, clipping, stills over 2 s).

**Read-time check per scene (rule: at most 3 words a second on screen; an intro over 2 lines +1.5 to 2 s; checked
7 Oct from the code and gen.py spans, words counted as shown; times on the storyboard clock, S3 on +145 f):**

| Scene / beat | Text on screen | Words / seconds | Rate | Result |
|---|---|---|---|---|
| S1.1 to S1.2 | "What can I help with?" + "Ask anything" (UI chrome, held through the typing) | 7 / about 7 s | 1.0 | pass |
| S1.2 typing | "Show me the best design agency out there right now" (f40 to f210) | 10 / 5.7 s | 1.8 | pass |
| s2-2 Craft card | "Craft" + "Type, spacing, systems thinking." (T f170 to about f233) | 5 / 2.1 s | 2.4 | pass |
| s2-2 if Shipped work returns | + "Shipped work" | 7 / 2.1 s | 3.3 | **fail**: give the cards about 0.3 s more each, or bring Shipped work in earlier |
| S3.1 to S3.2 | card: "LinqLabs", "TOP MATCH", "Design and build studio", "Meet LinqLabs, your design and build studio." (2 lines) | 14 / 2.8 s | 5.0 | **fail**: the sentence is 2 lines plus the card's labels. S3.2's push repeats the same sentence, so the reader gets 2.8 s; needs about 4.7 s, or fewer labels on the card (7 Oct: after the S3.2 fix the whole sentence is now on screen through the hold, so "studio." is readable; the rate is unchanged, still a fail) |
| S3b.1 to .4 | "We design products," / "we build websites" / "and we shape brands." / "One team, zero handoffs," | 3/1.8, 3/1.4, 4/1.6, 4/2.6 s | 1.7 to 2.5 | pass |
| S3b.5 | "we only hand off the finished product" | 7 / 1.9 s | 3.7 | **fail** (and over 6 words): needs 2.3 s or more, or a shorter line |
| S3b.6 | "to you." | 2 / 1.2 s | 1.7 | pass |
| S3c.1 to .2 | "Here are some of our featured works" (builds word by word) | 7 / 3.5 s | 2.0 | pass |
| S4 web cards | name + kind label per card ("RDAS Marketplace", "Web app") | 4 / 3.0 s | 1.3 | pass |
| S4.10 to .11 | "Mobile work" label | 2 / 2.4 s | 0.8 | pass |
| S4b.1 | "Have something to build?" | 4 / 2.4 s | 1.7 | pass |
| S4b.2 | 4 contacts, label + value (4 lines) | 11 / 3.6 s | 3.1 | **fail** (and over 2 lines): hold about 5.4 s |
| S5.2 | wordmark, "Connected by Design.", "Let's start.", linqlabs.design | 6 / 3.8 s | 1.6 | pass |

Four fixes come out of it (S3.1-3.2, S3b.5, S4b.2, and s2-2 if Shipped work returns). Each one is Alex's call when its scene comes up; the
fixes add about 4 s.

**Next beat in code (cloud or Mac):** s2-2 (the evidence cards arrive), then s2-3, s2-4, each reviewed in the studio and
approved by name before `approved.js` moves on. (Done 7 Oct, section 1a: the S2 to S3 seam smear, `CARD`'s grow in
`S3_Reveal`, f240 to f258, from rest).

**Alex's calls (pending):**
1. Keep, cut or level the two pan sounds: A06 (pan air) and A22 (shimmer).
2. The phone rim's grey band.
3. One Higgsfield Mirelo SFX trial (spends credits; Mirelo was tagged "Game pipeline only" when checked 2026-09-30).
4. His listening pass on the SFX (`audio/SFX-CHECK.md` section 4) and his yes on sourcing cue 15b (phone slaps, S4).
5. The 5 visual-pass calls on S3/S3b (A038): card double image at the seam, Thread High colour, caption faux bold,
   4-frame caption gap, 4-frame bloom. And A052: S3b captions to Inter Display 500 + Instrument Serif Italic (via
   `build_s3b.py`, gradient full stops re-placed).

**WIP master (7 Oct, Alex's A104 via his ORCH, render on sight):** `~/Downloads/linqlabs-launch-film-wip-2026-10-07.mp4`,
895 f / 29.83 s, **v2** (S3.2 fix) sha256 9d8d544799862c15c5b323e3d506d4428a33868f98f93b2495dceaae590afa07; v1 126920d17ab23a6a6a90af0b3103830ee04dd7a577bc4812d436dcb0ce80c3c6 kept as `renders/master-2026-10-07/linqlabs-launch-film-wip-2026-10-07-v1.mp4`; H.264 High CRF 14 yuv420p,
AAC 320k 48 kHz, -14.5 LUFS, -1.2 dBTP; gate PASS 895/895, no black; gridsheet
`stills/checks/card-b/2026-10-07-wip-master-gridsheet.jpg`. Covers: 0:00-0:10.03 S1 + pan (approved); 0:10.03-0:12.20 s2-2
(the UNDER REVIEW version); 0:12.20-0:13.83 s2-3 and s2-4 (not approved); 0:13.83-0:17.83 S3 (AE); 0:17.83-0:28.33 S3b
(AE, Atkinson captions); 0:28.33 hold 0.5 s, fade 1.0 s to PAPER. SFX only (no music chosen). Built by
`tools/master_wip.sh` from lossless `renders/master-2026-10-07/` (s1s2-code.mkv FFV1 via `seek_render.mjs` *.mkv,
ae-s3-s3b.mov via aerender Lossless). For it, **AE MAIN S3/S3b moved +30 f (S3 at f415, S3b f535 to f850, MAIN 1933 f)**,
matching the under-review s2-2; if Alex rejects s2-2's length, move them back. Code f414 vs AE f415: PSNR 43.6 dB.

**S3.2 crop, Alex's call (found by Alex's ORCH in the WIP gridsheet, 7 Oct):** the push into the sentence holds "your
design and build stu..." cut at the right edge for about 1.4 s (MAIN 15.9 to 16.5 s). It is the storyboard's own design
(BUILD-SPEC s3-2: "150 px, cropped off the right"), so it was built that way; but "studio." is never read, which adds to
S3's read-time fail. **Fixed on Alex's "fix it and re-render" (7 Oct, 11:2x WAT, via his ORCH):** `Meet`'s end scale 390.8 % to 312.2 % (key f72,
timing unchanged): the line ends at x 1799 over the whole hold (f70 to f84), peaks at x 1902 mid-push (f58, in frame,
moving). WIP master re-rendered as v2 (v1 kept in `renders/master-2026-10-07/`). Evidence `stills/checks/card-b/2026-10-07-s3-2-crop.jpg`.

**4K WIP (Alex, A106, 7 Oct):** `~/Downloads/linqlabs-launch-film-wip-2026-10-07-4k.mp4`, 3840x2160, 895 f, H.264 High 5.1
CRF 14, 15.2 MB, -16.4 LUFS (the A108 mix), sha256 22784970ab9ddc1bab45c9a4b9a7f540f7927c9de2cf442284850c597b3dafab, gate PASS
895/895. Native, not upscaled: S1+S2 via `SCALE=2 seek_render.mjs` (3840x2160 FFV1, 624 s); S3/S3b from the AE copy
`ae/build/linqlabs-launch-4k.aep` (git-ignored), comp `MAIN_4K` = MAIN at 200 %, collapsed: S3, S3b, the small card, the
pill (P_Card inside). NOT collapsed: P_CardTilt (its own 3D camera; collapsing its Card layer flattened the tilt, caught
by the look check at 12 dB), thread heads, lens point, glows (faded precomps show internal overlaps when collapsed).
Look check (4K scaled to 1080 vs the approved 1080, every frame): code median 41.8 dB, lowest 31 dB on the send press;
AE median 50 dB, lowest 35 dB on the fast grow and dive. Limits: the RDAS screenshot is 1440x900, so it stays soft at 4K.
Evidence `stills/checks/card-b/2026-10-07-wip-4k-gridsheet.jpg`, `2026-10-07-1080-vs-4k-crop.jpg`. `tools/master_wip_4k.sh`.

**Audio 20 % quieter (Alex, A108, 7 Oct):** the master mix x0.8 (-1.9 dB): `renders/master-2026-10-07/mix-master-vol80.wav`,
-16.4 LUFS, -3.5 dBTP on the MP4. The 1080 film in Downloads is now **v3** (video untouched, remuxed), sha256
5ea7fa533e59d4d163479a7fb57b8f082d3662afe2a106493ed60d2f4efd846e, gate PASS 895/895; v2 kept in `renders/master-2026-10-07/`.
The 4K master (A106, `tools/master_wip_4k.sh`) uses the same quieter mix.

**Type conflict, Alex's call (found 7 Oct):** the S3b big captions in AE are **Arial Rounded MT Bold** with faux bold
("websites", "brands", "zero handoffs", "the finished product", "you.", sizes 128 to 380), and gen.py's `.rnd` (S3b, S3c
storyboard) is Arial Rounded too. KingFizzy's ORCH (mailbox 15): LinqLabs motion never uses Arial Rounded. Alex's A052
asked for Inter Display 500 + Instrument Serif Italic. Options: (a) Atkinson Hyperlegible Bold (the LinqLabs token),
(b) A052's pair. **Resolved 7 Oct: (a) per the tokens** (Alex's ORCH d24ea8: mailbox 15 decides it, A052 predates it; Alex's to
override). Done in AE: S3b big captions, stops and "you." are Atkinson Hyperlegible Bold, no faux bold, tracking -20;
each stop moved by its word's measured change (-30 to -48 px); `build_s3b.py` follows; evidence
`stills/checks/card-b/2026-10-07-s3b-atkinson.jpg`. S3c and later use the same face.

**S3c, storyboard first (7 Oct):** gen.py's `.rnd` now sets Atkinson Hyperlegible Bold (-0.02 em) on every frame (only
that line changed in the 34 frames; the canvas 2XcJk is NOT republished: it sits in Alex's old organization and this
account cannot read or publish it (Alex's ORCH, 7 Oct). Until Alex moves it or logs in there, **the storyboard stills in
this repo are the record**: `stills/storyboard-v4/` (S1 to S3b, v4) and `stills/storyboard-v5/` (Atkinson type, S3c on)). S3c stills: `stills/storyboard-v5/` (sheet
`s3c-storyboard.jpg`). On today's clock S3c is **MAIN f820 to f925** (lights down f907), +30 f if s2-2 is approved.
Proposed build, waiting on notes: S3c.1 "Here are some of" (56 px GREY) then "our / featured / works" one word at a
time (ref-3), each rising 20 px and fading in over 8 f, about 0.45 s apart, on a soft teal glow; S3c.2 on the music hit
the room drops to NIGHT #0E1622 over 6 f, the text turns white and the three ellipsis points light one after another;
those points are where S4.1's line starts. Read time 7 words / 3.5 s = 2.0, pass.

**KingFizzy's calls and assets (owed from his side):**
6. The Fela "Let's Start" file and its licence (`tools/find_drop.py` waits on it).
7. The S5.2 end-card change.
8. Build-2 captures: the web project list with hero recordings, 3 to 4 phone screens per app, the Fucak reference video;
   the Matoa dashboard is a Studio still of `MatoaAgencyDashboard` in makiti-motion.
9. The length: 58.6 s after S4 grew to 0:26.0 to 0:47.6 on 2026-09-28 (the old S4 is recoverable from c6b868e), and
   about 63.4 s now that S3 onward sits 145 f later.

## 3. Rules that travel (bind every session, cloud or Mac)

- **Nothing posted, sent or published as Alex or KingFizzy.** No social post, email, Jira comment or public link
  without the exact text and a yes from the person it speaks for.
- **No generation and no spend without a yes, cost shown first, under 100 credits per generation.** No downloads of
  new media without a yes (licence recorded in `audio/sfx/LICENSES.md` or beside the file).
- **No LinqLabs mention near Makiti or Matoa material**, and no Gemini name or logo in S1 (Google trademark; reads as
  an endorsement).
- **Read time (both workspaces, every video):** at most 3 words a second on screen; an intro over 2 lines gets +1.5 to
  2 s. LinqLabs type comes from the LinqLabs tokens (Atkinson Hyperlegible), never Arial Rounded (Matoa/Makiti only).
- **Render only what is sent to him.** Review happens live in the studio; a render is for a card or for AE MAIN.
- **Brief on every change** (Alex's rule, A033): what changed and why, where to look (studio tab and MAIN timecode),
  the stills or clip as a card in the same turn, what is next. Carry on working after the briefing.
- After every round of notes, add what it taught to `docs/motion-lessons.md` (and, on Alex's Mac, to alex-workspace
  `modes/ts-motion` with `bash scripts/mode-note.sh ts-motion lesson "<title>"`).
- Commit by path, never `git add -A`. No em dashes in any file.

## 4. How the reviewer reviews, and what "done" means

- **The studio:** `code/studio.html`. One tab, "Approved so far (code, with sound)", plays `s1s2.html` in an iframe
  with the live mix on the audio clock (picture follows the sound, they cannot drift). Click the picture to drop a
  note (MAIN timecode, beat, x,y); "Copy notes" gives the text to paste into the session.
- **Where:** on Alex's Mac, `open -a "Google Chrome" code/studio.html`. From the cloud: the review URL (section 6).
- **The loop:** notes in, edit `s1s2.html`, check with stills (`node tools/seek_stills.mjs code/s1s2/s1s2.html
  <outdir> <frame> ...`), rebuild the live mix if a cue moved, push, he reloads the review URL. Scene by scene.
- **Done for a beat:** the reviewer approves it by name in the session; the session then extends `code/approved.js`
  (`end`, `scenes`, with who and the date) and rebuilds the live mix with `--approved`. Assumed 2026-10-06: Alex or
  KingFizzy can approve; theirs to override.

## 5. Running it on a cloud machine (Linux, no GPU)

```bash
npm install                              # playwright-core 1.62.1 (package.json)
npx playwright-core install chromium     # the seek tools use it when Google Chrome for Mac is absent
ffmpeg -version || sudo apt-get install -y ffmpeg   # seek_render, mix_preview, render-gate need it
python3 tools/mix_preview.py --wav audio/live/s1s2-live.wav --approved   # stdlib only
python3 -m http.server 8000              # then open http://localhost:8000/code/studio.html
```

- `tools/seek_stills.mjs` and `tools/seek_render.mjs` pick the browser from `$CHROME`, else Google Chrome on a Mac, else
  Playwright's Chromium. On Alex's Mac they fall back to Proc360's playwright-core as before.
- `tools/render-gate.sh <mp4> <frames> [--gs out.jpg]`: exact frame count + no black stretch; PIL optional.
- **Known cloud difference:** the status bar time renders in Linux's `system-ui`, not San Francisco. Iterate in the
  cloud; make the final S1+S2 render on a Mac (section 7).

## 6. Review URL

Cloudflare Pages with Git integration, one preview per branch, behind **Cloudflare Access** (Alex's choice,
2026-10-06: the film is unreleased). Static site, no build command, output directory `/` (repo root), so the studio is at
`https://<branch>.<project>.pages.dev/code/studio.html`. **Status: not set up yet** (a Pages Git project is created in
the Cloudflare dashboard by a person). When it exists, write the project name, the production URL and the Access
policy's allowed emails here.

## 7. What goes back to Alex's Mac, and how

- **S1+S2 for AE MAIN:** after `git pull` on the Mac, render there (San Francisco status bar):
  `node tools/seek_render.mjs code/s1s2/s1s2.html renders/s1s2/<date>-S1-S2-code.mp4 12.8333 30 8 0.5`
  (385 frames, 8 sub-frames = motion blur, about 6 min), then `tools/render-gate.sh <mp4> 385`.
  1920x1080, 30 fps, H.264 CRF 16. For a lossless import, keep the sub-frame PNGs (`seek-sub/`) or re-encode to ProRes.
- **Place it** in MAIN at 0:00 (f0 to f384). Move `S3_Reveal`, `S3b_WhatWeDo` and every later layer +145 f so S3
  starts at f385. Check the seam with a full-frame diff of f384 against f385.
- Renders stay out of git (`renders/` is ignored, section 8). Clips for a card go to the reviewer as a file.

## 8. Media left out of the repo (stays on Alex's Mac, `~/Desktop/Projects/linqlabs-launch-video/`)

Ignored by `.gitignore`: `renders/` (all renders, incl. two lossless MOVs of about 160 MB each, over GitHub's 100 MB
limit), `ae/build/` (import documents rebuilt by `ae/scripts/*.py`), `stills/checks/fs*/`, `stills/storyboard-v4/`,
`storyboard/publish/*.html` and `storyboard/opening-scenes/linqlabs-launch-storyboard-v3.html` (vendored canvas editor),
AE auto-saves and logs. One render is tracked on purpose: `renders/preview/2026-09-30-build1-0-22-notes1.mp4` (4.5 MB,
the studio's film source). The AE project `ae/linqlabs-launch.aep` is tracked but only After Effects opens it.

## 9. PC (pre-compact handoff)

At about **400k tokens of context**, or when the reviewer types **`PC`**, the session:
1. Finishes the open edit to a state that runs (the page loads, `seek(t)` paints, no console error). Nothing else.
2. Updates **State** (section 1) and **Open** (section 2) in this file.
3. Commits by path and pushes; checks `git ls-remote origin` shows the new HEAD.
4. Prints a short resume prompt for a new cloud session on this repo: "Read HANDOFF.md first. Resume at <beat>.
   Last commit <hash>. Open: <the top 3 items>."
5. Stops issuing work.
