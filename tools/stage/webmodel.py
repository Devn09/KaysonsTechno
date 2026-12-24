#!/usr/bin/env python3
"""Builds the models for the live stage on the website (.k3d files).

  python3 -I webmodel.py "<KJC H.step>" <out dir>

kjc.k3d is the KJC enclosure tessellated from the STEP file, with stand-in operators and internals.
gland.k3d is the M20B cable gland and head.k3d the Type B sensor head, both from their STEP files.
operators.k3d and plug.k3d are stand-ins built from primitives. tools.k3d holds the equipment of the process scenes.

File layout: "K3D1", uint32 length of the JSON header, the header (padded to 4 bytes), the vertex buffer
(12 bytes a vertex: int16 x, y, z; uint8 light assembled, light apart; int16 octahedral normal), then uint16 indices.
"""
import sys, os, json, struct, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("KAYSONS_SCENE", os.path.join(HERE, "..", "render")))
from scene import revolve, dome, box, tube, Mesh, MATS, MAT_ID, load_step  # noqa: E402

Z = (0, 0, 1)
MATS["zinc"] = ((0.50, 0.51, 0.53), 0.72, 0.30, (0, 0, 0), 0.0, 0)
MATS["tag"] = ((0.80, 0.80, 0.78), 0.5, 0.0, (0, 0, 0), 0.0, 1)
MATS["paint"] = ((0.56, 0.57, 0.585), 0.58, 0.0, (0, 0, 0), 0.018, 1)


# materials of the process scenes
for _n, _m in {"iron": ((0.20, 0.205, 0.215), 0.55, 0.55, (0, 0, 0), 0.03, 0), "sand": ((0.40, 0.33, 0.245), 0.95, 0.0, (0, 0, 0), 0.06, 0), "lining": ((0.62, 0.58, 0.52), 0.9, 0.0, (0, 0, 0), 0.04, 0),
               "melt": ((0.30, 0.10, 0.03), 0.5, 0.0, (1.75, 0.46, 0.06), 0.0, 0), "machine": ((0.66, 0.68, 0.69), 0.45, 0.0, (0, 0, 0), 0.0, 0), "ground": ((0.62, 0.63, 0.64), 0.30, 0.9, (0, 0, 0), 0.0, 0),
               "insert": ((0.80, 0.62, 0.22), 0.3, 0.8, (0, 0, 0), 0.0, 0), "polymer": ((0.045, 0.05, 0.056), 0.5, 0.0, (0, 0, 0), 0.0, 0), "gunblue": ((0.10, 0.17, 0.24), 0.4, 0.0, (0, 0, 0), 0.0, 0),
               "screen": ((0.02, 0.035, 0.035), 0.12, 0.0, (0, 0, 0), 0.0, 0), "seg": ((0.05, 0.25, 0.12), 0.4, 0.0, (0.12, 0.85, 0.36), 0.0, 0), "hollow": ((0.012, 0.012, 0.013), 0.9, 0.0, (0, 0, 0), 0.0, 0), "cavity": ((0.055, 0.043, 0.033), 1.0, 0.0, (0, 0, 0), 0.05, 0)}.items():
    MATS[_n] = _m
    if _n not in MAT_ID:
        MAT_ID[_n] = len(MAT_ID)


class Group:
    def __init__(self, name, dir=(0, 0, 1), travel=0.0, t0=0.0, t1=1.0, spin=0.0, pivot=(0, 0, 0)):
        self.name, self.mesh = name, Mesh()
        d = np.array(dir, float)
        self.meta = dict(name=name, dir=[round(float(v), 5) for v in d / np.linalg.norm(d)], travel=travel, t0=t0, t1=t1, spin=spin,
                         pivot=[round(float(v), 3) for v in pivot])


def subdivide(P, N, L, max_iter=9):
    """split every edge longer than L at its midpoint; the rule depends on the edge alone, so neighbours stay joined"""
    for _ in range(max_iter):
        el = np.stack([np.linalg.norm(P[:, (i + 1) % 3] - P[:, i], axis=1) for i in range(3)], 1)
        mark = el > L
        k = mark.sum(1)
        if not k.any():
            break
        outP, outN = [P[k == 0]], [N[k == 0]]

        def rolled(sel, s):
            idx = (np.arange(3)[None, :] + s[:, None]) % 3
            p = np.take_along_axis(P[sel], idx[:, :, None], 1); n = np.take_along_axis(N[sel], idx[:, :, None], 1)
            return p, n

        def mid(p, n, i, j):
            m = (p[:, i] + p[:, j]) / 2
            nn = n[:, i] + n[:, j]
            return m, nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)

        def emit(tris):
            for tp, tn in tris:
                outP.append(np.stack(tp, 1)); outN.append(np.stack(tn, 1))

        sel = k == 1
        if sel.any():
            p, n = rolled(sel, np.argmax(mark[sel], 1))
            m, mn = mid(p, n, 0, 1)
            emit([((p[:, 0], m, p[:, 2]), (n[:, 0], mn, n[:, 2])), ((m, p[:, 1], p[:, 2]), (mn, n[:, 1], n[:, 2]))])
        sel = k == 2
        if sel.any():
            p, n = rolled(sel, (np.argmin(mark[sel], 1) + 1) % 3)
            ab, abn = mid(p, n, 0, 1); bc, bcn = mid(p, n, 1, 2)
            emit([((ab, p[:, 1], bc), (abn, n[:, 1], bcn)), ((p[:, 0], ab, bc), (n[:, 0], abn, bcn)), ((p[:, 0], bc, p[:, 2]), (n[:, 0], bcn, n[:, 2]))])
        sel = k == 3
        if sel.any():
            p, n = P[sel], N[sel]
            ab, abn = mid(p, n, 0, 1); bc, bcn = mid(p, n, 1, 2); ca, can = mid(p, n, 2, 0)
            emit([((p[:, 0], ab, ca), (n[:, 0], abn, can)), ((ab, p[:, 1], bc), (abn, n[:, 1], bcn)),
                  ((ca, bc, p[:, 2]), (can, bcn, n[:, 2])), ((ab, bc, ca), (abn, bcn, can))])
        P, N = np.concatenate(outP), np.concatenate(outN)
    return P, N


def octenc(n):
    n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    p = n[:, :2] / np.abs(n).sum(1, keepdims=True)
    sg = np.where(p >= 0, 1.0, -1.0)
    w = (1 - np.abs(p[:, ::-1])) * sg
    p = np.where((n[:, 2] < 0)[:, None], w, p)
    return np.round(np.clip(p, -1, 1) * 32767).astype(np.int16)


def octdec(e):
    e = e.astype(np.float64) / 32767
    v = np.concatenate([e, (1 - np.abs(e).sum(1))[:, None]], 1)
    t = np.maximum(-v[:, 2], 0)
    v[:, 0] += np.where(v[:, 0] >= 0, -t, t); v[:, 1] += np.where(v[:, 1] >= 0, -t, t)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def export(name, groups, anchors, path, L=11.0, ao_dist=70.0, ao_samples=192, extra=None):
    soups = []
    for gi, g in enumerate(groups):
        P, N, M = g.mesh.arrays()
        for mid in np.unique(M):
            p, n = subdivide(P[M == mid].astype(np.float64), N[M == mid].astype(np.float64), L)
            soups.append((gi, int(mid), p, n))
    allp = np.concatenate([s[2].reshape(-1, 3) for s in soups])
    lo, hi = allp.min(0), allp.max(0)
    center, scale = (lo + hi) / 2, float((hi - lo).max() / 2 * 1.0005)

    chunks = []      # (group, mat, verts int16 (k,5), tris (m,3))
    def chunk(gi, mid, p, n):
        q = np.round((p.reshape(-1, 3) - center) / scale * 32767).astype(np.int16)
        key = np.concatenate([q, octenc(n.reshape(-1, 3))], 1)
        uniq, inv = np.unique(key, axis=0, return_inverse=True)
        tri = inv.reshape(-1, 3)
        if len(uniq) > 65535:
            c = p.mean(1); ax = int(np.argmax(c.max(0) - c.min(0))); m = np.median(c[:, ax]); a = c[:, ax] < m
            chunk(gi, mid, p[a], n[a]); chunk(gi, mid, p[~a], n[~a]); return
        ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
        chunks.append((gi, mid, uniq, tri[ok]))
    for gi, mid, p, n in soups:
        chunk(gi, mid, p, n)

    # light baked at each vertex: assembled (everything in place) and apart (the part on its own)
    V = np.concatenate([c[2] for c in chunks])
    pos = V[:, :3].astype(np.float64) / 32767 * scale + center
    nrm = octdec(V[:, 3:5])
    vg = np.concatenate([np.full(len(c[2]), c[0], np.int32) for c in chunks])
    tp, tg, base = [], [], 0
    for gi, mid, uniq, tri in chunks:
        tp.append(pos[base:base + len(uniq)][tri].reshape(-1, 9)); tg.append(np.full(len(tri), gi, np.int32)); base += len(uniq)
    tp, tg = np.concatenate(tp).astype(np.float32), np.concatenate(tg)
    tmp = path + ".tmp"
    rec = np.zeros(len(tp), dtype=[("p", "<f4", 9), ("g", "<i4")]); rec["p"], rec["g"] = tp, tg
    with open(tmp + ".tris", "wb") as f:
        f.write(struct.pack("<i", len(tp))); f.write(rec.tobytes())
    rec = np.zeros(len(pos), dtype=[("p", "<f4", 3), ("n", "<f4", 3), ("g", "<i4")]); rec["p"], rec["n"], rec["g"] = pos, nrm, vg
    with open(tmp + ".pts", "wb") as f:
        f.write(struct.pack("<i", len(pos))); f.write(rec.tobytes())
    subprocess.run([os.path.join(HERE, "ao"), tmp + ".tris", tmp + ".pts", tmp + ".ao", str(ao_dist), str(ao_samples)], check=True)
    ao = np.fromfile(tmp + ".ao", dtype="<f4").reshape(-1, 2)
    for e in (".tris", ".pts", ".ao"):
        os.remove(tmp + e)
    ao = np.clip(ao, 0, 1) ** 1.15

    vb = np.zeros(len(V), dtype=[("p", "<i2", 3), ("a", "u1", 2), ("n", "<i2", 2)])
    vb["p"], vb["n"], vb["a"] = V[:, :3], V[:, 3:5], np.round(ao * 255).astype(np.uint8)
    ranges, ib, vfirst, ifirst = [], [], 0, 0
    for gi, mid, uniq, tri in chunks:
        ranges.append([gi, mid, vfirst, len(uniq), ifirst, tri.size])
        ib.append(tri.astype("<u2").reshape(-1)); vfirst += len(uniq); ifirst += tri.size
    ib = np.concatenate(ib)
    used = sorted({r[1] for r in ranges})
    names = list(MATS)
    mats = {str(i): dict(a=list(MATS[names[i]][0]), r=MATS[names[i]][1], m=MATS[names[i]][2], e=list(MATS[names[i]][3]), b=MATS[names[i]][4], s=MATS[names[i]][5], n=names[i]) for i in used}
    gmeta = []
    for gi, g in enumerate(groups):
        pts = np.concatenate([s[2].reshape(-1, 3) for s in soups if s[0] == gi])
        gmeta.append(dict(g.meta, lo=[round(float(v), 2) for v in pts.min(0)], hi=[round(float(v), 2) for v in pts.max(0)]))
    head = dict(name=name, center=[round(float(v), 4) for v in center], scale=round(scale, 5), verts=int(len(vb)), indices=int(len(ib)),
                groups=gmeta, ranges=ranges, mats=mats, anchors=anchors)
    head.update(extra or {})
    js = json.dumps(head, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    data = b"K3D1" + struct.pack("<I", len(js)) + js + vb.tobytes() + ib.tobytes()
    with open(path, "wb") as f:
        f.write(data)
    print(f"{name}: {len(vb)} vertices, {len(ib) // 3} triangles, {len(ranges)} ranges, {len(groups)} groups, {len(data) / 1024:.0f} KB")


# ---------------------------------------------------------------- KJC enclosure (from the STEP file)
def kjc(step):
    body = Group("body")
    cover = Group("cover", travel=205, t0=0.20, t1=0.66)
    plate = Group("plate", travel=112, t0=0.50, t1=0.97)
    bolts, body_pts = [], None
    for name, P, N, T in load_step(step):
        if name == "Body1":
            c = (P.min(0) + P.max(0)) / 2
            g = Group("bolt", travel=350, spin=5 * 2 * np.pi, pivot=(c[0], c[1], 0))
            g.mesh.add(P, N, T, "bolt"); bolts.append((np.arctan2(c[0], c[1]) % (2 * np.pi), g, P.max(0)))
        elif name == "Base plate":
            plate.mesh.add(P, N, T, "zinc")
        elif name == "Cover":
            cover.mesh.add(P, N, T, "paint")
        else:
            if name == "Body":
                body_pts = P
            body.mesh.add(P, N, T, "paint")
    bolts.sort(key=lambda b: b[0])
    for k, (_, g, _) in enumerate(bolts):
        g.meta["t0"] = round(0.012 * k, 4); g.meta["t1"] = round(0.012 * k + 0.30, 4)

    ZC, ZI = 45.0, 29.0
    devices = Group("devices", travel=205, t0=0.20, t1=0.66)      # leave with the cover
    entries = Group("entries")
    m = devices.mesh

    def collar(x, y):
        revolve(m, "steel", (x, y, ZC), Z, [(0, 0), (21.5, 0), (21.5, 5.5), (0, 5.5)], sides=6, rot=np.pi / 6)
        revolve(m, "steel", (x, y, ZC + 5.5), Z, [(17, 0), (17, 6), (16, 7), (0, 7)], n=40)
        revolve(m, "shaft", (x, y, 2.0), Z, [(0, 0), (7, 0), (7, ZI - 2.0), (0, ZI - 2.0)], n=20)

    def contact_block(x, y, top="nogreen", holder="block"):
        box(m, holder, (x - 15, y - 21, -14), (x + 15, y + 21, ZI - 3))
        box(m, top, (x - 15, y - 21, -20), (x + 15, y + 21, -14))
        for sx in (-9, 9):
            for sy in (-15, 15):
                revolve(m, "brass", (x + sx, y + sy, -20), (0, 0, -1), [(0, 0), (2.6, 0), (2.6, 2.2), (0, 2.2)], n=10)

    def pushbutton(x, y, colour):
        collar(x, y)
        revolve(m, colour, (x, y, ZC + 12.5), Z, [(13.5, 0), (13.5, 6)] + [(r, 6 + h) for r, h in dome(13.5, 2.2)], n=40)
        contact_block(x, y, "nogreen" if colour == "green" else "ncred")

    def lamp(x, y, lens):
        collar(x, y)
        revolve(m, "steel", (x, y, ZC + 12.5), Z, [(15.5, 0), (15.5, 2.5), (14, 2.5)], n=40)
        revolve(m, lens, (x, y, ZC + 12.5), Z, [(14, 0), (14, 3)] + [(r, 3 + h) for r, h in dome(14, 7.5, 10)], n=40)
        contact_block(x, y, "ivory", "ivory")

    def lever(x, y, angle, z0):
        c, s = np.cos(angle), np.sin(angle)
        Lh, W, H = 21.0, 4.6, 7.5
        pts = [np.array([x + a * c - b * s, y + a * s + b * c]) for a, b in [(-Lh, -W), (Lh, -W), (Lh, W), (-Lh, W)]]
        tp, tn = [], []
        top = [np.array([p[0], p[1], z0 + H]) for p in pts]; bot = [np.array([p[0], p[1], z0]) for p in pts]
        n = np.array([0, 0, 1.0]); tp += [[top[0], top[1], top[2]], [top[0], top[2], top[3]]]; tn += [[n] * 3, [n] * 3]
        for i in range(4):
            j = (i + 1) % 4
            e = top[j] - top[i]; nn = np.array([e[1], -e[0], 0.0]); nn /= np.linalg.norm(nn)
            tp += [[bot[i], bot[j], top[j]], [bot[i], top[j], top[i]]]; tn += [[nn] * 3, [nn] * 3]
        m.tri(np.array(tp), np.array(tn), "black")

    def selector(x, y, angle):
        collar(x, y)
        revolve(m, "black", (x, y, ZC + 12.5), Z, [(15, 0), (15, 9), (13.5, 10.5), (0, 10.5)], n=40)
        lever(x, y, angle, ZC + 23.0)
        contact_block(x, y, "nogreen")

    def estop(x, y):
        collar(x, y)
        revolve(m, "black", (x, y, ZC + 12.5), Z, [(10, 0), (10, 7)], n=28)
        revolve(m, "red", (x, y, ZC + 19.5), Z, [(0, 0), (21, 0), (21, 5)] + [(r, 5 + h) for r, h in dome(21, 7.5, 10)], n=48)
        contact_block(x, y, "ncred")

    X1, X2 = -44.0, 44.0
    lamp(X1, 86, "lensg"); lamp(X2, 86, "lensr")
    pushbutton(X1, 0, "green"); pushbutton(X2, 0, "red")
    selector(X1, -86, np.radians(52)); estop(X2, -86)
    for x in (X1, X2):
        for y in (86, 0, -86):
            box(m, "tag", (x - 17, y + 25.5, ZC), (x + 17, y + 35.5, ZC + 0.8))

    m = plate.mesh
    ZP = -132.2

    def rail(y, x0, x1):
        box(m, "zinc", (x0, y - 17.5, ZP), (x1, y + 17.5, ZP + 1.2))
        box(m, "zinc", (x0, y - 13.5, ZP + 1.2), (x1, y + 13.5, ZP + 7.5))
    rail(-78, -74, 74)
    x = -64.0
    box(m, "block", (x - 8.5, -78 - 22, ZP + 7.5), (x - 0.4, -78 + 22, ZP + 44))
    for k in ["tgrey"] * 11 + ["tblue"] * 3 + ["tearth", "tyellow", "tearth"]:
        w = 6.2
        box(m, k, (x, -78 - 24, ZP + 7.5), (x + w - 0.5, -78 + 24, ZP + 40))
        box(m, k, (x, -78 - 13, ZP + 40), (x + w - 0.5, -78 + 13, ZP + 47))
        for sy in (-18.5, 18.5):
            revolve(m, "brass", (x + (w - 0.5) / 2, -78 + sy, ZP + 40), Z, [(0, 0), (2.1, 0), (2.1, 1.4), (0, 1.4)], n=8)
        x += w
    box(m, "block", (x + 0.2, -78 - 22, ZP + 7.5), (x + 8.3, -78 + 22, ZP + 44))
    rail(52, -74, 74)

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

    m = entries.mesh
    sel = (body_pts[:, 2] > -110) & (body_pts[:, 2] < -50)
    ywall = float(body_pts[sel][:, 1].min())
    DOWN = (0, -1, 0)
    for gx in (-48.0, 48.0):
        place_gland(m, (gx, ywall, -88.0), DOWN)
        revolve(m, "cable", (gx, ywall - 60, -88), DOWN, [(7.7, 0), (7.7, 44), (0, 44)], n=28)

    top = max(bolts, key=lambda b: b[2][0] + b[2][1])       # the bolt nearest the upper right corner
    bi = 3 + [b[1] for b in bolts].index(top[1])
    anchors = {
        "bolts": [round(float(top[1].meta["pivot"][0]), 1), round(float(top[1].meta["pivot"][1]), 1), 23.0, bi],
        "cover": [140.5, 96.0, 22.0, 1],
        "plate": [80.0, 6.0, ZP + 1.0, 2],
        "body": [140.5, -96.0, -84.0, 0],
        "devices": [-40.0, 52.0, ZP + 74.0, 2],
        "blocks": [X2 + 15.0, 0.0, 4.0, 1],
        "terminals": [-20.0, -78.0, ZP + 47.0, 2],
        "entries": [48.0, round(ywall - 22.0, 1), -88.0, 4 + len(bolts)],
    }
    groups = [body, cover, plate] + [b[1] for b in bolts] + [devices, entries]
    return groups, anchors


# ---------------------------------------------------------------- illustrative models
def thread(r, h0, h1, pitch=1.6, depth=0.75):
    pts, h, up = [], h0, True
    while h < h1 - 1e-6:
        pts.append((r if up else r - depth, h)); h += pitch / 2; up = not up
    pts.append((r, h1))
    return pts


def hexnut(mesh, mat, base, axis, R, h, hole, rot=0.0):
    """hexagonal prism with a round hole; R is across the corners / 2"""
    revolve(mesh, mat, base, axis, [(hole * 0.985, 0), (R, 0), (R, h), (hole * 0.985, h)], sides=6, rot=rot)
    revolve(mesh, mat, base, axis, [(hole, h), (hole, 0)], n=32)


# M20B cable gland: ten bodies along one axis, cached by step_to_npz.py from the STEP file
GLAND_PARTS = [  # name, material, travel when taken apart, turns
    ("back nut", "gland", 90, 2.5), ("outer seal", "cable", 63, 0), ("ferrule", "brass", 47.5, 0), ("body", "gland", 44, 0), ("clamping ring", "brass", 14, 0),
    ("cone", "brass", 0, 0), ("entry", "gland", -21, 0), ("inner seal", "cable", -4, 0), ("washer", "tgrey", -41, 0), ("locknut", "gland", -44, -2.5)]


def gland_parts(kind):
    z = np.load(os.environ.get("KAYSONS_GLAND", os.path.join(HERE, "m20b_%s.npz")) % kind)
    return [(z[f"{i}_P"], z[f"{i}_N"], z[f"{i}_T"]) for i in range(10)]


def place_gland(mesh, base, axis, seat=-38.85):
    """the gland screwed into a wall at base: its entry flange on the wall, the back nut pointing along axis. Outer parts only."""
    z = np.array(axis, float); z /= np.linalg.norm(z)
    a = np.array([1.0, 0, 0]) if abs(z[0]) < 0.9 else np.array([0, 1.0, 0])
    x = np.cross(a, z); x /= np.linalg.norm(x); R = np.stack([x, np.cross(z, x), z])
    parts = gland_parts("coarse")
    for i in (0, 3, 6):
        P, N, T = parts[i]
        T = T[P[T][:, :, 2].mean(1) > seat - 0.01]            # the thread inside the wall is not seen
        P = P - np.array([0, 0, seat])
        mesh.add(P @ R + np.array(base, float), N @ R, T, "gland")


def gland():
    groups = []
    turn = lambda a: np.column_stack([a[:, 2], a[:, 1], -a[:, 0]])          # the gland lies along x, entry thread to the left
    for (name, mat, travel, turns), (P, N, T) in zip(GLAND_PARTS, gland_parts("fine")):
        d = 1 if travel >= 0 else -1
        g = Group(name, dir=(d, 0, 0), travel=abs(travel), t0=0.0, t1=1.0, spin=abs(turns) * 2 * np.pi)
        g.mesh.add(turn(P), turn(N), T, mat); groups.append(g)
    return groups, {"back": [12.0, 14.0, 0.0, 0], "body": [-10.0, 12.0, 0.0, 3], "entry": [-37.0, 12.0, 0.0, 6]}


def operators():
    panel = Group("panel")
    heads = Group("heads", dir=(0, 0, 1), travel=34, t0=0.0, t1=0.9)
    blocks = Group("contact blocks", dir=(0, 0, -1), travel=40, t0=0.1, t1=1.0)
    T = 5.0
    box(panel.mesh, "paint", (-76, -84, -T), (76, 84, 0))
    spots = [(-36, 40, "lampg"), (36, 40, "pbred"), (-36, -40, "sel"), (36, -40, "estop")]
    for x, y, kind in spots:
        m = heads.mesh
        revolve(m, "steel", (x, y, 0), Z, [(0, 0), (21.5, 0), (21.5, 5.5), (0, 5.5)], sides=6, rot=np.pi / 6)
        revolve(m, "steel", (x, y, 5.5), Z, [(17, 0), (17, 6), (16, 7), (0, 7)], n=40)
        if kind == "lampg":
            revolve(m, "steel", (x, y, 12.5), Z, [(15.5, 0), (15.5, 2.5), (14, 2.5)], n=40)
            revolve(m, "lensg", (x, y, 12.5), Z, [(14, 0), (14, 3)] + [(r, 3 + h) for r, h in dome(14, 7.5, 10)], n=40)
        elif kind == "pbred":
            revolve(m, "red", (x, y, 12.5), Z, [(13.5, 0), (13.5, 6)] + [(r, 6 + h) for r, h in dome(13.5, 2.2)], n=40)
        elif kind == "sel":
            revolve(m, "black", (x, y, 12.5), Z, [(15, 0), (15, 9), (13.5, 10.5), (0, 10.5)], n=40)
            box(m, "black", (x - 4.6, y - 21, 23), (x + 4.6, y + 21, 30.5))
        else:
            revolve(m, "black", (x, y, 12.5), Z, [(10, 0), (10, 7)], n=28)
            revolve(m, "red", (x, y, 19.5), Z, [(0, 0), (21, 0), (21, 5)] + [(r, 5 + h) for r, h in dome(21, 7.5, 10)], n=48)
        box(m, "tag", (x - 17, y + 25.5, 0), (x + 17, y + 35.5, 0.8))
        revolve(panel.mesh, "shaft", (x, y, -T - 16), Z, [(0, 0), (11, 0), (11, 16), (0, 16)], n=28)
        b = blocks.mesh
        top = {"lampg": "ivory", "pbred": "ncred", "sel": "nogreen", "estop": "ncred"}[kind]
        box(b, "ivory" if kind == "lampg" else "block", (x - 15, y - 21, -T - 50), (x + 15, y + 21, -T - 16))
        box(b, top, (x - 15, y - 21, -T - 56), (x + 15, y + 21, -T - 50))
        for sx in (-9, 9):
            for sy in (-15, 15):
                revolve(b, "brass", (x + sx, y + sy, -T - 56), (0, 0, -1), [(0, 0), (2.6, 0), (2.6, 2.2), (0, 2.2)], n=10)
    return [panel, heads, blocks], {"heads": [36.0, 40.0, 22.0, 1], "blocks": [36.0, -40.0, -40.0, 2]}


def plug():
    t = np.radians(24)
    a = np.array([0, -np.sin(t), np.cos(t)])           # receptacle axis, tilted down
    up = np.array([0, np.cos(t), np.sin(t)])
    sx = np.array([1.0, 0, 0])
    socket = Group("socket")
    pl = Group("plug", dir=a, travel=128, t0=0.0, t1=1.0)
    m = socket.mesh
    box(m, "paint", (-46, -62, -74), (46, 62, 0))
    box(m, "paint", (-56, -74, -74), (56, 74, -66))
    for bx in (-48, 48):
        for by in (-66, 66):
            revolve(m, "bolt", (bx, by, -66), Z, [(0, 0), (4.6, 0), (4.6, 3.4), (0, 3.4)], sides=6)
    base = np.array([0.0, -4.0, -6.0])
    revolve(m, "paint", base, a, [(0, 0), (36, 0), (36, 50), (38, 50), (38, 56), (31, 56), (31, 12)], n=56)
    revolve(m, "block", base, a, [(31, 12), (0, 12)], n=40)
    for k in range(4):
        ang = np.pi / 4 + k * np.pi / 2
        c = base + 14 * (np.cos(ang) * sx + np.sin(ang) * up)
        revolve(m, "brass", c + a * 12, a, [(3.1, 0), (4.8, 0), (4.8, 9), (3.1, 9), (3.1, 0)], n=20)
    revolve(m, "brass", base + a * 12, a, [(3.4, 0), (5.2, 0), (5.2, 9), (3.4, 9), (3.4, 0)], n=20)
    # hinged cover, open
    phi = np.radians(112)
    H = base + a * 56 + up * 38
    rr = -np.cos(phi) * up + np.sin(phi) * a
    ax = np.cos(phi) * a + np.sin(phi) * up
    cc = H + rr * 39
    revolve(m, "paint", cc - ax * 3.5, ax, [(0, 0), (39, 0), (39, 7), (0, 7)], n=56)
    revolve(m, "cable", cc - ax * 5.0, -ax, [(0, 0), (32, 0), (32, 1.5), (0, 1.5)], n=40)
    revolve(m, "bolt", H - sx * 14, sx, [(0, 0), (4.2, 0), (4.2, 28), (0, 28)], n=20)
    # entry at the top
    place_gland(m, (0, 62, -37), (0, 1, 0))
    revolve(m, "cable", (0, 121, -37), (0, 1, 0), [(7.7, 0), (7.7, 34), (0, 34)], n=28)
    # plug
    m = pl.mesh
    revolve(m, "block", base + a * 14, a, [(0, 0), (29.5, 0), (29.5, 34)], n=48)
    for k in range(4):
        ang = np.pi / 4 + k * np.pi / 2
        c = base + 14 * (np.cos(ang) * sx + np.sin(ang) * up)
        revolve(m, "brass", c + a * 14, -a, [(0, 0), (2.9, 0), (2.9, 17), (1.6, 19), (0, 19)], n=16)
    revolve(m, "brass", base + a * 14, -a, [(0, 0), (3.2, 0), (3.2, 20), (1.8, 22), (0, 22)], n=16)
    revolve(m, "paint", base + a * 48, a, [(29.5, 0), (40, 0), (40, 14), (33, 20), (33, 78), (26, 90), (0, 90)], n=56)
    for k in range(18):          # grip ribs
        ang = k * 2 * np.pi / 18
        c = base + a * 76 + 33.2 * (np.cos(ang) * sx + np.sin(ang) * up)
        revolve(m, "paint", c, a, [(0, 0), (2.0, 0), (2.0, 44), (0, 44)], n=8)
    place_gland(m, base + a * 138, a)
    revolve(m, "cable", base + a * 197, a, [(7.7, 0), (7.7, 48), (0, 48)], n=28)
    return [socket, pl], {"socket": [46.0, 20.0, -30.0, 0], "plug": [float(v) for v in np.round(base + a * 110 + sx * 33, 1)] + [1]}


def tools():
    """the equipment of the process scenes, every group about its own origin; process.js places and moves them. Millimetres, y up."""
    Y, X = (0, 1, 0), (1, 0, 0)
    G = {}
    def new(name): G[name] = Group(name); return G[name].mesh
    # ladle: turns about its spout lip at the origin; the pot stands to the right of it
    m = new("ladle"); c = (86.0, -8.0, 0.0)
    revolve(m, "iron", (c[0], c[1] - 118, 0), Y, [(0, 0), (56, 0), (62, 8), (72, 118), (76, 118), (76, 124), (66, 124)], n=64)
    revolve(m, "lining", (c[0], c[1] - 118, 0), Y, [(66, 124), (60, 60)], n=64)
    revolve(m, "iron", (c[0], c[1] - 40, 0), Y, [(69.5, 0), (73, 0), (73, 14), (70.3, 14)], n=64)
    tube(m, "iron", [(24, -14, -15), (4, -7, -12), (-2, 0, -7)], 4.0, n=10); tube(m, "iron", [(24, -14, 15), (4, -7, 12), (-2, 0, 7)], 4.0, n=10)
    tube(m, "lining", [(30, -15, 0), (14, -8.5, 0), (-1, -3, 0)], 10.0, n=16)
    for sz in (-1, 1):
        revolve(m, "ground", (c[0], c[1] - 30, sz * 70), (0, 0, sz), [(0, 0), (11, 0), (11, 26), (0, 26)], n=28)
    m = new("ladle melt"); revolve(m, "melt", (c[0], c[1] - 14, 0), Y, [(61, 0), (0, 0.5)], n=48)
    m = new("bail")                                       # hangs from the crane, always upright; origin at the trunnion axis
    for sz in (-1, 1):
        box(m, "iron", (-9, -14, sz * 88 - 4), (9, 150, sz * 88 + 4))
    box(m, "iron", (-11, 146, -94), (11, 164, 94))
    revolve(m, "ground", (0, 164, 0), Y, [(8, 0), (8, 200), (0, 200)], n=20)
    m = new("stream"); revolve(m, "melt", (0, -1, 0), Y, [(4.2, 0), (5.4, 1)], n=20)      # one millimetre long, stretched to length
    # mould: two flasks filled with sand
    W, D = 212.0, 262.0
    def flask(name, h, top):
        m = new(name)
        box(m, "iron", (-W, 0, -D), (W, h, -D + 14)); box(m, "iron", (-W, 0, D - 14), (W, h, D)); box(m, "iron", (-W, 0, -D + 14), (-W + 14, h, D - 14)); box(m, "iron", (W - 14, 0, -D + 14), (W, h, D - 14))
        for yy in (0, h - 12):
            box(m, "iron", (-W - 10, yy, -D - 10), (W + 10, yy + 12, -D)); box(m, "iron", (-W - 10, yy, D), (W + 10, yy + 12, D + 10)); box(m, "iron", (-W - 10, yy, -D), (-W, yy + 12, D)); box(m, "iron", (W, yy, -D), (W + 10, yy + 12, D))
        for k in (-120, 0, 120):
            box(m, "iron", (k - 4, 12, D), (k + 4, h - 12, D + 8)); box(m, "iron", (k - 4, 12, -D - 8), (k + 4, h - 12, -D)); box(m, "iron", (W, 12, k * 1.35 - 4), (W + 8, h - 12, k * 1.35 + 4)); box(m, "iron", (-W - 8, 12, k * 1.35 - 4), (-W, h - 12, k * 1.35 + 4))
        for sz in (-1, 1):
            revolve(m, "ground", (0, h / 2, sz * (D + 8)), (0, 0, sz), [(15, 0), (15, 22), (20, 22), (20, 27), (0, 27)], n=28)
        box(m, "sand", (-W + 14, 2, -D + 14), (W - 14, h - top, D - 14))
        return m
    m = flask("drag", 130.0, 4.0); box(m, "cavity", (-140, 125.8, -186), (140, 126.4, 186))
    m = flask("cope", 130.0, 5.0)
    revolve(m, "sand", (-96, 124, 0), Y, [(36, 0), (32, 13), (26, 13), (12, 2)], n=40); revolve(m, "hollow", (-96, 124, 0), Y, [(26, 3), (0, 2.6)], n=40)
    revolve(m, "sand", (96, 124, 0), Y, [(20, 0), (17, 8), (12, 8), (10, 1.6)], n=32); revolve(m, "hollow", (96, 124, 0), Y, [(12, 2), (0, 1.8)], n=32)
    m = new("cup melt"); revolve(m, "melt", (-96, 0, 0), Y, [(25, 0), (0, 0.6)], n=36)
    m = new("riser melt"); revolve(m, "melt", (96, 0, 0), Y, [(11.4, 0), (0, 0.4)], n=28)
    # machining: table with T slots, clamps, spindle and face mill (tip of the cutter at the origin)
    m = new("table"); TW, TD = 300.0, 236.0
    box(m, "machine", (-TW, -46, -TD), (TW, -14, TD))
    ys = [-TD, -150, -50, 50, 150, TD]
    for a, b in zip(ys[:-1], ys[1:]):
        box(m, "ground", (-TW, -14, a + (0 if a == -TD else 9)), (TW, 0, b - (0 if b == TD else 9)))
    box(m, "hollow", (-TW + 0.5, -14, -TD + 1), (TW - 0.5, -12.5, TD - 1))
    m = new("clamp")                                      # origin where the strap meets the lug; strap runs towards +x
    box(m, "iron", (-16, 0, -14), (84, 15, 14)); box(m, "iron", (58, -LUG, -13), (82, 0, 13))
    revolve(m, "ground", (30, 15, 0), Y, [(0, 0), (13, 0), (13, 12), (0, 12)], sides=6); revolve(m, "ground", (30, 27, 0), Y, [(7, 0), (7, 16), (0, 16)], n=24)
    revolve(m, "ground", (30, -LUG, 0), Y, [(7, 0), (7, LUG)], n=24)
    m = new("cutter")
    revolve(m, "polymer", (0, 6, 0), Y, [(0, 0), (27, 0), (30, 4), (30, 30), (22, 38), (0, 38)], n=56)
    for k in range(6):
        t = k * np.pi / 3; u = np.array([np.cos(t), 0, np.sin(t)]); v = np.array([-np.sin(t), 0, np.cos(t)])
        P = [];
        lo, hi = (17, 0.0, -3.2), (33.5, 17.0, 3.2)
        tmp = Mesh(); box(tmp, "insert", lo, hi); p, n, _ = tmp.arrays(); R = np.stack([u, np.array([0, 1.0, 0]), v]); m.tri(p.astype(float) @ R, n.astype(float) @ R, "insert")
        tmp = Mesh(); box(tmp, "ground", (12, 8, 3.2), (31, 30, 9)); p, n, _ = tmp.arrays(); m.tri(p.astype(float) @ R, n.astype(float) @ R, "ground")
    revolve(m, "ground", (0, 44, 0), Y, [(15, 0), (15, 26), (31, 26), (31, 34), (27, 37), (31, 40), (31, 48), (0, 48)], n=48)
    m = new("spindle")
    revolve(m, "ground", (0, 92, 0), Y, [(0, 0), (40, 0), (44, 5), (44, 30), (60, 34), (60, 40)], n=64)
    revolve(m, "machine", (0, 132, 0), Y, [(62, 0), (66, 4), (66, 90), (74, 98), (74, 420), (0, 420)], n=64)
    revolve(m, "ground", (0, 206, 0), Y, [(66.3, 0), (67.4, 1), (67.4, 9), (66.3, 10)], n=64)
    for sx in (-1, 1):
        tube(m, "polymer", [(sx * 48, 238, 48), (sx * 56, 196, 54), (sx * 50, 110, 48), (sx * 34, 62, 34)], 4.2, n=12)
    # finishing: rail with hooks, powder gun (nozzle tip at the origin, pointing to -z)
    m = new("rail"); box(m, "iron", (-420, 152, -8), (420, 178, 8)); box(m, "iron", (-420, 146, -24), (420, 152, 24)); box(m, "iron", (-420, 178, -24), (420, 184, 24))
    for sx in (-1, 1):
        tube(m, "ground", [(sx * 112.5, 148, 0), (sx * 112.5, 70, 0), (sx * 112.5, 12, 0), (sx * 112.5, -1, 5), (sx * 112.5, 0, 12), (sx * 112.5, 9, 17)], 3.4, n=12)
    m = new("gun"); Zp = (0, 0, 1)
    revolve(m, "polymer", (0, 0, 0), Zp, [(3, 0), (9, 1), (13, 22), (13, 40)], n=36)
    revolve(m, "machine", (0, 0, 40), Zp, [(15, 0), (17, 3), (17, 100), (20, 104), (20, 176), (15, 184), (0, 184)], n=44)
    revolve(m, "gunblue", (0, 0, 60), Zp, [(17.4, 0), (17.9, 1), (17.9, 26), (17.4, 27)], n=44)
    hd = np.array([0, -1.0, 0.24]); hd /= np.linalg.norm(hd)
    revolve(m, "gunblue", np.array([0, -10.0, 170.0]), hd, [(0, 0), (17, 0), (18, 30), (16, 108), (13, 114), (0, 114)], n=40)
    tube(m, "gunblue", [(0, -16, 134), (0, -36, 130), (0, -52, 140)], 4.0, n=12)
    e0 = np.array([0, -10.0, 170.0]) + hd * 112
    tube(m, "polymer", [tuple(e0), tuple(e0 + [0, -60, 22]), tuple(e0 + [10, -150, 70]), tuple(e0 + [60, -230, 130])], 9.0, n=14)
    # testing: an insulation tester with ten segments on its screen, and two leads (origin at the foot of the tester)
    m = new("tester")
    box(m, "polymer", (-104, 0, -66), (104, 26, 66)); box(m, "gunblue", (-98, 26, -60), (98, 138, 52)); box(m, "polymer", (-104, 120, -66), (104, 146, 58))
    box(m, "polymer", (-88, 34, 52), (88, 114, 56)); box(m, "screen", (-78, 70, 56), (78, 106, 57.2))
    for kx, mat in ((-62, "red"), (-36, "black")):
        revolve(m, mat, (kx, 50, 56), Zp, [(8, 0), (8, 9), (4, 9), (4, 4)], n=28)
    revolve(m, "machine", (30, 51, 56), Zp, [(0, 0), (12.5, 0), (11.5, 11), (0, 11)], n=40); box(m, "polymer", (28.8, 51, 67), (31.2, 62, 67.8))
    revolve(m, "nogreen", (62, 51, 56), Zp, [(8, 0), (8, 4)] + [(r, 4 + h) for r, h in dome(8, 1.6)], n=32)
    tube(m, "polymer", [(-60, 144, -4), (-60, 172, -4), (60, 172, -4), (60, 144, -4)], 6.0, n=14)
    for k in range(10):
        m = new("seg%d" % k); box(m, "seg", (-71 + k * 14.4, 76, 57.2), (-60.5 + k * 14.4, 84 + k * 1.75, 58.4))
    order = ["ladle", "ladle melt", "bail", "stream", "drag", "cope", "cup melt", "riser melt", "table", "clamp", "cutter", "spindle", "rail", "gun", "tester"] + ["seg%d" % k for k in range(10)]
    # leads: from the tester's sockets to a terminal and to the earth lug, in the enclosure's own frame with the tester standing at TESTER
    T = np.array(TESTER)
    m = new("leads")
    tube(m, "wred", [tuple(T + [-62, 50, 66]), tuple(T + [-66, 46, 120]), (150, -150, 90), (60, -120, 60), (12, -92, 0), (6, -86, -78)], 3.6, n=12)
    tube(m, "wblack", [tuple(T + [-36, 50, 66]), tuple(T + [-34, 44, 124]), (238, -120, 130), (190, -78, 40), (150, -88, -70), (134, -97, -122)], 3.6, n=12)
    revolve(m, "red", (6, -86, -84), (0, 0.05, 1), [(2, 0), (4, 6), (6, 14), (6, 46), (3.6, 52)], n=20)
    revolve(m, "black", (123, -101, -166), np.array([12.0, 4, 44]), [(2, 0), (4, 5), (6, 12), (6, 40), (3.6, 46)], n=20)
    order.append("leads")
    return [G[n] for n in order], {"tip": [0.0, 0.0, 0.0, 0]}


LUG = 6.0            # height of the mounting lug above the machine table
TESTER = (318.0, -232.0, 40.0)


def cluster(P, N, T, cell):
    """merge the vertices that share a small cube; keeps hard edges by keeping one normal per direction in each cube"""
    cid = np.floor(P / cell).astype(np.int64)
    _, cinv = np.unique(cid, axis=0, return_inverse=True); cinv = cinv.reshape(-1)
    cnt = np.bincount(cinv).astype(float)
    C = np.column_stack([np.bincount(cinv, P[:, k]) / cnt for k in range(3)])
    nb = np.round(N * 2.2).astype(np.int64)                    # normals within roughly 25 degrees share a bucket
    key = np.column_stack([cinv, nb])
    _, first, kinv = np.unique(key, axis=0, return_index=True, return_inverse=True); kinv = kinv.reshape(-1)
    kc = np.bincount(kinv).astype(float)
    NN = np.column_stack([np.bincount(kinv, N[:, k]) / kc for k in range(3)])
    NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-12)
    PP = C[cinv[first]]
    tc = cinv[T]
    ok = (tc[:, 0] != tc[:, 1]) & (tc[:, 1] != tc[:, 2]) & (tc[:, 0] != tc[:, 2])
    return PP, NN, kinv[T][ok]


def head():
    """the Type B sensor head, from the STEP file tessellated into models/typeb_cache.npz.
    The stem is upright (STEP Z); the cover joint is inclined 22 degrees, so the cover unscrews along its own axis."""
    z = np.load(os.environ.get("KAYSONS_HEAD", os.path.join(os.path.dirname(os.path.abspath(__file__)), "typeb_cache.npz")))   # made once from Type B.step, see CONTENT_GUIDE.md
    turn = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]])
    parts = {str(n): (turn(z[f"{i}_P"]), turn(z[f"{i}_N"]), z[f"{i}_T"]) for i, n in enumerate(z["names"])}
    names = sorted(parts, key=lambda n: -len(parts[n][2]))            # body, cover, seal ring: by size
    # the cover's axis: the direction of its flat faces; the centre: the middle of its outline seen along that axis
    P, _, T = parts[names[1]]
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(fn, axis=1); fn = fn / np.maximum(ar[:, None], 1e-12)
    w, v = np.linalg.eigh((fn * ar[:, None]).T @ fn)
    ax = v[:, 2] * np.sign(v[1, 2])
    m = np.abs(fn @ ax) > 0.995
    ax = (fn[m] * np.sign(fn[m] @ ax)[:, None] * ar[m, None]).sum(0); ax /= np.linalg.norm(ax)
    e1 = np.cross(ax, [0, 0, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    c0 = (P @ e1).min() / 2 * e1 + (P @ e1).max() / 2 * e1 + (P @ e2).min() / 2 * e2 + (P @ e2).max() / 2 * e2
    top = float(((P - c0) @ ax).max())
    print("head: cover axis", np.round(ax, 4), "tilt", round(float(np.degrees(np.arccos(ax[1]))), 2), "deg, centre", np.round(c0, 2), "top", round(top, 1))
    axis, piv = tuple(float(q) for q in ax), tuple(float(q) for q in c0)
    body = Group("body")
    lid = Group("cover", dir=axis, travel=60, t0=0.0, t1=0.85, spin=1.25 * 2 * np.pi, pivot=piv)
    ring = Group("seal ring", dir=axis, travel=21, t0=0.3, t1=1.0, pivot=piv)
    body.mesh.add(*parts[names[0]], "paint"); lid.mesh.add(*parts[names[1]], "paint")
    # four thread flanks in the two cable entries cannot be meshed (see tess.DROPPED): a plain bore at the thread's outer radius closes the holes behind the flanks that can
    for i in range(int(z["ndrop"]) if "ndrop" in z else 0):
        d = turn(z[f"drop_{i}"])
        cy, cz = (d[:, 1].min() + d[:, 1].max()) / 2, (d[:, 2].min() + d[:, 2].max()) / 2
        r = float(np.hypot(d[:, 1] - cy, d[:, 2] - cz).max()) + 0.02
        x0, x1 = float(d[:, 0].min()), float(d[:, 0].max())
        if i % 2 == 0:
            revolve(body.mesh, "paint", (x0, cy, cz), (1, 0, 0), [(r, x1 - x0), (r, 0)], n=40)
    groups = [body, lid]
    if len(names) > 2:
        ring.mesh.add(*parts[names[2]], "black"); groups.append(ring)
    a_cov = c0 + ax * (top - 6) + e2 * 0 + np.array([0.0, 0.0, 44.0])
    return groups, {"cover": [round(float(a_cov[0]), 1), round(float(a_cov[1]), 1), round(float(a_cov[2]), 1), 1], "body": [16.0, -34.0, 22.0, 0]}


if __name__ == "__main__":
    step, out = sys.argv[1], sys.argv[2]
    only = sys.argv[3:] or ["kjc", "gland", "operators", "plug", "head", "tools"]
    os.makedirs(out, exist_ok=True)
    if "kjc" in only:
        g, a = kjc(step); export("kjc", g, a, os.path.join(out, "kjc.k3d"), L=float(os.environ.get("KJC_L", "16")), ao_dist=75.0, extra={"source": "STEP"})
    if "family" in only:
        g, a = family(); export("family", g, a, os.path.join(out, "family.k3d"), L=40.0, ao_dist=160.0, ao_samples=96, extra={"source": "STEP"})
    for nm, fn, L, D in (("gland", gland, 5.0, 20.0), ("operators", operators, 9.0, 40.0), ("plug", plug, 9.0, 45.0), ("head", head, 8.0, 40.0), ("tools", tools, 48.0, 60.0)):
        if nm in only:
            g, a = fn(); export(nm, g, a, os.path.join(out, nm + ".k3d"), L=L, ao_dist=D, extra={"source": "STEP" if nm in ("head", "gland") else "illustration"})
