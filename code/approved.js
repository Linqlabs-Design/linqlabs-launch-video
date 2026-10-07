// What Alex has approved so far: the studio plays exactly this much (plus a short hold on the last approved frame), and
// tools/mix_preview.py --approved mixes sound only up to it. Extend `end` as each new beat is approved; nothing past it
// is shown or heard in review (A080, "cut out everything after ... till I approve", 2026-09-30).
window.APPROVED = {
  end: 301 / 30,          // f301, MAIN 0:10.01: S1 + the S1->S2 pan (approved 2026-09-30 at f191; +110 f when the typing
                          // was slowed to a human pace, same day)
  hold: 0.5,              // seconds held on the last approved frame
  scenes: "S1, the pan",
};

// The beat under review (card B, 2026-10-07): NOT approved. The studio's second tab plays from a little before it to its
// end, and `mix_preview.py --wav audio/live/review.wav --review` mixes to the same end. On his yes, `end` above moves here
// and this block moves to the next beat.
window.REVIEW = {
  start: 270 / 30,        // f270: the last second of the approved pan, for context
  end: 366 / 30,          // f366, MAIN 0:12.20: the end of s2-2 (s2-2 is now f301 to f366)
  scenes: "s2-2: the line settles, the Craft card arrives (not approved)",
};
