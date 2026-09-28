"""Shared precomps and drawing helpers for build 1 (BUILD-SPEC section 2).

Every look value that R3 covers reads CTRL Look in MAIN by expression, so the gradient/glow colours stay
three (plus one) values. Shadows live on the INSTANCE layers in the scenes, not inside the precomps (a
precomp clips at its own bounds).
"""
import os, sys
import svg2ae
sys.path.insert(0, os.path.dirname(__file__))
from aejson import *  # noqa: F401,F403
import aejson as A

GLOW_COL = A.LOOK.format("Glow Colour")
MID_LOW = '(comp("MAIN").layer("CTRL Look").effect("Grad Mid")("Color") + comp("MAIN").layer("CTRL Look").effect("Grad Low")("Color")) / 2'

# ---------------------------------------------------------------- icons (storyboard gen.py ico(), 24-unit viewBox)
ICONS = {
    "plus": [("p", "M12 5v14M5 12h14")],
    "mic": [("r", 9, 3, 6, 11, 3), ("p", "M5 11a7 7 0 0014 0M12 18v3")],
    "send": [("p", "M12 19V5M5 12l7-7 7 7")],
    "copy": [("r", 8, 8, 12, 12, 2), ("p", "M16 8V6a2 2 0 00-2-2H6a2 2 0 00-2 2v8a2 2 0 002 2h2")],
    "share": [("c", 18, 5, 2.5), ("c", 6, 12, 2.5), ("c", 18, 19, 2.5), ("p", "M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4")],
    "up": [("p", "M7 11v9H4v-9zM7 11l4-8a2 2 0 012 2v4h6a2 2 0 012 2.3l-1.3 7A2 2 0 0117.7 20H7")],
    "down": [("p", "M17 13V4h3v9zM17 13l-4 8a2 2 0 01-2-2v-4H5a2 2 0 01-2-2.3l1.3-7A2 2 0 016.3 4H17")],
    "more": [("c", 5, 12, 1.2), ("c", 12, 12, 1.2), ("c", 19, 12, 1.2)],
    "grid": [("r", 4, 4, 7, 7, 1.5), ("r", 13, 4, 7, 7, 1.5), ("r", 4, 13, 7, 7, 1.5), ("r", 13, 13, 7, 7, 1.5)],
    "type": [("p", "M5 7V5h14v2M12 5v14M9 19h6")],
}


def icon_layers(name, color="GREY", sw=2, prefix="", offset=(0, 0), scale=1.0):
    """The icon as shape layers, ONE primitive per layer: the importer overwrites a second path in the same
    shape group (it looks groups up by matchName before adding), so each subpath, rect and circle gets its
    own layer and its own stroke. Coordinates are the 24-unit viewBox, times `scale`, plus `offset`."""
    out, n = [], 0
    ox, oy = offset
    for el in ICONS[name]:
        prims = []
        if el[0] == "p":
            prims = [path(sp) for sp in svg2ae.convert(el[1], (ox, oy), scale)]
        elif el[0] == "r":
            _, rx, ry, w, h, r = el
            prims = [rect(w * scale, h * scale, r * scale, (ox + (rx + w / 2) * scale, oy + (ry + h / 2) * scale))]
        else:
            _, cx, cy, r = el
            prims = [ell(2 * r * scale, 2 * r * scale, (ox + cx * scale, oy + cy * scale))]
        for pr in prims:
            n += 1
            out.append(shape_layer(f"{prefix}{name} {n}", [group("G", [pr, stroke(color, sw * scale)])]))
    return out


def p_icon(name, sw=2, suffix=""):
    """Icon precomp, 24 x 24, GREY stroke. Instances: scale = size / 24 * 100 %, Collapse Transformations on
    (set in post) so the vectors stay crisp at any size; recolour with a Fill effect on the instance."""
    return (f"P_Icon_{name}{suffix}", icon_layers(name, "GREY", sw), 24, 24)


# ---------------------------------------------------------------- precomps
def p_glow():
    """Soft light, 1000x1000: exactly CSS radial-gradient(closest-side, colour, transparent). A radial
    greyscale ramp (white centre, black at the edge) becomes the alpha (Shift Channels: alpha <- luminance),
    then Fill paints it Glow Colour. Instance scale = (w/10, h/10) %, opacity = the storyboard opacity."""
    body = shape_layer("Light", [group("Disc", [ell(1000, 1000), gfill((0, 0), (500, 0), kind=2)])], pos=(500, 500),
                       effects=[fx("ADBE Shift Channels", "Alpha from luma", {"ADBE Shift Channels-0001": 5}),
                                fill_fx("TEAL", GLOW_COL)])
    return ("P_Glow", [body], 1000, 1000)


def p_threadhead():
    """The line's leading point for head_r = 20 (instance scale = head_r * 5 %). Halo r 60 (3 x head_r),
    a brighter inner light, and the white core r 8.4 (0.42 x head_r), after gen.py thread()."""
    def disc(name, d, colour_expr, op=100):
        return shape_layer(name, [group("Disc", [ell(d, d), gfill((0, 0), (d / 2, 0), kind=2)])], pos=(64, 64), op=op,
                           effects=[fx("ADBE Shift Channels", "Alpha from luma", {"ADBE Shift Channels-0001": 5}),
                                    fill_fx("TEAL", colour_expr)])
    halo = disc("Halo", 120, A.LOOK.format("Grad Mid"))
    inner = disc("Inner", 54, A.LOOK.format("Grad High"))
    core = shape_layer("Core", [group("Core", [ell(16.8, 16.8), fill("WHITE")])], pos=(64, 64))
    return ("P_ThreadHead", [halo, inner, core], 128, 128)


def p_orb():
    """The orb, 420 px (s2-1): CSS radial-gradient(circle at 35% 30%, #FFF 0, #9AF0EA 22%, TEAL 55%, TEAL_D 100%).
    Greyscale radial ramp from the 35%/30% point out to the farthest corner (401 px), recoloured by Tritone:
    white, Grad Mid, Grad Low."""
    orb = shape_layer("Orb", [group("Orb", [ell(420, 420), gfill((-63, -84), (338, -84), kind=2)])], pos=(210, 210),
                      effects=[fx("ADBE Tritone", "Look", {"ADBE Tritone-0001": col("WHITE"), "ADBE Tritone-0002": col("TEAL"),
                                                           "ADBE Tritone-0003": col("TEAL_D")},
                                  {"ADBE Tritone-0002": A.LOOK.format("Grad Mid"), "ADBE Tritone-0003": A.LOOK.format("Grad Low")})])
    return ("P_Orb", [orb], 420, 420)


def p_sendbutton():
    """Send button at 250 px (s1-3), comp 420 so the ring and its shadow fit. 135deg TEAL -> TEAL_D body,
    a teal ring (box-shadow spread 0.18 x size at 16 %), a white up arrow at 0.46 x size, stroke 2.6."""
    c = 210
    ring = shape_layer("Ring", [group("Ring", [ell(340, 340), fill("TEAL", 16, A.LOOK.format("Grad Mid"))])], pos=(c, c))
    body = shape_layer("Body", [group("Body", [ell(250, 250), gfill((-125, -125), (125, 125))])], pos=(c, c),
                       effects=[fx("ADBE Tritone", "Look", {"ADBE Tritone-0001": col("TEAL"), "ADBE Tritone-0002": col("#2EB2AA"),
                                                            "ADBE Tritone-0003": col("TEAL_D")},
                                   {"ADBE Tritone-0001": A.LOOK.format("Grad Mid"), "ADBE Tritone-0002": MID_LOW,
                                    "ADBE Tritone-0003": A.LOOK.format("Grad Low")}),
                                shadow("TEAL_D", 0.35, 30, 100)])
    a = 250 * 0.46
    arrow = icon_layers("send", "WHITE", 2.6, "Arrow ", (c - a / 2, c - a / 2), a / 24)
    return ("P_SendButton", [ring, body] + arrow, 420, 420)


def p_phone():
    """Device shell at 1080 wide (s1-1): INK frame 16 px, radius 0.17 w, notch pill 0.3 w x 0.085 w at 0.035 w
    from the top, screen white to MINT to #CFF3EF (white until 55 %). Tall (2200) so its bottom is always off
    frame. The screen UI lives in the scene (it types and changes); the drop shadow is on the instance."""
    W, H, b = 1080, 2200, 16
    r = round(W * 0.17)
    frame = shape_layer("Frame", [group("Frame", [rect(W, H, r), fill("INK")])], pos=(W / 2, H / 2))
    sy0, sy1 = b + (1100 - 2 * b) * 0.55, 1100 - b   # the storyboard screen gradient spans the visible 1100
    screen = shape_layer("Screen", [group("Screen", [rect(W - 2 * b, H - 2 * b, r - b), gfill((0, sy0 - H / 2), (0, sy1 - H / 2))])],
                         pos=(W / 2, H / 2),
                         effects=[fx("ADBE Tritone", "Screen", {"ADBE Tritone-0001": col("WHITE"), "ADBE Tritone-0002": col("MINT"),
                                                                "ADBE Tritone-0003": col("SCREEN_LO")})])
    notch = shape_layer("Notch", [group("Notch", [rect(round(W * 0.3), round(W * 0.085), round(W * 0.085) / 2), fill("INK")])],
                        pos=(W / 2, round(W * 0.035) + round(W * 0.085) / 2))
    return ("P_Phone", [frame, screen, notch], W, H)


def p_pill():
    """TOP MATCH pill at 16 px (s3-1): MINT, TEAL_DD bold text, tracking 0.05 em, padding 8/14. The pill
    fits its text by expression and keeps roundness = height / 2, so it stays round at any width.
    Left edge at x 0 of the comp; s2-4 uses it at 75 %."""
    txt = text_layer("Label", "TOP MATCH", A.F_BODY_B, 16, "TEAL_DD", 14, 23.5, tracking_px=0.8)
    bg = shape_layer("Pill", [group("Pill", [rect(126, 36, 18, expr={
        "size": 'var w = thisComp.layer("Label").sourceRectAtTime(time, false).width; [w + 28, 36]',
        "pos": 'var w = thisComp.layer("Label").sourceRectAtTime(time, false).width; [(w + 28) / 2, 18]',
        "r": 'content("Pill").content("Rect").size[1] / 2'}), fill("MINT")])])
    return ("P_Pill", [bg, txt], 200, 36)


ALL = [p_glow, p_threadhead, p_orb, p_sendbutton, p_phone, p_pill] + [
    (lambda n=n: p_icon(n)) for n in ("plus", "mic", "send", "copy", "share", "up", "down", "more", "grid", "type")]


def icon_inst(name, icon, size, x, y, color=None, op=None, **kw):
    """Instance of P_Icon_<icon>: top-left (x, y), `size` px. color recolours it with a Fill effect.
    Collapse Transformations is switched on in post (see Doc.collapse)."""
    eff = [fill_fx(color)] if color else []
    L = comp_layer(name, f"P_Icon_{icon}", (24, 24), (x + size / 2, y + size / 2), scale=[size / 24 * 100] * 2, op=op,
                   effects=eff + list(kw.pop("effects", [])), **kw)
    L["_collapse"] = True
    return L


def glow(name, x, y, w, h, op, **kw):
    """Instance of P_Glow over the storyboard glow box (x, y, w, h) at opacity op (0-1)."""
    return comp_layer(name, "P_Glow", (1000, 1000), (x + w / 2, y + h / 2), scale=[w / 10, h / 10], op=op * 100, **kw)


THREAD_HI = A.LOOK.format("Thread High")
THREAD_MID = f'({A.LOOK.format("Grad Low")} + {THREAD_HI}) / 2'
FADE = 0.55                     # gen.py thread(): opacity 0.15 -> 1 and colour flat TEAL_D over the first 55 %


def bbox(sub):
    """Tight bounding box of one converted subpath (the curve, not its control points), as SVG's
    objectBoundingBox uses for the thread gradient."""
    V, I, O = sub["vertices"], sub["inTangents"], sub["outTangents"]
    n = len(V) if sub["closed"] else len(V) - 1
    xs, ys = [], []
    for i in range(n):
        j = (i + 1) % len(V)
        p0, p3 = V[i], V[j]
        p1, p2 = (V[i][0] + O[i][0], V[i][1] + O[i][1]), (V[j][0] + I[j][0], V[j][1] + I[j][1])
        for k in range(101):
            t = k / 100
            a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            xs.append(a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0])
            ys.append(a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1])
    return min(xs), min(ys), max(xs), max(ys)


def thread(name, d, width, draw, head_r=None, op=1.0, parent=None):
    """The one line, after gen.py thread(). Returns layers bottom-first: [line, fade, head].

    Line: the SVG path at storyboard coordinates, Trim Paths End = draw (0-100, or a K), round caps, and a
    greyscale gradient stroke across the path's bounding box: black (TEAL_D) up to 55 % of its width, rising to
    white (Thread High) at the right edge; the gradient clamps outside its two points, so the flat first 55 %
    needs no Levels. Tritone: Shadows Grad Low, Midtones the mean, Highlights Thread High (all CTRL Look, R3).
    Fade: gen.py's stop-opacity 0.15 -> 1 over the same 55 %. Gradient opacity stops are not scriptable, so a
    full-frame solid carries a Gradient Ramp (grey 0.15 at the box's left edge to white at 55 %) and is the
    line's LUMA matte (set in post). Head: P_ThreadHead riding the trim end (pointOnPath), hidden at draw 0.
    Line and head share `parent` and the line's transform is identity, so the path point is already in the
    head's parent space (no toComp: that would drop the camera's scale on a parented head)."""
    subs = svg2ae.convert(d)
    assert len(subs) == 1, f"{name}: {len(subs)} subpaths; the importer keeps one path per group"
    x0, y0, x1, y1 = bbox(subs[0])
    cy, xf = (y0 + y1) / 2, x0 + FADE * (x1 - x0)
    line = shape_layer(name, [group("Line", [path(subs[0]), trim(0, draw),
                                             gstroke((x1, cy), (xf, cy), width)])],
                       op=op * 100, parent=parent, matte=(f"{name} fade", "luma"),
                       effects=[fx("ADBE Tritone", "Look", {"ADBE Tritone-0001": col("HI"), "ADBE Tritone-0002": col("#4EB9B2"),
                                                            "ADBE Tritone-0003": col("TEAL_D")},
                                   {"ADBE Tritone-0001": THREAD_HI, "ADBE Tritone-0002": THREAD_MID,
                                    "ADBE Tritone-0003": A.LOOK.format("Grad Low")})])
    ramp = A._grp("ADBE Ramp", [A._prop("ADBE Ramp-0001", [x0, cy], "TwoD_SPATIAL"), A._prop("ADBE Ramp-0002", [0.15, 0.15, 0.15, 1], "COLOR"),
                                A._prop("ADBE Ramp-0003", [xf, cy], "TwoD_SPATIAL"), A._prop("ADBE Ramp-0004", [1, 1, 1, 1], "COLOR"),
                                A._prop("ADBE Ramp-0005", 1)], name="Fade")
    fade = A._layer("AVLayer", f"{name} fade", A._tf((960, 540), (960, 540)), [ramp], parent=parent, enabled=False)
    fade["_source"] = ("solid", "__fade__", 1920, 1080, "#FFFFFF")
    out = [line, fade]
    if head_r:
        ex = (f'var L = thisComp.layer("{name}"); var g = L.content("Line"); '
              'g.content("Path").path.pointOnPath(g.content("Trim Paths").end / 100)')
        out.append(comp_layer(f"{name} head", "P_ThreadHead", (128, 128), (x1, cy), scale=[head_r * 5] * 2, parent=parent,
                              exprs={"pos": ex, "op": f'thisComp.layer("{name}").content("Line").content("Trim Paths").end > 0 ? value : 0'}))
    return out


if __name__ == "__main__":
    d = Doc()
    only = sys.argv[2:] if len(sys.argv) > 2 else None
    for fn in ALL:
        name, layers, w, h = fn()
        if only and name not in only:
            continue
        d.comp(name, layers, w, h, dur=58.6, bg="PAPER")
    print(d.write(sys.argv[1]))
    json.dump(d.post, open(sys.argv[1].replace(".json", ".post.json"), "w"))
    print("post ops:", len(d.post))
