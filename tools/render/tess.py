import os, time
"""Tessellate the B-rep solids of a STEP file into triangles with exact surface normals.
Edges are sampled once and shared by both neighbouring faces, so the mesh is watertight."""
import numpy as np
from scipy.spatial import Delaunay
from scipy.interpolate import BSpline
from step import Step

TWO_PI = 2 * np.pi


class Tess:
    def __init__(self, step, unit_mm, chord_mm=0.03, line_mm=14.0):
        self.s, self.k = step, unit_mm
        self.chord = chord_mm / unit_mm          # chord tolerance in file units
        self.line = line_mm / unit_mm            # spacing along straight edges
        self.edge_cache = {}
        self.warn = []

    # ---------------- curves ----------------
    def arc_step(self, r):
        r = max(r, 1e-9)
        d = np.sqrt(8 * self.chord / r)
        return float(np.clip(d, TWO_PI / 128, TWO_PI / 12))

    def edge_points(self, ec):
        """3D samples of an EDGE_CURVE from its first to its second vertex."""
        if ec in self.edge_cache:
            return self.edge_cache[ec]
        s = self.s
        _, v1, v2, curve, sense = s.args(ec)
        p1, p2 = s.point(s.args(v1)[1]), s.point(s.args(v2)[1])
        closed = int(v1) == int(v2)
        fwd = sense == "T"
        name = s.name(curve)
        if name == "LINE":
            n = max(1, int(np.ceil(np.linalg.norm(p2 - p1) / self.line)))
            pts = p1 + (p2 - p1) * np.linspace(0, 1, n + 1)[:, None]
        elif name in ("CIRCLE", "ELLIPSE"):
            a = s.args(curve)
            o, x, y, z = s.placement(a[1])
            ra, rb = (a[2], a[2]) if name == "CIRCLE" else (a[2], a[3])
            ang = lambda p: np.arctan2(np.dot(p - o, y) / rb, np.dot(p - o, x) / ra)
            t1 = ang(p1)
            if closed:
                t2 = t1 + (TWO_PI if fwd else -TWO_PI)
            else:
                t2 = ang(p2)
                if fwd and t2 <= t1 + 1e-9:
                    t2 += TWO_PI
                if not fwd and t2 >= t1 - 1e-9:
                    t2 -= TWO_PI
            n = max(2 if not closed else 12, int(np.ceil(abs(t2 - t1) / self.arc_step(max(ra, rb)))))
            t = np.linspace(t1, t2, n + 1)
            pts = o + ra * np.cos(t)[:, None] * x + rb * np.sin(t)[:, None] * y
        elif name == "B_SPLINE_CURVE_WITH_KNOTS" or name == "&":
            if name == "&":
                a = s.args(curve)
                b = a["B_SPLINE_CURVE"]
                kk = a["B_SPLINE_CURVE_WITH_KNOTS"]
                deg, cps = int(b[0]), b[1]
                mults, knots = kk[0], kk[1]
                w = np.array(a["RATIONAL_B_SPLINE_CURVE"][0], float) if "RATIONAL_B_SPLINE_CURVE" in a else None
            else:
                a = s.args(curve)
                deg, cps, mults, knots, w = int(a[1]), a[2], a[6], a[7], None
            P = np.array([s.point(c) for c in cps])
            t = np.repeat(np.array(knots, float), np.array(mults, int))
            if w is not None:
                spl = BSpline(t, np.hstack([P * w[:, None], w[:, None]]), deg)
                ev = lambda u: (lambda q: q[:, :3] / q[:, 3:4])(spl(u))
            else:
                spl = BSpline(t, P, deg)
                ev = spl
            ta, tb = t[deg], t[-deg - 1]
            # parameters of the two vertices: nearest on a fine sampling, then local refinement
            fine = np.linspace(ta, tb, 801)
            F = ev(fine)

            def param(p, prefer):
                d = np.linalg.norm(F - p, axis=1)
                i = int(np.argmin(d))
                if closed:
                    return prefer
                lo, hi = fine[max(0, i - 1)], fine[min(len(fine) - 1, i + 1)]
                for _ in range(30):
                    m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
                    if np.linalg.norm(ev(np.array([m1]))[0] - p) < np.linalg.norm(ev(np.array([m2]))[0] - p):
                        hi = m2
                    else:
                        lo = m1
                return (lo + hi) / 2
            u1 = param(p1, ta if fwd else tb)
            u2 = param(p2, tb if fwd else ta)
            if closed:
                u1, u2 = (ta, tb) if fwd else (tb, ta)
            # segments from the turning of the tangent and the length
            probe = ev(np.linspace(u1, u2, 65))
            d = np.diff(probe, axis=0)
            L = np.linalg.norm(d, axis=1)
            d = d / np.maximum(L[:, None], 1e-12)
            turn = np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1)).sum()
            n = int(np.clip(max(np.ceil(turn / 0.11), np.ceil(L.sum() / self.line)), 1, 64))
            pts = ev(np.linspace(u1, u2, n + 1))
        else:
            raise ValueError("curve " + name)
        pts = np.array(pts, float)
        pts[0] = p1
        pts[-1] = p2          # exact vertices, so neighbouring edges meet
        self.edge_cache[ec] = pts
        return pts

    # ---------------- surfaces ----------------
    def surface(self, sid):
        """returns dict(params(P)->(u,v,degenerate), eval(u,v)->(P,N), period=(pu,pv), step=(du,dv))"""
        s = self.s
        name = s.name(sid)
        a = s.args(sid)
        if name in ("PLANE", "CYLINDRICAL_SURFACE", "CONICAL_SURFACE", "SPHERICAL_SURFACE", "TOROIDAL_SURFACE"):
            o, x, y, z = s.placement(a[1])
            loc = lambda P: ((P - o) @ x, (P - o) @ y, (P - o) @ z)
        if name == "PLANE":
            def params(P):
                lx, ly, lz = loc(P)
                return lx, ly, np.zeros(len(P), bool)

            def ev(u, v):
                return o + u[:, None] * x + v[:, None] * y, np.tile(z, (len(u), 1))
            return dict(params=params, ev=ev, period=(None, None), step=(None, None), kind="plane")
        if name == "CYLINDRICAL_SURFACE":
            r = a[2]

            def params(P):
                lx, ly, lz = loc(P)
                return np.arctan2(ly, lx), lz, np.zeros(len(P), bool)

            def ev(u, v):
                rad = np.cos(u)[:, None] * x + np.sin(u)[:, None] * y
                return o + r * rad + v[:, None] * z, rad
            return dict(params=params, ev=ev, period=(TWO_PI, None), step=(self.arc_step(r), None), kind="cyl")
        if name == "CONICAL_SURFACE":
            r, al = a[2], a[3]
            ta, ca, sa = np.tan(al), np.cos(al), np.sin(al)

            def params(P):
                lx, ly, lz = loc(P)
                rr = np.hypot(lx, ly)
                return np.arctan2(ly, lx), lz, rr < 1e-7 * max(1.0, abs(r))

            def ev(u, v):
                rad = np.cos(u)[:, None] * x + np.sin(u)[:, None] * y
                R = (r + v * ta)[:, None]
                n = rad * ca - z * sa
                return o + R * rad + v[:, None] * z, n * np.where(R >= 0, 1.0, -1.0)
            self._cone = (r, ta)
            return dict(params=params, ev=ev, period=(TWO_PI, None), step=("cone", None), kind="cone", r=r, ta=ta)
        if name == "SPHERICAL_SURFACE":
            r = a[2]

            def params(P):
                lx, ly, lz = loc(P)
                rr = np.hypot(lx, ly)
                return np.arctan2(ly, lx), np.arctan2(lz, rr), rr < 1e-7 * r

            def ev(u, v):
                n = np.cos(v)[:, None] * (np.cos(u)[:, None] * x + np.sin(u)[:, None] * y) + np.sin(v)[:, None] * z
                return o + r * n, n
            st = self.arc_step(r)
            return dict(params=params, ev=ev, period=(TWO_PI, None), step=(st, st), kind="sph")
        if name == "TOROIDAL_SURFACE":
            R, r = a[2], a[3]

            def params(P):
                lx, ly, lz = loc(P)
                rr = np.hypot(lx, ly)
                return np.arctan2(ly, lx), np.arctan2(lz, rr - R), np.zeros(len(P), bool)

            def ev(u, v):
                rad = np.cos(u)[:, None] * x + np.sin(u)[:, None] * y
                n = np.cos(v)[:, None] * rad + np.sin(v)[:, None] * z
                return o + R * rad + r * n, n
            return dict(params=params, ev=ev, period=(TWO_PI, TWO_PI), step=(self.arc_step(R + r), self.arc_step(r)), kind="tor")
        if name == "B_SPLINE_SURFACE_WITH_KNOTS":
            du, dv = int(a[1]), int(a[2])
            P = np.array([[s.point(c) for c in row] for row in a[3]])
            tu = np.repeat(np.array(a[10], float), np.array(a[8], int))
            tv = np.repeat(np.array(a[11], float), np.array(a[9], int))
            nu, nv = P.shape[0], P.shape[1]
            Bu = BSpline(tu, np.eye(nu), du)
            Bv = BSpline(tv, np.eye(nv), dv)
            Bu1, Bv1 = Bu.derivative(), Bv.derivative()
            ua, ub, va, vb = tu[du], tu[-du - 1], tv[dv], tv[-dv - 1]

            def raw(u, v):
                Nu, Nv = Bu(u), Bv(v)
                S = np.einsum("pi,pj,ijk->pk", Nu, Nv, P)
                Su = np.einsum("pi,pj,ijk->pk", Bu1(u), Nv, P)
                Sv = np.einsum("pi,pj,ijk->pk", Nu, Bv1(v), P)
                return S, Su, Sv

            gu, gv = np.meshgrid(np.linspace(ua, ub, 25), np.linspace(va, vb, 25), indexing="ij")
            G = raw(gu.ravel(), gv.ravel())[0]

            def params(Q):
                d = np.linalg.norm(Q[:, None, :] - G[None, :, :], axis=2)
                i = d.argmin(1)
                u, v = gu.ravel()[i].copy(), gv.ravel()[i].copy()
                for _ in range(25):
                    S, Su, Sv = raw(u, v)
                    e = S - Q
                    a11, a12, a22 = (Su * Su).sum(1), (Su * Sv).sum(1), (Sv * Sv).sum(1)
                    b1, b2 = (e * Su).sum(1), (e * Sv).sum(1)
                    det = a11 * a22 - a12 * a12
                    det = np.where(np.abs(det) < 1e-18, 1e-18, det)
                    u = np.clip(u - (a22 * b1 - a12 * b2) / det, ua, ub)
                    v = np.clip(v - (a11 * b2 - a12 * b1) / det, va, vb)
                self._proj_err = float(np.linalg.norm(raw(u, v)[0] - Q, axis=1).max())
                return u, v, np.zeros(len(Q), bool)

            def ev(u, v):
                S, Su, Sv = raw(np.clip(u, ua, ub), np.clip(v, va, vb))
                n = np.cross(Su, Sv)
                ln = np.linalg.norm(n, axis=1, keepdims=True)
                return S, n / np.maximum(ln, 1e-12)

            # spacing from how much the iso-curves turn
            def turning(Pts):
                d = np.diff(Pts, axis=0)
                d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12)
                return np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1)).sum()
            tu_turn = max(turning(raw(np.linspace(ua, ub, 33), np.full(33, vv))[0]) for vv in np.linspace(va, vb, 5))
            tv_turn = max(turning(raw(np.full(33, uu), np.linspace(va, vb, 33))[0]) for uu in np.linspace(ua, ub, 5))
            su = (ub - ua) / float(np.clip(np.ceil(tu_turn / 0.11), 1, 48))
            sv = (vb - va) / float(np.clip(np.ceil(tv_turn / 0.11), 1, 48))
            def grid():
                """the whole patch as a regular mesh, for faces that use the surface untrimmed (thread flanks, swept forms)"""
                tu2 = turning(raw(np.linspace(ua, ub, 769), np.full(769, (va + vb) / 2))[0])
                tv2 = turning(raw(np.full(769, (ua + ub) / 2), np.linspace(va, vb, 769))[0])
                n1 = int(np.clip(np.ceil(tu2 / 0.24), 2, 360)); n2 = int(np.clip(np.ceil(tv2 / 0.24), 2, 360))
                if n1 > 150: n2 = min(n2, 6)          # a long swept strip such as a thread flank needs few steps across
                if n2 > 150: n1 = min(n1, 6)
                uu, vv = np.meshgrid(np.linspace(ua, ub, n1 + 1), np.linspace(va, vb, n2 + 1), indexing="ij")
                S, Nn = ev(uu.ravel(), vv.ravel())
                idx = np.arange((n1 + 1) * (n2 + 1)).reshape(n1 + 1, n2 + 1)
                a_, b_, c_, d_ = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
                return S, Nn, np.vstack([np.column_stack([a_, b_, c_]), np.column_stack([a_, c_, d_])])
            return dict(params=params, ev=ev, period=(None, None), step=(su, sv), kind="bspl", grid=grid)
        raise ValueError("surface " + name)

    # ---------------- faces ----------------
    def face(self, fid):
        s = self.s
        _, bounds, sid, sense = s.args(fid)
        sf = self.surface(sid)
        if sf.get("grid"):
            edge = []
            for bd in bounds:
                loop = s.args(bd)[1]
                if s.name(loop) == "EDGE_LOOP":
                    edge += [self.edge_points(int(s.args(oe)[3])) for oe in s.args(loop)[1]]
            if edge:
                B = np.vstack([np.asarray(e_).reshape(-1, 3) for e_ in edge])
                G, GN, GT = sf["grid"]()
                tol = 0.03 * float((G.max(0) - G.min(0)).max()) + 1e-6
                if np.all(np.abs(B.min(0) - G.min(0)) < tol) and np.all(np.abs(B.max(0) - G.max(0)) < tol):
                    if sense != "T":
                        GN = -GN
                    gg = np.cross(G[GT[:, 1]] - G[GT[:, 0]], G[GT[:, 2]] - G[GT[:, 0]])
                    fl = (gg * GN[GT].mean(1)).sum(1) < 0
                    GT[fl] = GT[fl][:, [0, 2, 1]]
                    return G, GN, GT[np.linalg.norm(gg, axis=1) > 1e-14]
        loops3, loopsuv, loopdeg = [], [], []
        for bd in bounds:
            loop = s.args(bd)[1]
            if s.name(loop) != "EDGE_LOOP":
                continue
            P3, U, V = [], [], []
            joints = []                  # sample index where each edge starts, and whether that vertex is degenerate
            for oe in s.args(loop)[1]:
                ec, orient = s.args(oe)[3], s.args(oe)[4]
                pts = self.edge_points(int(ec))
                if orient != "T":
                    pts = pts[::-1]
                u, v, deg = sf["params"](pts)
                for arr, per in ((u, sf["period"][0]), (v, sf["period"][1])):
                    if per is None:
                        continue
                    # degenerate samples take the parameter of their neighbour inside the edge
                    good = np.where(~deg)[0]
                    if len(good) and deg.any():
                        arr[deg] = arr[good[np.abs(good[None, :] - np.where(deg)[0][:, None]).argmin(1)]]
                    arr[:] = np.unwrap(arr, period=per)
                    if len(pts) >= 3:      # direction of travel around a closed circle is not visible from its ends
                        pass
                    if U and arr is u:
                        arr += per * np.round((U[-1] - arr[0]) / per)
                    if V and arr is v:
                        arr += per * np.round((V[-1] - arr[0]) / per)
                joints.append((len(P3), bool(deg[0])))
                # drop the duplicated joint sample
                P3.extend(pts[:-1]); U.extend(u[:-1]); V.extend(v[:-1])
                last = (u[-1], v[-1])
            U, V, P3 = np.array(U), np.array(V), np.array(P3)
            # closure across periods: a seam met again after a degenerate point (cone apex, pole)
            for arr, per, end in ((U, sf["period"][0], last[0]), (V, sf["period"][1], last[1])):
                if per is None:
                    continue
                miss = end - arr[0]
                if abs(miss) > per / 2 and not joints[0][1]:
                    cut = [j for j, d in joints[1:] if d]
                    if cut:
                        arr[cut[0]:] -= per * np.round(miss / per)
                    else:
                        self.warn.append(f"face #{fid}: loop winds around the surface")
            loops3.append(P3); loopsuv.append(np.column_stack([U, V]))
        if not loops3:
            return None
        return self.triangulate(fid, sf, loops3, loopsuv, sense == "T")

    def triangulate(self, fid, sf, loops3, loopsuv, same):
        """Delaunay in parameter space. A ring of guard points just outside the boundary keeps the
        real boundary points off the convex hull, where collinear points would give sliver triangles."""
        allu = np.vstack(loopsuv)
        du, dv = sf["step"]
        if sf["kind"] == "cone":
            v = allu[:, 1]
            rmax = max(abs(sf["r"] + v.min() * sf["ta"]), abs(sf["r"] + v.max() * sf["ta"]))
            du = self.arc_step(rmax)
        span = np.maximum(allu.max(0) - allu.min(0), 1e-9)
        if sf["kind"] == "plane":
            du = dv = float(max(span))               # one unit = the size of the face
        else:
            if du is None:
                du = span[0]
            if dv is None or sf["kind"] in ("cyl", "cone"):
                dv = min(span[1], self.line)          # same spacing as the straight edges
        sc = np.array([1 / du, 1 / dv])
        loops = [l * sc for l in loopsuv]
        pts = np.vstack(loops)
        p3 = np.vstack(loops3)
        nb = len(pts)
        seg, off = [], 0
        for l in loops:
            n = len(l)
            seg += [(off + i, off + (i + 1) % n) for i in range(n)]
            off += n
        seg0 = np.array(seg)

        def inside(q, sg, P):
            a, b = P[sg[:, 0]], P[sg[:, 1]]
            den = np.where(b[:, 1] == a[:, 1], 1e-30, b[:, 1] - a[:, 1])
            out = np.zeros(len(q), bool)
            if len(q) * len(sg) <= 4e6:
                x, y = q[:, 0][:, None], q[:, 1][:, None]
                cond = (a[:, 1] > y) != (b[:, 1] > y)
                xi = a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / den
                return (cond & (x < xi)).sum(1) % 2 == 1
            # a long boundary: sort the segments into horizontal bands and test each point against its own band only
            ylo, yhi = np.minimum(a[:, 1], b[:, 1]), np.maximum(a[:, 1], b[:, 1])
            y0, y1 = float(ylo.min()), float(yhi.max())
            nb = int(min(8192, max(16, len(sg))))
            k = nb / max(y1 - y0, 1e-30)
            lo_b = np.clip(np.floor((ylo - y0) * k), 0, nb - 1).astype(np.int64); hi_b = np.clip(np.floor((yhi - y0) * k), 0, nb - 1).astype(np.int64)
            cnt = hi_b - lo_b + 1
            seg_idx = np.repeat(np.arange(len(sg)), cnt)
            band = np.repeat(lo_b, cnt) + (np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt))
            order = np.argsort(band, kind="stable"); seg_sorted = seg_idx[order]
            starts = np.searchsorted(band[order], np.arange(nb + 1))
            qb = np.clip(np.floor((q[:, 1] - y0) * k), 0, nb - 1).astype(np.int64)
            qorder = np.argsort(qb, kind="stable"); qstarts = np.searchsorted(qb[qorder], np.arange(nb + 1))
            for bnd in range(nb):
                qi = qorder[qstarts[bnd]:qstarts[bnd + 1]]
                si = seg_sorted[starts[bnd]:starts[bnd + 1]]
                if len(qi) == 0 or len(si) == 0:
                    continue
                x, y = q[qi, 0][:, None], q[qi, 1][:, None]
                aa, bb = a[si], b[si]
                cond = (aa[:, 1] > y) != (bb[:, 1] > y)
                xi = aa[:, 0] + (y - aa[:, 1]) * (bb[:, 0] - aa[:, 0]) / den[si]
                out[qi] = (cond & (x < xi)).sum(1) % 2 == 1
            return out

        def dist_to_boundary(q):
            a, b = pts[seg0[:, 0]], pts[seg0[:, 1]]
            if len(q) * len(a) > 4e6:
                from scipy.spatial import cKDTree
                return cKDTree(np.vstack([a, (a + b) / 2, (3 * a + b) / 4, (a + 3 * b) / 4])).query(q)[0]
            ab = b - a
            t = np.clip(((q[:, None, :] - a) * ab).sum(2) / np.maximum((ab * ab).sum(1), 1e-30), 0, 1)
            return np.linalg.norm(q[:, None, :] - (a + t[:, :, None] * ab), axis=2).min(1)

        # shortest boundary segment sets the guard distance
        seglen = np.linalg.norm(pts[seg0[:, 1]] - pts[seg0[:, 0]], axis=1)
        eps = max(1e-7, 0.02 * float(np.median(seglen[seglen > 1e-12])) if (seglen > 1e-12).any() else 1e-7)
        # guard points: each boundary vertex pushed to the outer side along the bisector
        guards = []
        off = 0
        for l in loops:
            n = len(l)
            prev, nxt = l[np.arange(n) - 1], l[(np.arange(n) + 1) % n]
            d1 = l - prev; d2 = nxt - l
            d1 /= np.maximum(np.linalg.norm(d1, axis=1, keepdims=True), 1e-30)
            d2 /= np.maximum(np.linalg.norm(d2, axis=1, keepdims=True), 1e-30)
            nrm = np.column_stack([d1[:, 1] + d2[:, 1], -(d1[:, 0] + d2[:, 0])])
            ln = np.linalg.norm(nrm, axis=1, keepdims=True)
            nrm = np.where(ln > 1e-9, nrm / np.maximum(ln, 1e-30), np.column_stack([d1[:, 1], -d1[:, 0]]))
            g = l + eps * nrm
            flip = inside(g, seg0, pts)
            g[flip] = (l - eps * nrm)[flip]
            guards.append(g)
            off += n
        guards = np.vstack(guards)

        extra = np.zeros((0, 2))
        if sf["kind"] != "plane":
            lo, hi = pts.min(0), pts.max(0)
            nx, ny = int(np.ceil(hi[0] - lo[0] - 1e-6)), int(np.ceil(hi[1] - lo[1] - 1e-6))
            gx = np.linspace(lo[0], hi[0], nx + 1)[1:-1] if nx > 1 else np.array([(lo[0] + hi[0]) / 2])
            gy = np.linspace(lo[1], hi[1], ny + 1)[1:-1] if ny > 1 else np.array([(lo[1] + hi[1]) / 2])
            if nx > 1 or ny > 1:
                g = np.array(np.meshgrid(gx, gy)).reshape(2, -1).T
                g = g[inside(g, seg0, pts)]
                if len(g):
                    extra = g[dist_to_boundary(g) > 0.55]
        seglist = [tuple(x) for x in seg0]
        real = np.vstack([pts, extra])
        splits = 0
        mids = []                                 # (new point, end a, end b) for split boundary segments
        for it in range(8):
            allp = np.vstack([real, guards])
            nreal = len(real)
            try:
                tri = Delaunay(allp).simplices
            except Exception:
                try:
                    tri = Delaunay(allp, qhull_options="QJ Pp").simplices
                except Exception:
                    return None
            tri = tri[(tri < nreal).all(1)]
            sg = np.array(seglist)
            if len(tri):
                tri = tri[inside(real[tri].mean(1), sg, real)]
            edges = set()
            for a, b, c in tri:
                edges.add((a, b) if a < b else (b, a)); edges.add((b, c) if b < c else (c, b)); edges.add((a, c) if a < c else (c, a))
            missing = [(a, b) for a, b in seglist if ((a, b) if a < b else (b, a)) not in edges and np.linalg.norm(real[a] - real[b]) > 1e-10]
            if not missing:
                break
            new = []
            for a, b in missing:
                m = len(real) + len(new)
                new.append((real[a] + real[b]) / 2)
                mids.append((m, a, b))
                seglist.remove((a, b)); seglist += [(a, m), (m, b)]
            splits += len(new)
            real = np.vstack([real, np.array(new)])
        else:
            self.warn.append(f"face #{fid}: boundary not fully recovered")
            self._bad = True
        self.splits = getattr(self, "splits", 0) + splits
        if not len(tri):
            return None
        uv = real / sc
        P, N = sf["ev"](uv[:, 0], uv[:, 1])
        P[:nb] = p3                               # shared edge samples, exactly
        for m, a, b in mids:                      # a split boundary point stays on the chord its neighbour uses
            P[m] = (P[a] + P[b]) / 2
        if not same:
            N = -N
        g = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
        area = np.linalg.norm(g, axis=1)
        flip = (g * N[tri].mean(1)).sum(1) < 0
        tri[flip] = tri[flip][:, [0, 2, 1]]
        tri = tri[area > 1e-14]
        return P, N, tri

    def solid(self, bid):
        s = self.s
        shell = s.args(bid)[1]
        Ps, Ns, Ts, off = [], [], [], 0
        for f in s.args(shell)[1]:
            _t0 = time.time()
            r = self.face(int(f))
            if os.environ.get("KAYSONS_VERBOSE") and time.time() - _t0 > 1.5: print("slow face", f, self.s.name(int(f)), round(time.time() - _t0, 1), "s", 0 if r is None else len(r[2]), "tris", flush=True)
            if r is None:
                self.warn.append(f"face #{f}: skipped")
                continue
            P, N, T = r
            bad, self._bad = getattr(self, "_bad", False), False
            if bad and len(T) > 3000 and os.environ.get("KAYSONS_DROP_BAD"):
                # a face whose outline could not be rebuilt and came out as thousands of stray triangles: leave it out and remember where it was
                DROPPED.append(P[np.unique(T)] * self.k)
                self.warn.append(f"face #{f}: left out")
                continue
            Ps.append(P); Ns.append(N); Ts.append(T + off); off += len(P)
        return np.vstack(Ps) * self.k, np.vstack(Ns), np.vstack(Ts)


DROPPED = []


def open_edges(P, T, tol=1e-4):
    """number of triangle edges used once after welding equal positions (0 for a closed solid)"""
    key = np.round(P / tol).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    t = inv[T]
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    e.sort(axis=1)
    _, cnt = np.unique(e, axis=0, return_counts=True)
    return int((cnt == 1).sum()), int((cnt > 2).sum())


def load(path):
    s = Step(path)
    unit = 1.0
    for u in s.ids("LENGTH_UNIT"):
        if s.name(u) == "&":
            pre = s.args(u)["SI_UNIT"][0]
            unit = {"MILLI": 1.0, "CENTI": 10.0, None: 1000.0}.get(pre, 1.0)
            break
    import os
    t = Tess(s, unit, chord_mm=float(os.environ.get("KAYSONS_CHORD", "0.03")))
    reps, pname, same, kids = s.solids()
    out = []        # (name, product, P, N, T)
    placed = {}     # brep rep -> list of 4x4
    child_reps = {}
    for r1, lst in kids.items():
        for r2, m1, m2 in lst:
            child_reps.setdefault(r1, []).append(m2 @ np.linalg.inv(m1))
    for rep, items in reps.items():
        if s.name(rep) != "ADVANCED_BREP_SHAPE_REPRESENTATION":
            continue
        owner = [o for o in same.get(rep, [])]
        mats = []
        for o in owner:
            mats += child_reps.get(o, [])
        prod = next((pname[o] for o in owner if o in pname), "")
        if not mats:
            mats = [np.eye(4)]
        for it in items:
            if s.name(it) not in ("MANIFOLD_SOLID_BREP", "BREP_WITH_VOIDS"):
                continue
            P, N, T = t.solid(int(it))
            for m in mats:
                mm = m.copy(); mm[:3, 3] *= unit
                out.append((s.args(it)[0], prod, P @ mm[:3, :3].T + mm[:3, 3], N @ mm[:3, :3].T, T))
    return out, t.warn
