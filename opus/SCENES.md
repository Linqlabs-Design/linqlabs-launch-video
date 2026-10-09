# SCENES.md: LinqLabs launch film, Opus rebuild (card H), v1 for notes

> The reel's flow file (SoT: `mailbox/attachments/2026-10-08-67-launch-opus/SOURCE-OF-TRUTH.md`, SCENES.md shape), rewritten from
> `flow.md` with the creative freedom he gave on 8 Oct. **30.0 s, 1920x1080, 60 fps, 16 scenes, a hard cut every 1 to 2 s.**
> Problem by 3 s, LinqLabs on screen by 8 s, three features, proof, end card held 4 s.
> Read rate: at most 3 words per second (worst scene 2.0 w/s). At most 6 words of our own copy on screen at once.
> **Tool: After Effects through the bridge** (Alex's answer "AE", relayed by his ORCH 8 Oct about 23:45, matching his 7 Oct
> route B). Project `ae/linqlabs-launch-opus.aep` (card B's `ae/linqlabs-launch.aep` is never opened or saved). Storyboard comps
> SB01 to SB16 run at 30 fps (stills only); the motion build targets 60 fps unless he says otherwise.
> Every line of copy is **proposed**, not approved: copy is his or Alex's to approve. Lines marked (site) are verbatim from
> linqlabs.design or the portfolio repo.

**The idea in one line.** The film is the brand's own metaphor: LinqLabs = the link. A teal line (card B's thread) is **broken**
by the handoff between design and build; LinqLabs **joins it**, and the joined line carries us through the work.

| # | Time (s) | Beat | Our words on screen | Picture (real UI only) | Ref move |
|---|---|---|---|---|---|
| 1 | 0.0 to 1.0 | PROBLEM | "Files." | Light canvas. The word types in with a teal caret; a teal line enters from the left and stops short. | ref-3 one word, caret |
| 2 | 1.0 to 2.0 | PROBLEM | "Handoffs." | Hard cut to dark navy. A second line enters from the right; a gap stays between the two. | ref-3 hard cut light/dark |
| 3 | 2.0 to 3.0 | PROBLEM | "Rebuilds." | Hard cut to light. The two lines sit 48 px out of line: the gap is the problem. | ref-3 |
| 4 | 3.0 to 5.0 | PROMISE | "We hand you products," (site) | Typed one word at a time (2 w/s). The lines slide level. | ref-3 / ref-1 promise |
| 5 | 5.0 to 6.5 | PROMISE | "not files." (site) | Dark. The two lines snap together; a teal bloom at the join. | ref-1 |
| 6 | 6.5 to 8.0 | REVEAL | LinqLabs logo + "Design and build studio" (site) | The join opens into the real logo (`linqlabs-logo-light.svg`, revealed by mask, never redrawn) with the site's real hero tag under it. | |
| 7 | 8.0 to 10.0 | FEATURE 1 | "We shape brands." | Headline left; right, the real /style page brand palette (linqlabs.design/style) in the portfolio's own work frame. | ref-1 feature layout |
| 8 | 10.0 to 11.5 | FEATURE 1 | (UI only: "#3FD6CD") | Camera pushes into one swatch, the teal accent card, until it fills the frame. | **ref-2 zoom into one detail** |
| 9 | 11.5 to 13.5 | FEATURE 2 | "We design products." | RDAS marketplace, the live site's opening screen, in the work frame. | ref-1 |
| 10 | 13.5 to 15.0 | FEATURE 2 | (UI only) | Push into one detail of RDAS: the "Search for services" bar. | **ref-2** |
| 11 | 15.0 to 17.0 | FEATURE 3 | "We build websites." | Fabby's Fashion live site scrolling (the real portfolio recording) in the work frame. | ref-1 |
| 12 | 17.0 to 19.0 | FEATURE 3 | Category kicker per cut (site): "Womenswear · Web", "Marketplace · Web", "Redesign · Web", "Menswear · Web" | Four hard cuts of 0.5 s, full frame: Fabby's, RDAS, TAK, HIM (HIM's hero only, unnamed, as the portfolio shows it). | ref-1 problem-cut rhythm |
| 13 | 19.0 to 21.0 | PROOF | "One team." | Dark. The two founders' real portrait photos (portfolio `team/`), no names. | |
| 14 | 21.0 to 23.0 | PROOF | "Zero handoffs." (card B S3c) | Light. One unbroken teal line runs through the four live sites, set side by side. | |
| 15 | 23.0 to 26.0 | CTA | (UI only: "Book a call", "Our work") | The live linqlabs.design hero, framed tight on its two buttons over the field; a pointer presses "Book a call". | ref-1 key press |
| 16 | 26.0 to 30.0 | END | "Connected by Design." (brand tagline) + "linqlabs.design" | The real logo over the site's own field image; held 4 s. | ref-1 end card |

**Excluded on purpose:** the portfolio's Matoa case study (no Makiti or MATOA in LinqLabs material); every placeholder client quote
on the site; HIM's journal pages (they carry "PLACEHOLDER, NOT FOR PUBLISH" tags); HIM's name (the brand keeps its privacy).

**Sound:** cut on the beat of the music, which KingFizzy owes (Alex message 74); no stand-in track. No VO in this cut; the Cora VO
(A099) can sit over scenes 4 to 6 and 16 if he wants it. **Still owed and not substituted:** music, Cora VO, the Pinterest slot,
a 2x RDAS capture (scenes 9, 10 and 12 use the portfolio's 1440x900 recording until it arrives).

**Card B's film is untouched.** Its approved S1 (the AI search typed) and the pan are not reused here, because a 30 s cut with the
problem inside 3 s cannot carry a 7 s typed query. If he wants S1 back, it replaces scenes 1 to 3 and the film runs about 34 s.

## Motion build v1 (9 Oct 2026, his notes on storyboard v1, mail 71, relayed by ORCH)

- **Built in AE at 60 fps:** comps M01 to M16 (one per scene, each on its own clock) and **MAIN Opus 60** (30 s, hard cuts), generator
  `ae/scripts/build_opus_motion.py` (appends to the storyboard comps). Preview: `opus/preview/motion-preview-v2-sheet.png` (120 AE frames,
  4 per second). **No film render** (his yes first).
- **His calls applied:** concept and copy kept; 60 fps; RDAS stays as a placeholder (scenes 9, 10, 12, 14) until a newer design and its 2x
  capture; **scene 8** frames only the accent card: swatch, `--color-accent`, `#3fd6cd` and "ink on it 8.19:1" (the "as text on surface 1.71:1"
  row is cut out of the capture, gap closed: `opus/assets/accent-card.png`, from /style at 6x); **TAK replaced by Healthrite** (scenes 12 and 14):
  its real app UI from healthrite.linqlabs.design, beside the hero, URL never on screen (Alex: "yes it csan"); kicker "Pharmacy · App" (proposed);
  **HIM** = the portfolio's HIM card (Alex: "its the same, both").
- **Motion, per scene:** 1 to 3 typed one letter per 50 ms with the caret, threads enter and stop short (3: the ends slip 24 px out of line);
  4 typed one word per 0.42 s, the ends slide level; 5 the heads meet at 0.5 s, bloom opens; 6 the logo sharpens out of a 30 px blur and settles,
  the site tag rises; 7, 9, 11 headline rises line by line, the frame slides in from the right and drifts closer (11 plays the real Fabby's
  recording); 8 and 10 the ref-2 push; 12 four 0.5 s cuts each drifting 4 %; 13 portraits rise in turn; 14 the line draws left to right and each
  site pops in as it passes; 15 the whole live hero, push to the buttons, the pointer arrives and presses "Book a call" (teal ring); 16 logo,
  tagline and URL tag arrive in turn, the field and logo drift and the tag dot pulses (the site's 2.4 s pulse), so nothing sits still past 2 s.
- **Clean gaps, nothing substituted:** music (marker at 0:00 in MAIN), Cora VO (marker at 0:03), Pinterest slot, 2x product capture.

## Motion v1.1 + preview render (9 Oct 2026, ORCH go; render on Alex's "yes now")

- **Motion blur** on (180 deg shutter) in every comp and on every moving layer.
- **Seam pass** at all 18 cuts (last and first frame each): five scenes (6, 7, 9, 11, 13) opened on an empty background; every entrance now starts
  0.12 s before its cut, so each hard cut lands mid-move. **Scene 15:** the hero headline now dissolves (0.55 to 0.88 s) before the push would crop it
  at the top edge (ORCH note); checked at 23.6 to 24.1 s.
- **Preview render v1:** `~/Downloads/linqlabs-launch-opus-preview-v1.mp4`, AE render queue, Best Settings, H.264 40 Mbps, 1920x1080, 60 fps, 1800 frames,
  sha256 `1a1294c66100d0f2050f04b78b1a0159ad42a0c4e69fac1382d2d8a624f0caa9`; render-gate PASS 1800/1800, no black; freezedetect (n 0.0005, 1.5 s): none.
  Gridsheet `opus/preview/render-v1-gridsheet.jpg`. A preview, not a delivery: no music, no VO.
- **Open (taste):** after the scene 15 push the top 40 % of the frame is plain paper for about 2 s; the 1 s problem cuts may read fast.

## Sound pass v1 + preview v2 with sound (9 Oct 2026, Alex's "go" in the ORCH chat, relayed by ORCH 371f9f)

- **SFX only**, from the project's own sound: the Mixkit library (`audio/sfx`, Alex's yes A025) and the code-built sounds (`audio/synth`). Nothing
  downloaded or generated. Generator `tools/mix_opus.py` (26 cues, 47 hits, ids O01 to O26, times read off `build_opus_motion.py`); cue list
  `opus/audio/sfx-mix-v1.cues.json`; map `opus/audio/cue-map-v1.png`.
- **Cues:** key taps (scenes 1 to 3 one tap per two characters plus the last key, since they type at 20 characters a second; scenes 4, 5 and 14 one
  per word; each tap peaks on the frame its text appears); air on the cuts that move (2, 7, 9, 11, 13) and on the ref-2 pushes (8, 10, 15); a pop on
  the join (5); ticks on the four montage cuts (12); pen-on-glass and pops as the line draws through the sites (14); the "Book a call" click (synth
  `send_click`, Alex's 30 Sep send pick) on the press at 25.2 s; a riser into each logo reveal (6, 16) landing on a sub and a shimmer; a soft chime on
  "Connected by Design.".
- **Mix:** -16.0 LUFS integrated, -1.5 dBTP true peak (ebur128 on the muxed mp4); a 4x-oversampled limiter takes at most about 4 dB off the single
  loudest transient. **Measured, not listened**: gains are starting points for Alex's ear.
- **In AE:** `opus/audio/sfx-mix-v1.wav` is on MAIN Opus 60 as layer 1 "SFX mix v1 (measured, not listened)", 0 to 30 s. A re-import with clearFirst
  drops it: re-add it after the rebuild recipe (import the WAV, `layer.create_footage` into MAIN).
- **Preview v2 with sound:** `~/Downloads/linqlabs-launch-opus-preview-v2-sound.mp4` = preview v1's video stream copied unchanged (video md5 identical
  to v1, so the gated picture is the same) plus the mix as AAC 256k 48 kHz; render-gate PASS 1800/1800, no black. Phone copy `-720p.mp4`.
  Music and the Cora VO stay empty (markers kept).

## v3: Alex's notes of 9 Oct ~02:3x (direct), preview v3 with music

His words: "Why is there empty white space here at the top [0:24]. Also remove rdas completely and do a different transition with newly captured
healthrite.linqlabs.design media there, then download a free bg music bed that goes with this video, Approval to download it and use".

- **Scene 15, the white band (cause):** the push ended centred on the buttons at 4x, which put the hero's headline and paragraph half out of the
  top edge; v1.1 hid them under a page-coloured "Top fade" (top 43 % of the frame), and that is the white band he saw. **Fix:** the fade is gone;
  the push now ends at 4x with the frame's top just under the paragraph (hero y 548) and its bottom above the field's fade to the page (hero y 818):
  the buttons sit in the upper third over the hills and the field. Pointer and press ring moved with them (press still on "Book a call").
- **RDAS removed from the film** (scenes 9, 10, 12, 14; the storyboard comps SB09 to SB14 keep it as history, outside MAIN).
  - **New captures:** `tools/cap_healthrite.mjs` -> `opus/assets/healthrite-cap/`: the live site's app section ("The app."), 1440x900 at 2x, one
    viewport per step (Pick a store, Shop real shelves, Prescriptions, Checkout, Delivered) found from the page's own step ranges, plus each
    phone screen alone and its rect (`capture.json`). No URL on screen.
  - **Scene 9** "We design products.": the work frame holds the Pick a store capture.
  - **Scene 10 "App flow" (new transition):** a match cut: the same capture opens out of scene 9's frame to full bleed (0 to 0.42 s), then the phone
    plays the site's own screen push (next screen in from the right, the last one 30 % left, the step list following) to Prescriptions at 0.5 s and
    to live tracking at 1.0 s, each push starting on a beat. Built as `C HR app` (pages + `C HR screens` under a rounded screen matte).
  - **Scene 12:** three cuts on the beat: Fabby's 0.5 s, Healthrite 0.5 s, HIM 1.0 s. **Scene 14:** three sites on the line.
- **Music:** KingFizzy's pick, relayed by Alex's ORCH (mail 76) in place of a new download: "What About Action?" (Diego Nava, Mixkit free licence,
  `audio/music/LICENSES.md`). **Alex's preview bed, KingFizzy may replace.** Conformed 121 -> 120 BPM so every cut sits on a beat; cut in at
  track 57.026 s so the film opens on the breakdown and the drop (63.472 s) lands on the logo reveal at 6.5 s (measured: first kick 6.493 s);
  ducked under the SFX by a sidechain; fades out over the last 1.6 s. Mix `opus/audio/mix-v2.wav` (-16.1 LUFS, -1.5 dBTP in the mp4), on MAIN
  as layer 1; map `opus/audio/cue-map-v2.png`. Cora VO slot still empty.
- **Preview v3:** `~/Downloads/linqlabs-launch-opus-preview-v3.mp4` (AE render queue, H.264 40 Mbps + AAC), sha256 `c0092c0c...fa53`, render-gate
  PASS 1800/1800, no black, freezedetect none; gridsheet `opus/preview/render-v3-gridsheet.jpg`; check frames `opus/preview/v3-checks/`.
  Phone copy `-720p.mp4`. **Rule-compliant, visual QA pending** (he was asleep).
