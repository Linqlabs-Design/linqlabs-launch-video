"""Emit Higgsfield batch ops that build P_Wordmark from the approved end card's SVG (Scene5.dc.html).
Letters and teal stroke are separate layers so the teal part can glow or trace alone."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import svg2ae
HERE = os.path.dirname(os.path.abspath(__file__))
s5 = open(os.path.join(HERE, "../../storyboard/opening-scenes/Scene5.dc.html"), encoding="utf-8").read()
svg = re.search(r"<svg.*?</svg>", s5, re.S).group(0)
paths = re.findall(r'<path d="([^"]+)" fill="(#[0-9A-Fa-f]{6})"', svg)
NAVY = [0.102, 0.1608, 0.2431, 1]
TEAL = [0.2471, 0.8392, 0.8039, 1]
C = "P_Wordmark"
ops = [{"operation": "comp.create", "args": {"name": C, "width": 455, "height": 178, "fps": 30, "duration": 55}}]
for lname, want in (("Letters", False), ("Teal", True)):
    ops.append({"operation": "layer.create_shape", "args": {"comp": C, "name": lname}})
    ops.append({"operation": "property.set", "args": {"comp": C, "layer": lname, "property": ["Transform", "Position"], "value": [0, 0]}})
    g = 0
    for d, fill in paths:
        if (fill.upper() == "#3FD6CD") != want:
            continue
        g += 1
        ops.append({"operation": "shape.add_group", "args": {"comp": C, "layer": lname, "name": f"{lname} {g}"}})
        for sp in svg2ae.convert(d):
            ops.append({"operation": "shape.add_path", "args": {"comp": C, "layer": lname, "groupIndex": g, "vertices": sp["vertices"],
                        "inTangents": sp["inTangents"], "outTangents": sp["outTangents"], "closed": True}})
        ops.append({"operation": "shape.add_fill", "args": {"comp": C, "layer": lname, "groupIndex": g, "color": TEAL if want else NAVY}})
json.dump({"ops": ops}, sys.stdout, separators=(",", ":"))
