"""Read pixels from a PNG without Pillow or numpy (neither is on this Mac): pure zlib + PNG filters.
8/16-bit greyscale, RGB, RGBA, grey+alpha; non-interlaced.
  python3 tools/px.py a.png x,y [x,y ...]           -> r g b a per point (0-255)
  python3 tools/px.py a.png b.png x,y [x,y ...]     -> both files side by side and the max channel difference
  import px; img = px.load(path); img.at(x, y)"""
import struct, sys, zlib


class Img:
    def __init__(self, w, h, ch, rows):
        self.w, self.h, self.ch, self.rows = w, h, ch, rows

    def at(self, x, y):
        r = self.rows[int(y)]
        v = r[int(x) * self.ch:(int(x) + 1) * self.ch]
        if self.ch == 1: return (v[0], v[0], v[0], 255)
        if self.ch == 2: return (v[0], v[0], v[0], v[1])
        if self.ch == 3: return (v[0], v[1], v[2], 255)
        return tuple(v)


def load(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    pos, idat, w = 8, b"", None
    while pos < len(data):
        n, t = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if t == b"IHDR":
            w, h, depth, ctype, _, _, inter = struct.unpack(">IIBBBBB", body)
            assert inter == 0, "interlaced PNG"
        elif t == b"IDAT":
            idat += body
        elif t == b"IEND":
            break
        pos += 12 + n
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    bpp = ch * depth // 8
    stride = w * bpp
    raw = zlib.decompress(idat)
    rows, prev = [], bytearray(stride)
    for y in range(h):
        f = raw[y * (stride + 1)]
        cur = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = cur[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            if f == 1: cur[i] = (cur[i] + a) & 255
            elif f == 2: cur[i] = (cur[i] + b) & 255
            elif f == 3: cur[i] = (cur[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                cur[i] = (cur[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = cur
        rows.append(cur if depth == 8 else bytes(cur[i] for i in range(0, stride, 2)))  # 16-bit: keep the high byte
    return Img(w, h, ch, rows)


if __name__ == "__main__":
    files = [a for a in sys.argv[1:] if a.endswith(".png")]
    pts = [tuple(float(v) for v in a.split(",")) for a in sys.argv[1:] if not a.endswith(".png")]
    imgs = [load(p) for p in files]
    for x, y in pts:
        vals = [im.at(x, y) for im in imgs]
        line = f"({x:.0f},{y:.0f})  " + "  |  ".join("%3d %3d %3d %3d" % v for v in vals)
        if len(vals) == 2:
            line += "   max diff %d" % max(abs(a - b) for a, b in zip(vals[0][:3], vals[1][:3]))
        print(line)
