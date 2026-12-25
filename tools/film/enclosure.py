import math, numpy as np
from kit import *
def enclosure(lit=True, plate=False):
    """the enclosure from KJC H.step with operators fitted in the cover; returns named empties"""
    root = empty("enclosure"); K = cad("kjc"); body = empty("body", root); cover = empty("cover", root); bolts = []
    P, N, T = K[14]; mesh("body", P, T, N, "paint", body)
    for i in (17, 18, 19, 20): P, N, T = K[i]; mesh("lug", P, T, N, "paint", body)
    P, N, T = K[15]; mesh("cover", P, T, N, "paint", cover)
    for i in range(14):
        P, N, T = K[i]; c = (P.min(0) + P.max(0)) / 2; e = empty("bolt", root); e.location = v((c[0], c[1], 0)); mesh("bolt", P - np.array([c[0], c[1], 0], np.float32), T, N, "bolt", e); bolts.append(e)
        lathe("washer", "bolt", (0, 0, 9.0), [(6.2, 0), (10.6, 0), (10.6, 1.6), (6.2, 1.6), (6.2, 0)], e, bevel=.25)
    Z = 45.0
    def base(x, y, ring="steel"):
        lathe("nut", ring, (x, y, Z), [(0, 0), (20.6, 0), (21.4, .8), (21.4, 5.2), (20.2, 6.2), (0, 6.2)], cover, sides=6, rot=math.pi / 6, bevel=.5)
        lathe("bezel", ring, (x, y, Z + 6.2), [(17.2, 0), (17.2, 1.6), (16.4, 2.0), (16.4, 3.0), (17.2, 3.4), (17.2, 7.6), (16.2, 8.6), (14.4, 8.6), (14.4, 3)], cover, bevel=.22)
    def button(x, y, c):
        base(x, y); lathe("cap", c, (x, y, Z + 9), [(13.9, 0), (13.9, 8.4), (13.0, 9.6)] + [(r, 9.0 + h) for r, h in dome(12.6, -1.1 if False else 1.0)][1:], cover, bevel=.35)
    def lamp(x, y, c):
        base(x, y); L = "lens" + c
        lathe("lens", L, (x, y, Z + 10), [(14.0, 0), (14.0, 6.0)] + [(r, 6.0 + h) for r, h in dome(14.0, 8.2, 28)][1:], cover, bevel=.2, n=192)
        lathe("inner", L, (x, y, Z + 10.1), [(12.0, 0), (12.0, 4)] + [(r, 4 + h) for r, h in dome(12.0, 7.0, 20)][1:], cover, bevel=0) if False else None
        if lit:                                   # a ribbed diffuser glows behind the clear lens, brightest at its middle
            lathe("diff", "diff" + c, (x, y, Z + 10.2), [(12.6, 0), (12.6, 4.6)] + [(r, 4.6 + h) for r, h in dome(12.6, 5.4, 18)][1:], cover, bevel=0)
            lathe("led", "led" + c, (x, y, Z + 20.21), dome(4.2, .55, 8), cover, bevel=0)
        lathe("seat", "steel", (x, y, Z + 9.6), [(0, .6), (13.4, .6)], cover, bevel=0)
    def selector(x, y, a):
        base(x, y); lathe("disc", "black", (x, y, Z + 9), [(13.9, 0), (13.9, 8), (12.8, 9.2), (0, 9.2)], cover, bevel=.4)
        k = block("lever", "black", (x - 18.5, y - 4.6, Z + 17.5), (x + 18.5, y + 4.6, Z + 27.5), cover, bevel=2.2, seg=6); k.rotation_euler = (0, -a, 0)
        w = block("mark", "plate", (x + 9, y - .7, Z + 27.4), (x + 17, y + .7, Z + 27.8), None, bevel=.1); w.parent = k; w.location = (13.0 * S, -5.1 * S, 0)
    def estop(x, y):
        lathe("disc", "yellow", (x, y, Z), [(0, 0), (30, 0), (30, 1.2), (0, 1.2)], cover, bevel=.2)
        base(x, y); lathe("neck", "black", (x, y, Z + 10), [(11, 0), (11, 9)], cover, bevel=.2)
        lathe("head", "red", (x, y, Z + 18.5), [(0, 0), (12, 0), (19.6, 1.2), (20.6, 3), (20.6, 6.6), (19.8, 8.2)] + [(r, 8.2 + h) for r, h in dome(19.4, 4.4, 18)][1:], cover, bevel=.5, n=192)
    X = 44.0
    lamp(-X, 86, "g"); lamp(X, 86, "r"); button(-X, 0, "green"); button(X, 0, "red"); selector(-X, -86, math.radians(52)); estop(X, -86)
    for x, y, s in ((-X, 86, "RUN"), (X, 86, "TRIP"), (-X, 0, "START"), (X, 0, "STOP"), (-X, -86, "LOCAL  OFF  REMOTE"), (X, -86, "EMERGENCY STOP")):
        yy = y + (36.5 if s.startswith("EM") else 31)
        block("label", "plate", (x - 23, yy - 5.2, Z), (x + 23, yy + 5.2, Z + 1.2), cover, bevel=.35); text(s, (x, yy - .1, Z + 1.22), 3.9 if len(s) > 8 else 5.6, parent=cover)
        for sx in (-20.6, 20.6): lathe("rivet", "steel", (x + sx, yy, Z + 1.2), dome(1.25, .6, 6), cover, n=32, bevel=0)
    ents = empty("entries", root)
    for gx in (-48.0, 48.0):
        gland(ents, (gx, -176.2 + 22.0 - 0, -88.0) if False else (gx, YW, -88.0), (0, -1, 0)); lathe("cable", "rubber", (gx, YW - 60, -88), [(7.7, 0), (7.7, 700)], ents, bevel=0, axis=(0, -1, 0))
    return dict(root=root, body=body, cover=cover, bolts=bolts, entries=ents)
YW = -154.2
