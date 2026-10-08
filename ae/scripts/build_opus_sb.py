"""Card H (opus-rebuild): the 16 storyboard stills of opus/SCENES.md as After Effects comps SB01..SB16.

Usage: python3 build_opus_sb.py ../build/opus-sb.json   (writes it and opus-sb.post.json)
Import with ae_project_import_json (inPath), then run the post ops with ae_do. Layout is opus/storyboard/board.html
(the HTML comp that locked the layout); every image is a real capture in opus/assets (portfolio repo, linqlabs.design,
brand/linqlabs). Stills only: each comp holds its frame for 2 s; motion comes after his notes.
"""
import os, sys

sys.path.insert(0, os.path.dirname(__file__))
from aejson import (Doc, HEX, K, col, rgb, rect, ell, fill, stroke, gstroke, group, path, fx, shadow, tritone,
                    shape_layer, text_layer, footage_layer, comp_layer)

HEX.update(SURF="#F8FAFC", SURF2="#F1F5F9", NIGHT="#111B29", INK9="#111B29", TEAL="#3FD6CD", BLUE="#3DADD6",
           INDIGO="#484183", DOTW="#E9FFFD")
A = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../opus/assets"))
SEMI, MED = "Inter-SemiBold", "Inter-Medium"
DUR = 2.0
TRK = -0.035  # em, the site's display tracking at film scale


def blur(amount, name="Blur"):
    """Gaussian blur with Repeat Edge Pixels OFF, so a glow is not clipped to its layer's box."""
    return fx("ADBE Gaussian Blur 2", name, {"ADBE Gaussian Blur 2-0001": amount, "ADBE Gaussian Blur 2-0003": 0})


def a(name):
    return os.path.join(A, name)


def bg(c):
    return shape_layer("Background", [group("bg", [rect(1920, 1080), fill(c)], pos=(960, 540))])


def word(name, text, size, base, color="INK9", x=960, center=True, op=None, font=SEMI, track=TRK):
    return text_layer(name, text, font, size, color, x, base, tracking_px=track * size, center=center, op=op)


def caret(name, of, size, base):
    """The teal caret, set just right of the text layer `of` by expression (its width is only known in AE)."""
    w, h = round(0.07 * size, 1), round(0.82 * size, 1)
    e = (f'var L = thisComp.layer("{of}"); var r = L.sourceRectAtTime(time, false); '
         f'L.toComp([r.left + r.width, 0]) + [{round(0.08 * size + w / 2, 1)}, {round(0.06 * size - h / 2, 1)}]')
    return shape_layer(name, [group("c", [rect(w, h, 3), fill("TEAL")])], pos=(0, base), exprs={"pos": e})


def wipe(completion, angle, feather):
    return fx("ADBE Linear Wipe", "Fade", {"ADBE Linear Wipe-0001": completion, "ADBE Linear Wipe-0002": angle,
                                           "ADBE Linear Wipe-0003": feather})


def line(name, x0, x1, y, from_left=True, fade=True):
    """The thread: a 6 px teal bar with a soft glow; its outer end fades out (the HTML gradient)."""
    w, cx = x1 - x0, (x0 + x1) / 2
    eff = [wipe(8, 90 if from_left else 270, round(0.22 * w))] if fade else []
    glow = shape_layer(name + " glow", [group("g", [rect(w, 10, 5), fill("TEAL", 70)])], pos=(cx, y),
                       effects=eff + [blur(16)])
    core = shape_layer(name, [group("l", [rect(w, 6, 3), fill("TEAL")])], pos=(cx, y), effects=list(eff))
    return [glow, core]


def dot(name, x, y, k=1.0):
    return [shape_layer(name + " glow", [group("g", [ell(70 * k, 70 * k), fill("TEAL", 75)])], pos=(x, y), effects=[blur(26)]),
            shape_layer(name + " ring", [group("r", [ell(34 * k, 34 * k), fill("TEAL", 45)])], pos=(x, y)),
            shape_layer(name, [group("d", [ell(22 * k, 22 * k), fill("DOTW")])], pos=(x, y))]


def img(name, file, src, left, top, width):
    s = width / src[0] * 100
    h = src[1] * s / 100
    return footage_layer(name, a(file), src, (left + width / 2, top + h / 2), scale=[s, s])


def frame(name, file, src, left, top, inner_w, lit=True, inner_h=None, crop_to=None):
    """The portfolio's .work-frame at film scale: a 12 px mat tinted 7 % teal, a 1.5 px brand-gradient ring
    (teal, blue, indigo via Tritone), four teal crop marks 10 px outside the corners, and on a lit frame the teal
    shadow under it."""
    s = inner_w / src[0] * 100
    ih = inner_h or src[1] * s / 100
    ow, oh = inner_w + 24, ih + 24
    cx, cy = left + ow / 2, top + oh / 2
    L = []
    if lit:
        L.append(shape_layer(name + " light", [group("l", [rect(ow * 0.8, oh * 0.5, 40), fill("TEAL", 55)])],
                             pos=(cx, cy + oh * 0.3), effects=[blur(70)]))
    L.append(shape_layer(name + " mat", [group("m", [rect(ow, oh, 20), fill("TEAL", 7)])], pos=(cx, cy)))
    L.append(footage_layer(name + " shot", a(file), src, (cx, cy), scale=[s, s]))
    L.append(shape_layer(name + " ring", [group("r", [rect(ow, oh, 20), gstroke((-ow / 2, -oh / 2), (ow / 2, oh / 2), 1.5)])],
                         pos=(cx, cy), effects=[tritone("INDIGO", "BLUE", "TEAL")]))
    # Crop marks: one layer per corner, each a single L-shaped path. The importer keeps only one child per
    # matchName at a level (BUILD-SPEC 2b), so two bars in one layer would collapse into one.
    m, g, wd = 26, 10, 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * (ow / 2 + g), sy * (oh / 2 + g)
            pts = [(0, 0), (-sx * m, 0), (-sx * m, -sy * wd), (-sx * wd, -sy * wd), (-sx * wd, -sy * m), (0, -sy * m)]
            v = {"closed": True, "vertices": [[px + x, py + y] for x, y in pts], "inTangents": [[0, 0]] * 6, "outTangents": [[0, 0]] * 6}
            L.append(shape_layer(f"{name} mark {'L' if sx < 0 else 'R'}{'T' if sy < 0 else 'B'}", [group("k", [path(v), fill("TEAL")])], pos=(cx, cy)))
    return L


def tag(prefix, text, cy, size=30):
    """The site's hero tag (.hero-tag) at film scale: frosted pill, teal dot in a halo, Inter Medium."""
    t = text_layer(prefix + " text", text, MED, size, "INK9", 960 + 18, cy + round(0.36 * size), center=True)
    wexp = f'var t = thisComp.layer("{prefix} text").sourceRectAtTime(time, false); [t.width + 96, 64]'
    pill = shape_layer(prefix + " pill", [group("p", [rect(300, 64, 32, expr={"size": wexp}), fill("WHITE", 80), stroke("WHITE", 2)])],
                       pos=(960, cy), effects=[shadow("INK9", 0.25, 14, 36)])
    dx = f'var t = thisComp.layer("{prefix} text").sourceRectAtTime(time, false); [960 - (t.width + 96) / 2 + 32, {cy}]'
    halo = shape_layer(prefix + " halo", [group("h", [ell(40, 40), fill("TEAL", 18)])], pos=(0, cy), exprs={"pos": dx})
    d = shape_layer(prefix + " dot", [group("d", [ell(12, 12), fill("TEAL")])], pos=(0, cy), exprs={"pos": dx})
    return [pill, halo, d, t]


POSTER = (1440, 900)


def feature(d, cname, l1, l2, file, inner_w=876):
    ih = POSTER[1] * inner_w / POSTER[0]
    top = 540 - (ih + 24) / 2
    d.comp(cname, [bg("SURF")] + frame("Shot", file, POSTER, 880, top, inner_w)
           + [word("Line 1", l1, 112, 519, x=150, center=False), word("Line 2", l2, 112, 642, x=150, center=False)], dur=DUR)


def build(out):
    d = Doc()
    # 1 to 3: PROBLEM, one word per cut (ref-3)
    d.comp("SB01 Files", [bg("SURF"), word("Word", "Files.", 260, 585), caret("Caret", "Word", 260, 585)]
           + line("Thread L", -40, 700, 760) + dot("Head L", 700, 760), dur=DUR)
    d.comp("SB02 Handoffs", [bg("NIGHT"), word("Word", "Handoffs.", 260, 585, color="SURF2"), caret("Caret", "Word", 260, 585)]
           + line("Thread L", -40, 760, 760) + line("Thread R", 1160, 1960, 760, from_left=False)
           + dot("Head L", 760, 760) + dot("Head R", 1160, 760), dur=DUR)
    d.comp("SB03 Rebuilds", [bg("SURF"), word("Word", "Rebuilds.", 260, 585), caret("Caret", "Word", 260, 585)]
           + line("Thread L", -40, 800, 736) + line("Thread R", 1120, 1960, 784, from_left=False)
           + dot("Head L", 800, 736) + dot("Head R", 1120, 784), dur=DUR)
    # 4: PROMISE typed word by word; the still is the third word landing, "products," still to come
    gap = 40
    main = word("Word", "We hand you", 150, 520, center=False)
    main["transformGroup"]["properties"][0]["expression"] = (
        f'var r = sourceRectAtTime(time, false); var g = thisComp.layer("Ghost").sourceRectAtTime(time, false); '
        f'[r.left + (r.width + {gap} + g.width) / 2, 0]')
    ghost = word("Ghost", "products,", 150, 520, color="INK9", center=False, op=18)
    ghost["transformGroup"]["properties"][1]["expression"] = (
        f'var m = thisComp.layer("Word"); var r = m.sourceRectAtTime(time, false); m.toComp([r.left + r.width, 0]) + [{gap}, 0]')
    d.comp("SB04 We hand you", [bg("SURF"), ghost, main, caret("Caret", "Word", 150, 520)]
           + line("Thread L", -40, 880, 752) + line("Thread R", 1040, 1960, 768, from_left=False)
           + dot("Head L", 880, 752) + dot("Head R", 1040, 768), dur=DUR)
    # 5: PROMISE, the join
    d.comp("SB05 not files", [bg("NIGHT"),
           shape_layer("Bloom", [group("b", [ell(520, 520), fill("TEAL", 55)])], pos=(960, 763), effects=[blur(140)]),
           word("Word", "not files.", 200, 540, color="SURF2"), caret("Caret", "Word", 200, 540)]
           + line("Thread L", -40, 960, 760) + line("Thread R", 960, 1960, 760, from_left=False) + dot("Join", 960, 760, 1.5), dur=DUR)
    # 6: REVEAL, the real logo and the site's hero tag
    d.comp("SB06 Reveal", [bg("SURF"),
           shape_layer("Halo", [group("h", [ell(1500, 760), fill("TEAL", 16)])], pos=(960, 470), effects=[blur(160)]),
           img("Logo", "logo-light.png", (2524, 650), 960 - 505, 420 - 130, 1010)]
           + tag("Tag", "Design and build studio", 732), dur=DUR)
    # 7, 8: FEATURE 1, brands; then the push into one swatch (ref-2)
    pal = (3480, 2700)
    d.comp("SB07 Brands", [bg("SURF")] + frame("Shot", "style-palette.png", pal, 880, 540 - (pal[1] * 876 / pal[0] + 24) / 2, 876)
           + [word("Line 1", "We shape", 112, 519, x=150, center=False), word("Line 2", "brands.", 112, 642, x=150, center=False)], dur=DUR)
    d.comp("SB08 Accent detail", [bg("SURF"), img("Palette", "style-palette.png", pal, 31, -681, 7000)], dur=DUR)
    # 9, 10: FEATURE 2, products (RDAS); then the push into its search bar (ref-2)
    feature(d, "SB09 Products", "We design", "products.", "rdas-marketplace-poster.jpg")
    d.comp("SB10 Search detail", [bg("WHITE"), img("RDAS", "rdas-marketplace-poster.jpg", POSTER, -40, -679, 2304)], dur=DUR)
    # 11, 12: FEATURE 3, websites; then four 0.5 s cuts (one still shows all four)
    feature(d, "SB11 Websites", "We build", "websites.", "fabbys-fashion-t2.jpg")
    quads = [("fabbys-fashion-poster.jpg", "Womenswear · Web"), ("rdas-marketplace-poster.jpg", "Marketplace · Web"),
             ("tak-poster.jpg", "Redesign · Web"), ("him-poster.jpg", "Menswear · Web")]
    qn = []
    for i, (f, k) in enumerate(quads):
        n = f"Q{i + 1} {k.split(' ')[0]}"
        kw = shape_layer("Kicker bg", [group("k", [rect(10, 40, 8, expr={"size": 'var t = thisComp.layer("Kicker").sourceRectAtTime(time, false); [t.width + 28, 40]',
                                                                        "pos": 'var t = thisComp.layer("Kicker").sourceRectAtTime(time, false); [t.width / 2 + 14, 0]'}), fill("INK9", 75)])], pos=(28, 493))
        kt = text_layer("Kicker", k.upper(), MED, 22, "WHITE", 42, 501, tracking_px=0.08 * 22)
        d.comp(n, [bg("NIGHT"), img("Shot", f, POSTER, 0, (537 - 598.1) / 2, 957), kw, kt], w=957, h=537, dur=DUR)
        qn.append(n)
    d.comp("SB12 Montage", [bg("NIGHT")] + [comp_layer(f"Cut {i + 1}", n, (957, 537), (478.5 + (i % 2) * 963, 268.5 + (i // 2) * 543))
                                             for i, n in enumerate(qn)], dur=DUR)
    # 13: PROOF, the team (real portfolio photos, no names)
    d.comp("SB13 One team", [bg("NIGHT"), word("Word", "One team.", 150, 595, color="SURF2", x=150, center=False)]
           + frame("Fuad", "fuad.jpg", (2000, 1973), 1000, 358, 340, lit=False) + frame("Alex", "alex.jpg", (2000, 2000), 1410, 358, 340, lit=False), dur=DUR)
    # 14: PROOF, one unbroken line through the four live sites
    L14 = [bg("SURF")] + line("Thread", -40, 1960, 650, fade=False)
    for i, (f, _) in enumerate(quads):
        L14 += frame(f"Site {i + 1}", f, POSTER, 96 + i * 452, 650 - (235 + 24) / 2, 376, lit=False)
    d.comp("SB14 Zero handoffs", L14 + [word("Word", "Zero handoffs.", 130, 300)], dur=DUR)
    # 15: CTA, the live hero framed tight on its two buttons; a pointer on Book a call
    cur = [(1, 1), (1, 24), (7, 18), (11, 27), (15, 25), (11, 16), (19, 16)]
    cur = {"closed": True, "vertices": [[x * 3, y * 3] for x, y in cur], "inTangents": [[0, 0]] * 7, "outTangents": [[0, 0]] * 7}
    d.comp("SB15 Book a call", [bg("SURF"), img("Site hero", "site-hero-4x.png", (7680, 4320), -2878, -1844, 7680),
           shape_layer("Top fade", [group("f", [rect(1920, 470), fill("SURF")])], pos=(960, 235), effects=[wipe(0, 0, 300)]),
           shape_layer("Pointer", [group("p", [path(cur), fill("INK9"), stroke("WHITE", 4.8)])], pos=(700, 575),
                       effects=[shadow("INK9", 0.3, 6, 12)])], dur=DUR)
    # 16: END, the logo over the site's own field
    d.comp("SB16 End card", [bg("SURF"), img("Field", "field-light-land.png", (1576, 876), (1920 - 1943) / 2, 0, 1943),
           img("Logo", "logo-light.png", (2524, 650), 960 - 430, 380 - 110.7, 860),
           word("Tagline", "Connected by Design.", 72, 650)] + tag("URL", "linqlabs.design", 760, 34), dur=DUR)
    d.write(out)
    import json
    json.dump(d.post, open(out.replace(".json", ".post.json"), "w"), separators=(",", ":"))
    print(out, "comps:", len(d.comps), "post ops:", len(d.post))


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "../build/opus-sb.json"))
