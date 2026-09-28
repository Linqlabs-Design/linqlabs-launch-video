"""S3 Reveal, 0:08.0 to 0:12.0 (local 0 to 4.0 s), BUILD-SPEC section 3, poses measured from the storyboard
DOM (storyboard/measure/s3-*.json, s2-4.json). Also builds P_Card, the small s2-4 answer card that S2 ends on
and S3 opens from.

Beats (local frames): card grows from the s2-4 card f0-18 (ease out), holds with a slow drift to f42;
camera pushes into the sentence f42-72 (in-out); dive through to the wordmark f84-100, teal glow f96-110.
Usage: python3 build_s3.py out.json   (writes out.json and out.post.json)
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from shared import *  # noqa: F401,F403
import aejson as A

C = (990.0, 442.65)                  # s3-1 card centre (card 1140 x 455.3 at 420, 215)
SMALL_C = (1386.0, 540.5)            # s2-4 card centre (412 x 241 at 1180, 420)
S0 = (450.0, 569.0)                  # s3-1 sentence origin (left, baseline)
B = (150.0, 462.0)                   # s3-2 sentence origin
K_SENT = 150 / 38                    # sentence type 38 -> 150 px
DRIFT = 101.0                        # the slow hold drift, % (CARD scale after the grow)
GROW0 = 412 / 1140 * 100             # CARD scale at f0: the big card at the small card's width
DIVE = 230.0                         # CARD scale at the end of the dive
WM_BIG = 1180 / 455 * 100            # s3-3 wordmark scale
f = A.f


def loc(world, s=DRIFT / 100):
    """World point -> CARD-local point while CARD sits at C with scale s (anchor C)."""
    return [C[0] + (world[0] - C[0]) / s, C[1] + (world[1] - C[1]) / s]


def fade_by_dive(extra=""):
    return 'value * (1 - thisComp.layer("CARD").effect("Dive")("Slider") / 100)' + extra


def p_card():
    """s2-4 small answer card, 412 x 241: tile with the wordmark, LinqLabs, TOP MATCH (right-aligned)."""
    bg = shape_layer("Card", [group("Card", [rect(412, 241, 22), fill("WHITE")])], pos=(206, 120.5))
    tile = shape_layer("Tile", [group("Tile", [rect(380, 170, 14), gfill((-190, -85), (190, 85))])], pos=(206, 101),
                       effects=[tritone("WHITE", "#F5FCFB", "MINT")])
    wm = comp_layer("Wordmark", "P_Wordmark", (455, 178), (206, 101.5), scale=[170 / 455 * 100] * 2)
    name = text_layer("Name", "LinqLabs", A.F_BODY_B, 22, "NAVY", 16, 219)
    pill = comp_layer("Pill", "P_Pill", (200, 36), (396, 211.5), scale=[75, 75],
                      exprs={"anchor": 'var w = comp("P_Pill").layer("Label").sourceRectAtTime(time, false).width + 28; [w, 18]'})
    return ("P_Card", [bg, tile, wm, name, pill], 412, 241)


def s3():
    L = []
    L.append(shape_layer("BG", [group("BG", [rect(1920, 1080), fill("PAPER")])], pos=(960, 540)))
    # one light, carried through every pose: s2-4 glow -> s3-1 -> s3-2 -> s3-3
    g = lambda x, y, w, h: ([x + w / 2, y + h / 2], [w / 10, h / 10])
    g24, g31, g32, g33 = g(980, 330, 700, 520), g(250, 120, 1400, 900), g(-200, 300, 1400, 800), g(260, 200, 1400, 700)
    L.append(comp_layer("Glow", "P_Glow", (1000, 1000), g24[0],
                        scale=K([(0, g24[1]), (f(18), g31[1], 'o'), (f(42), g31[1]), (f(72), g32[1]), (f(84), g32[1]), (f(100), g33[1])]),
                        op=K([(0, 35), (f(18), 26, 'o'), (f(42), 26), (f(72), 24), (f(84), 24), (f(100), 30)])))
    L[-1]["transformGroup"]["properties"][1] = A._prop("ADBE Position", K([(0, g24[0]), (f(18), g31[0], 'o'), (f(42), g31[0]),
                                                                          (f(72), g32[0]), (f(84), g32[0]), (f(100), g33[0])]), "ThreeD_SPATIAL")

    # CARD: the whole answer. Grows from the s2-4 card, drifts, then dives (scale about the card centre).
    L.append(null_layer("CARD", pos=K([(0, SMALL_C, 'o'), (f(18), C)]), scale=K([(0, [GROW0] * 2, 'o'), (f(18), [100, 100], 'lin'),
                                                                                 (f(42), [DRIFT] * 2), (f(84), [DRIFT] * 2), (f(100), [DIVE] * 2)]),
                        effects=[slider("Dive", K([(0, 0), (f(84), 0), (f(92), 100)]))], exprs=None))
    L[-1]["transformGroup"]["properties"][0] = A._prop("ADBE Anchor Point", list(C) + [0], "ThreeD_SPATIAL")
    # PUSH: the camera push onto the sentence. Maps S0 to B with total scale K_SENT (CARD x PUSH).
    s = DRIFT / 100
    L.append(null_layer("PUSH", pos=K([(0, list(S0)), (f(42), list(S0)), (f(72), loc(B))]),
                        scale=K([(0, [100, 100]), (f(42), [100, 100]), (f(72), [K_SENT / s * 100] * 2)]), parent="CARD"))
    L[-1]["transformGroup"]["properties"][0] = A._prop("ADBE Anchor Point", list(S0) + [0], "ThreeD_SPATIAL")

    card_fade = K([(0, 0), (f(8), 100), (f(48), 100), (f(66), 0)])
    L.append(shape_layer("Card", [group("Card", [rect(1140, 455.3, 34), fill("WHITE")])], pos=C, op=card_fade, parent="PUSH",
                         effects=[shadow("NAVY", 0.14, 30, 90)]))
    L.append(shape_layer("Thumb", [group("Tile", [rect(362, 252, 22), gfill((-181, -126), (181, 126))])], pos=(631, 371), op=card_fade,
                         parent="PUSH", effects=[tritone("WHITE", "#F5FCFB", "MINT")]))
    L.append(shape_layer("Thumb line", [group("Line", [rect(361, 251, 21.5), stroke("CARD_LINE", 1)])], pos=(631, 371), op=card_fade,
                         parent="PUSH"))
    L.append(comp_layer("Wordmark small", "P_Wordmark", (455, 178), (631, 371), scale=[250 / 455 * 100] * 2, op=card_fade, parent="PUSH"))
    L[-1]["_collapse"] = True   # vector, not a 455 px raster scaled up (the dive takes it to 230 %)
    L.append(text_layer("Name", "LinqLabs", A.F_BODY_B, 52, "NAVY", 846, 365.5, op=card_fade, parent="PUSH"))
    L.append(comp_layer("Pill", "P_Pill", (200, 36), (1082, 348.5), anchor=[0, 18], op=card_fade, parent="PUSH",
                        exprs={"pos": 'var n = thisComp.layer("Name"); var r = n.sourceRectAtTime(time, false); '
                                      '[n.transform.position[0] + r.left + r.width + 16, value[1]]'}))
    # the s2-4 card the answer grows out of (crossfades away in the first 8 frames)
    L.append(comp_layer("Small card", "P_Card", (412, 241), list(C), scale=[100 / (GROW0 / 100)] * 2, parent="CARD",
                        op=K([(0, 100), (f(5), 0)]), effects=[shadow("NAVY", 0.16, 18, 50)]))

    # the studio line: 26 px GREY in the card -> 60 px GREY_LL at 55 % (s3-2)
    st_b = loc((160, 227))
    L.append(text_layer("Studio", "Design and build studio", A.F_BODY, 26, "GREY", K([(0, [846, 417.5]), (f(42), [846, 417.5]), (f(72), st_b)]),
                        None, scale=K([(0, [100, 100]), (f(42), [100, 100]), (f(72), [60 / 26 / s * 100] * 2)]),
                        op=K([(0, 0), (f(8), 100), (f(42), 100), (f(72), 55)]), parent="CARD",
                        effects=[fx("ADBE Fill", "Colour", {"ADBE Fill-0002": K([(0, col("GREY")), (f(42), col("GREY")), (f(72), col("GREY_LL"))])})],
                        exprs={"op": fade_by_dive()}))
    # the sentence: two lines that start inline and stack (Stack slider), the second half in the gradient
    L.append(text_layer("Meet", "Meet LinqLabs,", A.F_BODY_B, 38, "NAVY", K([(0, list(S0)), (f(42), list(S0)), (f(72), loc(B))]), None,
                        scale=K([(0, [100, 100]), (f(42), [100, 100]), (f(72), [K_SENT / s * 100] * 2)]),
                        op=K([(0, 0), (f(8), 100)]), parent="CARD",
                        effects=[slider("Stack", K([(0, 0), (f(42), 0), (f(72), 100)]))], exprs={"op": fade_by_dive()}))
    line2 = (627 - 462) / K_SENT            # second line's baseline offset, in 38 px units
    L.append(text_layer("Grad text", "your design and build studio.", A.F_BODY_B, 38, "NAVY", 0, 0, parent="Meet", enabled=False,
                        exprs={"pos": 'var m = thisComp.layer("Meet"); var s = m.effect("Stack")("Slider") / 100; '
                                      'var w = m.sourceRectAtTime(time, false); var inl = w.left + w.width + 0.278 * 38; '
                                      f'[ease(s, 0.35, 1, inl, 0), ease(s, 0, 0.6, 0, {line2:.2f})]'}))
    # the gradient itself: a greyscale ramp over the text box, recoloured by CTRL Look, matted by the text
    L.append(shape_layer("Grad fill", [group("Ramp", [rect(600, 60, 0, expr={
        "size": 'var r = thisComp.layer("Grad text").sourceRectAtTime(time, false); [r.width + 8, r.height + 8]',
        "pos": 'var r = thisComp.layer("Grad text").sourceRectAtTime(time, false); [r.left + r.width / 2, r.top + r.height / 2]'}),
        gfill((0, 0), (0, 0))])], parent="Grad text", matte=("Grad text", "alpha"), op=K([(0, 0), (f(8), 100)]),
        effects=[tritone("#8FEFE8", "TEAL", "TEAL_D", link=True)],
        exprs={"op": fade_by_dive()}))
    # the ramp runs white (start) at the right end to black (end) at the left: 95deg ~ horizontal, R3 look
    ramp = L[-1]["contentsGroup"]["groups"][0]["groups"][0]["groups"][1]["properties"]
    ramp[1]["expression"] = 'var r = thisComp.layer("Grad text").sourceRectAtTime(time, false); [r.left + r.width, 0]'
    ramp[2]["expression"] = 'var r = thisComp.layer("Grad text").sourceRectAtTime(time, false); [r.left, 0]'
    # answer actions: 30 px at 60 px pitch -> 64 px at 128 px pitch (s3-2)
    icons_b = loc((160, 760))
    L.append(null_layer("ICONS", pos=K([(0, [450, 610.3]), (f(42), [450, 610.3]), (f(72), icons_b)]),
                        scale=K([(0, [100, 100]), (f(42), [100, 100]), (f(72), [64 / 30 / s * 100] * 2)]), parent="CARD"))
    L[-1]["transformGroup"]["properties"][0] = A._prop("ADBE Anchor Point", [450, 610.3, 0], "ThreeD_SPATIAL")
    for i, n in enumerate(("copy", "share", "up", "down", "more")):
        L.append(icon_inst(f"Icon {n}", n, 30, 450 + 60 * i, 610.3, parent="ICONS", op=K([(0, 0), (f(8), 100)]), exprs={"op": fade_by_dive()}))

    # s3-3: the mark fills the frame; its teal stroke lights up (glow copy added in post, under it)
    L.append(comp_layer("Wordmark", "P_Wordmark", (455, 178), (960, 540), scale=K([(0, [140, 140]), (f(84), [140, 140]), (f(100), [WM_BIG] * 2)]),
                        op=K([(0, 0), (f(88), 0), (f(98), 100)])))
    # collapsed: a precomp scaled to 259 % otherwise renders as an upscaled 455 px raster (soft edges; it also
    # made the S3 -> S3b cut pop against S3b's vector copies, 0.5 % of pixels > 24/255 until collapsed)
    L[-1]["_collapse"] = True
    markers = [(0, "s3-1"), (1.4, "s3-2"), (2.8, "s3-3")]
    return L, markers


if __name__ == "__main__":
    out = sys.argv[1]
    d = Doc()
    name, layers, w, h = p_card()
    d.comp(name, layers, w, h, dur=58.6)
    layers, markers = s3()
    d.comp("S3_Reveal", layers, 1920, 1080, dur=4.0, markers=markers)
    # post: the teal glow on the big mark (the importer cannot reference P_Wordmark's inner layers)
    top_first = [L["name"] for L in reversed(layers)]
    wm_idx = top_first.index("Wordmark") + 1
    d.post += [
        {"operation": "layer.copy_to_comp", "args": {"comp": "P_Wordmark", "layer": "Teal", "targetComp": "S3_Reveal"}},
        {"operation": "layer.set_props", "args": {"comp": "S3_Reveal", "layer": 1, "props": {"name": "Wordmark glow"}}},
        {"operation": "layer.move", "args": {"comp": "S3_Reveal", "layer": "Wordmark glow", "toIndex": wm_idx + 1}},
        {"operation": "layer.set_parent", "args": {"comp": "S3_Reveal", "layer": "Wordmark glow", "parentLayer": "Wordmark", "jump": True}},
        {"operation": "effect.add", "args": {"comp": "S3_Reveal", "layer": "Wordmark glow", "matchName": "ADBE Gaussian Blur 2", "name": "Bloom"}},
        {"operation": "effect.set_property", "args": {"comp": "S3_Reveal", "layer": "Wordmark glow", "effectIndex": 1, "property": ["Blurriness"], "value": 34}},
        {"operation": "keyframe.set_batch", "args": {"comp": "S3_Reveal", "layer": "Wordmark glow", "property": ["Transform", "Opacity"],
                                                     "times": [f(96), f(110)], "values": [0, 100]}},
    ]
    d.write(out)
    json.dump(d.post, open(out.replace(".json", ".post.json"), "w"), separators=(",", ":"))
    print(out, "post ops:", len(d.post))
