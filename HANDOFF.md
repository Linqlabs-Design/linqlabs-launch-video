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

## Resume card (paste into a fresh session)

```
START TS:MOTION
Model: Opus 5.5 (claude-opus-5-5) · Effort: high. Why: taste-critical creative (the launch film in AE
against the Fucak/Gemini baseline). Set both before pasting.

DELIVERABLE HE READS: the AE project ~/Desktop/Projects/linqlabs-launch-video/ae/linqlabs-launch.aep with
build 1 comps (s1, s2, s3, s3b) built to the edited canvas, plus stills/<column>-vs-storyboard.jpg contact
sheets; reaches him through the ORCH.

You resume the launch-video build-1 worker (PC from session "Launch video build" [743651], 2026-09-28).
Log every request he makes: bash scripts/ask.sh new "<ask>" --to ts-motion --source chat.
Close through bash scripts/orch.sh submit ts-motion "<title>" at every checkpoint, then WIRE: SendMessage the
ORCH (the name orch.sh status gives) with the submission path and commit hashes.
Orientation: prompts/coldstart/_ORIENTATION.md, then the card prompts/coldstart/2026-09-28-launch-video-build.md
(its rules bind: worker in an orchestrated run, no mailbox writes, questions to the ORCH), then
~/Desktop/Projects/linqlabs-launch-video/HANDOFF.md and BUILD-SPEC.md. bash scripts/orch.sh status names the
ORCH to WIRE.

Facts, settled:
- Canvas is https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH (NOT ByB2x). Alex is editing it now.
- R1-R4 confirmed by KingFizzy (A172).
- Bridge = Higgsfield AE (reversible; Bridge A panel down).
- Scene compositing waits for Alex's "canvas edits done" (via the ORCH). Until then: finish step 3's shared
  precomps (thread rig, P_ThreadHead, P_Orb, P_SendButton, P_Card, P_Phone, P_Pill, P_Glow), calibrate the
  Tritone gradient against a known render, and still one style frame beside the baseline.
- When the edits are done: read 2XcJk, diff its frames against storyboard/opening-scenes/v3-*.dc.html,
  re-spec changed rows, then build S3, S3b, S1, S2 per BUILD-SPEC section 4, contact sheet per column,
  submit after the first column and after the last.
- Captures for build 2 are owed by KingFizzy's side. Next mailbox number is 07 and belongs to the ORCH.
```
