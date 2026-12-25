"""Shared kit for the photo-real renders: CAD import, materials, turned parts, light. 1 Blender unit = 100 mm; CAD x right, y up, z out -> Blender x, z, -y."""
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix
S = 0.01
CAD = "/home/claude/v13/cad/"
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles
    c.device = "CPU"; c.use_adaptive_sampling = True; c.max_bounces = 10; c.transmission_bounces = 10; c.glossy_bounces = 6; c.diffuse_bounces = 4; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
    c.use_denoising = True
    try: c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "ACCURATE"
    except Exception as ex: print("denoiser", ex)
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.threads_mode = "AUTO"; sc.render.use_persistent_data = True
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.007, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1
    return sc
def v(p): return Vector((p[0] * S, -p[2] * S, p[1] * S))
M = {}
def mat(name, base, rough=.4, metal=0., bevel=.5, peel=0., peel_scale=1., coat=0., coat_rough=.1, trans=0., ior=1.5, emit=None, estr=0., aniso=0., var=0., sss=0., wear=0.):
    """bevel, in mm, rounds hard edges in the shading; peel is the texture of powder coat"""
    if name in M: return M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; I = b.inputs
    I["Base Color"].default_value = (*base, 1); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal; I["IOR"].default_value = ior
    I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = coat_rough; I["Transmission Weight"].default_value = trans; I["Anisotropic"].default_value = aniso
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (.03, .01, .006); I["Subsurface Scale"].default_value = .5
    if emit: I["Emission Color"].default_value = (*emit, 1); I["Emission Strength"].default_value = estr
    co = t.nodes.new("ShaderNodeTexCoord"); last = None
    if bevel:
        bv = t.nodes.new("ShaderNodeBevel"); bv.samples = 6; bv.inputs["Radius"].default_value = bevel * S; last = bv.outputs[0]
    if peel:
        n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 62 * peel_scale; n1.inputs["Detail"].default_value = 3.5; n1.inputs["Roughness"].default_value = .55; t.links.new(co.outputs["Object"], n1.inputs["Vector"])
        bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = peel; bp.inputs["Distance"].default_value = .0035; t.links.new(n1.outputs[0], bp.inputs["Height"])
        if last: t.links.new(last, bp.inputs["Normal"])
        last = bp.outputs[0]
    if last: t.links.new(last, I["Normal"])
    if var:
        n2 = t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.1; n2.inputs["Detail"].default_value = 8; n2.inputs["Roughness"].default_value = .68; t.links.new(co.outputs["Object"], n2.inputs["Vector"])
        r = t.nodes.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7; r.inputs["To Min"].default_value = max(.02, rough - var); r.inputs["To Max"].default_value = rough + var; t.links.new(n2.outputs[0], r.inputs["Value"]); t.links.new(r.outputs[0], I["Roughness"])
    M[name] = m; return m
def mats():
    M.clear()
    mat("paint", (.47, .485, .50), .40, 0, .9, .34, 1, coat=.12, coat_rough=.28, var=.07)
    mat("steel", (.70, .69, .67), .24, 1, .35, aniso=.3, var=.07)
    mat("bolt", (.60, .595, .585), .30, 1, .25, var=.09)
    mat("nickel", (.74, .70, .62), .20, 1, .22, var=.07)
    mat("brass", (.78, .55, .25), .22, 1, .2, var=.06)
    mat("cast", (.52, .52, .53), .44, 1, .8, .42, 1.25, var=.08)
    mat("rubber", (.018, .018, .02), .55, 0, .4, .25, 1.5, var=.08)
    mat("black", (.016, .016, .018), .34, 0, .5, .10, 2.2, var=.06)
    mat("red", (.50, .010, .012), .30, 0, .5, .05, 1.2, coat=.35, coat_rough=.12, sss=.06, var=.05)
    mat("green", (.012, .20, .055), .30, 0, .5, .05, 1.2, coat=.35, coat_rough=.12, sss=.05, var=.05)
    mat("yellow", (.80, .50, .02), .42, 0, .3, .08, 2)
    mat("plate", (.86, .86, .85), .42, 1, .15, aniso=.6, var=.05)
    mat("ink", (.012, .012, .013), .6, 0, 0)
    mat("lensg", (.05, .95, .28), .05, 0, .3, trans=1, ior=1.49); mat("lensr", (1., .035, .02), .05, 0, .3, trans=1, ior=1.49)
    mat("diffg", (.10, .85, .32), .6, 0, 0, emit=(.02, 1., .16), estr=.62); mat("diffr", (.9, .05, .03), .6, 0, 0, emit=(1., .012, .006), estr=.85)
    mat("ledg", (.0, .0, .0), .5, emit=(.05, 1., .24), estr=3.2); mat("ledr", (.0, .0, .0), .5, emit=(1., .04, .02), estr=4.2)
    mat("floor", (.010, .011, .013), .20, 0, 0, .05, .06, var=.10)
    return M
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name, P, T, N, m, parent=None):
    me = bpy.data.meshes.new(name); P = np.asarray(P, np.float64); me.from_pydata((np.column_stack([P[:, 0], -P[:, 2], P[:, 1]]) * S).tolist(), [], T.tolist())
    me.polygons.foreach_set("use_smooth", np.ones(len(T), bool)); me.materials.append(M[m] if isinstance(m, str) else m); me.validate(clean_customdata=False)
    if N is not None and len(me.loops) == len(T) * 3:
        me.normals_split_custom_set_from_vertices(np.column_stack([N[:, 0], -N[:, 2], N[:, 1]]).tolist())
    o = link(bpy.data.objects.new(name, me))
    if parent: o.parent = parent
    return o
_c = {}
def cad(f):
    if f not in _c: z = np.load(CAD + f + ".npz"); _c[f] = [(z[f"{i}_P"], z[f"{i}_N"], z[f"{i}_T"]) for i in range(len([k for k in z.files if k.endswith("_P")]))]
    return _c[f]
def empty(name, parent=None):
    o = link(bpy.data.objects.new(name, None)); o.parent = parent; return o
def weld(bm): bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
def finish(bm, name, m, at, parent, bevel=.3, seg=3, angle=32):
    weld(bm); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M[m]); o = link(bpy.data.objects.new(name, me)); o.location = v(at); o.parent = parent
    for p in me.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel * S; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = math.radians(angle); b.harden_normals = True
    return o
def lathe(name, m, at, prof, parent=None, n=144, sides=None, bevel=.3, rot=0., axis=(0, 0, 1)):
    """a turned part: profile (radius, height) in mm along CAD z, or a prism with sides=6"""
    bm = bmesh.new(); k = sides or n; rings = []
    for r, h in prof:
        rings.append([bm.verts.new((r * S * math.cos(rot + 2 * math.pi * i / k), -h * S, r * S * math.sin(rot + 2 * math.pi * i / k))) for i in range(k)] if r > 1e-6 else [bm.verts.new((0, -h * S, 0))])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(k):
            j = (i + 1) % k; q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; u = []
            for x in q:
                if x not in u: u.append(x)
            if len(u) > 2: bm.faces.new(u)
    o = finish(bm, name, m, at, parent, bevel)
    z = Vector((axis[0], -axis[2], axis[1])).normalized(); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(z)
    return o
def dome(r, h, n=16):
    R = (r * r + h * h) / (2 * h); a0 = math.asin(min(1, r / R)); return [(R * math.sin(a0 * (1 - i / n)), h - R * (1 - math.cos(a0 * (1 - i / n)))) for i in range(n + 1)]
def block(name, m, lo, hi, parent=None, bevel=.4, seg=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); c = [(a + b) / 2 for a, b in zip(lo, hi)]; d = [b - a for a, b in zip(lo, hi)]
    for w in bm.verts: w.co = Vector((w.co.x * d[0] * S, w.co.y * d[2] * S, w.co.z * d[1] * S))
    return finish(bm, name, m, c, parent, bevel, seg)
FONT = None
def text(s, at, size, m="ink", parent=None, depth=.04, font="/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", space=1.05):
    c = bpy.data.curves.new("t", "FONT"); c.body = s; c.size = size * S; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = depth * S; c.space_character = space
    try: c.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception as ex: print("font", ex)
    c.materials.append(M[m]); o = link(bpy.data.objects.new("t", c)); o.location = v(at); o.rotation_euler = (math.pi / 2, 0, 0); o.parent = parent; return o
def gland(parent, at, axis, seat=-38.85, parts=(0, 3, 6, 8), spin=0.):
    g = empty("gland", parent); g.location = v(at); z = Vector((axis[0], -axis[2], axis[1])).normalized(); g.rotation_mode = "QUATERNION"
    g.rotation_quaternion = Vector((0, -1, 0)).rotation_difference(z)
    for i in parts:
        P, N, T = cad("gland")[i]; mesh(f"g{i}", P - np.array([0, 0, seat]), T, N, {8: "rubber", 1: "rubber", 7: "rubber", 2: "brass", 4: "brass", 5: "brass"}.get(i, "nickel"), g)
    return g
def area(name, at, look, size, power, colour=(1, 1, 1), sizey=None, spread=180, cam=False):
    l = bpy.data.lights.new(name, "AREA"); l.energy = power; l.color = colour; l.shape = "RECTANGLE"; l.size = size * S; l.size_y = (sizey or size) * S; l.spread = math.radians(spread)
    o = link(bpy.data.objects.new(name, l)); o.location = v(at); d = v(look) - v(at); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); o.visible_camera = cam; return o
def camera(at, look, lens=85, fstop=None, focus=None, roll=0.):
    c = bpy.data.cameras.new("cam"); c.lens = lens; c.sensor_width = 36; c.clip_start = .01; c.clip_end = 500; o = link(bpy.data.objects.new("cam", c)); o.location = v(at); q = (v(look) - v(at)).to_track_quat("-Z", "Y"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Matrix.Rotation(roll, 3, "Z").to_quaternion()
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = ((v(focus or look)) - v(at)).length; c.dof.aperture_blades = 9
    bpy.context.scene.camera = o; return o
def shot(path, w, h, spp=128, noise=.02, alpha=False):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.cycles.samples = spp; s.cycles.adaptive_threshold = noise; s.render.film_transparent = alpha
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA" if alpha else "RGB"; s.render.filepath = path; bpy.ops.render.render(write_still=True)
