// What Alex has approved so far: the studio plays exactly this much (plus a short hold on the last approved frame), and
// tools/mix_preview.py --approved mixes sound only up to it. Extend `end` as each new beat is approved; nothing past it
// is shown or heard in review (A080, "cut out everything after ... till I approve", 2026-09-30).
window.APPROVED = {
  end: 301 / 30,          // f301, MAIN 0:10.01: S1 + the S1->S2 pan (approved 2026-09-30 at f191; +110 f when the typing
                          // was slowed to a human pace, same day)
  hold: 0.5,              // seconds held on the last approved frame
  scenes: "S1, the pan",
};
