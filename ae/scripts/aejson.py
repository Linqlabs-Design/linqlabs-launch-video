"""Build After Effects comps as an import document for the Higgsfield bridge (ae_project_import_json).

Why: the bridge has no eval, and passing hundreds of atomic ops through a chat turn is slow and costly.
The importer takes a whole comp tree from a file on disk. What it does NOT carry (checked in
fnf-after-effects-mcp/jsx/import.jsx, 2026-09-28): keyframe easing, track mattes, blend modes, text
justification, and references to items already in the project. Those go into `doc.post`, a short list
of ae_do ops run after the import (see run_post in the build scripts).

Coordinates are storyboard pixels (1920x1080, y down), measured from the live storyboard DOM by
tools/measure.py. Layers are listed bottom-first (HTML paint order) and reversed on emit.
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(__file__))
import svg2ae

HEX = dict(NAVY="#1A293E", NIGHT="#0E1622", INK="#0B1320", TEAL="#3FD6CD", TEAL_D="#1E8D86", TEAL_DD="#0E4D48",
           MINT="#EBF9F8", PAPER="#FBFCFD", GREY="#527288", GREY_L="#7B94A9", GREY_LL="#ADBBC9", WHITE="#FFFFFF",
           HI="#7FE6DF", DISABLED="#D5DEE5", CARD_LINE="#E1ECF0", SCREEN_LO="#CFF3EF")
FPS = 30
# Fonts. Atkinson Hyperlegible installed 2026-09-28 (ORCH, on Alex's yes); the project was swapped from Helvetica Neue.
F_RND, F_BODY, F_BODY_B = "ArialRoundedMTBold", "AtkinsonHyperlegible-Regular", "AtkinsonHyperlegible-Bold"
LOOK = 'comp("MAIN").layer("CTRL Look").effect("{}")("Color")'

# KeyframeInterpolationType
LIN, BEZ, HOLD = 6612, 6613, 6614


def col(h, a=1.0):
    h = HEX.get(h, h).lstrip("#")
    return [round(int(h[i:i + 2], 16) / 255, 5) for i in (0, 2, 4)] + [a]


def rgb(h):
    return col(h)[:3]


# ---------------------------------------------------------------- properties and keys
class K:
    """A keyed value: K([(t, v, ease), ...]). ease names the curve INTO the next key:
    'io' cubic in-out, 'o' ease-out (decelerate), 'i' ease-in (accelerate), 'back' out with overshoot
    (done with an extra key), 'lin', 'hold'. Times in seconds (local comp time)."""
    def __init__(self, keys):
        self.keys = [(float(k[0]), list(k[1]) if isinstance(k[1], tuple) else k[1], k[2] if len(k) > 2 else 'io') for k in keys]


def f(t):
    """frames -> seconds"""
    return t / FPS


def _prop(match, value, vt="OneD", expr=None):
    p = {"name": match, "matchName": match, "propertyValueType": vt}
    if isinstance(value, K):
        p["value"] = value.keys[0][1]
        p["keyframes"] = [{"time": t, "value": v, "inInterp": HOLD if e == 'hold' else (LIN if e == 'lin' else BEZ),
                           "outInterp": HOLD if e == 'hold' else (LIN if e == 'lin' else BEZ)} for t, v, e in value.keys]
    elif value is not None:
        p["value"] = value
    if expr:
        p["expression"] = expr
    return p


def _grp(match, props=(), groups=(), name=None):
    return {"name": name or match, "matchName": match, "properties": list(props), "groups": list(groups)}


# ---------------------------------------------------------------- shape contents
def rect(w, h, r=0, pos=(0, 0), expr=None):
    return _grp("ADBE Vector Shape - Rect", [_prop("ADBE Vector Rect Size", [w, h], "TwoD", (expr or {}).get("size")),
                                             _prop("ADBE Vector Rect Position", list(pos), "TwoD_SPATIAL", (expr or {}).get("pos")),
                                             _prop("ADBE Vector Rect Roundness", r, "OneD", (expr or {}).get("r"))], name="Rect")


def ell(w, h, pos=(0, 0)):
    return _grp("ADBE Vector Shape - Ellipse", [_prop("ADBE Vector Ellipse Size", [w, h], "TwoD"),
                                                _prop("ADBE Vector Ellipse Position", list(pos), "TwoD_SPATIAL")], name="Ellipse")


def path(sub, name="Path"):
    v = sub if isinstance(sub, K) else {"__kind": "Shape", "closed": sub["closed"], "vertices": sub["vertices"],
                                        "inTangents": sub["inTangents"], "outTangents": sub["outTangents"]}
    return _grp("ADBE Vector Shape - Group", [_prop("ADBE Vector Shape", v, "SHAPE")], name=name)


def shape_value(sub):
    return {"__kind": "Shape", "closed": sub["closed"], "vertices": sub["vertices"],
            "inTangents": sub["inTangents"], "outTangents": sub["outTangents"]}


def svg_paths(d, offset=(0, 0), scale=1.0):
    return [path(s, f"Path {i + 1}") for i, s in enumerate(svg2ae.convert(d, offset, scale))]


def fill(c, op=100, expr=None):
    return _grp("ADBE Vector Graphic - Fill", [_prop("ADBE Vector Fill Color", col(c), "COLOR", expr),
                                               _prop("ADBE Vector Fill Opacity", op)], name="Fill")


def stroke(c, width, cap=2, join=2, op=100, expr=None):
    """cap/join: 1 butt/miter, 2 round, 3 projecting/bevel"""
    return _grp("ADBE Vector Graphic - Stroke", [_prop("ADBE Vector Stroke Color", col(c), "COLOR", expr),
                                                 _prop("ADBE Vector Stroke Opacity", op), _prop("ADBE Vector Stroke Width", width),
                                                 _prop("ADBE Vector Stroke Line Cap", cap), _prop("ADBE Vector Stroke Line Join", join)],
                name="Stroke")


def gfill(start, end, kind=1, op=100):
    """Greyscale gradient fill (AE default white at start -> black at end; stops are not scriptable).
    Recolour with a Tritone effect on the layer. kind 1 linear, 2 radial."""
    return _grp("ADBE Vector Graphic - G-Fill", [_prop("ADBE Vector Grad Type", kind), _prop("ADBE Vector Grad Start Pt", list(start), "TwoD_SPATIAL"),
                                                 _prop("ADBE Vector Grad End Pt", list(end), "TwoD_SPATIAL"), _prop("ADBE Vector Fill Opacity", op)],
                name="Gradient Fill")


def gstroke(start, end, width, cap=2, join=2, taper=None):
    kl = lambda v: v if isinstance(v, K) else list(v)   # points may be keyed (a morphing thread's box moves)
    props = [_prop("ADBE Vector Grad Type", 1), _prop("ADBE Vector Grad Start Pt", kl(start), "TwoD_SPATIAL"),
             _prop("ADBE Vector Grad End Pt", kl(end), "TwoD_SPATIAL"), _prop("ADBE Vector Stroke Width", width),
             _prop("ADBE Vector Stroke Line Cap", cap), _prop("ADBE Vector Stroke Line Join", join)]
    groups = []
    if taper:
        groups.append(_grp("ADBE Vector Stroke Taper", [_prop(k, v) for k, v in taper.items()]))
    return _grp("ADBE Vector Graphic - G-Stroke", props, groups, name="Gradient Stroke")


def trim(start=0, end=100, offset=0):
    return _grp("ADBE Vector Filter - Trim", [_prop("ADBE Vector Trim Start", start), _prop("ADBE Vector Trim End", end),
                                              _prop("ADBE Vector Trim Offset", offset)], name="Trim Paths")


def group(name, items, pos=(0, 0), anchor=(0, 0), scale=(100, 100), rot=0, op=100):
    tf = _grp("ADBE Vector Transform Group", [_prop("ADBE Vector Anchor", list(anchor), "TwoD_SPATIAL"),
                                              _prop("ADBE Vector Position", list(pos) if not isinstance(pos, K) else pos, "TwoD_SPATIAL"),
                                              _prop("ADBE Vector Scale", list(scale) if not isinstance(scale, K) else scale, "TwoD"),
                                              _prop("ADBE Vector Rotation", rot), _prop("ADBE Vector Group Opacity", op)])
    return _grp("ADBE Vector Group", [], [_grp("ADBE Vectors Group", [], items, name="Contents"), tf], name=name)


# ---------------------------------------------------------------- effects
def fx(match, name, values=None, exprs=None):
    props = [_prop(k, v) for k, v in (values or {}).items()]
    for k, e in (exprs or {}).items():
        hit = [p for p in props if p["matchName"] == k]
        if hit:
            hit[0]["expression"] = e
        else:
            props.append(_prop(k, None, expr=e))
    return _grp(match, props, name=name)


def blur(amount, name="Blur", key=None):
    return fx("ADBE Gaussian Blur 2", name, {"ADBE Gaussian Blur 2-0001": key if key is not None else amount, "ADBE Gaussian Blur 2-0003": 1})


def shadow(c, alpha, dist, soft, direction=180, name="Shadow"):
    """CSS box-shadow 0 <dist> <soft> rgba(c, alpha) -> Drop Shadow (opacity is 0-255 in the property)."""
    return fx("ADBE Drop Shadow", name, {"ADBE Drop Shadow-0001": col(c), "ADBE Drop Shadow-0002": round(alpha * 255, 2),
                                         "ADBE Drop Shadow-0003": direction, "ADBE Drop Shadow-0004": dist,
                                         "ADBE Drop Shadow-0005": soft})


def tritone(hi, mid, lo, name="Look", link=False):
    """link=True ties the three colours to CTRL Look (R3: the gradient look is three values in MAIN)."""
    ex = {"ADBE Tritone-0001": LOOK.format("Grad High"), "ADBE Tritone-0002": LOOK.format("Grad Mid"),
          "ADBE Tritone-0003": LOOK.format("Grad Low")} if link else None
    return fx("ADBE Tritone", name, {"ADBE Tritone-0001": col(hi), "ADBE Tritone-0002": col(mid), "ADBE Tritone-0003": col(lo)}, ex)


def fill_fx(c, expr=None, name="Colour"):
    return fx("ADBE Fill", name, {"ADBE Fill-0002": col(c)}, {"ADBE Fill-0002": expr} if expr else None)


def slider(name, value):
    return fx("ADBE Slider Control", name, {"ADBE Slider Control-0001": value})


# ---------------------------------------------------------------- layers
def _tf(pos=None, anchor=None, scale=None, rot=None, op=None, rx=None, ry=None, exprs=None):
    exprs = exprs or {}
    props = []
    for match, val, vt, key in (("ADBE Anchor Point", anchor, "ThreeD_SPATIAL", "anchor"), ("ADBE Position", pos, "ThreeD_SPATIAL", "pos"),
                                ("ADBE Scale", scale, "ThreeD", "scale"), ("ADBE Rotate X", rx, "OneD", "rx"),
                                ("ADBE Rotate Y", ry, "OneD", "ry"), ("ADBE Rotate Z", rot, "OneD", "rot"),
                                ("ADBE Opacity", op, "OneD", "op")):
        if val is not None or key in exprs:
            v = val if isinstance(val, K) or val is None or not isinstance(val, (tuple, list)) else list(val)
            props.append(_prop(match, v, vt, exprs.get(key)))
    return _grp("ADBE Transform Group", props, name="Transform")


def _layer(kind, name, tf, effects=(), parent=None, start=0, inp=None, outp=None, three_d=False, extra=None, enabled=True,
           matte=None, blend=None, markers=None, label=None):
    L = {"name": name, "type": kind, "enabled": enabled, "startTime": start, "transformGroup": tf,
         "_parent": parent, "_matte": matte, "_blend": blend}
    if inp is not None:
        L["inPoint"] = inp
    if outp is not None:
        L["outPoint"] = outp
    if three_d:
        L["threeDLayer"] = True
    if effects:
        L["effectsGroup"] = _grp("ADBE Effect Parade", [], list(effects), name="Effects")
    if markers:
        L["markers"] = [{"time": t, "value": {"__kind": "MarkerValue", "comment": c}} for t, c in markers]
    if label is not None:
        L["label"] = label
    L.update(extra or {})
    return L


def shape_layer(name, groups, pos=(0, 0), anchor=(0, 0), scale=None, rot=None, op=None, effects=(), exprs=None, **kw):
    L = _layer("ShapeLayer", name, _tf(pos, anchor, scale, rot, op, kw.pop("rx", None), kw.pop("ry", None), exprs), effects, **kw)
    L["contentsGroup"] = _grp("ADBE Root Vectors Group", [], groups, name="Contents")
    return L


def text_layer(name, text, font, size, color, x, base, tracking_px=0, center=False, op=None, scale=None, effects=(), exprs=None, **kw):
    """Point text, left edge at x and baseline at `base` (both measured from the storyboard DOM).
    center=True keeps the text centred on x by an anchor expression (the importer drops justification)."""
    exprs = dict(exprs or {})
    anchor = [0, 0]
    if center:
        exprs.setdefault("anchor", "var r = sourceRectAtTime(time, false); [r.left + r.width / 2, 0]")
    doc = {"__kind": "TextDocument", "text": text, "font": font, "fontSize": size, "fillColor": rgb(color),
           "tracking": round(tracking_px / size * 1000, 1) if tracking_px else 0, "applyFill": True, "applyStroke": False}
    L = _layer("TextLayer", name, _tf([x, base] if not isinstance(x, K) else x, anchor, scale, None, op, exprs=exprs), effects, **kw)
    L["text"] = text
    L["textGroup"] = {"name": "Text", "matchName": "ADBE Text Properties", "groups": [],
                      "properties": [_prop("ADBE Text Document", doc, "TEXT_DOCUMENT", exprs.get("text"))]}
    return L


def null_layer(name, pos=(960, 540), scale=None, rot=None, op=None, effects=(), exprs=None, **kw):
    """A parent/controller: a 100x100 solid named __null__, imported DISABLED (it never renders; parenting and
    expressions still read it). nullLayer is read-only in AE scripting, so a true null cannot be imported."""
    kw.setdefault("enabled", False)
    L = _layer("AVLayer", name, _tf(pos, [50, 50], scale, rot, op, exprs=exprs), effects, **kw)
    L["_source"] = ("solid", "__null__", 100, 100, "#FFFFFF")
    L["_is_null"] = True
    return L


def comp_layer(name, comp_name, size, pos, scale=None, rot=None, op=None, anchor=None, effects=(), exprs=None, **kw):
    """An instance of a comp. If the comp is built in this same document it is linked directly; otherwise a
    placeholder solid of the same size is imported and swapped for the real comp in post (replace_source)."""
    L = _layer("AVLayer", name, _tf(pos, anchor or [size[0] / 2, size[1] / 2], scale, rot, op, kw.pop("rx", None), kw.pop("ry", None), exprs),
               effects, **kw)
    L["_source"] = ("comp", comp_name, size[0], size[1])
    return L


def footage_layer(name, file, size, pos, scale=None, op=None, anchor=None, effects=(), exprs=None, **kw):
    L = _layer("AVLayer", name, _tf(pos, anchor or [size[0] / 2, size[1] / 2], scale, None, op, kw.pop("rx", None), kw.pop("ry", None), exprs),
               effects, **kw)
    L["_source"] = ("file", file, size[0], size[1])
    return L


# ---------------------------------------------------------------- document
class Doc:
    def __init__(self):
        self.items, self.comps, self.post, self._id = [], {}, [], 9000
        self._solids, self._files = {}, {}

    def nid(self):
        self._id += 1
        return self._id

    def comp(self, name, layers, w=1920, h=1080, dur=4.0, bg="PAPER", markers=None):
        """layers: bottom-first. Returns the comp's doc id."""
        cid = self.nid()
        self.comps[name] = cid
        top_first = list(reversed(layers))
        names = [L["name"] for L in top_first]
        assert len(set(names)) == len(names), f"duplicate layer names in {name}: {names}"
        out, parents = [], []
        for i, L in enumerate(top_first):
            L = dict(L)
            L["index"] = i + 1
            L.setdefault("inPoint", 0)
            L.setdefault("outPoint", dur)
            L["stretch"] = 100
            p = L.pop("_parent")
            if p:
                # NOT parentIndex: the importer parents after the keys, and AE then compensates every key for
                # the parent's pose at time 0 (seen 2026-09-28: PUSH keys divided by CARD's 36 % start scale).
                # jump=True parents without compensation, so local values land exactly as written.
                assert p in names, f"{L['name']}: parent {p} not in {name}"
                parents.append({"operation": "layer.set_parent", "args": {"comp": name, "layer": L["name"], "parentLayer": p, "jump": True}})
            m, bl = L.pop("_matte"), L.pop("_blend")
            if m:
                self.post.append({"operation": "layer.set_track_matte", "args": {"comp": name, "layer": L["name"], "matteLayer": m[0], "matteType": m[1]}})
            if bl:
                self.post.append({"operation": "layer.set_blend_mode", "args": {"comp": name, "layer": L["name"], "mode": bl}})
            if L.pop("_collapse", False):
                self.post.append({"operation": "layer.set_props", "args": {"comp": name, "layer": L["name"], "props": {"collapseTransformation": True}}})
            src = L.pop("_source", None)
            is_null = L.pop("_is_null", False)
            if src:
                kind = src[0]
                if kind == "comp" and src[1] in self.comps:
                    L["sourceId"] = self.comps[src[1]]
                elif kind == "file":
                    L["sourceId"] = self._file(src[1], src[2], src[3])
                else:
                    ph = src[1] if kind == "solid" else f"__ph_{src[1]}"
                    L["sourceId"] = self._solid(ph, src[2], src[3], src[4] if len(src) > 4 else "#FF00FF")
                    if kind == "comp":
                        self.post.append({"operation": "layer.replace_source", "args": {"comp": name, "layer": L["name"], "item": src[1]}})
            self._ease_posts(name, L)
            out.append(L)
        self.post[0:0] = parents
        item = {"id": cid, "name": name, "type": "CompItem", "width": w, "height": h, "frameRate": FPS, "duration": dur,
                "pixelAspect": 1, "bgColor": rgb(bg), "workAreaStart": 0, "workAreaDuration": dur, "layers": out,
                "markers": [{"time": t, "value": {"__kind": "MarkerValue", "comment": c}} for t, c in (markers or [])]}
        self.items.append(item)
        return cid

    def _solid(self, name, w, h, c):
        key = (name, w, h)
        if key not in self._solids:
            sid = self.nid()
            self._solids[key] = sid
            self.items.insert(0, {"id": sid, "name": name, "type": "FootageItem", "sourceKind": "solid", "color": rgb(c),
                                  "width": w, "height": h, "sourceWidth": w, "sourceHeight": h, "duration": 0})
        return self._solids[key]

    def _file(self, path_, w, h):
        if path_ not in self._files:
            fid = self.nid()
            self._files[path_] = fid
            self.items.insert(0, {"id": fid, "name": os.path.basename(path_), "type": "FootageItem", "sourceKind": "file",
                                  "file": path_, "width": w, "height": h})
        return self._files[path_]

    def _ease_posts(self, comp, L, path_prefix=None):
        """Walk the layer's property trees; every keyed property gets keyframe.set_easing posts."""
        def walk(g, pathnames):
            for p in g.get("properties", []):
                if p.get("_ease"):
                    for idx, spec in p["_ease"]:
                        self.post.append({"operation": "keyframe.set_easing", "args": dict(comp=comp, layer=L["name"],
                                          property=pathnames + [p["matchName"]], keyIndex=idx, **spec)})
                p.pop("_ease", None)
            for s in g.get("groups", []):
                walk(s, pathnames + [s["matchName"]])
        for top in ("transformGroup", "effectsGroup", "contentsGroup", "textGroup"):
            if L.get(top):
                walk(L[top], [L[top]["matchName"]])

    def write(self, path_):
        doc = {"schemaVersion": 2, "aeVersion": "26.5", "project": {}, "items": self.items}
        json.dump(doc, open(path_, "w"), separators=(",", ":"))
        return path_


# ---------------------------------------------------------------- easing
def _speed(a, b, dt, spatial):
    if isinstance(a, (list, tuple)):
        return math.dist(a[:2], b[:2]) / dt if spatial else abs(b[0] - a[0]) / dt
    return abs(b - a) / dt


def attach_easing(p):
    """Turn a keyed property's K ease names into set_easing specs (applied in post)."""
    kf = p.get("keyframes")
    if not kf or p.get("_eases") is None:
        return
    if p.get("propertyValueType") == "COLOR":   # set_easing fails on colour keys (wrong ease-array length): stay linear
        p.pop("_eases")
        return
    eases = p.pop("_eases")
    specs = {}
    for i in range(len(kf) - 1):
        a, b, e = kf[i], kf[i + 1], eases[i]
        if e in ('hold', 'lin') or a["value"] == b["value"]:
            continue
        dt = b["time"] - a["time"]
        v = _speed(a["value"], b["value"], dt, str(p["propertyValueType"]).endswith("SPATIAL")) if not isinstance(a["value"], dict) else 0
        out_ = {"io": (0, 65), "o": (v * 2.2, 22), "i": (0, 75)}[e]
        in_ = {"io": (0, 65), "o": (0, 75), "i": (v * 2.2, 22)}[e]
        specs.setdefault(i + 1, {})
        specs[i + 1].update(outSpeed=round(out_[0], 3), outInfluence=out_[1])
        specs.setdefault(i + 2, {})
        specs[i + 2].update(inSpeed=round(in_[0], 3), inInfluence=in_[1])
    p["_ease"] = sorted(specs.items())


EASE_EXPR = False   # S3b onwards: easing by expression (below) instead of keyframe.set_easing post ops


def ease_expr(eases):
    """Keys stay LINEAR and visible (editable values and times); this expression re-times each segment through the
    named cubic (BUILD-SPEC: in-out cubic), so no easing ops are needed after the import (the importer carries
    interpolation types but not easing, and S3b needed 250 set_easing calls)."""
    return ('var e = "' + ",".join(eases) + '".split(","); var n = numKeys; '
            'if (n < 2 || time <= key(1).time || time >= key(n).time) { value; } else { '
            'var i = 1; while (i < n - 1 && key(i + 1).time <= time) i++; '
            'var t0 = key(i).time, t1 = key(i + 1).time, p = (time - t0) / (t1 - t0), s = e[i - 1], q = p; '
            'if (s == "io") q = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; '
            'else if (s == "o") q = 1 - Math.pow(1 - p, 3); '
            'else if (s == "i") q = p * p * p; '
            'valueAtTime(t0 + q * (t1 - t0)); }')


_orig_prop = _prop


def _prop(match, value, vt="OneD", expr=None):  # noqa: F811  (wrap to record ease names)
    """Interpolation per key side: a segment that holds a value (equal ends) or is 'lin' is LINEAR on both of
    its sides (flat, and no post op); 'hold' is HOLD out; a moving segment is BEZIER and gets explicit easing
    in post. Without this AE smooths bezier curves through equal keys and overshoots (seen 2026-09-28:
    PUSH at 276 % scale during a hold)."""
    p = _orig_prop(match, value, vt, expr)
    if isinstance(value, K):
        kf, eases = p["keyframes"], [e for _, _, e in value.keys]
        seg = []
        for i in range(len(kf) - 1):
            e = eases[i]
            seg.append(HOLD if e == 'hold' else LIN if (e == 'lin' or kf[i]["value"] == kf[i + 1]["value"]) else BEZ)
        for i, k in enumerate(kf):
            k["outInterp"] = seg[i] if i < len(seg) else (seg[-1] if seg else LIN)
            k["inInterp"] = (LIN if seg[i - 1] == HOLD else seg[i - 1]) if i > 0 else (LIN if seg and seg[0] == HOLD else (seg[0] if seg else LIN))
        if EASE_EXPR and not expr:
            if any(x == BEZ for x in seg):
                for k in kf:
                    k["inInterp"] = LIN if k["inInterp"] == BEZ else k["inInterp"]
                    k["outInterp"] = LIN if k["outInterp"] == BEZ else k["outInterp"]
                p["expression"] = ease_expr(eases[:-1])
            return p
        p["_eases"] = eases
        attach_easing(p)
    return p
