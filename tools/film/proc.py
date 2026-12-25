"""The five process sets."""
from sets import *
LAY = Matrix.Rotation(math.radians(90), 4, "X")        # the enclosure on its back: its front looks up (CAD z -> up)
def design():
    """a drawing office at night: the enclosure on the design screen, a gland on the desk"""
    floor(-2, .32); r = empty("r")
    block("bezel", "polymer", (-318, 60, -14), (318, 428, 6), r, bevel=3); block("chin", "polymer", (-318, 52, -14), (318, 66, 7), r, bevel=2)
    block("neck", "ground", (-30, 0, -36), (30, 130, -20), r, bevel=3); block("foot", "ground", (-130, -2, -110), (130, 4, 60), r, bevel=3)
    im = bpy.data.materials.new("scr"); im.use_nodes = True; t = im.node_tree; b = t.nodes["Principled BSDF"]; tx = t.nodes.new("ShaderNodeTexImage"); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Roughness"].default_value = .22; t.links.new(tx.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.7
    bpy.ops.mesh.primitive_plane_add(size=1, location=v((0, 246, 6.6)), rotation=(math.pi / 2, 0, 0)); p = bpy.context.object; p.scale = (6.16, 3.465, 1); p.data.materials.append(im)
    kb = empty("kb", r); block("board", "polymer", (-150, 0, 110), (150, 9, 212), kb, bevel=3)
    for row in range(5):
        for k in range(15):
            if row == 4 and 3 < k < 9: continue
            block("key", "block", (-143 + k * 19.2, 8, 116 + row * 18.6), (-126.5 + k * 19.2, 14, 131.5 + row * 18.6), kb, bevel=1.4)
    block("space", "block", (-66, 8, 190.4), (28, 14, 205.9), kb, bevel=1.4); m = lathe("mouse", "polymer", (208, 0, 160), [(0, 0), (29, 0), (30, 5), (28, 14), (20, 22), (0, 25)], None, axis=(0, 1, 0), bevel=0); m.scale = (1, 1.0, 1.0)
    g = empty("gl"); K = cad("gland"); nm = {0: "nickel", 3: "nickel", 6: "nickel", 8: "rubber", 9: "nickel", 2: "brass", 5: "brass"}
    for i, mm in nm.items(): P, N, T = K[i]; mesh(f"g{i}", P, T, N, mm, g)
    g.rotation_euler = (0, 0, math.radians(52)); g.location = v((-232, 12.2, 176))
    area("back", (-500, 420, -260), (0, 160, 0), 60, 160, (.55, .74, 1), 500); area("warm", (-420, 330, 330), (-170, 0, 160), 60, 130, (1, .86, .68), 60); area("edge", (460, 260, -320), (0, 200, 0), 50, 120, (.7, .84, 1), 420)
    def pose(u):
        f = "/home/claude/v13/cadui/%03d.png" % round(u * 23); tx.image = bpy.data.images.load(f, check_existing=True); tx.image.colorspace_settings.name = "sRGB"
        cam((-300, 300, 1120), (-22, 176, 60), 46, 4, (-60, 236, 6))
    return pose
def flicker(u, k): return .94 + .06 * math.sin(2 * math.pi * (u * k))
def cast():
    """the pour: the metal is the light"""
    r = empty("r"); d = grp("tools", "drag", r); d.location = v((0, -222, 0)); c = grp("tools", "cope", r); c.location = v((0, -92, 0)); cm = grp("tools", "cup melt", r); cm.location = v((0, 41, 0))
    lx, ly, tilt = -86, 132, 56; l = empty("lad", r); l.location = v((lx, ly, 0)); l.rotation_euler = (0, math.radians(-tilt), 0); grp("tools", "ladle", l); lm = grp("tools", "ladle melt", l)
    tr = l.matrix_basis @ v((86, -38, 0)); bl = empty("b", r); bl.location = tr; grp("tools", "bail", bl)
    pr = [(5.2, 0), (4.6, -12), (4.0, -34), (3.7, -60), (3.9, -84), (6.5, -92)]; st = lathe("stream", "melt", (lx - 7, ly - 2, 0), pr, r, bevel=0, axis=(0, 1, 0), n=48)
    floor(-224, .5); hot = area("hot", (lx - 10, 70, 60), (lx - 10, 0, 0), 30, 0, (1, .42, .12)); gl = bpy.data.lights.new("p", "POINT"); gl.color = (1, .36, .09); gl.energy = 95; gl.shadow_soft_size = .16; go = link(bpy.data.objects.new("p", gl)); go.location = v((lx - 7, 62, 34)); go.visible_camera = False
    area("rim", (-520, 330, -420), (0, 0, 0), 60, 520, (.45, .66, 1), 620); area("rim2", (560, 260, -360), (0, 60, 0), 60, 360, (.5, .7, 1), 500); area("top", (100, 700, 100), (0, 0, 0), 200, 40, (.8, .88, 1), 200)
    random.seed(9); sp = []
    for i in range(46):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, radius=random.uniform(.5, 1.25) * S); o = bpy.context.object; o.data.materials.append(M["melt"]); a = random.uniform(0, 6.283); s = random.uniform(30, 190); sp.append((o, a, s, random.uniform(120, 330), random.random(), random.uniform(.35, .6)))
    def pose(u):
        gl.energy = 95 * flicker(u, 3) * flicker(u + .3, 7)
        for o, a, s, w, ph, life in sp:
            t = ((u * 1.0 / life * round(1 / life) * life + ph) % 1) * life * 1.6; o.location = v((lx - 7 + math.cos(a) * s * t * 1.5, 44 + w * t * 1.6 - 900 * t * t, math.sin(a) * s * t * 1.5)); z = max(.05, 1 - t / (life * 1.6)); dv = Vector((math.cos(a) * s, -math.sin(a) * s, w * 1.1 - 1100 * t)).normalized(); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv); o.scale = (z * .7, z * .7, z * 5)
        st.scale = (1 + .06 * math.sin(2 * math.pi * u * 5), 1 + .06 * math.sin(2 * math.pi * u * 5 + 1.4), 1)
        cam((-540, 330, 900), (-14, 26, 0), 50, 5, (lx, 60, 30))
    return pose
def path(p):
    a = (p - .125) * 2 * math.pi; c, s = math.cos(a), math.sin(a); r = ((abs(c) / 119) ** 5 + (abs(s) / 167) ** 5) ** (-1 / 5); return c * r, s * r
def machine():
    """a face mill on the joint face"""
    r = empty("r"); e = empty("lay", r); e.matrix_basis = Matrix.Rotation(math.radians(-90), 4, "X"); P, N, T = cad("kjc")[14]; bd = mesh("body", P, T, N, "raw", e)
    for i in (17, 18, 19, 20): Q, NN, TT = cad("kjc")[i]; mesh("lug", Q, TT, NN, "raw", e)
    # the milled share of the joint face: raw behind the cutter turns bright
    m = M["raw"].copy(); bd.data.materials.clear(); bd.data.materials.append(m); t = m.node_tree; b = t.nodes["Principled BSDF"]; L = t.links; co = t.nodes.new("ShaderNodeTexCoord"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); L.new(co.outputs["Object"], sx.inputs[0])
    def mth(op, a, bb=None, clampit=False):
        n = t.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clampit
        for i, x in enumerate((a, bb)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    ang = mth("FRACT", mth("ADD", mth("DIVIDE", mth("ARCTAN2", sx.outputs[2], sx.outputs[0]), 6.2831853), .125)); prog = t.nodes.new("ShaderNodeValue"); done = mth("LESS_THAN", ang, prog.outputs[0]); flat = mth("LESS_THAN", mth("ABSOLUTE", sx.outputs[1]), .006); w = mth("MULTIPLY", done, flat)
    def blend(sock, val):
        old = b.inputs[sock]; n = t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA" if sock == "Base Color" else "FLOAT"; i0, i1 = (6, 7) if sock == "Base Color" else (2, 3); L.new(w, n.inputs[0])
        if old.links: L.new(old.links[0].from_socket, n.inputs[i0])
        else: n.inputs[i0].default_value = old.default_value
        n.inputs[i1].default_value = val; L.new(n.outputs[2 if sock == "Base Color" else 0], old)
    blend("Base Color", (.86, .86, .86, 1)); blend("Roughness", .17)
    tb = grp("tools", "table", r); tb.location = v((0, -173, 0))
    for x in (1, -1):
        for y in (1, -1): c = grp("tools", "clamp", r); c.location = v((x * 116, -167, y * 105)); c.rotation_euler = (0, 0, 0 if x > 0 else math.pi)
    h = empty("h", r); sp = grp("tools", "spindle", h, only=("ground", "machine")); cu = grp("tools", "cutter", h)
    area("rimL", (-520, 260, -260), (0, 0, 0), 50, 420, (.55, .74, 1), 700); area("rimR", (560, 330, -240), (0, 0, 0), 50, 480, (.75, .87, 1), 600); area("top", (-160, 640, 220), (0, 0, 0), 260, 260, (1, .95, .88), 60); area("low", (-460, 40, 520), (0, -40, 0), 60, 60, (1, .9, .8), 300); floor(-222, .25)
    random.seed(3); ch = []
    for i in range(40):
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=random.uniform(1.2, 2.6) * S, depth=random.uniform(.5, 1.1) * S); o = bpy.context.object; o.data.materials.append(M["milled"]); ch.append((o, random.uniform(-2.4, .6), random.uniform(130, 420), random.uniform(40, 220), random.random(), [random.uniform(-9, 9) for _ in range(3)]))
    def pose(u):
        p = .36 + .10 * u; x, y = path(p); prog.outputs[0].default_value = p; h.location = v((x, 0, -y)); cu.rotation_euler = (0, 0, u * 2 * math.pi * 5)
        for o, a, s, w0, ph, sp_ in ch:
            t = ((u * 3 + ph) % 1) * .55; k = (path(.36 + .10 * max(0, u - t * .1))); o.location = v((k[0] + math.cos(a) * (30 + s * t), 3 + w0 * t - 700 * t * t, -k[1] + math.sin(a) * (30 + s * t))); o.rotation_euler = tuple(q * t * 6 + ph * 6 for q in sp_)
        cam((-560, 330, 700), (4, 18, 0), 62, 4.5, (x, 10, -y))
    return pose
def coat():
    """powder coat: the gun works down the bare metal"""
    r = empty("r"); K = cad("kjc"); obs = [mesh("b", *[K[i][j] for j in (0, 2, 1)], "raw", r) for i in (14, 15, 17, 18, 19, 20)]
    m = M["raw"].copy(); t = m.node_tree; L = t.links; b = t.nodes["Principled BSDF"]; co = t.nodes.new("ShaderNodeTexCoord"); sx = t.nodes.new("ShaderNodeSeparateXYZ"); L.new(co.outputs["Object"], sx.inputs[0]); ns = t.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 6; L.new(co.outputs["Object"], ns.inputs["Vector"])
    ad = t.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; L.new(ns.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .7; L.new(sx.outputs[2], ad.inputs[2]); mr = t.nodes.new("ShaderNodeMapRange"); L.new(ad.outputs[0], mr.inputs["Value"])
    pm = M["paint"]; pb = t.nodes.new("ShaderNodeBsdfPrincipled"); pb.inputs["Base Color"].default_value = pm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value; pb.inputs["Roughness"].default_value = .5; mxs = t.nodes.new("ShaderNodeMixShader"); L.new(mr.outputs[0], mxs.inputs[0]); L.new(b.outputs[0], mxs.inputs[1]); L.new(pb.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], t.nodes["Material Output"].inputs["Surface"])
    if b.inputs["Normal"].links: L.new(b.inputs["Normal"].links[0].from_socket, pb.inputs["Normal"])
    for o in obs: o.data.materials.clear(); o.data.materials.append(m)
    rl = grp("tools", "rail", r); rl.location = v((0, 109, -176)); g = grp("tools", "gun", r)
    # the cloud between the nozzle and the metal
    vm = bpy.data.materials.new("mist"); vm.use_nodes = True; vt = vm.node_tree; vt.nodes.clear(); out = vt.nodes.new("ShaderNodeOutputMaterial"); vp = vt.nodes.new("ShaderNodeVolumePrincipled"); vp.inputs["Color"].default_value = (.92, .94, .97, 1); vp.inputs["Anisotropy"].default_value = .35; vc = vt.nodes.new("ShaderNodeTexCoord"); vs = vt.nodes.new("ShaderNodeSeparateXYZ"); vt.links.new(vc.outputs["Object"], vs.inputs[0]); vn = vt.nodes.new("ShaderNodeTexNoise"); vn.noise_dimensions = "4D"; vn.inputs["Scale"].default_value = 3.2; vn.inputs["Detail"].default_value = 4; vt.links.new(vc.outputs["Object"], vn.inputs["Vector"])
    def vm2(op, a, bb, c=False):
        n = vt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = c
        for i, x in enumerate((a, bb)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: vt.links.new(x, n.inputs[i])
        return n.outputs[0]
    # object space: the cone opens along -y .. from the nozzle (0) to 1.75
    rad = vm2("POWER", vm2("ADD", vm2("POWER", vs.outputs[0], 2), vm2("POWER", vs.outputs[2], 2)), .5); wid = vm2("ADD", vm2("MULTIPLY", vs.outputs[1], .40), .05); edge = vm2("SUBTRACT", 1, vm2("DIVIDE", rad, wid), True); nz = vm2("MULTIPLY", vm2("SUBTRACT", vn.outputs[0], .40, True), 6.5); fall = vm2("SUBTRACT", 1, vm2("MULTIPLY", vs.outputs[1], .42), True); vt.links.new(vm2("MULTIPLY", vm2("MULTIPLY", edge, nz), vm2("MULTIPLY", fall, 3.4)), vp.inputs["Density"]); vt.links.new(vp.outputs[0], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cube_add(size=1); mist = bpy.context.object; mist.scale = (1, 1, 1); me = mist.data
    for w in me.vertices: w.co = Vector((w.co.x * 1.9, (w.co.y + .5) * 2.0, w.co.z * 1.9))
    me.materials.append(vm); bpy.context.scene.cycles.volume_step_rate = 2.5 if hasattr(bpy.context.scene.cycles, "volume_step_rate") else 1
    area("rimL", (-520, 60, -240), (0, 0, 0), 60, 800, (.55, .74, 1), 800); area("rimR", (560, 160, -200), (0, 0, 0), 60, 760, (.75, .87, 1), 800); area("rake", (40, 600, 190), (0, -60, 40), 300, 330, (1, .95, .88), 50); area("mistlight", (420, 240, 420), (80, 20, 120), 60, 60, (1, .95, .9), 120)
    def pose(u):
        y = mix(120, -30, ss(0, 1, u)); x = 40 + 34 * math.sin(2 * math.pi * u * 1.5); at = (x + 92, y, 232); g.location = v(at); g.rotation_euler = (0, 0, math.radians(26)); mr.inputs["From Min"].default_value = (y - 20) * S + .35 - .25; mr.inputs["From Max"].default_value = (y + 34) * S + .35 + .25; mist.location = v(at); mist.rotation_euler = (0, 0, math.radians(26)); vn.inputs["W"].default_value = u * 3.2
        cam((-420, 60, 1080), (34, 6, 60), 60, 6, (0, y, 60))
    return pose
def test():
    """insulation test: leads on, the reading rises"""
    x = E.enclosure(); inside(x["body"]); x["cover"].location = (0, 0, 0)
    for o in list(x["cover"].children_recursive) + [c for b in x["bolts"] for c in b.children_recursive]: o.hide_render = True
    T = (318.0, -232.0, 40.0); t = grp("tools", "tester"); t.location = v(T); grp("tools", "leads"); sg = [grp("tools", f"seg{i}") for i in range(10)]
    for s in sg: s.location = v(T)
    floor(-233, .18); area("rimL", (-560, 120, -260), (0, 0, 0), 60, 900, (.55, .74, 1), 800); area("rimR", (900, 420, -160), (250, -100, 40), 60, 620, (.75, .87, 1), 300); area("tk", (560, 40, 420), (318, -150, 60), 60, 40, (1, .95, .9), 160); area("top", (120, 640, 330), (100, 0, 0), 420, 330, (1, .95, .88), 80); area("inn", (-260, 160, 460), (0, 0, -100), 60, 90, (1, .95, .9), 240)
    def pose(u):
        n = round(u * 10)
        for i, s in enumerate(sg):
            for c in s.children: c.hide_render = i >= n
        cam((-330, 90, 1350), (122, -30, 0), 58, 6.3, (60, -40, 0))
    return pose
