"""SVG path `d` -> After Effects shape paths.

Each subpath becomes {vertices, inTangents, outTangents, closed}, tangents relative to their vertex,
in the SVG's own coordinate space (the storyboard is 1920x1080, so with a shape layer whose position
and anchor are [0, 0] the numbers land exactly where the storyboard drew them).

Handles M L H V C S Q T A Z, absolute and relative. Arcs become cubics (<= 90 degrees per segment).

  python3 svg2ae.py "<d>" [--offset X Y] [--scale S]   -> JSON on stdout
  import svg2ae; svg2ae.convert(d)
"""
import json, math, re, sys

_TOK = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def _arc_to_cubics(x1, y1, rx, ry, phi, fa, fs, x2, y2):
    if rx == 0 or ry == 0:
        return [((x1, y1), (x2, y2), (x2, y2))]
    rx, ry = abs(rx), abs(ry)
    cp, sp = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0, num / den)) if den else 0
    if fa == fs:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    n = max(1, int(math.ceil(abs(dt) / (math.pi / 2) - 1e-9)))
    step = dt / n
    k = 4 / 3 * math.tan(step / 4)
    out = []

    def pt(t):
        x, y = rx * math.cos(t), ry * math.sin(t)
        return (cp * x - sp * y + cx, sp * x + cp * y + cy)

    def dpt(t):
        x, y = -rx * math.sin(t), ry * math.cos(t)
        return (cp * x - sp * y, sp * x + cp * y)

    t = t1
    for _ in range(n):
        p0, p3 = pt(t), pt(t + step)
        d0, d3 = dpt(t), dpt(t + step)
        c1 = (p0[0] + k * d0[0], p0[1] + k * d0[1])
        c2 = (p3[0] - k * d3[0], p3[1] - k * d3[1])
        out.append((c1, c2, p3))
        t += step
    # snap the final point to the exact endpoint
    c1, c2, _ = out[-1]
    out[-1] = (c1, c2, (x2, y2))
    return out


def _tokens(d):
    """Like _TOK.findall, but reads arc flags as single characters, so compact arcs such as
    'a2 2 0 00-2-2' (flags 0 0 written '00') parse (icon paths from the storyboard use them)."""
    out, cmd, argi, i = [], None, 0, 0
    num = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
    while i < len(d):
        ch = d[i]
        if ch.isalpha():
            out.append(ch); cmd, argi = ch, 0; i += 1; continue
        if ch in " ,\t\n\r":
            i += 1; continue
        if cmd in ("a", "A") and argi % 7 in (3, 4):
            out.append(ch); argi += 1; i += 1; continue
        m = num.match(d, i)
        if not m:
            raise ValueError(f"bad path data at {i}: {d[i:i+12]!r}")
        out.append(m.group(0)); argi += 1; i = m.end()
    return out


def convert(d, offset=(0.0, 0.0), scale=1.0):
    toks = _tokens(d)
    i, cmd = 0, None
    subs, cur = [], None
    x = y = sx = sy = 0.0
    last_c2 = None  # previous cubic's second control point (for S)
    last_q = None   # previous quadratic control point (for T)

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v

    def start(px, py):
        nonlocal cur
        cur = {"v": [[px, py]], "i": [[0, 0]], "o": [[0, 0]], "closed": False}
        subs.append(cur)

    def cubic(c1, c2, p):
        # out tangent of the current last vertex, in tangent of the new vertex
        lv = cur["v"][-1]
        cur["o"][-1] = [c1[0] - lv[0], c1[1] - lv[1]]
        cur["v"].append([p[0], p[1]])
        cur["i"].append([c2[0] - p[0], c2[1] - p[1]])
        cur["o"].append([0, 0])

    def line(p):
        cur["v"].append([p[0], p[1]]); cur["i"].append([0, 0]); cur["o"].append([0, 0])

    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t; i += 1
            if cmd in "Zz":
                if cur is not None:
                    cur["closed"] = True
                    # a closing vertex that duplicates the first one folds into it
                    if len(cur["v"]) > 1 and math.dist(cur["v"][-1], cur["v"][0]) < 1e-6:
                        cur["i"][0] = cur["i"][-1]
                        cur["v"].pop(); cur["i"].pop(); cur["o"].pop()
                x, y = sx, sy
                cur = None
                last_c2 = last_q = None
                continue
        rel = cmd.islower()
        c = cmd.upper()
        if c == "M":
            px, py = num(), num()
            if rel: px, py = x + px, y + py
            x, y, sx, sy = px, py, px, py
            start(x, y)
            cmd = "l" if rel else "L"  # implicit lineto after the first pair
            last_c2 = last_q = None
            continue
        if cur is None:
            start(x, y)
        if c == "L":
            px, py = num(), num()
            if rel: px, py = x + px, y + py
            line((px, py)); x, y = px, py; last_c2 = last_q = None
        elif c == "H":
            px = num(); px = x + px if rel else px
            line((px, y)); x = px; last_c2 = last_q = None
        elif c == "V":
            py = num(); py = y + py if rel else py
            line((x, py)); y = py; last_c2 = last_q = None
        elif c == "C":
            a = [num() for _ in range(6)]
            if rel: a = [a[0] + x, a[1] + y, a[2] + x, a[3] + y, a[4] + x, a[5] + y]
            cubic((a[0], a[1]), (a[2], a[3]), (a[4], a[5]))
            last_c2 = (a[2], a[3]); x, y = a[4], a[5]; last_q = None
        elif c == "S":
            a = [num() for _ in range(4)]
            if rel: a = [a[0] + x, a[1] + y, a[2] + x, a[3] + y]
            c1 = (2 * x - last_c2[0], 2 * y - last_c2[1]) if last_c2 else (x, y)
            cubic(c1, (a[0], a[1]), (a[2], a[3]))
            last_c2 = (a[0], a[1]); x, y = a[2], a[3]; last_q = None
        elif c in "QT":
            if c == "Q":
                a = [num() for _ in range(4)]
                if rel: a = [a[0] + x, a[1] + y, a[2] + x, a[3] + y]
                q, p = (a[0], a[1]), (a[2], a[3])
            else:
                a = [num() for _ in range(2)]
                if rel: a = [a[0] + x, a[1] + y]
                q = (2 * x - last_q[0], 2 * y - last_q[1]) if last_q else (x, y)
                p = (a[0], a[1])
            c1 = (x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y))
            c2 = (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1]))
            cubic(c1, c2, p); last_q = q; last_c2 = None; x, y = p
        elif c == "A":
            rx, ry, phi, fa, fs, px, py = [num() for _ in range(7)]
            if rel: px, py = x + px, y + py
            for c1, c2, p in _arc_to_cubics(x, y, rx, ry, phi, int(fa), int(fs), px, py):
                cubic(c1, c2, p)
            x, y = px, py; last_c2 = last_q = None
        else:
            raise ValueError("unsupported command " + cmd)

    ox, oy = offset
    out = []
    for s in subs:
        if len(s["v"]) < 2:
            continue
        out.append({
            "vertices": [[round(v[0] * scale + ox, 3), round(v[1] * scale + oy, 3)] for v in s["v"]],
            "inTangents": [[round(t[0] * scale, 3), round(t[1] * scale, 3)] for t in s["i"]],
            "outTangents": [[round(t[0] * scale, 3), round(t[1] * scale, 3)] for t in s["o"]],
            "closed": s["closed"],
        })
    return out


def sample(sub, n=16):
    """Points along a converted subpath, for self-checks."""
    V, I, O = sub["vertices"], sub["inTangents"], sub["outTangents"]
    segs = len(V) if sub["closed"] else len(V) - 1
    pts = []
    for k in range(segs):
        p0, p3 = V[k], V[(k + 1) % len(V)]
        c1 = (p0[0] + O[k][0], p0[1] + O[k][1])
        c2 = (p3[0] + I[(k + 1) % len(V)][0], p3[1] + I[(k + 1) % len(V)][1])
        for j in range(n):
            t = j / n
            mt = 1 - t
            pts.append((mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p3[0],
                        mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p3[1]))
    return pts


if __name__ == "__main__":
    args = sys.argv[1:]
    off, sc = (0.0, 0.0), 1.0
    if "--offset" in args:
        k = args.index("--offset"); off = (float(args[k + 1]), float(args[k + 2])); del args[k:k + 3]
    if "--scale" in args:
        k = args.index("--scale"); sc = float(args[k + 1]); del args[k:k + 2]
    print(json.dumps(convert(args[0], off, sc)))
