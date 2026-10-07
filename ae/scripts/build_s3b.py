"""S3b What we do, 0:12.0 to 0:22.5 (local 0 to 10.5 s, f 0 to 315), BUILD-SPEC section 3. Also builds
P_Browser (the s3b-5 RDAS browser card) and P_LensPoint (R2: the point that flies at the lens, isolated so the
alternative is one layer swap). Geometry from storyboard/measure/s3b-*.json and gen.py's path strings.

Beats (local frames) and the settled pose each still is taken at (start + 80 %):
  s3b-1 f0-54   (still f43)  mark leaves, its teal bar slides out; the line draws a phone        draw 72.7 %
  s3b-2 f54-96  (still f88)  the same line re-forms into a browser (8-vertex morph, never lifts)  loop closed
  s3b-3 f96-144 (still f134) browser -> ring; the tail draws out of the ring, head on its end
  s3b-4 f144-222(still f206) camera pulls back: the ring shrinks into a row of three drawings; one line joins them
  s3b-5 f222-279(still f268) the line pulls the RDAS browser toward camera (3D tilt -30/12 -> -14/5)
  s3b-6 f279-315(still f308) "to you."; the point flies to (1540, 540) as a 420 bloom, then at the lens
Usage: python3 build_s3b.py out.json   (writes out.json and out.post.json)
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from shared import *  # noqa: F401,F403
import aejson as A
import svg2ae
A.EASE_EXPR = True

f = A.f
B1, B2, B3, B4, B5, B6, END = 0, 54, 96, 144, 222, 279, 315
DUR = END / 30
PHONE_D = "M 1380 250 H 1560 A 60 60 0 0 1 1620 310 V 830 A 60 60 0 0 1 1560 890 H 1380 A 60 60 0 0 1 1320 830 V 310 A 60 60 0 0 1 1380 250 Z M 1440 285 H 1500"
BROWSER_D = "M 1150 330 H 1760 A 30 30 0 0 1 1790 360 V 780 A 30 30 0 0 1 1760 810 H 1150 A 30 30 0 0 1 1120 780 V 360 A 30 30 0 0 1 1150 330 Z M 1120 400 H 1790"
TAIL_D = "M 1650 700 L 1790 860"
RING_C, RING_R = (1560.0, 540.0), 190.0
LINE4_D = ("M -40 800 C 200 800, 280 700, 420 700 "
           "M 420 700 H 520 A 26 26 0 0 1 546 726 V 900 A 26 26 0 0 1 520 926 H 420 A 26 26 0 0 1 394 900 V 726 A 26 26 0 0 1 420 700 "
           "M 546 800 C 640 800, 700 760, 780 760 "
           "M 800 700 H 1060 A 16 16 0 0 1 1076 716 V 900 A 16 16 0 0 1 1060 916 H 800 A 16 16 0 0 1 784 900 V 716 A 16 16 0 0 1 800 700 Z M 784 740 H 1076 "
           "M 1076 800 C 1160 800, 1220 810, 1290 810 "
           "M 1290 810 a 96 96 0 1 0 192 0 a 96 96 0 1 0 -192 0 M 1440 890 L 1510 960 "
           "M 1482 810 C 1620 810, 1760 780, 1960 780")
LINE4_ROLES = ["C", "D", "C", "D", "D", "C", "R", "R", "C"]      # connector / drawing / ring (hands over from the morph)
S5_D = "M -40 980 C 400 980, 640 900, 880 760"
# gen.py .rnd tracking is -0.012 em (-0.02 on "you."); AE's faux bold adds 0.027 em of advance per glyph gap that
# Chrome's synthetic bold does not (measured on s3b-1/3/4: 33, 24, 48 px), so -0.039 lands the ink within 1 px
RND_TRACK = -0.039
# 2026-10-07 (card B): LinqLabs motion uses the LinqLabs tokens, never Arial Rounded (KingFizzy's ORCH, mailbox 15). The
# big captions, full stops and "you." are Atkinson Hyperlegible Bold, no faux bold, tracking -0.020 em, set in the live
# .aep with each stop moved by its word's measured change. A rebuild from here must re-measure dot_x for this face.
BIG_FONT, BIG_TRACK = A.F_BODY_B, -0.020


# ---------------------------------------------------------------- geometry
def sub_len(s, n=200):
    V, I, O = s["vertices"], s["inTangents"], s["outTangents"]
    segs = len(V) if s["closed"] else len(V) - 1
    L = 0
    for i in range(segs):
        j = (i + 1) % len(V)
        p = [V[i], (V[i][0] + O[i][0], V[i][1] + O[i][1]), (V[j][0] + I[j][0], V[j][1] + I[j][1]), V[j]]
        prev = p[0]
        for k in range(1, n + 1):
            t = k / n
            a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            q = (a * p[0][0] + b * p[1][0] + c * p[2][0] + e * p[3][0], a * p[0][1] + b * p[1][1] + c * p[2][1] + e * p[3][1])
            L += math.dist(prev, q)
            prev = q
    return L


def point_at(s, frac, n=400):
    """Point at an arc-length fraction of a subpath (to place the head where the storyboard drew it)."""
    V, I, O = s["vertices"], s["inTangents"], s["outTangents"]
    segs = len(V) if s["closed"] else len(V) - 1
    pts = []
    for i in range(segs):
        j = (i + 1) % len(V)
        p = [V[i], (V[i][0] + O[i][0], V[i][1] + O[i][1]), (V[j][0] + I[j][0], V[j][1] + I[j][1]), V[j]]
        for k in range(n):
            t = k / n
            a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            pts.append((a * p[0][0] + b * p[1][0] + c * p[2][0] + e * p[3][0], a * p[0][1] + b * p[1][1] + c * p[2][1] + e * p[3][1]))
    pts.append(tuple(V[0]) if s["closed"] else tuple(V[-1]))
    cum = [0]
    for a_, b_ in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.dist(a_, b_))
    target = frac * cum[-1]
    for k in range(1, len(cum)):
        if cum[k] >= target:
            return pts[k]
    return pts[-1]


def frac_of(s, pt, n=400):
    """Arc-length fraction of the point on subpath s nearest to pt."""
    best, bf = 1e9, 0
    for k in range(0, 1001):
        q = point_at(s, k / 1000, 60)
        d = math.dist(q, pt)
        if d < best:
            best, bf = d, k / 1000
    return bf


def ring_like(rect):
    """A closed 8-vertex circle whose vertices sit at the polar angles of the rect's vertices (about the rect's
    centre), so the browser -> ring morph moves every vertex straight out or in, and keeps the loop's direction."""
    V = rect["vertices"]
    cx, cy = sum(v[0] for v in V) / len(V), sum(v[1] for v in V) / len(V)
    ang = [math.atan2(v[1] - cy, v[0] - cx) for v in V]
    verts, ins, outs = [], [], []
    for i, a in enumerate(ang):
        a0, a1 = ang[i - 1], ang[(i + 1) % len(ang)]
        d_in, d_out = (a - a0) % (2 * math.pi), (a1 - a) % (2 * math.pi)
        h_in, h_out = 4 / 3 * math.tan(d_in / 4) * RING_R, 4 / 3 * math.tan(d_out / 4) * RING_R
        tx, ty = -math.sin(a), math.cos(a)
        verts.append([RING_C[0] + RING_R * math.cos(a), RING_C[1] + RING_R * math.sin(a)])
        outs.append([tx * h_out, ty * h_out])
        ins.append([-tx * h_in, -ty * h_in])
    return {"closed": True, "vertices": verts, "inTangents": ins, "outTangents": outs}, [math.degrees(a) for a in ang]


def box_of(subs):
    bs = [bbox(s) for s in subs]
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)


def grad_pts(box):
    x0, y0, x1, y1 = box
    cy = (y0 + y1) / 2
    return (x1, cy), (x0 + FADE * (x1 - x0), cy), (x0, cy)     # stroke start (white), stroke end (black) = ramp end, ramp start


def look_fx():
    return fx("ADBE Tritone", "Look", {"ADBE Tritone-0001": col("HI"), "ADBE Tritone-0002": col("#4EB9B2"), "ADBE Tritone-0003": col("TEAL_D")},
              {"ADBE Tritone-0001": THREAD_HI, "ADBE Tritone-0002": THREAD_MID, "ADBE Tritone-0003": A.LOOK.format("Grad Low")})


def trim_x(end, offset=0, end_expr=None):
    return A._grp("ADBE Vector Filter - Trim", [A._prop("ADBE Vector Trim Start", 0), A._prop("ADBE Vector Trim End", end, "OneD", end_expr),
                                                A._prop("ADBE Vector Trim Offset", offset)], name="Trim Paths")


def line_layer(name, shape, trim_g, gs, ge, width, parent=None, matte=None, op=None):
    """One stroked subpath with the calibrated thread look. shape, gs, ge and width may be K."""
    return shape_layer(name, [group("Line", [path(shape), trim_g, gstroke(gs, ge, width)])], op=op, parent=parent,
                       matte=(matte, "luma") if matte else None, effects=[look_fx()])


def fade_layer(name, rs, re, parent=None, cover=None):
    """The luma matte carrying the thread's opacity ramp. `cover` = (cx, cy, w, h) in the parent's space: the solid
    must cover every pixel the line can reach, since luma outside it is 0 (a 1920 solid under CAM at 50.5 % clipped
    s3b-4 to the middle 970 px). Ramp points are in the solid's own space, so they are shifted by its offset."""
    cx, cy, w, h = cover or (960, 540, 1920, 1080)
    sh = lambda p: p if isinstance(p, K) else [p[0] - cx + w / 2, p[1] - cy + h / 2]
    ramp = A._grp("ADBE Ramp", [A._prop("ADBE Ramp-0001", sh(rs), "TwoD_SPATIAL"), A._prop("ADBE Ramp-0002", [0.15, 0.15, 0.15, 1], "COLOR"),
                                A._prop("ADBE Ramp-0003", sh(re), "TwoD_SPATIAL"), A._prop("ADBE Ramp-0004", [1, 1, 1, 1], "COLOR"),
                                A._prop("ADBE Ramp-0005", 1)], name="Fade")
    L = A._layer("AVLayer", name, A._tf((cx, cy), (w / 2, h / 2)), [ramp], parent=parent, enabled=False)
    L["_source"] = ("solid", f"__fade_{w:.0f}x{h:.0f}__", round(w), round(h), "#FFFFFF")
    return L


def grad_text(name, text, font, size, x, base, tracking_px, op, rise=None, parent=None):
    """Text in the R3 gradient: a Gradient Ramp over its own box (black left, white right), Tritone to CTRL Look.
    The ramp's points are read in comp space on a text layer, so the layer-space box goes through toComp (without it
    the gradient ran ~90 px ahead of the storyboard; with it, within 9/255)."""
    ramp = A._grp("ADBE Ramp", [A._prop("ADBE Ramp-0001", [0, 0], "TwoD_SPATIAL", 'var r = sourceRectAtTime(time, false); toComp([r.left, r.top + r.height / 2])'),
                                A._prop("ADBE Ramp-0002", [0, 0, 0, 1], "COLOR"),
                                A._prop("ADBE Ramp-0003", [100, 0], "TwoD_SPATIAL", 'var r = sourceRectAtTime(time, false); toComp([r.left + r.width, r.top + r.height / 2])'),
                                A._prop("ADBE Ramp-0004", [1, 1, 1, 1], "COLOR"), A._prop("ADBE Ramp-0005", 1)], name="Ramp")
    return text_layer(name, text, font, size, "NAVY", rise if rise is not None else x, base if rise is None else None, tracking_px=tracking_px,
                      op=op, parent=parent, effects=[ramp, tritone("#8FEFE8", "TEAL", "TEAL_D", link=True)])


# ---------------------------------------------------------------- captions
def beat_keys(t_in, t_out):
    """Opacity and the 20 px rise: in over 6 f (ease out) from t_in; out over the 4 f BEFORE t_out, so a beat's
    caption is gone when the next one starts (None = holds). Overlapping them read as a double exposure (f225)."""
    op = [(f(t_in), 0, 'o'), (f(t_in + 6), 100)]
    if t_out is not None:
        op += [(f(t_out - 4), 100, 'i'), (f(t_out), 0)]
    return K(op)


def rise(x, base, t_in):
    return K([(f(t_in), [x, base + 20], 'o'), (f(t_in + 6), [x, base])])


def caption(tag, t_in, t_out, small, small_base, bigs, big_base, big_size, dot_x=None):
    L = [text_layer(f"{tag} small", small, A.F_BODY, 56, "GREY", rise(150, small_base, t_in), None, op=beat_keys(t_in, t_out))]
    lh = big_size * 1.02
    for i, b in enumerate(bigs):
        L.append(text_layer(f"{tag} big{i + 1}" if len(bigs) > 1 else f"{tag} big", b, BIG_FONT, big_size, "NAVY",
                            rise(150, big_base + i * lh, t_in), None, tracking_px=BIG_TRACK * big_size, op=beat_keys(t_in, t_out)))
    if dot_x is not None:
        L.append(grad_text(f"{tag} dot", ".", BIG_FONT, big_size, dot_x, big_base, -0.012 * big_size, beat_keys(t_in, t_out),
                           rise=rise(dot_x, big_base, t_in)))
    return L


# ---------------------------------------------------------------- precomps
def p_browser():
    """The s3b-5 card, 1000 x 625 (gen.py browser(): radius 0.018 w, bar 0.06 h, dots, url pill, RDAS shot cover/top).
    Everything inside is alpha-matted by Clip, the card's rounded rect (CSS overflow:hidden)."""
    W, H, bar = 1000, 625, 37.5
    r = round(W * 0.018)
    card = lambda n, en=True: shape_layer(n, [group("Card", [rect(W, H, r), fill("WHITE")])], pos=(W / 2, H / 2), enabled=en)
    shot = footage_layer("Shot", os.path.abspath(os.path.join(os.path.dirname(__file__), "../../storyboard/opening-scenes/rdas.jpg")),
                         (1440, 900), (W / 2, bar + 1440 * (W / 1440) * 900 / 1440 / 2), scale=[W / 1440 * 100] * 2, matte=("Clip", "alpha"))
    barl = shape_layer("Bar", [group("Bar", [rect(W, bar), fill("#EDF2F5")])], pos=(W / 2, bar / 2), matte=("Clip", "alpha"))
    dots = [shape_layer(f"Dot {i + 1}", [group("Dot", [ell(bar * 0.3, bar * 0.3), fill("#C6D3DB")])],
                        pos=(bar * 0.45 + bar * 0.15 + i * (bar * 0.3 + bar * 0.22), bar / 2)) for i in range(3)]
    x0 = bar * 0.45 + 3 * bar * 0.3 + 2 * bar * 0.22 + bar * 0.5
    x1 = W - bar * 0.45
    pill = shape_layer("URL pill", [group("Pill", [rect(x1 - x0, bar * 0.52, bar * 0.26), fill("WHITE")])], pos=((x0 + x1) / 2, bar / 2))
    url = text_layer("URL", "rdasmarketplace.com", A.F_BODY, round(bar * 0.3), "GREY_L", x0 + bar * 0.4, bar / 2 + 3.9)
    return ("P_Browser", [card("Body"), shot, barl] + dots + [pill, url, card("Clip", False)], W, H)


def p_cardtilt():
    """The s3b-5 tilt, 1920 x 1080, card centred so the camera's axis is the CSS perspective origin (the card's
    centre); the scene places this comp with the card centre at (1360, 562.5). Keys are in S3b local time."""
    card = comp_layer("Card", "P_Browser", (1000, 625), K([(f(B5), [960, 540, 700], 'o'), (f(268), [960, 540, 0])]),
                      # CSS rotateX(5deg) rotateY(-14deg) (from X 12 / Y -30): AE's z points away from the viewer, CSS's
                      # toward it, so both signs flip (seen: -14 in AE turned the wrong edge toward camera)
                      rx=K([(f(B5), -12, 'o'), (f(268), -5)]), ry=K([(f(B5), 30, 'o'), (f(268), 14)]), three_d=True,
                      effects=[shadow("#000000", 0.5, 50, 120)])
    return ("P_CardTilt", [card], 1920, 1080)


def p_lenspoint():
    """R2, 420 x 420: gen.py s3b-6 bloom, radial-gradient(circle, #FFF 0, #C9FAF6 18 %, TEAL 45 %, transparent 72 %).
    Percentages are of the farthest corner (297 px), clipped to the 420 circle. Colour: a radial ramp over the first
    45 % (white -> black), Tritone white / #C9FAF6 / Grad Mid. Alpha: a radial ramp over 72 % through Levels (input
    white 0.375), so it holds 1 to 45 % and falls to 0 at 72 %;
    it is the colour layer's luma matte."""
    c, fc = 210, 210 * 2 ** 0.5        # CSS radial-gradient(circle) runs to the farthest corner, not the edge
    colour = shape_layer("Colour", [group("Disc", [ell(420, 420), gfill((0, 0), (0.45 * fc, 0), kind=2)])], pos=(c, c),
                         matte=("Alpha", "luma"),
                         effects=[fx("ADBE Tritone", "Look", {"ADBE Tritone-0001": col("WHITE"), "ADBE Tritone-0002": col("#C9FAF6"),
                                                              "ADBE Tritone-0003": col("TEAL")}, {"ADBE Tritone-0003": A.LOOK.format("Grad Mid")})])
    alpha = shape_layer("Alpha", [group("Disc", [ell(420, 420), gfill((0, 0), (0.72 * fc, 0), kind=2)])], pos=(c, c), enabled=False,
                        effects=[fx("ADBE Easy Levels2", "Hold", {"ADBE Easy Levels2-0004": round(1 - 0.45 / 0.72, 4)})])
    return ("P_LensPoint", [colour, alpha], 420, 420)


# ---------------------------------------------------------------- the scene
def s3b():
    L = [shape_layer("BG", [group("BG", [rect(1920, 1080), fill("PAPER")])], pos=(960, 540))]

    # the light, one layer, pose per beat (s3-3's glow at f0)
    g = lambda x, y, w, h: ([x + w / 2, y + h / 2], [w / 10, h / 10])
    poses = [(0, g(260, 200, 1400, 700), 30), (10, g(1100, 180, 800, 800), 22), (B2, g(1100, 180, 800, 800), 22),
             (B2 + 14, g(1000, 180, 900, 800), 22), (B3, g(1000, 180, 900, 800), 22), (B3 + 14, g(1150, 180, 800, 800), 22),
             (B4, g(1150, 180, 800, 800), 22), (B4 + 26, g(600, 560, 1200, 600), 20), (B5, g(600, 560, 1200, 600), 20),
             (B5 + 20, g(700, 200, 1300, 900), 24), (B6, g(700, 200, 1300, 900), 24), (B6 + 17, g(620, 180, 1100, 900), 38)]
    L.append(comp_layer("Glow", "P_Glow", (1000, 1000), poses[0][1][0], scale=K([(f(t), p[1]) for t, p, _ in poses]),
                        op=K([(f(t), o) for t, _, o in poses])))
    L[-1]["transformGroup"]["properties"][1] = A._prop("ADBE Position", K([(f(t), p[0]) for t, p, _ in poses]), "ThreeD_SPATIAL")

    # s3b-1 opening: the s3-3 mark (P_Wordmark's layers are copied in post and parented here)
    L.append(null_layer("MARK", pos=(960, 540), scale=K([(0, [1180 / 455 * 100] * 2), (f(12), [1180 / 455 * 100 * 0.92] * 2, 'lin')])))
    L[-1]["transformGroup"]["properties"][0] = A._prop("ADBE Anchor Point", [227.5, 89, 0], "ThreeD_SPATIAL")
    L.append(null_layer("TEALBAR", pos=K([(0, [50, 50], 'i'), (f(12), [50 + 190, 50 - 60])]), parent="MARK",
                        scale=K([(0, [100, 100], 'i'), (f(12), [45, 45])]),
                        effects=[slider("Fade", K([(0, 100, 'o'), (f(10), 0)])), slider("Letters", K([(0, 100, 'o'), (f(6), 0)]))]))

    # captions
    L += caption("S1", 8, B2, "We design", 379, ["products"], 555.6, 176, 894)
    L += caption("S2", B2, B3, "We build", 379, ["websites"], 555.6, 176, 887.1)
    L += caption("S3", B3, B4, "We shape", 379, ["brands"], 555.6, 176, 731.9)
    L += caption("S4", B4 + 6, B5, "One team,", 199, ["zero handoffs"], 352.6, 150, 1117.7)
    L += caption("S5", B5, B6, "we only hand off", 219, ["the finished", "product"], 353.6, 128)
    L.append(text_layer("S6 to", "to", A.F_BODY, 64, "GREY", rise(150, 361, B6 + 2), None, op=beat_keys(B6 + 2, None)))
    L.append(grad_text("S6 you", "you.", BIG_FONT, 380, 140, 690, BIG_TRACK * 380, beat_keys(B6 + 4, None), rise=rise(140, 690, B6 + 4)))

    # ---- the morphing drawing (s3b-1..3), all under CAM, which pulls back in s3b-4
    phone, notch = svg2ae.convert(PHONE_D)
    browser, bar = svg2ae.convert(BROWSER_D)
    ring, ring_angles = ring_like(browser)
    tail = svg2ae.convert(TAIL_D)[0]
    bx = [box_of([phone, notch]), box_of([browser, bar]), (RING_C[0] - RING_R, RING_C[1] - RING_R, 1790, 860)]
    gp = [grad_pts(b) for b in bx]
    sv = shape_value
    seq = lambda a, b, c: K([(0, a), (f(B2), a), (f(B2 + 14), b), (f(B3), b), (f(B3 + 14), c)])
    SCALE4 = 96 / RING_R
    L.append(null_layer("CAM", pos=K([(0, list(RING_C)), (f(B4), list(RING_C)), (f(B4 + 26), [1386, 810])]),
                        scale=K([(0, [100, 100]), (f(B4), [100, 100]), (f(B4 + 26), [SCALE4 * 100] * 2)]),
                        effects=[slider("Head on tail", K([(0, 0, 'hold'), (f(B3 + 14), 1, 'hold')]))]))
    L[-1]["transformGroup"]["properties"][0] = A._prop("ADBE Anchor Point", list(RING_C) + [0], "ThreeD_SPATIAL")
    width = K([(0, 7), (f(B4), 7), (f(B4 + 26), 6 / SCALE4)])
    # outline: phone draws to the storyboard head (1320, 700), closes, then Trim Offset carries the head on round
    # the loop: to (1790, 690) on the browser, then to the tail's root on the ring
    head1 = frac_of(phone, (1320, 700)) * 100
    off_b = frac_of(browser, (1790, 690)) * 360
    off_r = frac_of(ring, (1650, 700)) * 360
    off_r = off_r if off_r > off_b else off_r + 360
    out_trim = trim_x(K([(f(8), 0, 'lin'), (f(43), head1, 'lin'), (f(60), 100)]),
                      K([(0, 0), (f(60), 0, 'lin'), (f(88), off_b, 'o'), (f(B3 + 14), off_r)]))
    L.append(line_layer("Draw outline", K([(0, sv(phone)), (f(B2), sv(phone)), (f(B2 + 14), sv(browser)), (f(B3), sv(browser)),
                                          (f(B3 + 14), sv(ring))]), out_trim,
                        seq(*[p[0] for p in gp]), seq(*[p[1] for p in gp]), width, parent="CAM", matte="Draw fade",
                        op=K([(0, 100), (f(B4 + 16), 100), (f(B4 + 26), 0)])))
    det_trim = trim_x(K([(f(14), 0), (f(24), 100), (f(B3), 100), (f(B3 + 8), 0, 'lin'), (f(B3 + 14), 0), (f(B3 + 32), 100)]))
    L.append(line_layer("Draw detail", K([(0, sv(notch)), (f(B2), sv(notch)), (f(B2 + 14), sv(bar)), (f(B3), sv(bar)), (f(B3 + 14), sv(tail))]),
                        det_trim, seq(*[p[0] for p in gp]), seq(*[p[1] for p in gp]), width, parent="CAM", matte="Draw fade",
                        op=K([(0, 100), (f(B4 + 16), 100), (f(B4 + 26), 0)])))
    L.append(fade_layer("Draw fade", seq(*[p[2] for p in gp]), seq(*[p[1] for p in gp]), parent="CAM"))
    head_ex = ('var cam = thisComp.layer("CAM"); var onTail = cam.effect("Head on tail")("Slider") > 0.5; '
               'var g = thisComp.layer(onTail ? "Draw detail" : "Draw outline").content("Line"); var t = g.content("Trim Paths"); '
               'var p = onTail ? t.end : (t.end + t.offset / 3.6) % 100; if (p < 0) p += 100; g.content("Path").path.pointOnPath(p / 100)')
    L.append(comp_layer("Draw head", "P_ThreadHead", (128, 128), list(RING_C), scale=[90, 90], parent="CAM",
                        op=K([(f(8), 0), (f(12), 100), (f(B4 + 6), 100), (f(B4 + 14), 0)]), exprs={"pos": head_ex}))

    # ---- s3b-4: one line through the row of three (connectors draw left to right; drawings fade in; the ring and
    # its tail take over from the pulled-back morph)
    # CAM-local coordinates of the final (post pull-back) layout: p_local = anchor + (p - pos) / s
    subs4 = svg2ae.convert(LINE4_D, (RING_C[0] - 1386 / SCALE4, RING_C[1] - 810 / SCALE4), 1 / SCALE4)
    box4 = box_of(subs4)
    gs4, ge4, rs4 = grad_pts(box4)
    conn = [(i, sub_len(s)) for i, s in enumerate(subs4) if LINE4_ROLES[i] == "C"]
    tot = sum(l for _, l in conn)
    starts, acc = {}, 0
    for i, l in conn:
        starts[i] = acc
        acc += l
    last = conn[-1][0]
    to_cam = lambda p: (RING_C[0] + (p[0] - 1386) / SCALE4, RING_C[1] + (p[1] - 810) / SCALE4)
    d206 = (starts[last] + frac_of(subs4[last], to_cam((1900, 781))) * sub_len(subs4[last])) / tot
    speed = d206 / (206 - (B4 + 6))
    draw4 = K([(f(B4 + 6), 0, 'lin'), (f(206), d206, 'lin'), (f(B5 + 4), min(1, d206 + speed * (B5 + 4 - 206)))])
    L.append(null_layer("LINE4", effects=[slider("Draw", draw4)]))
    op_in = lambda a, b: K([(f(a), 0, 'o'), (f(b), 100), (f(B5 - 6), 100, 'i'), (f(B5), 0)])   # clear before the card lands
    for i, s in enumerate(subs4):
        role = LINE4_ROLES[i]
        nm = f"Line4 {i + 1}"
        if role == "C":
            ex = f'var D = thisComp.layer("LINE4").effect("Draw")("Slider"); clamp((D * {tot:.3f} - {starts[i]:.3f}) / {sub_len(s):.3f} * 100, 0, 100)'
            tg, op = trim_x(0, 0, ex), K([(f(B5 - 6), 100, 'i'), (f(B5), 0)])
        else:
            tg, op = trim_x(100), (op_in(B4 + 16, B4 + 26) if role == "R" else op_in(B4 + 4, B4 + 18))
        L.append(line_layer(nm, sv(s), tg, list(gs4), list(ge4), 6 / SCALE4, matte="Line4 fade", op=op, parent="CAM"))
    c4 = to_cam((960, 540))
    L.append(fade_layer("Line4 fade", list(rs4), list(ge4), parent="CAM", cover=(c4[0], c4[1], 2200 / SCALE4, 1300 / SCALE4)))
    names = ", ".join(f'"Line4 {i + 1}"' for i, _ in conn)
    lens = ", ".join(f"{l:.3f}" for _, l in conn)
    head4 = (f'var n = [{names}], l = [{lens}]; var s = thisComp.layer("LINE4").effect("Draw")("Slider") * {tot:.3f}; var p = [0, 0]; '
             'for (var i = 0; i < n.length; i++) { if (s <= l[i] || i == n.length - 1) { '
             'p = thisComp.layer(n[i]).content("Line").content("Path").path.pointOnPath(clamp(s / l[i], 0, 1)); break; } s -= l[i]; } p')
    L.append(comp_layer("Line4 head", "P_ThreadHead", (128, 128), [0, 800], scale=[90 / SCALE4] * 2, parent="CAM",
                        op=K([(f(B4 + 6), 0), (f(B4 + 14), 100), (f(B5 - 6), 100, 'i'), (f(B5), 0)]), exprs={"pos": head4}))

    # ---- s3b-5: the line pulls the RDAS card toward camera
    s5 = svg2ae.convert(S5_D)[0]
    gs5, ge5, rs5 = grad_pts(bbox(s5))
    L.append(line_layer("Line5", sv(s5), trim_x(K([(f(B5), 0, 'io'), (f(B5 + 26), 100)])), list(gs5), list(ge5), 6, matte="Line5 fade",
                        op=K([(f(B5), 90), (f(B6), 90, 'i'), (f(B6 + 8), 0)])))
    L.append(fade_layer("Line5 fade", list(rs5), list(ge5)))
    L.append(comp_layer("Browser", "P_CardTilt", (1920, 1080), [1360, 562.5],
                        op=K([(f(B5), 0, 'o'), (f(B5 + 10), 100), (f(B6), 100, 'i'), (f(B6 + 8), 0)])))

    # ---- s3b-6: R2, the point flies to the bloom's pose, then at the lens
    L.append(comp_layer("Lens point", "P_LensPoint", (420, 420), K([(f(B6), [880, 760], 'o'), (f(B6 + 17), [1540, 540])]),
                        scale=K([(f(B6), [20, 20], 'o'), (f(B6 + 17), [100, 100]), (f(308), [100, 100], 'i'), (f(END), [900, 900])]),
                        op=K([(f(B6), 0), (f(B6 + 3), 100)]),
                        effects=[blur(0, key=K([(f(308), 0, 'i'), (f(END), 40)]))]))
    markers = [(f(t), n) for t, n in ((B1, "s3b-1"), (B2, "s3b-2"), (B3, "s3b-3"), (B4, "s3b-4"), (B5, "s3b-5"), (B6, "s3b-6"))]
    return L, markers


if __name__ == "__main__":
    out = sys.argv[1]
    d = Doc()
    for fn in (p_browser, p_lenspoint, p_cardtilt):
        name, layers, w, h = fn()
        d.comp(name, layers, w, h, dur=DUR if name == "P_CardTilt" else 58.6, bg="PAPER")
    layers, markers = s3b()
    d.comp("S3b_WhatWeDo", layers, 1920, 1080, dur=DUR, markers=markers)
    C = "S3b_WhatWeDo"
    # post: the s3-3 mark's own layers, so the letters can leave while the teal bar slides out (the importer cannot
    # reference P_Wordmark's inner layers), plus the teal glow copy S3 ended on
    fade = 'thisComp.layer("TEALBAR").effect("Fade")("Slider")'
    for src, nm, par, ex, bl in (("Letters", "Mark letters", "MARK", 'thisComp.layer("TEALBAR").effect("Letters")("Slider")', False),
                                 ("Teal", "Mark teal glow", "TEALBAR", fade, True), ("Teal", "Mark teal", "TEALBAR", fade, False)):
        # rename by the copy's own name, never by index: inside one batch a copy does not land at index 1 (seen
        # 2026-09-28: three renames hit the wrong layers)
        d.post += [{"operation": "layer.copy_to_comp", "args": {"comp": "P_Wordmark", "layer": src, "targetComp": C}},
                   {"operation": "layer.set_props", "args": {"comp": C, "layer": src, "props": {"name": nm}}},
                   {"operation": "layer.set_parent", "args": {"comp": C, "layer": nm, "parentLayer": par, "jump": True}},
                   {"operation": "expression.set", "args": {"comp": C, "layer": nm, "property": ["Transform", "Opacity"], "expression": ex}}]
        if bl:
            d.post += [{"operation": "effect.add", "args": {"comp": C, "layer": nm, "matchName": "ADBE Gaussian Blur 2", "name": "Bloom"}},
                       {"operation": "effect.set_property", "args": {"comp": C, "layer": nm, "effectIndex": 1, "property": ["Blurriness"], "value": 34}}]
    d.post.append({"operation": "layer.move", "args": {"comp": C, "layer": "Mark teal glow", "toIndex": 3}})
    # P_Wordmark stacks Teal over Letters, and S3 put the glow under the whole mark: same order here, or the N's stem
    # jumps in front of the teal bar at the S3 -> S3b cut (seen at f360)
    d.post.append({"operation": "layer.move", "args": {"comp": C, "layer": "Mark letters", "toIndex": 2}})
    # gen.py .rnd sets font-weight 800 on Arial Rounded MT Bold, a one-weight face, so Chrome synthesises bold; AE's
    # faux bold is the same move (the importer does not carry it)
    for L in layers:
        if L.get("textGroup") and L["textGroup"]["properties"][0]["value"]["font"] == A.F_RND:
            d.post.append({"operation": "text.set_style", "args": {"comp": C, "layer": L["name"], "fauxBold": True}})
    # CSS perspective(2000px): zoom 2000 at distance 2000, so the card at z 0 keeps its size
    T = "P_CardTilt"
    d.post += [{"operation": "layer.create_camera", "args": {"comp": T, "name": "Card camera"}},
               {"operation": "property.set", "args": {"comp": T, "layer": "Card camera", "property": ["Camera Options", "Zoom"], "value": 2000}},
               {"operation": "property.set", "args": {"comp": T, "layer": "Card camera", "property": ["Transform", "Point of Interest"], "value": [960, 540, 0]}},
               {"operation": "property.set", "args": {"comp": T, "layer": "Card camera", "property": ["Transform", "Position"], "value": [960, 540, -2000]}}]
    d.write(out)
    json.dump(d.post, open(out.replace(".json", ".post.json"), "w"), separators=(",", ":"))
    print(out, "post ops:", len(d.post))
