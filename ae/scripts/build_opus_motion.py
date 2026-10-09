"""Card H (opus-rebuild): the motion build of opus/SCENES.md in After Effects, 60 fps, 30 s.

Usage: python3 build_opus_motion.py ../build/opus-motion.json
Import with ae_project_import_json (inPath) into ae/linqlabs-launch-opus.aep (appends: the storyboard comps SB01..SB16 stay).
One comp per scene (M01..M16, each its own clock from 0), a frame precomp per framed shot, and MAIN (30 s) that places the
scenes back to back with hard cuts. Easing by expression (aejson.EASE_EXPR): keys stay linear and editable.
His notes on v1 (mail 71, 9 Oct): 60 fps; scene 8 frames only the swatch, token, hex and the 8.19:1 line; TAK is replaced by
Healthrite (unnamed, no URL); HIM is the portfolio's HIM card (ORCH assumption A); RDAS stays as a placeholder.
Owed and left as clean gaps: music, Cora VO, Pinterest slot, 2x product capture.
"""
import os, sys, json, copy

sys.path.insert(0, os.path.dirname(__file__))
import aejson
aejson.FPS = 60
aejson.EASE_EXPR = True
from aejson import (Doc, K, rect, ell, fill, stroke, gstroke, group, path, fx, shadow, tritone,
                    shape_layer, text_layer, footage_layer, comp_layer, _prop)
import build_opus_sb as sb
from build_opus_sb import bg, word, line, dot, img, tag, blur, wipe, a, SEMI, MED, TRK, POSTER

aejson.HEX.update(sb.HEX)

SCENES = [("M01 Files", 1.0), ("M02 Handoffs", 1.0), ("M03 Rebuilds", 1.0), ("M04 We hand you", 2.0), ("M05 not files", 1.5),
          ("M06 Reveal", 1.5), ("M07 Brands", 2.0), ("M08 Accent detail", 1.5), ("M09 Products", 2.0), ("M10 App flow", 1.5),
          ("M11 Websites", 2.0), ("M12 Montage", 2.0), ("M13 One team", 2.0), ("M14 Zero handoffs", 2.0), ("M15 Book a call", 3.0),
          ("M16 End card", 4.0)]
assert abs(sum(d for _, d in SCENES) - 30.0) < 1e-9


# ---------------------------------------------------------------- animation helpers
VT = {"ADBE Position": "ThreeD_SPATIAL", "ADBE Scale": "ThreeD", "ADBE Opacity": "OneD", "ADBE Anchor Point": "ThreeD_SPATIAL"}


def tprops(L):
    return L["transformGroup"]["properties"]


def base(L, match, default=None):
    for p in tprops(L):
        if p["matchName"] == match:
            return p.get("value", default)
    return default


def setk(L, match, keys):
    """Replace (or add) a transform property with keyed values. keys: [(t, value, ease_into_next), ...]."""
    p = _prop(match, K(keys), VT[match])
    ps = tprops(L)
    for i, q in enumerate(ps):
        if q["matchName"] == match:
            assert not q.get("expression"), f"{L['name']}: {match} is driven by an expression; animate a precomp instead"
            ps[i] = p
            return L
    ps.append(p)
    return L


def move(layers, keys):
    """keys: [(t, (dx, dy), ease)] offsets from each layer's own position."""
    for L in layers:
        x, y = base(L, "ADBE Position", [960, 540])[:2]
        setk(L, "ADBE Position", [(t, [x + dx, y + dy], e) for t, (dx, dy), e in keys])
    return layers


def fade(layers, keys):
    for L in layers:
        setk(L, "ADBE Opacity", [(t, v, e) for t, v, e in keys])
    return layers


def scl(layers, keys):
    for L in layers:
        setk(L, "ADBE Scale", [(t, [v, v], e) for t, v, e in keys])
    return layers


PRE = 0.12   # an entrance that starts at the cut begins this much before it: the cut lands mid-move, never on an empty frame


def rise(layers, t0, dy=40, dur=0.4):
    if t0 < 0.05:
        t0 -= PRE
    move(layers, [(t0, (0, dy), 'o'), (t0 + dur, (0, 0), 'o')])
    fade(layers, [(t0, 0, 'o'), (t0 + dur * 0.7, 100, 'lin')])
    return layers


def typed(name, full, size, base_y, t0, step, color="INK9", by="char", x_center=960, left=None):
    """Typed text that never shifts: a hidden full copy fixes the left edge; the visible copy grows from it.
    by='char' types one character per `step` s; by='word' one word per `step` s (ref-3)."""
    full_l = word(name + " full", full, size, base_y, color=color, center=False, op=0)
    full_l["enabled"] = True
    vis = word(name, full, size, base_y, color=color, center=False)
    ex = (f"[{left}, {base_y}]" if left is not None else
          f'var fr = thisComp.layer("{name} full").sourceRectAtTime(time, false); [{x_center} - fr.width / 2 - fr.left, {base_y}]')
    for L in (vis, full_l):
        for p in tprops(L):
            if p["matchName"] == "ADBE Position":
                p["expression"] = ex
    s = json.dumps(full)
    if by == "char":
        e = f'var s = {s}; var n = Math.floor((time - {t0}) / {step}) + 1; n < 1 ? "" : s.substr(0, Math.min(s.length, n))'
    else:
        e = (f'var w = {s}.split(" "); var n = Math.floor((time - {t0}) / {step}) + 1; '
             f'n < 1 ? "" : w.slice(0, Math.min(w.length, n)).join(" ")')
    vis["textGroup"]["properties"][0]["expression"] = e
    n = len(full) if by == "char" else len(full.split(" "))
    return [full_l, vis], t0 + step * (n - 1)


def caret(name, of, size, base_y, t_done):
    """The teal caret at the end of the typed text; solid while typing, then blinks (0.45 s)."""
    L = sb.caret(name, of, size, base_y)
    tprops(L).append({"name": "ADBE Opacity", "matchName": "ADBE Opacity", "propertyValueType": "OneD", "value": 100,
                      "expression": f"time < {t_done + 0.15} ? 100 : (Math.floor((time - {t_done + 0.15}) / 0.45) % 2 ? 0 : 100)"})
    return L


def frame_comp(d, cname, file, src, inner_w, lit=True, dur=30.0):
    """The portfolio's work frame as its own comp (so it moves and scales as one object), padded for its light."""
    s = inner_w / src[0] * 100
    ih = src[1] * s / 100
    pad = 120
    ow, oh = inner_w + 24, ih + 24
    W, H = round(ow + 2 * pad), round(oh + 2 * pad)
    L = sb.frame("F", file, src, pad, pad, inner_w, lit=lit)
    d.comp(cname, L, w=W, h=H, dur=dur)
    return (W, H), (ow, oh)


def frame_at(d, cname, size, left, top, name="Frame"):
    """Place a frame comp so its frame's outer box has its top-left at (left, top)."""
    W, H = size
    return comp_layer(name, cname, (W, H), (left - 120 + W / 2, top - 120 + H / 2))


# ---------------------------------------------------------------- scenes
def build(out):
    d = Doc()
    # frame comps
    pal = (3480, 2700)
    f_pal = frame_comp(d, "F Palette", "style-palette.png", pal, 876)
    # RDAS is out of the film entirely (Alex, 9 Oct ~02:3x: "remove rdas completely"); scenes 9 and 10 use new 2x captures of
    # healthrite.linqlabs.design's app section (tools/cap_healthrite.mjs -> opus/assets/healthrite-cap/, 1440x900 at 2x)
    f_hr = frame_comp(d, "F Healthrite", "healthrite-cap/s1-pick.png", (2880, 1800), 876)
    f_fab = frame_comp(d, "F Fabbys", "fabbys-fashion-loop.mp4", POSTER, 876, dur=10.0)   # the real recording, scrolling
    team = [frame_comp(d, "F Fuad", "fuad.jpg", (2000, 1973), 340, lit=False), frame_comp(d, "F Alex", "alex.jpg", (2000, 2000), 340, lit=False)]
    SITES = [("fabbys-fashion-poster.jpg", POSTER, "Womenswear · Web"),
             # Healthrite: its app UI beside the hero, name row blurred (unnamed, no URL on screen); HIM: the portfolio's card (A)
             ("healthrite-app.png", (1540, 962), "Pharmacy · App"), ("him-poster.jpg", POSTER, "Menswear · Web")]
    f_sites = [frame_comp(d, f"F Site {i + 1}", f, s, 376, lit=False) for i, (f, s, _) in enumerate(SITES)]

    # M01 to M03: PROBLEM, one word per cut, typed with a caret (ref-3); the thread enters and stops short
    def problem(cname, text, dark, threads, heads):
        Ls = [bg("NIGHT" if dark else "SURF")]
        tl, done = typed("Word", text, 260, 585, 0.04, 0.05, color="SURF2" if dark else "INK9")
        Ls += tl + [caret("Caret", "Word", 260, 585, done)]
        for (x0, x1, y, fl), (hx, hy) in zip(threads, heads):
            th = line("Thread " + ("L" if fl else "R"), x0, x1, y, from_left=fl)
            hd = dot("Head " + ("L" if fl else "R"), hx, hy)
            dx = -700 if fl else 700
            move(th + hd, [(0, (dx, 0), 'o'), (0.55, (0, 0), 'o')])
            Ls += th + hd
        d.comp(cname, Ls, dur=dict(SCENES)[cname], bg="NIGHT" if dark else "SURF")

    problem("M01 Files", "Files.", False, [(-40, 700, 760, True)], [(700, 760)])
    problem("M02 Handoffs", "Handoffs.", True, [(-40, 760, 760, True), (1160, 1960, 760, False)], [(760, 760), (1160, 760)])
    # M03: the two ends slip out of line (the gap is the problem)
    Ls = [bg("SURF")]
    tl, done = typed("Word", "Rebuilds.", 260, 585, 0.04, 0.05)
    Ls += tl + [caret("Caret", "Word", 260, 585, done)]
    l3 = line("Thread L", -40, 800, 760) + dot("Head L", 800, 760)
    r3 = line("Thread R", 1120, 1960, 760, from_left=False) + dot("Head R", 1120, 760)
    move(l3, [(0.1, (0, 0), 'io'), (0.6, (0, -24), 'lin')])
    move(r3, [(0.1, (0, 0), 'io'), (0.6, (0, 24), 'lin')])
    d.comp("M03 Rebuilds", Ls + l3 + r3, dur=1.0)

    # M04: PROMISE typed word by word (2 words/s); the ends slide level
    Ls = [bg("SURF")]
    tl, done = typed("Word", "We hand you products,", 150, 520, 0.0, 0.42, by="word")
    Ls += tl + [caret("Caret", "Word", 150, 520, done)]
    l4 = line("Thread L", -40, 880, 760) + dot("Head L", 880, 760)
    r4 = line("Thread R", 1040, 1960, 760, from_left=False) + dot("Head R", 1040, 760)
    move(l4, [(0, (0, -24), 'io'), (1.4, (0, 0), 'lin')])
    move(r4, [(0, (0, 24), 'io'), (1.4, (0, 0), 'lin')])
    d.comp("M04 We hand you", Ls + l4 + r4, dur=2.0)

    # M05: "not files." and the join: the two heads meet at 0.5 s, a bloom opens from the join
    Ls = [bg("NIGHT")]
    bloom = shape_layer("Bloom", [group("b", [ell(520, 520), fill("TEAL", 55)])], pos=(960, 763), effects=[blur(140)])
    fade([bloom], [(0.45, 0, 'o'), (0.8, 100, 'lin')])
    scl([bloom], [(0.45, 40, 'o'), (1.1, 100, 'lin')])
    tl, done = typed("Word", "not files.", 200, 540, 0.0, 0.35, color="SURF2", by="word")
    l5 = line("Thread L", -40, 960, 760)
    r5 = line("Thread R", 960, 1960, 760, from_left=False)
    move(l5, [(0, (-80, 0), 'io'), (0.5, (0, 0), 'lin')])
    move(r5, [(0, (80, 0), 'io'), (0.5, (0, 0), 'lin')])
    join = dot("Join", 960, 760, 1.5)
    fade(join, [(0.45, 0, 'lin'), (0.5, 100, 'lin')])
    scl(join, [(0.5, 60, 'o'), (0.8, 100, 'lin')])
    pre = dot("Head L", 880, 760) + dot("Head R", 1040, 760)
    move(pre[:3], [(0, (0, 0), 'io'), (0.5, (80, 0), 'lin')])
    move(pre[3:], [(0, (0, 0), 'io'), (0.5, (-80, 0), 'lin')])
    fade(pre, [(0.48, 100, 'lin'), (0.5, 0, 'lin')])
    d.comp("M05 not files", Ls + [bloom] + tl + [caret("Caret", "Word", 200, 540, done)] + l5 + r5 + pre + join, dur=1.5)

    # M06: REVEAL: the real logo sharpens out of the teal light; the site's tag rises under it
    halo = shape_layer("Halo", [group("h", [ell(1500, 760), fill("TEAL", 16)])], pos=(960, 470), effects=[blur(160)])
    fade([halo], [(-PRE, 0, 'o'), (0.45, 100, 'lin')])
    logo = img("Logo", "logo-light.png", (2524, 650), 960 - 505, 420 - 130, 1010)
    s0 = base(logo, "ADBE Scale")[0]
    scl([logo], [(-PRE, s0 * 0.92, 'o'), (0.6, s0, 'o'), (1.5, s0 * 1.015, 'lin')])
    fade([logo], [(-PRE, 0, 'o'), (0.3, 100, 'lin')])
    logo["effectsGroup"] = aejson._grp("ADBE Effect Parade", [], [fx("ADBE Gaussian Blur 2", "Focus", {"ADBE Gaussian Blur 2-0001": K([(-PRE, 30, 'o'), (0.45, 0, 'lin')]), "ADBE Gaussian Blur 2-0003": 0})], name="Effects")
    d.comp("C Tag studio", tag("Tag", "Design and build studio", 732), dur=30.0)
    tg = [comp_layer("Tag", "C Tag studio", (1920, 1080), (960, 540))]
    rise(tg, 0.45, dy=24, dur=0.4)
    d.comp("M06 Reveal", [bg("SURF"), halo, logo] + tg, dur=1.5)

    # M07, M09, M11: FEATURE: headline rises line by line; the frame slides in from the right and drifts closer
    def feature(cname, l1, l2, fcomp, dur, extra=None):
        (W, H), (ow, oh) = fcomp
        fl = comp_layer("Frame", fcomp_name[cname], (W, H), (880 - 120 + W / 2, 540 - oh / 2 - 120 + H / 2))
        move([fl], [(-PRE, (140, 0), 'o'), (0.6, (0, 0), 'o'), (dur, (-14, 0), 'lin')])
        fade([fl], [(-PRE, 0, 'o'), (0.3, 100, 'lin')])
        scl([fl], [(0.6, 100, 'io'), (dur, 103, 'lin')])
        w1 = word("Line 1", l1, 112, 519, x=150, center=False)
        w2 = word("Line 2", l2, 112, 642, x=150, center=False)
        rise([w1], 0.0)
        rise([w2], 0.12)
        d.comp(cname, [bg("SURF"), fl, w1, w2], dur=dur)

    fcomp_name = {"M07 Brands": "F Palette", "M09 Products": "F Healthrite", "M11 Websites": "F Fabbys"}
    feature("M07 Brands", "We shape", "brands.", f_pal, 2.0)

    # M08: push into one swatch (ref-2), the accent card only (1.71:1 row removed, ORCH decision)
    card = img("Card", "accent-card.png", (1680, 1164), 960 - 450, 540 - 312, 900)
    s0 = base(card, "ADBE Scale")[0]
    scl([card], [(0, s0, 'io'), (1.2, s0 * 1.62, 'lin')])
    move([card], [(0, (0, 0), 'io'), (1.2, (0, 150), 'lin')])
    d.comp("M08 Accent detail", [bg("SURF"), card], dur=1.5)

    feature("M09 Products", "We design", "products.", f_hr, 2.0)

    # M10: APP FLOW (Alex, 9 Oct: "a different transition with newly captured healthrite media"). A match cut: scene 9's frame
    # holds the app section at "Pick a store"; here the same capture opens out of that frame to full bleed, then the phone
    # plays the site's own screen push (the next screen slides in from the right, the last one slides 30 % left, as
    # .scr does on the live page) to Prescriptions, then to live tracking, while the step list follows.
    CAP = (2880, 1800)
    SR = (1799, 228, 620, 1342)       # the pinned phone screen in the capture, px at 2x (capture.json: 899.5, 114.1, 310.2 x 671.6 CSS)
    flow = [("s1-pick", 0.0), ("s3-rx", 0.5), ("s5-track", 1.0)]   # each push starts on a beat of the 120 BPM bed
    PUSH = 0.28
    scr = []
    for i, (n, t) in enumerate(flow):
        L = footage_layer(f"Screen {i + 1}", sb.a(f"healthrite-cap/{n}-screen.png"), (SR[2], SR[3]), (SR[2] / 2, SR[3] / 2))
        keys = []
        if i > 0:
            keys += [(t, (SR[2], 0), 'io'), (t + PUSH, (0, 0), 'lin')]
        if i < len(flow) - 1:
            t1 = flow[i + 1][1]
            keys += [(t1, (0, 0), 'io'), (t1 + PUSH, (-0.3 * SR[2], 0), 'lin')]
            L["outPoint"] = t1 + PUSH
        if i > 0:
            L["inPoint"] = t
        if keys:
            move([L], sorted(keys, key=lambda k: k[0]))
        scr.append(L)
    d.comp("C HR screens", scr, w=SR[2], h=SR[3], dur=1.5)   # bottom-first: each incoming screen sits above the one it covers
    bases = []
    for i, (n, t) in enumerate(flow):
        L = footage_layer(f"Page {i + 1}", sb.a(f"healthrite-cap/{n}.png"), CAP, (CAP[0] / 2, CAP[1] / 2))
        if i > 0:
            fade([L], [(t, 0, 'io'), (t + PUSH, 100, 'lin')])
        bases.append(L)
    sm = shape_layer("Screen shape", [group("s", [rect(SR[2], SR[3], 84), fill("WHITE")])], pos=(SR[0] + SR[2] / 2, SR[1] + SR[3] / 2))
    sl = comp_layer("Screens", "C HR screens", (SR[2], SR[3]), (SR[0] + SR[2] / 2, SR[1] + SR[3] / 2), matte=("Screen shape", "alpha"))
    d.comp("C HR app", bases + [sl, sm], w=CAP[0], h=CAP[1], dur=1.5)   # bottom-first: pages, the screens, their matte on top
    # start: exactly where scene 9's frame image sits at its last frame (frame comp centre (1316, 540.25), 876 px wide at 103 %);
    # end: full bleed, 1920 wide, top edge on the page's top (the nav whole), then a slow drift closer
    app = comp_layer("App", "C HR app", CAP, (1316, 540.25))
    s_start, s_full = 876 * 1.03 / CAP[0] * 100, 1920 / CAP[0] * 100
    setk(app, "ADBE Scale", [(0, [s_start, s_start], 'io'), (0.42, [s_full, s_full], 'lin'), (1.5, [s_full * 1.025, s_full * 1.025], 'lin')])
    setk(app, "ADBE Position", [(0, [1316, 540.25], 'io'), (0.42, [960, 600], 'lin'), (1.5, [960, 600], 'lin')])
    d.comp("M10 App flow", [bg("SURF"), app], dur=1.5)

    feature("M11 Websites", "We build", "websites.", f_fab, 2.0)

    # M12: three hard cuts (RDAS out) on the beats of the 120 BPM bed: 0.5, 0.5, then HIM holds 1.0 s; full frame, each
    # drifting closer, with its category kicker
    Ls = [bg("NIGHT")]
    T0 = [0.0, 0.5, 1.0, 2.0]
    for i, (f, s, k) in enumerate(SITES):
        w = 1920
        h = s[1] * w / s[0]
        sh = img(f"Cut {i + 1}", f, s, 0, (1080 - h) / 2, w)
        s0 = base(sh, "ADBE Scale")[0]
        scl([sh], [(T0[i], s0, 'lin'), (T0[i + 1], s0 * (1 + 0.04 * (T0[i + 1] - T0[i]) / 0.5), 'lin')])
        kt = text_layer(f"Kicker {i + 1}", k.upper(), MED, 30, "WHITE", 64, 1020, tracking_px=0.08 * 30)
        kb = shape_layer(f"Kicker bg {i + 1}", [group("k", [rect(10, 54, 10, expr={
            "size": f'var t = thisComp.layer("Kicker {i + 1}").sourceRectAtTime(time, false); [t.width + 40, 54]',
            "pos": f'var t = thisComp.layer("Kicker {i + 1}").sourceRectAtTime(time, false); [t.width / 2 + 20, 0]'}), fill("INK9", 78)])], pos=(44, 1009))
        for L in (sh, kt, kb):
            L["inPoint"], L["outPoint"] = T0[i], T0[i + 1]
        Ls += [sh, kb, kt]
    d.comp("M12 Montage", Ls, dur=2.0)

    # M13: PROOF, one team: the line rises; the two portraits slide in
    w = word("Word", "One team.", 150, 595, color="SURF2", x=150, center=False)
    rise([w], 0.0)
    tl = []
    for i, (fc, nm, x) in enumerate(zip(team, ("F Fuad", "F Alex"), (1000, 1410))):
        (W, H), (ow, oh) = fc
        L = comp_layer(nm.replace("F ", "Portrait "), nm, (W, H), (x - 120 + W / 2, 358 - 120 + H / 2))
        move([L], [(0.15 + i * 0.12, (0, 60), 'o'), (0.65 + i * 0.12, (0, 0), 'o')])
        fade([L], [(0.15 + i * 0.12, 0, 'o'), (0.45 + i * 0.12, 100, 'lin')])
        tl.append(L)
    d.comp("M13 One team", [bg("NIGHT"), w] + tl, dur=2.0)

    # M14: PROOF, zero handoffs: one line draws through the four live sites; each pops in as the line reaches it
    th = line("Thread", -40, 1960, 650, fade=False)
    for L in th:   # the line draws left to right: Linear Wipe at 270 deg hides the right part, completion 100 -> 0
        w_ = fx("ADBE Linear Wipe", "Draw", {"ADBE Linear Wipe-0001": K([(0.1, 100, 'io'), (1.0, 0, 'lin')]),
                                              "ADBE Linear Wipe-0002": 270, "ADBE Linear Wipe-0003": 60})
        if L.get("effectsGroup"):
            L["effectsGroup"]["groups"].insert(0, w_)
        else:
            L["effectsGroup"] = aejson._grp("ADBE Effect Parade", [], [w_], name="Effects")
    fr = []
    for i, fc in enumerate(f_sites):
        (W, H), (ow, oh) = fc
        L = comp_layer(f"Site {i + 1}", f"F Site {i + 1}", (W, H), (200 + i * 560 - 120 + W / 2, 650 - oh / 2 - 120 + H / 2))
        t0 = 0.19 + i * 0.26   # as the line (0.1 to 1.0 s across 1920 px) reaches each frame
        scl([L], [(t0, 88, 'o'), (t0 + 0.35, 100, 'lin')])
        fade([L], [(t0, 0, 'o'), (t0 + 0.2, 100, 'lin')])
        fr.append(L)
    tl, done = typed("Word", "Zero handoffs.", 130, 300, 0.0, 0.4, by="word")
    d.comp("M14 Zero handoffs", [bg("SURF")] + th + fr + tl, dur=2.0)

    # M15: CTA: the live hero, whole, then the push to its buttons; the pointer arrives and presses Book a call
    hero = img("Site hero", "site-hero-4x.png", (7680, 4320), 0, 0, 1920)
    s0 = base(hero, "ADBE Scale")[0]   # 25 %: the whole hero
    # end framing (Alex, 9 Oct: "why is there empty white space here at the top"): the old end centred the buttons, so the
    # headline and paragraph sat cut at the top edge and a page-colour fade hid them, which read as an empty white band.
    # Now 100 % (4x) with the frame's top just under the paragraph (hero y 548) and its bottom above the field's fade to
    # the page (hero y 818): the buttons in the upper third, the hills and the field below. No fade layer.
    scl([hero], [(0.3, s0, 'io'), (1.6, 100, 'lin')])
    move([hero], [(0.3, (0, 0), 'io'), (1.6, (962 - 960, -32 - 540), 'lin')])
    cur = [(1, 1), (1, 24), (7, 18), (11, 27), (15, 25), (11, 16), (19, 16)]
    cur = {"closed": True, "vertices": [[x * 3, y * 3] for x, y in cur], "inTangents": [[0, 0]] * 7, "outTangents": [[0, 0]] * 7}
    ptr = shape_layer("Pointer", [group("p", [path(cur), fill("INK9"), stroke("WHITE", 4.8)])], pos=(650, 212),
                      effects=[shadow("INK9", 0.3, 6, 12)])
    move([ptr], [(1.5, (520, 330), 'io'), (2.1, (0, 0), 'lin')])
    fade([ptr], [(1.45, 0, 'lin'), (1.6, 100, 'lin')])
    scl([ptr], [(2.15, 100, 'io'), (2.25, 84, 'io'), (2.4, 100, 'lin')])
    ring = shape_layer("Press", [group("r", [ell(60, 60), stroke("TEAL", 4)])], pos=(653, 215))
    scl([ring], [(2.2, 40, 'o'), (2.7, 260, 'lin')])
    fade([ring], [(2.2, 0, 'lin'), (2.25, 100, 'o'), (2.7, 0, 'lin')])
    d.comp("M15 Book a call", [bg("SURF"), hero, ring, ptr], dur=3.0)

    # M16: END: the field drifts; logo, tagline and URL tag arrive in turn; held to 4 s
    field = img("Field", "field-light-land.png", (1576, 876), (1920 - 1943) / 2, 0, 1943)
    s0 = base(field, "ADBE Scale")[0]
    scl([field], [(0, s0 * 1.04, 'lin'), (4.0, s0, 'lin')])
    logo = img("Logo", "logo-light.png", (2524, 650), 960 - 430, 380 - 110.7, 860)
    fade([logo], [(-PRE, 0, 'o'), (0.45, 100, 'lin')])
    s0 = base(logo, "ADBE Scale")[0]
    scl([logo], [(-PRE, s0 * 0.95, 'o'), (0.7, s0, 'lin'), (4.0, s0 * 1.02, 'lin')])   # keeps drifting: nothing sits still past 2 s
    tagl = word("Tagline", "Connected by Design.", 72, 650)
    rise([tagl], 0.4, dy=24)
    tu = tag("URL", "linqlabs.design", 760, 34)
    # the site's tag pulse (.hero-tag-dot::after, 2.4 s): a teal ring grows out of the dot and fades
    pulse = shape_layer("URL pulse", [group("p", [ell(12, 12), fill("TEAL")])], pos=(0, 760),
                        exprs={"pos": base(tu[2], "ADBE Position") and [p for p in tprops(tu[2]) if p["matchName"] == "ADBE Position"][0]["expression"],
                               "scale": "var c = (time % 2.4) / 2.4; var k = Math.min(c / 0.7, 1); var v = 100 + 220 * k; [v, v]",
                               "op": "var c = (time % 2.4) / 2.4; 70 * (1 - Math.min(c / 0.7, 1))"})
    d.comp("C Tag url", [pulse] + tu, dur=30.0)
    url = [comp_layer("URL", "C Tag url", (1920, 1080), (960, 540))]
    rise(url, 0.75, dy=20)
    d.comp("M16 End card", [bg("SURF"), field, logo, tagl] + url, dur=4.0)

    # MAIN: hard cuts, back to back
    t, layers = 0.0, []
    for cname, dur in SCENES:
        L = comp_layer(cname, cname, (1920, 1080), (960, 540), start=t, inp=t, outp=t + dur)
        layers.append(L)
        t += dur
    d.comp("MAIN Opus 60", list(reversed(layers)), dur=30.0, markers=[(0, "music in: owed (his yes first)"), (3.0, "VO slot: owed (Cora, his yes on script)")])
    # Motion blur (ORCH go, 9 Oct): the switch on every comp, and on every layer that moves (keyed transform), 180 deg shutter.
    for it in d.items:
        if it.get("type") != "CompItem":
            continue
        it["motionBlur"], it["shutterAngle"] = True, 180
        for L in it["layers"]:
            if any(p.get("keyframes") for p in L["transformGroup"]["properties"]) or it["name"].startswith("MAIN"):
                d.post.append({"operation": "layer.set_props", "args": {"comp": it["name"], "layer": L["name"], "props": {"motionBlur": True}}})
    d.write(out)
    json.dump(d.post, open(out.replace(".json", ".post.json"), "w"), separators=(",", ":"))
    print(out, "comps:", len(d.comps), "post ops:", len(d.post))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "../build/opus-motion.json"))
