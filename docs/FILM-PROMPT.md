# FILM PROMPT: the LinqLabs launch film

> The reel's prompt shape (KingFizzy's ORCH, mailbox 14 section 4; Alex, 7 Oct: "the reel's six steps apply to the
> launch video's planning and production"), written for this film. Every scene session reads this before it builds.
> Written 2026-10-07 by the card B worker [4644c8]. The film's own spec beats the reel's example numbers.

## THE BRIEF

A launch film for LinqLabs, a design and build studio, in After Effects (route B, through the bridge) with the
approved S1 + S2 kept in code. 1920x1080, 30 fps, no duration cap, under a minute preferred (now about 63.4 s; trim
where the taste allows, never by rushing a beat). The story: someone asks an assistant for "the best design agency out
there right now" (S1); the answer threads through the evidence (S2); it is LinqLabs (S3); what we do (S3b); our featured
works (S3c, S4); have something to build? (S4b); the end card, "Connected by Design." (S5). One continuous object, the
teal line, carries the whole film; scene changes are camera moves, never cuts.

## REFERENCES (contact sheets in `stills/refs/`, 24 frames each, timestamps on every cell)

Picked 7 Oct on whatships.com. Each has one job; nothing else is copied from it.

| Ref | Film | Its job here | Not taken |
|---|---|---|---|
| ref-1 | Maket 2.0, @Maketplans, 78 s, 2 Oct (https://whatships.com/videos/maket-2/) | **Pacing and arc** of a film over a minute: a light, calm canvas; a short line of type between UI beats ("Shouldn't be this hard", "Just talk to Maket"); a typed ask, then the product answers; UI pushed into one detail (the floor plan) | its hard cuts |
| ref-2 | Swivel, @samuel_uiux, 43 s, 3 Oct (https://whatships.com/videos/swivel/) | **The works showcase (S4)**: tilted device cards, phones and laptops that drop in and stack, each held long enough to read | its blue and flower backdrops (one accent: teal) |
| ref-3 | Paper Snapshot, @motionimo, 37 s, 5 Oct (https://whatships.com/videos/paper-snapshot-2/) | **Word-by-word type (S3b captions, S3c sentence)**: short lines that build one word at a time on a quiet canvas, one continuous camera | its cursor-led demo |
| anti-ref | Graphical, @joshpuckett, 39 s, 5 Oct | what not to do: the end card holds about 14 s with almost nothing moving | |

Checked and not picked: Demoverse (a presenter on camera; we have none), Melty (video taken down, "Dmcaed").

## REAL UI ONLY

Real LinqLabs work and real screens only: RDAS Marketplace and TAK Kinship captures (`storyboard/opening-scenes/
rdas.jpg`, `tak.jpg`), the LinqLabs wordmark from `Scene5.dc.html` / `P_Wordmark`. Placeholders are labelled as
placeholders and never shipped. Owed, and asked for rather than invented: the 3 other web projects with hero
recordings, 3 to 4 phone screens per app (6 phones), the Fucak reference video, the Matoa dashboard still (no LinqLabs
near Makiti or Matoa material: check before use), the Fela "Let's Start" licence, and A098's **Pinterest slot**
(KingFizzy's, asked 7 Oct). S1's assistant is Gemini-styled with no Gemini name or logo.

## BRAND

LinqLabs tokens (BUILD-SPEC Palette): NAVY #1A293E, INK #0B1320, TEAL #3FD6CD (the one accent), TEAL_D #1E8D86,
MINT #EBF9F8, PAPER #FBFCFD, GREY #527288. Gradients are teal only (Grad Low/Mid/High on `CTRL Look`). Type:
**Atkinson Hyperlegible** (UI and captions), never Arial Rounded (Matoa/Makiti only). A052's display pair (Inter Display
500 + Instrument Serif Italic) is Alex's open call for S3b captions. Short lines, at most 6 words on screen at once in a
caption. **Read time: at most 3 words a second on screen; an intro over 2 lines gets +1.5 to 2 s** (the per-scene check
is in HANDOFF.md).

## THE FLOW

Scene by scene, in BUILD-SPEC and the canvas (https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH, v4). For each scene:
1. One storyboard still per beat (the canvas already holds them for S1 to S5); notes before building.
2. Build in AE through the bridge, **one beat per execute-script call, see-frame between calls** (card A's lesson).
3. Review live (studio for code; AE frames for AE scenes), sound under every approved beat.
4. Done on a typed yes from Alex or KingFizzy, quoted in HANDOFF.md.
Alex's standing motion direction applies to every beat (`docs/motion-lessons.md`): slower than feels right, one
continuous object, exit in the direction of travel, never three things on screen, cards only after the move earns them.

## WHEN YOU RENDER

Only on a typed yes. Then: `tools/render-gate.sh <mp4> <frames> --gs <sheet.jpg>` (exact frame count, no black stretch),
look at the gridsheet, and watch the render frame by frame for overlaps, clipping and any still over 2 s. Fix and
re-render before it is sent. Path and sha256 go to KingFizzy's ORCH through Alex's ORCH.
