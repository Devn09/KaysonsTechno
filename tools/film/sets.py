"""All film sets of version 13. Each set builds its scene and returns pose(u): 0..1 along the shot."""
import sys, os, math, random, numpy as np
sys.path.insert(0, "/home/claude/v13/scenes")
from kit import *
import kit, enclosure as E
def ss(a, b, x): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def mixv(a, b, t): return tuple(mix(x, y, t) for x, y in zip(a, b))
def more():
    mat("iron", (.052, .053, .056), .55, .6, 1.2, .8, .5, var=.12); mat("sand", (.20, .145, .092), .95, 0, 1.5, 1.6, 2.4); mat("lining", (.36, .32, .27), .9, 0, 1., 1.2, 1.4); mat("cavity", (.02, .015, .01), 1, 0, 0)
    mat("melt", (.05, .01, .0), .4, emit=(1., .31, .035), estr=6.0); mat("ground", (.55, .55, .55), .22, 1, .3, aniso=.4, var=.08); mat("machine", (.36, .38, .40), .38, 0, .8, .12, 1.6, coat=.2, var=.05)
    mat("insert", (.75, .52, .14), .24, 1, .2); mat("polymer", (.014, .015, .017), .42, 0, .8, .25, 2.2, var=.06); mat("gunblue", (.012, .05, .11), .34, 0, .8, .06, 2, coat=.3); mat("screen", (.004, .008, .008), .08, 0, 0, coat=.6); mat("seg", (0, 0, 0), .4, emit=(.05, 1., .38), estr=5)
    mat("hollow", (.004, .004, .004), 1, 0, 0); mat("raw", (.40, .40, .405), .50, 1, 1.0, .55, .8, var=.10); mat("milled", (.80, .80, .80), .16, 1, .2, aniso=.8, var=.04)
    mat("tgrey", (.36, .38, .41), .42, 0, .3, .06, 3); mat("tblue", (.015, .10, .42), .42, 0, .3, .06, 3); mat("tearth", (.10, .34, .04), .42, 0, .3, .06, 3); mat("tyellow", (.68, .50, .02), .42, 0, .3, .06, 3)
    mat("block", (.022, .024, .028), .42, 0, .4, .08, 3); mat("ivory", (.62, .61, .57), .40, 0, .5, .05, 3); mat("lever", (.01, .06, .32), .34, 0, .4); mat("nogreen", (.02, .26, .07), .4, 0, .3); mat("ncred", (.46, .02, .02), .4, 0, .3); mat("zinc", (.52, .53, .54), .40, 1, .3, var=.1); mat("shaft", (.5, .5, .5), .3, 1, .2)
    mat("wred", (.52, .012, .012), .36, 0, 0, coat=.2); mat("wblack", (.012, .012, .014), .40, 0, 0, coat=.2); mat("wblue", (.012, .07, .42), .36, 0, 0, coat=.2); mat("wearth", (.12, .36, .03), .36, 0, 0, coat=.2)
ALIAS = {"gland": "nickel", "cable": "rubber", "steel": "steel", "tag": "plate", "lensg": "lensg", "lensr": "lensr"}
_g = {}
def grp(f, name, parent=None, only=None, swap=None, keep=None):
    if f not in _g: _g[f] = np.load(CAD + f + ".npz")
    z = _g[f]; e = empty(name, parent)
    for k in z.files:
        g, m, a = k.split("|")
        if g != name or a != "P" or (only and m not in only): continue
        P, N = z[k].reshape(-1, 3), z[f"{g}|{m}|N"].reshape(-1, 3)
        if keep is not None: ok = keep(z[k].mean(1)); P, N = z[k][ok].reshape(-1, 3), z[f"{g}|{m}|N"][ok].reshape(-1, 3)
        if not len(P): continue
        mm = (swap or {}).get(m) or ALIAS.get(m, m); mesh(name + "_" + m, P, np.arange(len(P)).reshape(-1, 3), N, mm, e)
    return e
def wire(pts, r, m, parent=None):
    c = bpy.data.curves.new("w", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r * S; c.bevel_resolution = 5; c.resolution_u = 16; s = c.splines.new("BEZIER"); s.bezier_points.add(len(pts) - 1)
    for b, p in zip(s.bezier_points, pts): b.co = v(p); b.handle_left_type = b.handle_right_type = "AUTO"
    c.materials.append(M[m]); o = link(bpy.data.objects.new("w", c)); o.parent = parent; return o
def inside(parent):
    """mounting plate with rail devices, terminals and the wiring between them"""
    p = grp("inside", "plate", parent); random.seed(4)
    cols = ["wblack", "wred", "wblue", "wblack", "wred", "wblack", "wblue", "wblack"]
    for i in range(9):
        x0 = -57 + i * 9.4 if i < 6 else 4 + (i - 6) * 14.5; x1 = -60 + i * 6.2 + (1.5 if i > 5 else 0); y0, z0 = (16, -79) if i < 6 else (19, -69.5)
        wire([(x0, y0, z0), (x0 + 1, y0 - 9, z0 + 7 + random.random() * 4), (mix(x0, x1, .5) + random.uniform(-3, 3), -22 + random.uniform(-5, 5), -76 + random.uniform(-4, 5)), (x1, -50, -82), (x1, -59.5, -91)], 1.35, cols[i % 8], p)
    for i in range(8):
        x1 = -60 + i * 6.2; wire([(x1, -96.5, -91), (x1, -106, -80), (x1 * .6 - (48 if i < 4 else -48) * .4, -126, -86), ((-48 if i < 4 else 48) + random.uniform(-4, 4), -150, -88)], 1.35, ["wblack", "wred", "wblue", "wearth"][i % 4], p)
    return p
def behind(cover):
    grp("inside", "devices", cover, only=("block", "ivory", "nogreen", "ncred", "brass", "shaft"), keep=lambda c: c[:, 2] < 24)
def floor(y, rough=.2):
    M["floor"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, y * S)); o = bpy.context.object; o.data.materials.append(M["floor"]); return o
CAM = {}
def cam(at, look, lens, f, focus):
    if not CAM.get("o") or CAM["o"].name not in bpy.data.objects: CAM["o"] = camera(at, look, lens, f, focus); return
    o = CAM["o"]; o.location = v(at); o.rotation_quaternion = (v(look) - v(at)).to_track_quat("-Z", "Y"); d = o.data; d.lens = lens; d.dof.aperture_fstop = f; d.dof.focus_distance = (v(focus) - v(at)).length
def herolight():
    return [area("rimL", (-520, 40, -260), (-90, 0, -60), 60, 900, (.62, .78, 1), 900), area("rimR", (520, 90, -330), (90, 0, -60), 60, 620, (.74, .86, 1), 900), area("rake", (-40, 560, 105), (-10, -60, 40), 340, 120, (1, .96, .90), 34, spread=60),
            area("side", (600, 60, 230), (20, 30, 40), 50, 34, (.62, .78, 1), 700), area("fill", (-700, 60, 700), (0, 20, 40), 300, 9, (1, .93, .85), 500)]
def dive(portrait=False):
    """from the first screen into the glowing lamps"""
    E.enclosure(); A = herolight(); B = [area("l1", (-420, 200, -120), (0, 60, 0), 50, 300, (.72, .84, 1), 500), area("l2", (-60, 520, 110), (-20, 40, 40), 260, 150, (1, .95, .88), 40), area("l3", (300, 60, 260), (0, 40, 40), 50, 26, (.8, .9, 1), 300)]
    pa, pb = [l.data.energy for l in A], [l.data.energy for l in B]
    def pose(u):
        e = ss(0, 1, u); k = e ** .8
        for l, p in zip(A, pa): l.data.energy = p * (1 - .88 * e)
        for l, p in zip(B, pb): l.data.energy = p * e
        if portrait: a0, l0, L0 = (330, -120, 1330), (0, 104, 0), 60; a1, l1, L1 = (-170, 34, 360), (-38, 52, 46), 46
        else: a0, l0, L0 = (330, -120, 1330), (0, 138, 0), 66; a1, l1, L1 = (-190, 40, 330), (-6, 74, 46), 62
        cam(mixv(a0, a1, k), mixv(l0, l1, e), mix(L0, L1, e), mix(6.3, 2.2, e), mixv((0, 86, 55), (-44, 90, 64), e))
    return pose
def opening(portrait=False):
    """the cover screws come out, the cover lifts, the wiring shows"""
    x = E.enclosure(); inside(x["body"]); behind(x["cover"])
    area("rimL", (-620, 120, -260), (-90, 0, -60), 60, 1100, (.62, .78, 1), 900); area("rimR", (560, 160, -420), (90, 0, -60), 60, 1000, (.74, .86, 1), 900); area("top", (60, 620, 260), (40, 0, 60), 420, 460, (1, .96, .90), 90); inn = area("inner", (330, 120, 360), (0, 0, -90), 60, 0, (1, .95, .88), 260); area("fill", (-500, 0, 800), (0, 0, 60), 300, 40, (.9, .94, 1), 400)
    bolts = x["bolts"]; base = [b.location.copy() for b in bolts]; order = sorted(range(14), key=lambda i: math.atan2(base[i].x, base[i].z))
    def pose(u):
        for k, i in enumerate(order):
            t = ss(.02 + .014 * k, .02 + .014 * k + .34, u); bolts[i].location = base[i] + Vector((0, -300 * S * t, 0)); bolts[i].rotation_euler = (0, -t * 2 * math.pi * 5, 0)
        c = ss(.26, .86, u); x["cover"].location = (0, -215 * S * c, 0); inn.data.energy = 230 * c
        e = ss(0, .95, u); r = mix(1330, 1500, e); a = math.radians(mix(14, 47, e)); h = mix(-20, 330, e); L = mix(66, 58, e) * (.74 if portrait else 1)
        cam((math.sin(a) * r, h, math.cos(a) * r), mixv((0, 4, 0), (0, -6, 62), e), L, 9, mixv((0, 0, 45), (20, 0, 20), e))
    return pose
def glandopen(portrait=False):
    r = empty("r"); K = cad("gland"); nm = {0: "nickel", 1: "rubber", 2: "brass", 3: "nickel", 4: "brass", 5: "brass", 6: "nickel", 7: "rubber", 8: "rubber", 9: "nickel"}
    off = {0: 92, 1: 66, 2: 50, 3: 40, 4: 20, 5: 6, 6: -21, 7: -7, 8: -36, 9: -44}; turn = {0: 2.0, 9: -2.0}
    ob = {i: mesh(f"g{i}", K[i][0] + np.array([0, 0, off[i] - 14], np.float32), K[i][2], K[i][1], nm[i], r) for i in range(10)}
    area("top", (0, 150, 20), (0, 0, 0), 330, 34, (1, .97, .92), 16); area("low", (0, -120, 90), (0, 0, 0), 330, 6, (.62, .78, 1), 14); area("back", (0, 60, -130), (0, 0, 0), 330, 30, (.70, .84, 1), 12); area("end", (190, 20, 90), (60, 0, 0), 14, 9, (1, .95, .9), 90)
    if portrait: area("sideL", (-130, 0, 30), (0, 0, 0), 14, 30, (1, .97, .92), 330); area("sideR", (130, 0, -60), (0, 0, 0), 14, 26, (.7, .84, 1), 330)
    def pose(u):
        e = ss(0, 1, u)
        for i, o in ob.items():
            o.location = (0, (off[i] - 29) * (1 - e) * S, 0)
            if i in turn: o.rotation_euler = (0, turn[i] * 2 * math.pi * (1 - e), 0)
        if portrait:
            r.rotation_mode = "QUATERNION"; d = Vector((math.sin(math.radians(24 * (1 - e) + 5)), -.42 - .28 * (1 - e), 1)).normalized(); r.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(d); k = mix(.52, 1, e); cam((0, 20 * k, 470 * k), (0, 0, 0), 60, 9, (0, 0, 10))
        else: r.rotation_euler = (0, 0, math.radians(76 - 34 * (1 - e))); k = mix(.60, 1, e); cam((0, 34 * mix(.9, 1, e), 420 * k), (0, 0, 0), 64, 9, (0, 0, 10))
    return pose
def plug(portrait=False):
    r = empty("r"); s = grp("plug", "socket", r); p = grp("plug", "plug", r); t = math.radians(24); a = np.array([0, -math.sin(t), math.cos(t)])
    r.rotation_euler = (0, 0, math.radians(-44)); area("rimL", (-330, 120, -200), (0, 0, 0), 40, 260, (.62, .78, 1), 420); area("rimR", (330, 200, -160), (0, 0, 0), 40, 220, (.80, .89, 1), 380); area("top", (-60, 420, 140), (0, 0, 40), 260, 130, (1, .96, .9), 40); area("low", (260, -60, 330), (0, 0, 60), 60, 14, (1, .92, .84), 260); floor(-150, .16)
    def pose(u):
        d = a * 74 * u; p.location = v(tuple(d)); cam((-10, 90, 1000), (-60, -4, 60) if not portrait else (-14, 40, 60), 54 if not portrait else 38, 7, (0, 0, 90))
    return pose
def head(portrait=False, lift=0):
    r = empty("r"); K = cad("head"); ax = Vector((0, -math.sin(math.radians(22)), math.cos(math.radians(22)))); tr = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]]); ob = []
    for i, m in ((0, "cast"), (1, "cast"), (2, "rubber")): P, N, T = K[i]; ob.append(mesh(f"h{i}", tr(P), T, tr(N), m, r))
    r.rotation_euler = (0, 0, math.radians(-28)); floor(-55, .16)
    area("rim", (-200, 70, -130), (0, 0, 0), 24, 130, (.62, .78, 1), 330); area("rim2", (220, 100, -110), (0, 0, 0), 24, 120, (.74, .86, 1), 320); area("key", (-90, 230, 120), (0, 10, 0), 130, 60, (1, .95, .88), 24); area("fill", (-190, 30, 230), (0, 0, 0), 60, 12, (1, .93, .86), 160)
    def pose(u):
        if portrait: cam((-100, 42, 540), (0, 24, 0), 52, 5.6, (0, 10, 40))
        else: cam((-118, 42, 540), (-46, -4, 0), 74, 5.6, (0, 10, 40))
    return pose

def xray(portrait=False):
    """the first screen's camera with the cover taken off: seen through the look-inside circle"""
    x = E.enclosure(); inside(x["body"]); herolight(); area("inner", (120, 330, 420), (0, 0, -100), 120, 190, (1, .96, .9), 160)
    for o in list(x["cover"].children_recursive) + [c for b in x["bolts"] for c in b.children_recursive]: o.hide_render = True
    return lambda u: cam((330, -120, 1330), (0, 138, 0), 66, 9, (0, 40, -60))
def right(portrait=False):
    """the enclosure to the right of the picture, room for text on the left"""
    E.enclosure(); herolight(); area("wash", (-300, 500, 500), (0, 0, 40), 200, 60, (1, .96, .9), 200)
    return lambda u: cam((-420, 60, 1330), (-128, -4, 0), 58, 9, (0, 20, 45)) if not portrait else cam((-420, 60, 1330), (0, 20, 0), 46, 9, (0, 20, 45))
