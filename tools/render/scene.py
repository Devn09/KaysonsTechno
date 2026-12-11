"""Builds the hero scene: the KJC H enclosure from the STEP file, with illustrative cover operators,
cable glands and internal components (the STEP model holds only the casting, cover, plates and bolts).
Writes scene.bin for rt.c. Millimetres; x across, y up, z out of the cover."""
import os
import struct
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tess

HERE = os.path.dirname(os.path.abspath(__file__))

# name: (albedo, rough, metal, emit, bump, shell)
MATS = {
    "paint":   ((0.60, 0.61, 0.62), 0.56, 0.0, (0, 0, 0), 0.018, 1),
    "bolt":    ((0.62, 0.62, 0.63), 0.34, 1.0, (0, 0, 0), 0.0, 1),
    "steel":   ((0.80, 0.80, 0.81), 0.28, 1.0, (0, 0, 0), 0.0, 1),
    "green":   ((0.03, 0.36, 0.12), 0.38, 0.0, (0, 0, 0), 0.0, 1),
    "red":     ((0.62, 0.03, 0.04), 0.38, 0.0, (0, 0, 0), 0.0, 1),
    "black":   ((0.025, 0.025, 0.028), 0.42, 0.0, (0, 0, 0), 0.0, 1),
    "lensg":   ((0.08, 0.50, 0.18), 0.2, 0.0, (0.03, 0.55, 0.11), 0.0, 1),
    "lensr":   ((0.55, 0.05, 0.04), 0.2, 0.0, (0.60, 0.025, 0.02), 0.0, 1),
    "gland":   ((0.76, 0.74, 0.70), 0.26, 1.0, (0, 0, 0), 0.0, 1),
    "cable":   ((0.03, 0.03, 0.032), 0.55, 0.0, (0, 0, 0), 0.0, 1),
    "tag":     ((0.74, 0.74, 0.75), 0.38, 1.0, (0, 0, 0), 0.0, 1),
    # inside the enclosure
    "zinc":    ((0.50, 0.51, 0.53), 0.55, 1.0, (0, 0, 0), 0.0, 0),
    "tgrey":   ((0.50, 0.52, 0.55), 0.5, 0.0, (0, 0, 0), 0.0, 0),
    "tblue":   ((0.06, 0.24, 0.62), 0.5, 0.0, (0, 0, 0), 0.0, 0),
    "tearth":  ((0.20, 0.52, 0.12), 0.5, 0.0, (0, 0, 0), 0.0, 0),
    "tyellow": ((0.80, 0.68, 0.06), 0.5, 0.0, (0, 0, 0), 0.0, 0),
    "block":   ((0.07, 0.075, 0.085), 0.5, 0.0, (0, 0, 0), 0.0, 0),
    "ivory":   ((0.56, 0.55, 0.51), 0.5, 0.0, (0, 0, 0), 0.0, 0),
    "brass":   ((0.80, 0.62, 0.30), 0.3, 1.0, (0, 0, 0), 0.0, 0),
    "shaft":   ((0.55, 0.55, 0.56), 0.4, 1.0, (0, 0, 0), 0.0, 0),
    "wred":    ((0.62, 0.04, 0.04), 0.45, 0.0, (0, 0, 0), 0.0, 0),
    "wblack":  ((0.03, 0.03, 0.035), 0.45, 0.0, (0, 0, 0), 0.0, 0),
    "wblue":   ((0.05, 0.20, 0.60), 0.45, 0.0, (0, 0, 0), 0.0, 0),
    "nogreen": ((0.05, 0.42, 0.14), 0.45, 0.0, (0, 0, 0), 0.0, 0),
    "ncred":   ((0.60, 0.05, 0.05), 0.45, 0.0, (0, 0, 0), 0.0, 0),
    "lever":   ((0.05, 0.16, 0.50), 0.4, 0.0, (0, 0, 0), 0.0, 0),
}
MAT_ID = {k: i for i, k in enumerate(MATS)}


class Mesh:
    def __init__(self):
        self.P, self.N, self.M = [], [], []          # (n,3,3), (n,3,3), (n,)

    def add(self, P, N, T, mat):
        self.P.append(P[T]); self.N.append(N[T]); self.M.append(np.full(len(T), MAT_ID[mat], np.int32))

    def tri(self, tp, tn, mat):
        self.P.append(tp); self.N.append(tn); self.M.append(np.full(len(tp), MAT_ID[mat], np.int32))

    def arrays(self):
        return np.concatenate(self.P).astype(np.float32), np.concatenate(self.N).astype(np.float32), np.concatenate(self.M)


def frame(axis):
    z = np.array(axis, float); z /= np.linalg.norm(z)
    a = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0])
    x = np.cross(a, z); x /= np.linalg.norm(x)
    return x, np.cross(z, x), z


def revolve(mesh, mat, base, axis, profile, n=48, sides=None, rot=0.0):
    """profile: list of (r, h) along the axis; consecutive points joined; sides=6 gives a hexagon (flat shaded)."""
    x, y, z = frame(axis)
    base = np.array(base, float)
    prof = np.array(profile, float)
    m = sides or n
    ang = rot + np.arange(m + 1) * 2 * np.pi / m
    ca, sa = np.cos(ang), np.sin(ang)
    tp, tn = [], []
    for (r0, h0), (r1, h1) in zip(prof[:-1], prof[1:]):
        if abs(r0 - r1) < 1e-9 and abs(h0 - h1) < 1e-9:
            continue
        # outward normal of this band in the (radial, axial) plane
        dr, dh = r1 - r0, h1 - h0
        nr, nh = dh, -dr
        ln = np.hypot(nr, nh); nr, nh = nr / ln, nh / ln
        for i in range(m):
            def pt(r, h, j):
                return base + r * (ca[j] * x + sa[j] * y) + h * z

            def nm(j, jm=None):
                if sides:      # flat facet
                    am = (ang[i] + ang[i + 1]) / 2
                    return nr * (np.cos(am) * x + np.sin(am) * y) + nh * z
                return nr * (ca[j] * x + sa[j] * y) + nh * z
            a, b, c, d = pt(r0, h0, i), pt(r0, h0, i + 1), pt(r1, h1, i + 1), pt(r1, h1, i)
            na, nb = nm(i), nm(i + 1)
            if r0 > 1e-9:
                tp.append([a, b, c]); tn.append([na, nb, nb])
            if r1 > 1e-9:
                tp.append([a, c, d]); tn.append([na, nb, na])
    tp, tn = np.array(tp), np.array(tn)
    # make winding agree with normals
    g = np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0])
    flip = (g * tn.mean(1)).sum(1) < 0
    tp[flip] = tp[flip][:, [0, 2, 1]]; tn[flip] = tn[flip][:, [0, 2, 1]]
    mesh.tri(tp, tn, mat)


def dome(r, h, steps=8):
    """profile points of a spherical cap of base radius r and height h, starting at the rim (r, 0)"""
    R = (r * r + h * h) / (2 * h)
    a0 = np.arcsin(min(1.0, r / R))
    return [(R * np.sin(a), h - R * (1 - np.cos(a))) for a in np.linspace(a0, 0, steps + 1)]


def box(mesh, mat, lo, hi, bevel=0.0):
    lo, hi = np.array(lo, float), np.array(hi, float)
    c = [(lo[0], hi[0]), (lo[1], hi[1]), (lo[2], hi[2])]
    tp, tn = [], []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for side in (0, 1):
            n = np.zeros(3); n[ax] = 1 if side else -1
            q = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = np.zeros(3); p[ax] = c[ax][side]; p[u] = c[u][a]; p[v] = c[v][b]
                q.append(p)
            if not side:
                q = q[::-1]
            tp += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; tn += [[n, n, n], [n, n, n]]
    mesh.tri(np.array(tp), np.array(tn), mat)


def tube(mesh, mat, pts, r, n=10):
    """round wire through control points (Catmull-Rom)"""
    pts = np.array(pts, float)
    P = np.vstack([pts[0], pts, pts[-1]])
    path = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, 9)[:-1]:
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            path.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    path.append(pts[-1])
    path = np.array(path)
    tang = np.gradient(path, axis=0)
    tang /= np.linalg.norm(tang, axis=1, keepdims=True)
    x, y, _ = frame(tang[0])
    rings, norms = [], []
    ang = np.arange(n + 1) * 2 * np.pi / n
    for p, t in zip(path, tang):
        x = x - t * np.dot(x, t); x /= np.linalg.norm(x); y = np.cross(t, x)
        d = np.cos(ang)[:, None] * x + np.sin(ang)[:, None] * y
        rings.append(p + r * d); norms.append(d)
    tp, tn = [], []
    for i in range(len(rings) - 1):
        for j in range(n):
            a, b, c, d = rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]
            na, nb, nc, nd = norms[i][j], norms[i][j + 1], norms[i + 1][j + 1], norms[i + 1][j]
            tp += [[a, b, c], [a, c, d]]; tn += [[na, nb, nc], [na, nc, nd]]
    mesh.tri(np.array(tp), np.array(tn), mat)


def load_step(path):
    cache = os.path.join(HERE, "cache_" + os.path.basename(path).replace(" ", "_") + ".npz")
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=False)
        return [(str(z["names"][i]), z[f"{i}_P"], z[f"{i}_N"], z[f"{i}_T"]) for i in range(len(z["names"]))]
    parts, warn = tess.load(path)
    if warn:
        print("tessellation warnings:", warn[:5])
    np.savez(cache, names=np.array([p[0] for p in parts]), **{f"{i}_{k}": v for i, p in enumerate(parts) for k, v in (("P", p[2]), ("N", p[3]), ("T", p[4]))})
    return [(p[0], p[2], p[3], p[4]) for p in parts]


def build(step_path, dressed=True):
    m = Mesh()
    body_pts = None
    for name, P, N, T in load_step(step_path):
        if name == "Body1":
            mat = "bolt"
        elif name == "Base plate":
            mat = "zinc"
        else:
            mat = "paint"
        if name == "Body":
            body_pts = P
        m.add(P, N, T, mat)

    if not dressed:
        return m, 0.0
    ZC = 45.0            # front face of the cover
    ZI = 29.0            # inner face of the cover
    Z = (0, 0, 1)

    # ---- cover operators (illustrative) ----
    def collar(x, y):
        revolve(m, "steel", (x, y, ZC), Z, [(0, 0), (21.5, 0), (21.5, 5.5), (0, 5.5)], sides=6, rot=np.pi / 6)
        revolve(m, "steel", (x, y, ZC + 5.5), Z, [(17, 0), (17, 6), (16, 7), (0, 7)])
        revolve(m, "shaft", (x, y, 2.0), Z, [(0, 0), (7, 0), (7, ZI - 2.0), (0, ZI - 2.0)], n=24)      # spindle through the cover

    def contact_block(x, y, top="nogreen", holder="block"):
        box(m, holder, (x - 15, y - 21, -14), (x + 15, y + 21, ZI - 3))
        box(m, top, (x - 15, y - 21, -20), (x + 15, y + 21, -14))
        for sx in (-9, 9):
            for sy in (-15, 15):
                revolve(m, "brass", (x + sx, y + sy, -20), (0, 0, -1), [(0, 0), (2.6, 0), (2.6, 2.2), (0, 2.2)], n=12)

    def pushbutton(x, y, colour):
        collar(x, y)
        revolve(m, colour, (x, y, ZC + 12.5), Z, [(13.5, 0), (13.5, 6)] + [(r, 6 + h) for r, h in dome(13.5, 2.2)], n=48)
        contact_block(x, y, "nogreen" if colour == "green" else "ncred")

    def lamp(x, y, lens):
        collar(x, y)
        revolve(m, "steel", (x, y, ZC + 12.5), Z, [(15.5, 0), (15.5, 2.5), (14, 2.5)])
        revolve(m, lens, (x, y, ZC + 12.5), Z, [(14, 0), (14, 3)] + [(r, 3 + h) for r, h in dome(14, 7.5, 10)], n=48)
        contact_block(x, y, "ivory", "ivory")

    def selector(x, y, angle):
        collar(x, y)
        revolve(m, "black", (x, y, ZC + 12.5), Z, [(15, 0), (15, 9), (13.5, 10.5), (0, 10.5)], n=48)
        c, s = np.cos(angle), np.sin(angle)
        # lever: a bar across the knob
        L, W, H = 21.0, 4.6, 7.5
        z0 = ZC + 23.0
        cor = [(-L, -W), (L, -W), (L, W), (-L, W)]
        pts = [np.array([x + a * c - b * s, y + a * s + b * c]) for a, b in cor]
        tp, tn = [], []
        top = [np.array([p[0], p[1], z0 + H]) for p in pts]; bot = [np.array([p[0], p[1], z0]) for p in pts]
        n = np.array([0, 0, 1.0]); tp += [[top[0], top[1], top[2]], [top[0], top[2], top[3]]]; tn += [[n] * 3, [n] * 3]
        for i in range(4):
            j = (i + 1) % 4
            e = top[j] - top[i]; nn = np.array([e[1], -e[0], 0.0]); nn /= np.linalg.norm(nn)
            tp += [[bot[i], bot[j], top[j]], [bot[i], top[j], top[i]]]; tn += [[nn] * 3, [nn] * 3]
        m.tri(np.array(tp), np.array(tn), "black")
        contact_block(x, y, "nogreen")

    def estop(x, y):
        collar(x, y)
        revolve(m, "black", (x, y, ZC + 12.5), Z, [(10, 0), (10, 7)], n=32)
        revolve(m, "red", (x, y, ZC + 19.5), Z, [(0, 0), (21, 0), (21, 5)] + [(r, 5 + h) for r, h in dome(21, 7.5, 10)], n=56)
        contact_block(x, y, "ncred")

    X1, X2 = -44.0, 44.0
    lamp(X1, 86, "lensg"); lamp(X2, 86, "lensr")
    pushbutton(X1, 0, "green"); pushbutton(X2, 0, "red")
    selector(X1, -86, np.radians(52)); estop(X2, -86)
    # legend plates above each operator
    for x in (X1, X2):
        for y in (86, 0, -86):
            box(m, "tag", (x - 17, y + 25.5, ZC), (x + 17, y + 35.5, ZC + 0.8))

    # ---- inside: rail, terminals and devices on the base plate (illustrative) ----
    ZP = -132.2
    def rail(y, x0, x1):
        box(m, "zinc", (x0, y - 17.5, ZP), (x1, y + 17.5, ZP + 1.2))
        box(m, "zinc", (x0, y - 13.5, ZP + 1.2), (x1, y + 13.5, ZP + 7.5))
    rail(-78, -74, 74)
    x = -64.0
    box(m, "block", (x - 8.5, -78 - 22, ZP + 7.5), (x - 0.4, -78 + 22, ZP + 44));
    kinds = ["tgrey"] * 11 + ["tblue"] * 3 + ["tearth", "tyellow"] * 1 + ["tearth"]
    term_x = []
    for k in kinds:
        w = 6.2 if k in ("tgrey", "tblue") else 6.2
        box(m, k, (x, -78 - 24, ZP + 7.5), (x + w - 0.5, -78 + 24, ZP + 40))
        box(m, k, (x, -78 - 13, ZP + 40), (x + w - 0.5, -78 + 13, ZP + 47))
        for sy in (-18.5, 18.5):
            revolve(m, "brass", (x + (w - 0.5) / 2, -78 + sy, ZP + 40), Z, [(0, 0), (2.1, 0), (2.1, 1.4), (0, 1.4)], n=10)
        term_x.append(x + (w - 0.5) / 2)
        x += w
    box(m, "block", (x + 0.2, -78 - 22, ZP + 7.5), (x + 8.3, -78 + 22, ZP + 44))
    rail(52, -74, 74)
    # devices on the upper rail: three breakers and a contactor
    def breaker(x0, w):
        box(m, "ivory", (x0, 52 - 42, ZP + 7.5), (x0 + w - 0.6, 52 + 42, ZP + 52))
        box(m, "ivory", (x0, 52 - 22, ZP + 52), (x0 + w - 0.6, 52 + 22, ZP + 70))
        box(m, "lever", (x0 + w / 2 - 3.4, 52 - 4, ZP + 70), (x0 + w / 2 + 3.0, 52 + 9, ZP + 78))
        for sy in (-36, 36):
            revolve(m, "brass", (x0 + (w - 0.6) / 2, 52 + sy, ZP + 52), Z, [(0, 0), (2.6, 0), (2.6, 1.2), (0, 1.2)], n=10)
    for i in range(3):
        breaker(-66 + i * 18, 18)
    box(m, "block", (-6, 52 - 39, ZP + 7.5), (42, 52 + 39, ZP + 62))
    box(m, "block", (-1, 52 - 24, ZP + 62), (37, 52 + 24, ZP + 80))
    box(m, "tgrey", (9, 52 - 9, ZP + 80), (27, 52 + 9, ZP + 82))
    for i in range(3):
        for sy in (-33, 33):
            revolve(m, "brass", (4 + i * 14.5, 52 + sy, ZP + 62), Z, [(0, 0), (2.8, 0), (2.8, 1.2), (0, 1.2)], n=10)
    box(m, "ivory", (48, 52 - 38, ZP + 7.5), (70, 52 + 38, ZP + 58))
    box(m, "ivory", (51, 52 - 20, ZP + 58), (67, 52 + 20, ZP + 72))

    # ---- wires from the contact blocks down to the terminals ----
    wires = [((X1, 86), 1, "wred"), ((X2, 86), 3, "wred"), ((X1, 0), 5, "wblack"), ((X2, 0), 7, "wblack"),
             ((X1, -86), 9, "wblue"), ((X2, -86), 12, "wblue")]
    for (ox, oy), ti, col in wires:
        for k, dx in enumerate((-9, 9)):
            tx = term_x[min(ti + k, len(term_x) - 1)]
            side = -1 if ox < 0 else 1
            sx = ox + dx
            start = (sx, oy - 15, -22)
            mid1 = (sx + side * 6, oy - 24, -55 - 6 * k)
            mid2 = (side * (84 - 4 * k), min(oy - 30, -20) if oy > -60 else -30, -100)
            mid3 = (side * (80 - 4 * k), -40, ZP + 62)
            end_above = (tx, -78 + 18.5, ZP + 60)
            end = (tx, -78 + 18.5, ZP + 41.5)
            tube(m, col, [start, mid1, mid2, mid3, end_above, end], 1.45, n=8)

    # ---- cable glands and cables at the bottom wall ----
    sel = (body_pts[:, 2] > -110) & (body_pts[:, 2] < -50)
    ywall = float(body_pts[sel][:, 1].min())
    DOWN = (0, -1, 0)
    for gx in (-48.0, 48.0):
        b = (gx, ywall, -88.0)
        revolve(m, "gland", b, DOWN, [(0, 0), (19.5, 0), (19.5, 7), (0, 7)], sides=6)
        revolve(m, "gland", (gx, ywall - 7, -88), DOWN, [(15.5, 0), (15.5, 9)], n=40)
        revolve(m, "gland", (gx, ywall - 16, -88), DOWN, [(0, 0), (18.5, 0), (18.5, 13), (0, 13)], sides=6, rot=np.pi / 6)
        revolve(m, "gland", (gx, ywall - 29, -88), DOWN, [(15, 0), (15, 3)] + [(r, 3 + h) for r, h in dome(15, 9, 8) if r >= 8.4] + [(8.4, 11.2)], n=40)
        revolve(m, "cable", (gx, ywall - 36, -88), DOWN, [(8.2, 0), (8.2, 900)], n=32)
    return m, ywall


def write(mesh, path):
    P, N, M = mesh.arrays()
    with open(path, "wb") as f:
        f.write(struct.pack("<ii", len(P), len(MATS)))
        for k, (alb, rough, metal, emit, bump, shell) in MATS.items():
            f.write(struct.pack("<9fi", *alb, rough, metal, *emit, bump, shell))
        rec = np.zeros(len(P), dtype=[("p", "<f4", 9), ("n", "<f4", 9), ("m", "<i4")])
        rec["p"] = P.reshape(-1, 9); rec["n"] = N.reshape(-1, 9); rec["m"] = M
        f.write(rec.tobytes())
    return len(P)


if __name__ == "__main__":
    mesh, ywall = build(sys.argv[1], dressed=(len(sys.argv) < 4 or sys.argv[3] != "bare"))
    n = write(mesh, sys.argv[2])
    print("triangles", n, "bottom wall y", round(ywall, 1))
