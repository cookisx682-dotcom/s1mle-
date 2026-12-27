"""Shared building blocks: materials, mesh helpers, animation helpers."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion

PI = math.pi
MATS = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    s = bpy.context.scene
    s.render.fps = 24
    w = bpy.data.worlds.new("World"); s.world = w
    return s

# ---------------------------------------------------------------- materials
def _nodes(m):
    if not m.node_tree: m.use_nodes = True
    return m.node_tree

def pbr(name, col, metal=0., rough=.4, coat=0., noise=0., emit=None, strength=0., sss=0., bump=0., nscale=9.):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = _nodes(m); b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .12
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (.03, .012, .008)
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
        m.cycles.emission_sampling = 'NONE'
    if noise or bump:
        co = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = nscale; n.inputs["Detail"].default_value = 5
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        if noise:
            r = nt.nodes.new("ShaderNodeMapRange")
            r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7
            r.inputs["To Min"].default_value = max(.03, rough-noise); r.inputs["To Max"].default_value = min(1, rough+noise)
            nt.links.new(n.outputs["Fac"], r.inputs["Value"]); nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
        if bump:
            u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .01
            nt.links.new(n.outputs["Fac"], u.inputs["Height"]); nt.links.new(u.outputs["Normal"], b.inputs["Normal"])
    MATS[name] = m
    return m

def glow(name, col, strength):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = _nodes(m); nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.name = "E"; o = nt.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    nt.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'
    MATS[name] = m
    return m

def key_glow(name, frame, strength):
    s = MATS[name].node_tree.nodes["E"].inputs[1]
    s.default_value = strength; s.keyframe_insert("default_value", frame=frame)

def carbon():
    if "carbon" in MATS: return MATS["carbon"]
    m = pbr("carbon", (.02, .022, .03), .3, .35, coat=.8); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord"); c = nt.nodes.new("ShaderNodeTexChecker"); c.inputs["Scale"].default_value = 70
    c.inputs["Color1"].default_value = (.012, .014, .02, 1); c.inputs["Color2"].default_value = (.07, .08, .10, 1)
    nt.links.new(co.outputs["Object"], c.inputs["Vector"]); nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    return m

def glass(name, col, alpha=.12):
    """Cheap see-through shell: transparent centre, bright rim."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = _nodes(m); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); g = N("ShaderNodeBsdfGlossy"); e = N("ShaderNodeEmission")
    add = N("ShaderNodeAddShader"); mix = N("ShaderNodeMixShader"); lw = N("ShaderNodeLayerWeight"); r = N("ShaderNodeMapRange")
    t.inputs[0].default_value = (.92, .97, 1, 1)
    g.inputs["Roughness"].default_value = .08; e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = .55
    lw.inputs[0].default_value = .35; r.inputs["To Min"].default_value = alpha*.35; r.inputs["To Max"].default_value = .75
    L(lw.outputs["Facing"], r.inputs["Value"]); L(r.outputs["Result"], mix.inputs[0])
    L(g.outputs[0], add.inputs[0]); L(e.outputs[0], add.inputs[1]); L(t.outputs[0], mix.inputs[1]); L(add.outputs[0], mix.inputs[2]); L(mix.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; MATS[name] = m
    return m

def holo(name, col, strength=2.2):
    """Hologram: glowing rim, scan lines, revealed up to world height MATS[name]['scan']."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = _nodes(m); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); mix = N("ShaderNodeMixShader")
    lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .45
    geo = N("ShaderNodeNewGeometry"); sep = N("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sep.inputs[0])
    w = N("ShaderNodeMath"); w.operation = 'SINE'; k = N("ShaderNodeMath"); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 420
    L(sep.outputs[2], k.inputs[0]); L(k.outputs[0], w.inputs[0])
    lines = N("ShaderNodeMapRange"); lines.inputs["From Min"].default_value = -1; lines.inputs["To Min"].default_value = .55; L(w.outputs[0], lines.inputs[0])
    lt = N("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.name = "scan"; lt.inputs[1].default_value = 99; L(sep.outputs[2], lt.inputs[0])
    a = N("ShaderNodeMapRange"); a.inputs["To Min"].default_value = .045; a.inputs["To Max"].default_value = .85; L(lw.outputs["Facing"], a.inputs[0])
    m1 = N("ShaderNodeMath"); m1.operation = 'MULTIPLY'; m2 = N("ShaderNodeMath"); m2.operation = 'MULTIPLY'
    L(a.outputs[0], m1.inputs[0]); L(lines.outputs[0], m1.inputs[1]); L(m1.outputs[0], m2.inputs[0]); L(lt.outputs[0], m2.inputs[1])
    e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = strength
    L(m2.outputs[0], mix.inputs[0]); L(t.outputs[0], mix.inputs[1]); L(e.outputs[0], mix.inputs[2]); L(mix.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; MATS[name] = m
    return m

def beam(name, col, strength):
    """Fake volumetric beam: soft, fades along local Z."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = _nodes(m); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); e = N("ShaderNodeEmission"); e.name = "E"; add = N("ShaderNodeAddShader")
    lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; tc = N("ShaderNodeTexCoord"); sep = N("ShaderNodeSeparateXYZ")
    inv = N("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L(lw.outputs["Facing"], inv.inputs[1])
    p = N("ShaderNodeMath"); p.operation = 'POWER'; p.inputs[1].default_value = 2.2; L(inv.outputs[0], p.inputs[0])
    z = N("ShaderNodeMath"); z.operation = 'MULTIPLY'; L(tc.outputs["Generated"], sep.inputs[0]); L(p.outputs[0], z.inputs[0]); L(sep.outputs[2], z.inputs[1])
    s = N("ShaderNodeMath"); s.operation = 'MULTIPLY'; s.name = "S"; s.inputs[1].default_value = strength; L(z.outputs[0], s.inputs[0]); L(s.outputs[0], e.inputs[1])
    e.inputs[0].default_value = (*col, 1); L(t.outputs[0], add.inputs[0]); L(e.outputs[0], add.inputs[1]); L(add.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; MATS[name] = m
    return m

def pulse(name, col, base, peak, speed, bands=3., axis=0):
    """Light pulses travelling along a curve (UV X) – data in a cable."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = _nodes(m); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); tc = N("ShaderNodeTexCoord"); sep = N("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sep.inputs[0])
    mul = N("ShaderNodeMath"); mul.operation = 'MULTIPLY_ADD'; mul.inputs[1].default_value = bands; L(sep.outputs[axis], mul.inputs[0])
    d = mul.inputs[2]
    d.default_value = 0; d.keyframe_insert("default_value", frame=1); d.default_value = -speed*100/24; d.keyframe_insert("default_value", frame=101)
    fr = N("ShaderNodeMath"); fr.operation = 'FRACT'; L(mul.outputs[0], fr.inputs[0])
    pw = N("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 9; L(fr.outputs[0], pw.inputs[0])
    r = N("ShaderNodeMapRange"); r.inputs["To Min"].default_value = base; r.inputs["To Max"].default_value = peak; L(pw.outputs[0], r.inputs[0])
    e.inputs[0].default_value = (*col, 1); L(r.outputs[0], e.inputs[1]); L(e.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; MATS[name] = m
    linear(nt)
    return m

def screen(name, path=None, frames=0, start=1, strength=1.6):
    """Monitor picture: still or image sequence."""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); nt = _nodes(m); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N("ShaderNodeOutputMaterial"); e = N("ShaderNodeEmission"); e.name = "E"; t = N("ShaderNodeTexImage"); uv = N("ShaderNodeTexCoord")
    im = bpy.data.images.load(path); t.image = im; t.interpolation = 'Cubic'; t.extension = 'EXTEND'
    if frames:
        im.source = 'SEQUENCE'; t.image_user.frame_duration = frames; t.image_user.frame_start = start; t.image_user.use_auto_refresh = True
    L(uv.outputs["UV"], t.inputs[0]); L(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = strength; L(e.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; MATS[name] = m
    return m

def palette():
    pbr("blue",   (.012, .10, .62), .35, .30, coat=.7, noise=.08)
    pbr("navy",   (.012, .022, .075), .4, .36, coat=.5, noise=.10)
    pbr("orange", (1.0, .20, .015), .1, .34, coat=.7, noise=.08)
    pbr("white",  (.72, .78, .86), .15, .32, coat=.5, noise=.06)
    pbr("silver", (.62, .67, .74), 1., .27, noise=.10)
    pbr("steel",  (.26, .29, .34), 1., .36, noise=.12)
    pbr("dark",   (.022, .026, .040), .5, .48, noise=.1)
    pbr("rubber", (.012, .013, .018), 0, .75)
    pbr("copper", (.95, .38, .14), 1., .26)
    pbr("brass",  (.95, .62, .22), 1., .28)
    pbr("black",  (.004, .005, .008), 0, .06, coat=1.)
    carbon()
    glow("cyan", (.0, .50, 1.), 2.4); glow("blueglow", (.0, .16, 1.), 4); glow("orangeglow", (1., .16, .0), 3); glow("purple", (.36, .03, 1.), 3)
    glow("eye", (.0, .13, 1.), 1.0); glow("eyecore", (.10, .55, 1.), 9); glow("strip", (.0, .48, 1.), 2.2); glow("core", (.0, .42, 1.), 4)

def linear(id_):
    """Linear interpolation on all keys of an ID."""
    for fc in fcurves(id_):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def fcurves(id_):
    ad = id_.animation_data
    if not ad or not ad.action: return []
    out = []
    for lay in ad.action.layers:
        for st in lay.strips:
            for bag in st.channelbags: out += list(bag.fcurves)
    return out

# ---------------------------------------------------------------- objects
def link(o, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); o.empty_display_size = .1
    return link(o, parent, loc, rot)

def mat(m): return MATS[m] if isinstance(m, str) else m

def mesh(name, v, f, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0., seg=2, smooth=True, sub=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], f); me.validate(); me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if m: me.materials.append(mat(m))
    o = link(bpy.data.objects.new(name, me), parent, loc, rot)
    if smooth: me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
    if bevel:
        b = o.modifiers.new("bevel", 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(28); b.harden_normals = True
    if sub:
        s = o.modifiers.new("sub", 'SUBSURF'); s.levels = s.render_levels = sub
    elif smooth and not bevel:
        me.set_sharp_from_angle(angle=math.radians(35))
    return o

def box(name, size, loc, parent, m, bevel=.018, rot=(0, 0, 0), top=(1, 1), sub=0):
    x, y, z = [s/2 for s in size]; tx, ty = top
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x*tx, -y*ty, z), (x*tx, -y*ty, z), (x*tx, y*ty, z), (-x*tx, y*ty, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh(name, v, f, m, parent, loc, rot, bevel, sub=sub)

def prism(name, pts, w, loc, parent, m, bevel=.022, taper=1., rot=(0, 0, 0)):
    """Armour plate: a side profile (y,z) extruded across x, side faces shrunk by taper."""
    cy = sum(p[0] for p in pts)/len(pts); cz = sum(p[1] for p in pts)/len(pts); n = len(pts); v = []
    layers = [(-w/2, taper), (-w/2*.72, 1), (w/2*.72, 1), (w/2, taper)] if taper < 1 else [(-w/2, 1), (w/2, 1)]
    for x, t in layers: v += [(x, cy+(y-cy)*t, cz+(z-cz)*t) for y, z in pts]
    f = [tuple(range(n)), tuple(range((len(layers)-1)*n, len(layers)*n))]
    for l in range(len(layers)-1):
        for i in range(n):
            j = (i+1) % n; f.append((l*n+i, l*n+j, l*n+n+j, l*n+n+i))
    return mesh(name, v, f, m, parent, loc, rot, bevel)

AX = {'x': (0, PI/2, 0), 'y': (PI/2, 0, 0), 'z': (0, 0, 0)}
def cyl(name, r, h, axis, loc, parent, m, seg=32, r2=None, bevel=.008, rot=None):
    r2 = r if r2 is None else r2
    v = [(r*math.cos(2*PI*i/seg), r*math.sin(2*PI*i/seg), -h/2) for i in range(seg)] + [(r2*math.cos(2*PI*i/seg), r2*math.sin(2*PI*i/seg), h/2) for i in range(seg)]
    f = [tuple(range(seg))[::-1], tuple(range(seg, 2*seg))] + [(i, (i+1) % seg, seg+(i+1) % seg, seg+i) for i in range(seg)]
    return mesh(name, v, f, m, parent, loc, rot or AX[axis], bevel)

def ring(name, ro, ri, h, axis, loc, parent, m, seg=40, bevel=.004, rot=None):
    v = []; 
    for z in (-h/2, h/2):
        for r in (ro, ri): v += [(r*math.cos(2*PI*i/seg), r*math.sin(2*PI*i/seg), z) for i in range(seg)]
    f = []
    for i in range(seg):
        j = (i+1) % seg; a, b, c, d = i, seg+i, 2*seg+i, 3*seg+i; a2, b2, c2, d2 = j, seg+j, 2*seg+j, 3*seg+j
        f += [(a, a2, c2, c), (b, d, d2, b2), (a, b, b2, a2), (c, c2, d2, d)]
    return mesh(name, v, f, m, parent, loc, rot or AX[axis], bevel)

def ball(name, r, loc, parent, m, scale=(1, 1, 1), seg=28, rings=16, rot=(0, 0, 0)):
    v = [(0, 0, r)]; f = []
    for i in range(1, rings):
        t = PI*i/rings
        v += [(r*math.sin(t)*math.cos(2*PI*j/seg), r*math.sin(t)*math.sin(2*PI*j/seg), r*math.cos(t)) for j in range(seg)]
    v.append((0, 0, -r)); last = len(v)-1
    for j in range(seg):
        k = (j+1) % seg; f.append((0, 1+j, 1+k)); f.append((last, last-seg+k, last-seg+j))
        for i in range(rings-2):
            a = 1+i*seg; f.append((a+j, a+seg+j, a+seg+k, a+k))
    v = [(x*scale[0], y*scale[1], z*scale[2]) for x, y, z in v]
    return mesh(name, v, f, m, parent, loc, rot)

def capsule(name, r, L, parent, m, r2=None, loc=(0, 0, 0), seg=20):
    """Limb hanging along -Z from its origin."""
    r2 = r if r2 is None else r2; prof = []
    for i in range(1, 7): a = PI/2*i/6; prof.append((r*math.sin(a), r*math.cos(a)))
    for i in range(0, 6): a = PI/2*i/6; prof.append((r2*math.cos(a), -L-r2*math.sin(a)))
    v = [(0, 0, r)]; 
    for q, z in prof: v += [(q*math.cos(2*PI*j/seg), q*math.sin(2*PI*j/seg), z) for j in range(seg)]
    v.append((0, 0, -L-r2)); last = len(v)-1; f = []
    for j in range(seg):
        k = (j+1) % seg; f.append((0, 1+j, 1+k)); f.append((last, last-seg+k, last-seg+j))
        for i in range(len(prof)-1): a = 1+i*seg; f.append((a+j, a+seg+j, a+seg+k, a+k))
    return mesh(name, v, f, m, parent, loc)

def tube(name, pts, r, parent, m, res=3, cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.resolution_u = 10; c.use_fill_caps = True
    s = c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u = cyclic
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    c.materials.append(mat(m))
    return link(bpy.data.objects.new(name, c), parent)

def gear(name, module, teeth, w, axis, loc, parent, m, hole=.3, internal=False, outer=None, bevel=.0015):
    """Spur gear (or internal ring gear) with trapezoid teeth; tooth 0 is centred on local +X."""
    R = module*teeth/2; ra = R+module*.95; rd = R-module*1.15; p = 2*PI/teeth; prof = []
    if internal: ra, rd = R-module*.95, R+module*1.15
    for i in range(teeth):
        a = i*p
        for d, r in ((-.36, rd), (-.27, rd), (-.13, ra), (.13, ra), (.27, rd), (.36, rd)): prof.append((r, a+d*p))
    n = len(prof); inner = [(outer if internal else R*hole, a) for _, a in prof]; v = []
    for z in (-w/2, w/2):
        for ring_ in (prof, inner): v += [(r*math.cos(a), r*math.sin(a), z) for r, a in ring_]
    f = []
    for i in range(n):
        j = (i+1) % n; a, b, c, d = i, n+i, 2*n+i, 3*n+i; a2, b2, c2, d2 = j, n+j, 2*n+j, 3*n+j
        f += [(a, a2, c2, c), (b, d, d2, b2), (a, b, b2, a2), (c, c2, d2, d)]
    return mesh(name, v, f, m, parent, loc, AX[axis], bevel)

def bolts(n, r, axis, loc, parent, m="silver", size=.014, phase=0.):
    e = empty("bolts", parent, loc, AX[axis])
    for i in range(n):
        a = 2*PI*i/n+phase; cyl("bolt", size, size*1.1, 'z', (r*math.cos(a), r*math.sin(a), 0), e, m, seg=6, bevel=.002)
    return e

def look(o, target, up='Y', track='-Z'):
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (Vector(target)-Vector(o.location)).to_track_quat(track, up)

# ---------------------------------------------------------------- easing + keys
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x*x*(3-2*x)
def out(x, p=3): x = clamp(x); return 1-(1-x)**p
def inn(x, p=3): return clamp(x)**p
def back(x, s=1.4): x = clamp(x)-1; return x*x*((s+1)*x+s)+1
def seg(f, a, b): return clamp((f-a)/(b-a))
def mix(a, b, t):
    if isinstance(a, (int, float)): return a+(b-a)*t
    return tuple(x+(y-x)*t for x, y in zip(a, b))
def shake(f, amp, seed=0): return tuple(amp*(math.sin(f*1.9+seed+i*2.1)+.6*math.sin(f*3.7+seed*1.7+i)) for i in range(3))

def key(o, f, **k):
    for a, v in k.items(): setattr(o, a, v); o.keyframe_insert(a, frame=f)

def show(o, on, f=None):
    for c in [o]+list(o.children_recursive):
        c.hide_render = c.hide_viewport = not on
        if f is not None: c.keyframe_insert("hide_render", frame=f); c.keyframe_insert("hide_viewport", frame=f)

def recolor(root, m, skip=()):
    for c in [root]+list(root.children_recursive):
        if c.data and hasattr(c.data, "materials") and c.data.materials:
            for i in range(len(c.data.materials)):
                if c.data.materials[i].name.split(".")[0] not in skip: c.data.materials[i] = mat(m)

def area(name, loc, target, col, power, size=1., size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = col; l.size = size
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = link(bpy.data.objects.new(name, l), None, loc); look(o, target); o.visible_camera = False
    return o

def point(name, loc, col, power, r=.05, parent=None):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = power; l.color = col; l.shadow_soft_size = r
    o = link(bpy.data.objects.new(name, l), parent, loc); o.visible_camera = False
    return o

def key_power(o, f, p): o.data.energy = p; o.data.keyframe_insert("energy", frame=f)
