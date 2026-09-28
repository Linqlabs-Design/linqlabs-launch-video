# Sound plan: LinqLabs launch film (58.6 s, 30 fps; was 55.0 s before the new S4, A027)

> **2026-09-28, A028: measured check done**, see [SFX-CHECK.md](SFX-CHECK.md): per-file measurements, picks and
> rejects (cue 5 = 2133; the 2132 alt is a mid-band buzz, rejected), a frame-exact placement table for AE, the
> new S4 cues (15a drops, 15b phone slaps: none of the 15 files fits 15b), and the questions for the listening
> pass. Still not auditioned by ear.

> Alex, 2026-09-28 (A023): "We need to source all the sound effects and music." He was away, so the options
> below are the recommended ones, labelled; each is his to override.
> Cues come from the storyboard captions (canvas https://claude.ai/artifact/2XcJkZB492m5ecRx1p9aFH, v2).
> Status 2026-09-28: **15 SFX downloaded** on Alex's yes (A025) into `audio/sfx/`, one or two per cue, source and
> licence per file in `audio/sfx/LICENSES.md` (Mixkit free licence). Not auditioned by ear yet. The music file
> is still owed by KingFizzy's side (mailbox 05, item 4); its licence is his question (mailbox 08).

## 1. Music

| Item | Decision |
|---|---|
| Track | Fela Kuti, "Let's Start" (KingFizzy's pick in v3). File requested from KingFizzy's side (mailbox 05). |
| **Cue test A (try first, Alex)** | Track fades in at **S2.1, 0:04.3 to 0:05.2 (f 129 to 156)**, under the reasoning hum. A strong hit of the track must then land on the lights-down at 0:25.4, so the track's in-point is chosen backwards from that hit. |
| **Cue test B (only if A is not kept, Alex)** | Track starts on the lights-down at **S3c.2, 0:25.4 (f 762)**, as v3 had it. Act 1 is then SFX and voice only. |
| How the test is built | `CTRL Timing` in MAIN gets two sliders: **Music in (s)** (4.3 for A, 25.4 for B) and **Track offset (s)** (which second of the song plays at "Music in"). One music layer reads both, so A to B is two values, no rebuild. |
| End | Music resolves or fades out by 0:58.6 (S5.2 caption; was 0:55.0 before A027). |
| **Licensing, flagged (recommended: check before render)** | "Let's Start" is a commercial recording (Fela's estate holds publishing; the master sits with his label). Baked into a video posted by a company, it can draw a Content ID claim or a takedown on YouTube, LinkedIn or X, and platform music libraries only cover in-app use. Recommended: KingFizzy confirms a licence or the platform plan before the 09-30 render. If none: pick a licence-clear Afrobeat track (Artlist or Epidemic subscription, or a free Pixabay Music track) with the same tempo, and keep the A/B cue tests. |

## 2. Sound effects: cue sheet

Times are film time. "Sync" is the frame the sound must hit. Durations are targets.

| # | Scene | Film time (frames) | Sound | Character | Sync |
|---|---|---|---|---|---|
| 1 | S1.1 | 0:00.0 to 0:00.5 (0 to 15), bed under S1 | room tone | near-silent air, soft, no hiss | fades in from f 0 |
| 2 | S1.2 | 0:00.5 to 0:03.4 (15 to 102) | soft key taps, one per typed character | glassy phone taps, not a mechanical keyboard; varied, human pace with two small pauses | each character reveal |
| 3 | S1.3 | 0:03.4 to 0:04.0 (102 to 120) | last key tap | the same tap, slightly louder | f ~105 |
| 4 | S1.4 | 0:04.0 to 0:04.3 (120 to 129) | button tap, then a soft send whoosh | tap f 120, whoosh 0.3 s rising as the orb lifts | f 120, f 121 |
| 5 | S2.1 | 0:04.3 (129), bed to 0:07.4 | low processing hum starts | warm low drone, very quiet under music test A | f 129 |
| 6 | S2.2 | 0:05.2 to 0:06.4 (156 to 192) | a soft tick as each evidence card is passed (now two cards: Shipped work, Craft) | small bright ticks, pitched, not clicks | as the head passes each card |
| 7 | S2.3 | 0:06.4 to 0:07.4 (192 to 222) | the hum rises and thins | filter sweep up on cue 5 (can be made from cue 5 in AE or a DAW) | f 192 to 222 |
| 8 | S2.4 | 0:07.4 (222) | bright, soft chime: the answer | one clean bell/mallet note, short tail, lands the reveal | f 222 |
| 9 | S3.3 | 0:10.8 to 0:11.4 (324 to 342) | dive whoosh through the thumbnail, then a soft shimmer as the teal stroke lights | airy, under the VO | f 324, f 336 |
| 10 | S3b.1 to 3 | 0:12.0 to 0:16.8 | the line drawing: a thin, continuous "pen on glass" swish per drawing (phone, browser, ring) | very subtle, under the VO | draw starts f 360, 414, 456 |
| 11 | S3b.4 | 0:16.8 to 0:19.4 | one long unbroken line swish | the same texture, longer | f 504 |
| 12 | S3b.5 | 0:19.4 (582) | soft whoosh as the finished product tilts to camera | low air | f 582 |
| 13 | S3b.6 | 0:21.3 to 0:22.5 (639 to 675) | the point flies at the lens: rising whoosh into a soft bloom | builds to f ~670 | f 639 to 670 |
| 14 | S3c.2 | 0:25.4 (762) | lights-down impact (with the music hit in test A, alone in test B) | deep, soft sub hit, no crash | f 762 |
| 15 | S4, S4b, S5 | 0:26.0 to 0:58.6 | music carries; light sounds on the new S4 moves (15a, 15b below) and a final soft ping on "Let's start." (15c) | sparing | per scene start |
| 15a | S4 web drops | 0:29.8, 0:33.2, 0:36.6, 0:40.0, 0:43.4 | soft whoosh down as each card falls and the next drops in | low air, downward | each drop |
| 15b | S4 phone stack | about every 0.3 s, 0:43.7 to 0:45.2 (6 hits) | soft card or photo slap as each phone lands | varied, 2 or 3 variants | each landing |
| 15c | S5.2 | on "Let's start." | final soft ping | sparing | the line's reveal |

VO (Cora) is separate and needs KingFizzy's yes per generation (09-30): 0:08.6 to 0:25.4 per the captions.

## 3. Where the effects come from (recommended route)

**Recommended: a licence-clear free library first, generation only for gaps.** This follows the workspace
rule "free workaround before paid credits".

1. **Pixabay Sound Effects** (Pixabay Content License: commercial use, no attribution) and **Mixkit**
   (Mixkit Sound Effects Free License) for cues 1, 2, 3, 4, 8, 9, 12, 13, 14.
2. **Freesound**, filtered to **CC0 only**, for the texture cues (5, 6, 10, 11) when the two above lack a
   match. Record each file's licence line in `audio/sfx/LICENSES.md`.
3. **Higgsfield `generate_audio`** only for a cue nothing in 1 or 2 fits. Each generation needs KingFizzy's
   yes (hard rule 2), and credits lapse around 10-07.

Search terms per cue: "phone keyboard tap soft", "UI send whoosh", "low drone hum ambient", "UI tick soft",
"notification chime soft bell", "air whoosh transition", "pen swish glass", "cinematic sub hit soft",
"room tone quiet".

**Done 2026-09-28:** all 15 cues sourced from Mixkit (the recommended free route); nothing needed Freesound or
Higgsfield. **Next:** audition by ear, trim, then place each in AE on the cue frames above (cue 7 is cue 5
filtered, cue 3 is the last tap of the cue 2 file).
