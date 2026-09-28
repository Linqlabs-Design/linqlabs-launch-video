"""Emit Higgsfield batch ops for one thread: a shape layer whose path is the storyboard's SVG `d`
(position and anchor at [0,0], so storyboard coordinates land exactly), a greyscale gradient stroke
(black at the tail, white at the head), Trim Paths End = draw %, round caps, and a Tritone recolour whose
three colours read CTRL Look in MAIN (R3: the look is three values, never baked)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import svg2ae

LOOK = 'comp("MAIN").layer("CTRL Look").effect("{}")("Color")'


def thread(comp, name, d, width, draw=100, grad=None):
    subs = svg2ae.convert(d)
    v0 = subs[0]["vertices"][0]; v1 = subs[-1]["vertices"][-1]
    head, tail = grad or (v1, v0)
    ops = [{"operation": "layer.create_shape", "args": {"comp": comp, "name": name}},
           {"operation": "property.set", "args": {"comp": comp, "layer": name, "property": ["Transform", "Position"], "value": [0, 0]}},
           {"operation": "shape.add_group", "args": {"comp": comp, "layer": name, "name": "Line"}}]
    for sp in subs:
        ops.append({"operation": "shape.add_path", "args": {"comp": comp, "layer": name, "groupIndex": 1, "vertices": sp["vertices"],
                    "inTangents": sp["inTangents"], "outTangents": sp["outTangents"], "closed": sp["closed"]}})
    ops += [{"operation": "shape.add_trim_paths", "args": {"comp": comp, "layer": name, "groupIndex": 1, "start": 0, "end": draw}},
            # AE's default gradient runs white (start point) to black (end point): white sits at the head.
            {"operation": "shape.add_gradient_stroke", "args": {"comp": comp, "layer": name, "groupIndex": 1, "gradientType": "linear",
             "startPoint": list(head), "endPoint": list(tail), "width": width}},
            {"operation": "effect.add", "args": {"comp": comp, "layer": name, "matchName": "ADBE Tritone", "name": "Look"}}]
    for prop, ctrl in (("Highlights", "Grad High"), ("Midtones", "Grad Mid"), ("Shadows", "Grad Low")):
        ops.append({"operation": "expression.set", "args": {"comp": comp, "layer": name, "property": ["Effects", "Look", prop],
                    "expression": LOOK.format(ctrl)}})
    return ops


if __name__ == "__main__":
    comp, name, d, width = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
    draw = float(sys.argv[5]) if len(sys.argv) > 5 else 100
    json.dump({"ops": thread(comp, name, d, width, draw)}, sys.stdout, separators=(",", ":"))
