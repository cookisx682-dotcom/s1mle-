"""My First Mech – all shots. Usage:
  python shots.py <shot> preview <outdir> <percent> f1,f2,..      quick stills
  python shots.py <shot> render  <outdir> <start> <end>           final frames (skips finished ones)
  python shots.py <shot> save    <file.blend>                     Blender project of the shot
  python shots.py <shot> track   <file.json>                      label positions"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; from mech import *; from kid import *; from workshop import *; from studio import *; import motion

SHOTS = dict(s01=72, s02=60, s03=60, s04=84, s05=60, s06=48, s07=84, s08=48, s09=72, s10=48, s11=24, s12=60)
FACE_L = -PI/2                                   # kid facing the desk (-X)
POINTS = {}

class Local:
    """world -> kid space"""
    def __init__(s, loc, rz): s.m = (Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z')).inverted()
    def __call__(s, *p): return tuple(s.m @ Vector(p))

def soft(name, col, a):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N("ShaderNodeOutputMaterial"); t = N("ShaderNodeBsdfTransparent"); d = N("ShaderNodeEmission"); mx = N("ShaderNodeMixShader"); lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5
    i = N("ShaderNodeMath"); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; p = N("ShaderNodeMath"); p.operation = 'POWER'; p.inputs[1].default_value = 2.5; k = N("ShaderNodeMath"); k.operation = 'MULTIPLY'; k.inputs[1].default_value = a; k.name = "A"
    d.inputs[0].default_value = (*col, 1); d.inputs[1].default_value = 1; L(lw.outputs["Facing"], i.inputs[1]); L(i.outputs[0], p.inputs[0]); L(p.outputs[0], k.inputs[0]); L(k.outputs[0], mx.inputs[0]); L(t.outputs[0], mx.inputs[1]); L(d.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    m.cycles.emission_sampling = 'NONE'; MATS[name] = m
    return m

def sparks(n, at, f0, life, seed, col="spark", dirv=(0, 0, 1), speed=2.2, spread=1.):
    glow("spark", (1., .42, .06), 14); r = random.Random(seed); at = Vector(at)
    for i in range(n):
        s = f0+r.uniform(0, life*.6); L = r.uniform(7, 16); v = (Vector(dirv)+Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))*spread*.6)*speed*r.uniform(.5, 1.1)
        o = ball("sp", .0055, at, None, col, (1, 1, 5), seg=6, rings=4); o.rotation_mode = 'QUATERNION'
        o.scale = (0,)*3; o.keyframe_insert("scale", frame=max(0, int(s)-1))
        for q in range(0, int(L)+1, 1):
            t = q/24; p = at+v*t+Vector((0, 0, -4.9*t*t)); vv = v+Vector((0, 0, -9.8*t))
            if p.z < .01: p.z = .01
            key(o, int(s)+q, location=p, rotation_quaternion=vv.to_track_quat('Z', 'Y'), scale=((1-q/L)**.5+.05,)*3)
        o.scale = (0,)*3; o.keyframe_insert("scale", frame=int(s)+int(L)+1)

def stool_monitors(W, main="off", side="off", kb=True):
    d = W["desk"]; pbr("off", (.004, .006, .012), 0, .08, coat=1)
    monitor(d, (-.45, .0, 1.30), PI/2, main, 1.34, .754); monitor(d, (-.30, 1.18, 1.24), PI/2+.42, side, .92, .52)
    if not kb: return
    box("kb", (.17, .46, .02), (.32, -.12, .792), d, "dark", .006); [box("kk", (.024, .026, .012), (.255+.034*j, -.31+.032*i, .806), d, "steel" if (i+j) % 7 else "orange", .003) for i in range(13) for j in range(4)]

def base(kind="build", mech=True, pose=True):
    s = reset(); palette(); W = workshop(); L = lights(kind); m = None
    if mech:
        m = Mech()
        if pose: m.pose(1)
        for n in "RL": m.spin(n, 1, 0)
    return W, L, m

# ------------------------------------------------------------------ 1. the idea
def s01(N):
    W, L, _ = base("night", mech=False); stool_monitors(W, kb=False); k = Kid(loc := (-4.86, -.62, 0), FACE_L); T = Local(loc, FACE_L)
    m = screen("sketch", ASSETS+"/sketch/s_0001.jpg", N, 1); nt = m.node_tree; e = nt.nodes["E"]; b = nt.nodes.new("ShaderNodeBsdfDiffuse"); tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]; nt.links.new(tex.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0])
    px, py, pw, ph = -5.45, -.58, .84, .594
    monitor(None, (px, py, .786), 0, m, pw, ph, stand=False); o = bpy.context.scene.objects["monitor.002"] if "monitor.002" in bpy.context.scene.objects else None
    e = [x for x in bpy.context.scene.objects if x.name.startswith("monitor") and x.parent is None][0]
    for c in list(e.children):
        if c.name.startswith("mb"): bpy.data.objects.remove(c)
    e.rotation_euler = Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_euler() if False else (0, 0, 0)
    # picture right = +Y, picture up = -X, normal = +Z  (mesh: x right, z up, normal -y)
    e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0))).to_quaternion()
    box("sheet", (ph+.02, pw+.02, .004), (px, py, .782), None, "paper", 0); box("sheet", (.42, .30, .003), (px-.30, py+.52, .782), None, "paper", 0, rot=(0, 0, .5))
    pen = empty("pencil"); cyl("pb", .0055, .15, 'z', (0, 0, .10), pen, "orange", 6, bevel=0); cyl("pt", .0008, .024, 'z', (0, 0, .013), pen, "wood", 8, r2=.0055, bevel=0); cyl("pe", .006, .012, 'z', (0, 0, .18), pen, "cyan", 8, bevel=0); pen.rotation_mode = 'QUATERNION'
    area("lampl", (-6.02, -1.24, 1.42), (-5.40, -.55, .78), (1., .60, .28), 26, .16); point("bounce", (-5.45, -.75, 1.12), (1., .62, .34), 3.2, .15)
    c = camera(35, 2.8)
    for f in range(1, N+1):
        t = f/N; u = f*.42; tx = .20+.10*math.sin(f*.09)+.028*math.sin(u*1.3); ty = -.02-.16*t+.03*math.cos(u*1.7)+.02*math.sin(u*.7)
        tip = Vector((px-ty, py+tx, .789+.004*max(0, math.sin(u*.8)))); d = Vector((.42, .22, .9)).normalized(); key(pen, f, location=tip, rotation_quaternion=d.to_track_quat('Z', 'Y')); hand = tip+d*.075+Vector((.035, .012, .055))
        k.pose(f, hips=(0, -.02, .60), lean=.34, twist=-.10, head=(.30, .03*math.sin(f*.05), .10), look=(-.1, -.5), handR=T(*hand), handL=T(-5.22, -.90, .83), smile=1.2)
        q = smooth(seg(f, 4, N+8)); cam(c, f, mix((-5.02, -.06, 1.46), (-4.02, .52, 1.66), q), mix((-5.50, -.50, .78), (-5.50, -.66, .93), q), mix(40, 33, q), focus=mix((-5.45, -.45, .78), (-5.35, -.6, .85), q))
    setup(N, haze_amt=.16, ambient=.22)

# ------------------------------------------------------------------ 2. 3D design hologram
def s02(N):
    W, L, _ = base("night", mech=False); stool_monitors(W, screen("cad", ASSETS+"/cad.png", strength=1.1), screen("cad", ASSETS+"/cad.png"), kb=False); loc = (-4.70, -.84, 0); k = Kid(loc, FACE_L); T = Local(loc, FACE_L)
    holo("holo", (.01, .36, 1.), 1.7); holo("holo2", (1., .20, .01), 1.8); ctr = (-5.42, -.42)
    cyl("proj", .20, .035, 'z', (*ctr, .80), None, "dark", 48, bevel=.01); ring("projr", .185, .165, .008, 'z', (*ctr, .820), None, "strip", 48, 0); ring("projr2", .12, .11, .008, 'z', (*ctr, .820), None, "orangeglow", 48, 0)
    m = Mech((*ctr, .84), .145); m.pose(1)
    for o in m.base.children_recursive:
        if o.data and o.data.materials: nm = o.data.materials[0].name; o.data.materials[0] = MATS["holo2" if nm in ("orange", "copper", "white") else "holo"]
    for o in m.base.children_recursive:
        if any(q in o.name for q in ("wind", "statcore", "magnet", "bolt", "vent", "seam", "pin", "grill")): o.hide_render = True
    sl = ring("scanl", .24, .225, .004, 'z', (*ctr, .85), None, "cyan", 64, 0)
    cyl("hbeam", .19, .72, 'z', (*ctr, 1.19), None, beam("hb", (.02, .45, 1.), .10), 48, r2=.30, bevel=0).rotation_euler = (0, 0, 0)
    pl = point("holol", (ctr[0], ctr[1], 1.22), (.08, .50, 1.), 8, .12); area("facel", (-5.7, -1.5, 1.55), (-4.7, -.84, 1.1), (1., .74, .55), 26, .4)
    c = camera(32, 2.8)
    for f in range(1, N+1):
        h = .84+.68*out(seg(f, 2, 34), 2); key(m.base, f, rotation_euler=(0, 0, 1.0+f*.030)); key(sl, f, location=(*ctr, h), scale=(1, 1, 1) if f < 40 else (max(.01, 1-(f-40)*.2),)*3)
        for nm in ("holo", "holo2"): s = MATS[nm].node_tree.nodes["scan"].inputs[1]; s.default_value = h; s.keyframe_insert("default_value", frame=f)
        key_power(pl, f, 2+2.6*seg(f, 2, 34)+.6*math.sin(f*1.7)); g = smooth(seg(f, 18, 36)); sw = .07*math.sin((f-30)*.12)*g
        k.pose(f, hips=(0, 0, .60), lean=.14-.05*g, head=(.10-.16*g, 0, .10*math.sin(f*.06)), look=(.1, -.25+.35*g), handL=T(-5.02, -1.18+sw, .84+.26*g), handR=T(-5.12, -.50+sw, .83+.22*g), smile=1.3, open_=.55*smooth(seg(f, 26, 38)), brow=g, blink=max(0, 1-abs(f-22)/2.5))
        q = f/N; cam(c, f, mix((-6.10, -1.62, 1.12), (-6.02, -1.44, 1.20), smooth(q)), mix((-5.05, -.62, 1.13), (-4.95, -.66, 1.15), q), 25, focus=mix((-5.5, -.6, 1.1), (-5.0, -.80, 1.15), q))
    setup(N, haze_amt=.18, ambient=.22, bloom=.6)

# ------------------------------------------------------------------ 3. building the structure (time-lapse)
def s03(N):
    W, L, m = base("build"); loc = (-1.75, -3.35, 0); rz = PI+.45; k = Kid(loc, rz); arm = W["arm"]
    c = camera(26)
    tab = box("tablet", (.24, .016, .17), (0, 0, 0), None, "dark", .008); tg = box("tabg", (.215, .004, .145), (0, -.009, 0), tab, "cyan", 0); tab.rotation_mode = 'QUATERNION'
    for f in range(1, N+1):
        m.explode(f, .06+.96*seg(f, 1, 56), amount=1.0); m.pose(f, shoR=(0, .10, 0), shoL=(0, -.10, 0), head=(.0, 0, .35*smooth(seg(f, 44, 58))))
        a, a1, a2, a3 = arm; b = f*.22; key(a, f, rotation_euler=(0, 0, 2.6+.35*math.sin(b))); key(a1, f, rotation_euler=(.35+.18*math.sin(b*1.3), 0, 0)); key(a2, f, rotation_euler=(1.35+.3*math.cos(b), 0, 0))
        g = seg(f, 1, N); up = .12*math.sin(f*.35)
        k.pose(f, head=(-.32, 0, -.1+.3*math.sin(f*.13)), twist=.12*math.sin(f*.13), handL=(.20, -.24, .80), handR=(-.20+.10*math.sin(f*.21), -.28, 1.02+up), look=(0, .4), footR=(-.10, 0, 0), footL=(.10, -.03, 0))
        M = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z'); p = M @ Vector((.17, -.29, .86)); key(tab, f, location=p, rotation_quaternion=(M.to_quaternion() @ Euler((.55, 0, PI)).to_quaternion()))
        L["key"].location = (-3.6+5.2*g, -5.5, 5.8); look(L["key"], (0, 0, 2)); key(L["key"], f, location=L["key"].location, rotation_quaternion=L["key"].rotation_quaternion)
        q = smooth(g); cam(c, f, mix((-3.3, -6.1, .75), (1.4, -6.55, 1.35), q), mix((-.1, 0, 2.05), (-.15, 0, 2.15), q), mix(24, 26, q))
    for i, (p, f0) in enumerate((((.52, -.2, 1.3), 12), ((-.52, -.2, .5), 20), ((.8, 0, 3.4), 30), ((-.8, 0, 3.4), 36), ((0, -.4, 3.0), 44))): sparks(16, p, f0, 8, i, speed=2.6)
    setup(N, blur=.5)

# ------------------------------------------------------------------ 4. inside the knee: motor + planetary gears
def s04(N):
    W, L, m = base("build"); g = m.gear["L"]; gl = glass("shell", (.05, .42, 1.))
    for o in [m.j["hipL"]]+list(m.j["hipL"].children_recursive):
        if o.name.split(".")[0] in ("thigh", "thighplate", "shin", "shinplate", "housing", "kneeguard", "thighline", "tside", "tseam", "sseam", "shinline"): o.data.materials[0] = gl
    pbr("orange2", (1., .20, .015), .3, .3); bx = g["box"].location.x; cx = g["cover"].location.x; mx = g["motor"].location.x
    pw = tube("power", [(.05, .30, .75), (.10, .34, .45), (.06, .30, .18), (-.02, .17, .04)], .013, m.j["kneeL"], pulse("pw", (1., .32, .02), .5, 9, 1.4, 3)); W["power"] = pw
    kl = area("kl", (3.2, -2.2, 3.2), (.6, -.2, 1.35), (1., .80, .60), 80, 1.0); area("kr", (2.2, 2.0, 1.9), (.6, 0, 1.35), (.1, .5, 1.), 110, .8); point("in", (.75, -.55, 1.35), (.8, .9, 1.), 5, .1)
    c = camera(50, 4.); bpy.context.view_layer.update()
    P = {"MOTOR": empty("pM", g["motor"], (.02, 0, .15)), "GEARS": empty("pG", g["box"], (0, -.14, -.15)), "KNEE": empty("pK", m.j["kneeL"], (.22, -.1, -.45))}; POINTS.update(P)
    ang = 0
    for f in range(1, N+1):
        e = smooth(seg(f, 5, 22))*(1-smooth(seg(f, 54, 66))); w = .16+.50*smooth(seg(f, 8, 24)); fl = seg(f, 60, N); lift = smooth(fl*1.05); ang += w
        m.pose(f, footL=(.02+.32*lift, ANK+.42*lift, .35*lift), root=(-.04*lift, 0, 2.24)); m.spin("L", f, ang)
        key(g["cover"], f, location=(cx+.74*e, 0, 0)); key(g["box"], f, location=(bx+.36*e, 0, 0)); key(g["motor"], f, location=(mx, 0, 0))
        q = smooth(seg(f, 1, 60)); r = smooth(seg(f, 56, N)); a = mix((2.05, -2.05, 1.62), (2.55, -1.22, 1.52), q); a = mix(a, (3.25, -1.75, 1.45), r); ta = mix((.74, -.18, 1.34), (.82, -.16, 1.33), q); ta = mix(ta, (.55, -.05, 1.22), r)
        cam(c, f, a, ta, mix(54, 50, r), focus=mix((.86, -.2, 1.33), (.7, -.2, 1.3), r))
    setup(N, haze_amt=.10, haze_far=9, blur=.35, bloom=.35)

# ------------------------------------------------------------------ 5. controller board
def s05(N):
    W, L, m = base("build"); loc = (-4.80, -.42, 0); k = Kid(loc, FACE_L); T = Local(loc, FACE_L); B = empty("board", None, (-5.42, -.62, .80)); r = random.Random(5); stool = None
    box("pcb", (.44, .62, .012), (0, 0, 0), B, pbr("pcb", (.004, .035, .10), .2, .32, coat=.8), .003); box("tray", (.50, .68, .016), (0, 0, -.018), B, "steel", .006)
    box("cpu", (.115, .115, .018), (0, 0, .015), B, "dark", .003); box("cpul", (.080, .080, .006), (0, 0, .026), B, "silver", .003); ring("cpur", .034, .029, .004, 'z', (0, 0, .030), B, "core", 40, 0); cyl("cpuc", .013, .004, 'z', (0, 0, .030), B, "core", 6, bevel=0)
    ring("cpuf", .088, .083, .003, 'z', (0, 0, .0075), B, "strip", 4, 0)
    for x, y, w, h, c in ((-.15, .20, .09, .06, "black"), (-.15, -.20, .09, .06, "black"), (.13, .22, .06, .05, "black"), (.15, -.12, .05, .07, "black")): box("chip", (w, h, .014), (x, y, .013), B, c, .002); [box("leg", (.004, .003, .004), (x+q*w/2+q*.002, y-h/2+.006+i*(h-.012)/6, .008), B, "silver", 0) for i in range(7) for q in (-1, 1)]
    hs = empty("sink", B, (.12, .07, .008)); [box("fin", (.09, .004, .04), (0, i*.010-.03, .022), hs, "blue", .001) for i in range(8)]
    for i in range(12): cyl("cap", .010, .030, 'z', (-.19+.024*(i % 6), -.07-.028*(i//6) if i < 12 else 0, .022), B, "orange" if i % 3 else "teal", 16, bevel=.002)
    for i in range(26): box("smd", (.008, .005, .004), (r.uniform(-.2, .2), r.choice((-.27, .27, .13, -.26))+r.uniform(-.015, .015), .008), B, r.choice(("brass", "silver", "orange")), 0)
    glow("tr0", (.0, .30, .8), .4); pulse("trace", (.0, .55, 1.), .35, 11, 1.5, 2.); pulse("trace2", (1., .28, .02), .3, 10, 1.2, 2.)
    n = 0
    for sx, sy, ex, ey in [(.05, .02+.012*i, .21, .10+.03*i) for i in range(4)]+[(-.05, .03+.01*i, -.21, .05+.022*i) for i in range(3)]+[(.03-.014*i, .05, .05-.05*i, .29) for i in range(5)]+[(.03-.014*i, -.05, .08-.045*i, -.29) for i in range(5)]+[(-.05, -.02-.01*i, -.21, -.03-.012*i) for i in range(2)]:
        z = .0085; mid = (sx+(ex-sx)*.45, sy+(ey-sy)*.15, z) if abs(ex-sx) > abs(ey-sy) else (sx+(ex-sx)*.1, sy+(ey-sy)*.45, z)
        c = bpy.data.curves.new("trace", 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0016; sp = c.splines.new('POLY'); sp.points.add(3); [setattr(p, "co", (*q, 1)) for p, q in zip(sp.points, ((sx, sy, z), mid, (ex, mid[1]+(ey-mid[1])*.9, z) if abs(ex-sx) > abs(ey-sy) else (mid[0]+(ex-mid[0])*.9, ey*.85, z), (ex, ey, z)))]
        c.materials.append(MATS["trace2" if n % 4 == 3 else "trace"]); link(bpy.data.objects.new("trace", c), B); n += 1
    for i in range(3): box("sock", (.05, .06, .030), (.20, -.21+.0*i, .02) if i == 0 else (-.02+.11*(i-1), .285, .02), B, "white", .004)
    for i in range(2): tube("wire", [(-.02+.11*i, .30, .03), (-.03+.11*i, .42, .08), (-.10+.08*i, .62, .02), (-.2, 1.0, .0)], .009, B, pulse("wire%d" % i, ((1., .28, .02), (0, .5, 1.))[i], .5, 7, 1.0, 4.))
    plug = empty("plug", None); box("pl", (.055, .046, .024), (0, 0, 0), plug, "orange", .005); 
    cab = tube("pcable", [(.02, 0, 0), (.10, .02, .03), (.24, -.12, .02), (.34, -.40, -.02)], .010, plug, "orange")
    lk = area("lk", (-5.9, -1.3, 1.7), (-5.42, -.6, .8), (1., .72, .5), 6, .3); area("lb", (-5.0, .3, 1.5), (-5.42, -.6, .8), (.1, .40, 1.), 6, .3)
    for n_ in L: L[n_].data.energy *= .35; cp = point("cpu", (-5.42, -.62, .90), (.05, .45, 1.), 0, .03)
    c = camera(55, 2.2); POINTS["CONTROLLER"] = empty("pC", B, (0, 0, .03))
    s0 = (-5.42+.20+.055, -.62-.21, .82)
    for f in range(1, N+1):
        a = out(seg(f, 1, 13), 2); on = seg(f, 14, 24); p = mix((s0[0]+.16, s0[1]-.02, s0[2]+.07), s0, a); key(plug, f, location=p); w = smooth(seg(f, 20, 34)); h = (p[0]+.055, p[1]+.004, p[2]+.045); h = mix(h, (h[0]+.16, h[1]+.06, h[2]+.10), w)
        k.pose(f, hips=(0, 0, .60), lean=.30-.08*w, head=(.22-.05*w, 0, .22), look=(.2, -.4), handL=T(*h), handR=T(-5.13, -.08, .84), smile=1.2, brow=w*.6)
        for nm, st in (("core", 3), ("strip", 2.2)): key_glow(nm, f, .02+st*out(on))
        for nm in ("trace", "trace2", "wire0", "wire1"):
            r_ = [x for x in MATS[nm].node_tree.nodes if x.type == 'MAP_RANGE'][0]; r_.inputs["To Max"].default_value = .1+11*seg(f, 15, 26); r_.inputs["To Min"].default_value = .03+.4*seg(f, 15, 26); r_.inputs["To Max"].keyframe_insert("default_value", frame=f); r_.inputs["To Min"].keyframe_insert("default_value", frame=f)
        key_power(cp, f, 1.5*out(on)+.15*math.sin(f)); q = smooth(f/N); cam(c, f, mix((-5.86, -1.16, 1.02), (-5.80, -.98, 1.20), q), mix((-5.30, -.74, .82), (-5.40, -.60, .81), q), mix(50, 46, q), focus=mix(tuple(s0), (-5.42, -.62, .82), smooth(seg(f, 12, 26))))
    setup(N, haze_amt=.05, bloom=.5, ambient=.2)

# ------------------------------------------------------------------ 6. sensors
def bracket(center, size, m, w=.012):
    e = empty("bracket", None, center); x, y, z = [q/2 for q in size]; l = min(size)*.28
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1): box("bk", (l, w, w), (a*(x-l/2), b*y, c*z), e, m, 0); box("bk", (w, l, w), (a*x, b*(y-l/2), c*z), e, m, 0); box("bk", (w, w, l), (a*x, b*y, c*(z-l/2)), e, m, 0)
    return e
def s06(N):
    W, L, m = base("build"); loc = (-.55, -3.7, 0); k = Kid(loc, PI-.12); glow("lock", (0., .85, 1.), 3.2); glow("lock2", (1., .30, .02), 3.2)
    g = empty("crate2", None, (1.15, -3.0, .24), (0, 0, .4)); box("c", (.48, .48, .48), (0, 0, 0), g, "orange", .03); box("c", (.5, .5, .06), (0, 0, .05), g, "dark", .01); gear("bg", .045, 14, .10, 'z', (.75, -4.55, .05), None, "silver")
    bs = [(bracket((-.55, -3.7, .68), (.62, .55, 1.40), "lock"), 14), (bracket((1.15, -3.0, .26), (.72, .72, .62), "lock2"), 20), (bracket((.75, -4.55, .08), (.80, .80, .24), "lock2"), 26)]
    POINTS.update({"KID": empty("a", None, (-.86, -3.7, 1.42)), "CRATE": empty("a", None, (1.15, -3.0, .66)), "GEAR": empty("a", None, (.95, -4.5, .24))})
    rs = []
    for i in range(4):
        mt = glow("wave%d" % i, (0, .55, 1.), 0); rs.append(ring("wave", 1., .972, .006, 'z', (0, -.4, .02), None, mt, 96, 0))
    fan = cyl("fan", 1.9, 4.4, 'z', (0, 0, 0), None, beam("fanm", (.02, .45, 1.), .30), 64, r2=.04, bevel=0); fan.rotation_mode = 'QUATERNION'; pl = point("eyel", (0, -.6, 3.9), (.05, .4, 1.), 10, .1)
    for n_ in ("top", "rim", "key"): L[n_].data.energy *= .38
    c = camera(26, 5.6)
    for f in range(1, N+1):
        t = f/N; hx = .30+.05*math.sin(f*.1); hz = .38*math.sin(f*.115-.5); m.pose(f, head=(hx, 0, hz), torso=(.03, 0, hz*.15)); key(m.j["lidar"], f, rotation_euler=(0, 0, f*.9))
        tgt = Vector((2.4*math.sin(hz)+.1, -3.7, 0)); src = Vector((.2*math.sin(hz), -.42, 3.86)); d = src-tgt; key(fan, f, location=src-d.normalized()*2.2, rotation_quaternion=d.to_track_quat('Z', 'Y'))
        for i, r in enumerate(rs): p = ((f/22+i*.25) % 1); key(r, f, scale=(.3+6.2*p, .3+6.2*p, 1)); key_glow("wave%d" % i, f, 11*(1-p)**1.2)
        for b, f0 in bs: a = back(seg(f, f0, f0+7)); key(b, f, scale=((.001,)*3 if f < f0 else (1.5-.5*a,)*3), rotation_euler=(0, 0, .5*(1-a)))
        wv = seg(f, 22, 30); k.pose(f, head=(-.40, 0, 0), look=(0, .5), handR=(-.24-.02*wv, -.10, .55+.72*smooth(wv)) if wv < 1 else (-.27+.05*math.sin(f*.9), -.10, 1.27), handL=(.20, -.10, .55), smile=1.4, open_=.4, brow=.7, poleR=(-1, .2, -.3))
        q = smooth(t); cam(c, f, mix((-1.05, .70, 4.85), (-.92, .42, 4.95), q), mix((.16, -3.0, 1.62), (.14, -3.1, 1.42), q), mix(29, 31, q), focus=5.0)
    setup(N, haze_amt=.10, bloom=.45)

# ------------------------------------------------------------------ 7. programming
def s07(N):
    W, L, m = base("build"); stool_monitors(W, screen("ui", ASSETS+"/ui/u_0001.jpg", N, 1, 1.15), screen("cad", ASSETS+"/cad.png", strength=.9)); loc = (-4.93, -.98, 0); rz = FACE_L+.18; k = Kid(loc, rz); T = Local(loc, rz)
    for n in L: L[n].data.energy *= .45
    sc = point("scr", (-5.75, -.85, 1.35), (.15, .5, 1.), 9, .25); c = camera(32, 3.2)
    for f in range(1, N+1):
        fail = seg(f, 27, 30)*(1-seg(f, 42, 48)); ok = smooth(seg(f, 67, 73)); ty = 1 if (f < 24 or 40 < f < 54) else .15
        sc.data.color = mix((.15, .5, 1.), (1., .10, .12), fail) if ok <= 0 else mix((.15, .5, 1.), (.1, 1., .55), ok); sc.data.keyframe_insert("color", frame=f); key_power(sc, f, 9+4*fail+4*ok)
        a = Vector((-5.40, -.86+.02*math.sin(f*1.9)*ty, .845+.014*abs(math.sin(f*1.55))*ty)); b = Vector((-5.42, -.66+.02*math.sin(f*1.6)*ty, .845+.014*abs(math.cos(f*1.55))*ty))
        l = Vector(mix(tuple(a), (-5.10, -1.24, 1.30+.03*math.sin(f*.9)), ok))
        k.pose(f, hips=(0, 0, .60+.015*ok*abs(math.sin(f*.5))), lean=.16+.06*fail-.12*ok, head=(.02+.10*fail-.10*ok, .10*fail, -.28), look=(-.35, 0), handL=T(*l), handR=T(*b), smile=1.4 if not fail else -.8, open_=.9*ok, brow=.9*ok-.7*fail+.6*seg(f, 27, 29)*(f < 34))
        q = smooth(seg(f, 1, 62)); r = smooth(seg(f, 60, N)); p = mix((-3.62, .12, 1.58), (-4.52, -.44, 1.33), smooth(seg(f, 1, 48))); p = mix(p, (-4.02, -.34, 1.40), r); cam(c, f, p, mix((-6.1, -.80, 1.22), (-6.2, -.74, 1.27), q), 30, focus=(-6.2, -.6, 1.3))
    setup(N, haze_amt=.10, bloom=.35, ambient=.2)

# ------------------------------------------------------------------ 8. first test, sparks, repair
def s08(N):
    W, L, m = base("build"); bpy.context.view_layer.update(); kp = m.j["kneeL"].matrix_world.translation.copy(); loc = (1.13, kp.y-.24, .42); rz = FACE_L+.32; box("step", (.62, .62, .36), (1.16, kp.y-.24, .18), None, "yellow", .03); box("step", (.66, .66, .06), (1.16, kp.y-.24, .39), None, "dark", .015); k = Kid(loc, rz); T = Local(loc, rz)
    glow("alarm", (1., .10, .0), 4); cv = m.gear["L"]["cover"]
    for o in cv.children_recursive:
        if o.name.startswith("coverglow"): o.data.materials[0] = MATS["alarm"]
    # welding goggles down
    k.gog.location = (0, -.138, .205); k.gog.rotation_euler = (0, 0, 0); k.gog.scale = (1.14, 1.1, 1.14)
    wr = empty("wrench"); box("wh", (.030, .018, .30), (0, 0, .15), wr, "silver", .006); ring("wring", .040, .022, .024, 'y', (0, 0, 0), wr, "silver", 6, .003); box("wg", (.036, .026, .13), (0, 0, .23), wr, "orange", .008); wr.rotation_mode = 'QUATERNION'
    cyl("nut", .021, .05, 'x', (.215, 0, 0), m.j["kneeL"], "brass", 6, bevel=.003)
    fl = point("flash", (kp.x+.32, kp.y-.1, kp.z+.05), (1., .45, .12), 0, .04); gl = point("okl", (kp.x+.40, kp.y-.12, kp.z), (0, .5, 1.), 0, .05); c = camera(38, 3.2)
    for f in range(1, N+1):
        j = (1-seg(f, 12, 16))*math.sin(f*2.4)*.05; m.pose(f, footL=(.02+j*.4, ANK, 0), root=(j*.25, -j*.2, 2.22+j*.4), torso=(j*.5, j*.4, 0)); 
        ph = seg(f, 16, 40); a = -.25+1.0*(ph*2-int(ph*2) if ph < 1 else 1); a = .75-1.35*smooth((ph*2) % 1 if ph < 1 else 1); d = Vector((.22, -math.cos(a), math.sin(a))).normalized(); piv = kp+Vector((.225, 0, 0)); off = Vector((.27, -.10, -.16))*(1-smooth(seg(f, 9, 16)))
        key(wr, f, location=piv+off, rotation_quaternion=d.to_track_quat('Z', 'Y')); h = piv+off+d*.23
        key_power(fl, f, 26*random.Random(f).random() if f < 14 else 0); on = seg(f, 40, 44); key_power(gl, f, 5*on); n = MATS["alarm"].node_tree.nodes["E"].inputs; n[0].default_value = (*mix((1., .10, .0), (0., .5, 1.), on), 1); n[0].keyframe_insert("default_value", frame=f); n[1].default_value = (4 if (f//4) % 2 else 1.2) if on == 0 else 4; n[1].keyframe_insert("default_value", frame=f)
        lb = (1-seg(f, 8, 15)); k.pose(f, hips=(0, .10*lb, .60), lean=.16-.40*lb, head=(-.05+.1*lb, 0, .05), handL=T(*(h+Vector((.03, -.015, .0)))), handR=mix((-.18, -.30, 1.02), T(kp.x+.30, kp.y+.02, kp.z-.18), 1-lb), smile=.7+.7*on, open_=.7*lb, brow=lb, footL=(.10, -.04, 0), footR=(-.10, .05, 0))
        q = smooth(f/N); cam(c, f, mix((1.95, -2.85, 1.42), (1.62, -2.25, 1.55), q), mix((.92, -.25, 1.38), (.88, -.25, 1.42), q), 32, focus=(1.0, kp.y-.1, 1.3), roll=.012*math.sin(f*2.2)*(f < 14))
    sparks(46, kp+Vector((.24, -.10, .05)), 1, 13, 4, dirv=(.6, -.5, .7), speed=2.6); setup(N, haze_amt=.10, haze_far=10)

# ------------------------------------------------------------------ 9. activation
def powered(f, seq):
    for nm, st, f0, d in seq: t = seg(f, f0, f0+d); fk = 1 if t >= 1 or t <= 0 else (.55+.45*math.sin(f*2.9)); key_glow(nm, f, st*out(t)*fk+.004)
def console():
    e = empty("console", None, (.42, -3.35, 0)); box("c", (.30, .26, .74), (0, 0, .37), e, "navy", .03); box("ct", (.36, .32, .05), (0, 0, .76), e, "orange", .015, rot=(-.0, 0, 0)); cyl("btn", .055, .04, 'z', (0, 0, .80), e, "orangeglow", 32); ring("bt", .085, .062, .03, 'z', (0, 0, .79), e, "silver"); box("cl", (.2, .01, .02), (0, .135, .55), e, "orangeglow", 0)
    return e
def s09(N):
    W, L, m = base("night"); loc = (.02, -3.62, 0); rz = PI-.10; k = Kid(loc, rz); T = Local(loc, rz); console()
    for nm in ("cyan", "purple", "blueglow", "lampglow"): MATS[nm].node_tree.nodes["E"].inputs[1].default_value *= .10
    MATS["beamm"].node_tree.nodes["S"].inputs[1].default_value = .012
    cl = point("corel", (0, -1.05, 3.1), (.05, .42, 1.), 0, .15); el = point("eyel", (0, -.75, 3.98), (.04, .35, 1.), 0, .08); fl = area("ringl", (0, -.2, .3), (0, 0, 3), (.05, .45, 1.), 0, 2.4); area("rimk", (-3.6, 3.6, 4.6), (0, -.6, 2.4), (.22, .40, 1.), 360, 1.2); area("rimw", (3.8, 2.6, 3.4), (0, -.4, 2.6), (1., .35, .10), 120, 1.); area("kidrim", (-1.7, -2.2, 2.6), (.02, -3.62, .9), (.12, .45, 1.), 40, .6); area("kidw", (1.9, -2.6, 1.5), (.1, -3.6, .9), (1., .42, .14), 20, .5)
    c = camera(24, 4.)
    for f in range(1, N+1):
        powered(f, (("core", 5, 15, 12), ("strip", 2.4, 22, 14), ("eye", 1.0, 34, 7), ("eyecore", 9, 36, 7))); key_power(cl, f, 15*out(seg(f, 15, 28))); key_power(el, f, 16*out(seg(f, 34, 41))); key_power(fl, f, 26*out(seg(f, 22, 38)))
        pr = smooth(seg(f, 3, 11)); rel = smooth(seg(f, 18, 30)); b = Vector((.42, -3.35, .87)); h = mix((.25, -3.45, 1.12), (b.x-.02, b.y-.03, b.z+.03), pr); h = mix(h, (.22, -3.52, .62), rel)
        k.pose(f, head=(.10-.55*rel, 0, 0), lean=.10*pr*(1-rel), handR=T(*h), look=(0, .4), handL=(.20, -.05, .54)); wk = smooth(seg(f, 38, 56)); m.pose(f, head=(.34*(1-wk)+.12*wk, 0, .0), torso=(.06*(1-wk), 0, 0), root=(0, 0, 2.18+.06*wk), grip=.9-.5*wk, elbR=.35+.25*wk, elbL=.35+.25*wk); key(m.j["core"], f, rotation_euler=(-.18, 0, 0))
        q = smooth(seg(f, 14, 68)); p = mix((-.95, -5.75, 1.02), (.62, -2.30, 3.86), q); p = (p[0]+.85*math.sin(PI*q), p[1]-.25*math.sin(PI*q), p[2]); s_ = shake(f, .006*seg(f, 34, 38)*(1-seg(f, 40, 60)), 2); cam(c, f, tuple(a+b_ for a, b_ in zip(p, s_)), mix((.05, -1.2, 1.75), (0, -.2, 3.96), smooth(seg(f, 14, 58))), mix(25, 38, q), focus=mix((0, -2.6, 1.6), (0, -.33, 3.95), q))
    setup(N, haze_amt=.20, haze=(.03, .08, .26), bloom=.8, ambient=.12)

# ------------------------------------------------------------------ 10. the first step
STEP = .85
def step_pose(m, f, f0=5, f1=34):
    """left foot lifts, swings, lands; weight follows"""
    w = smooth(seg(f, 1, f0+7)); t = seg(f, f0+4, f1); y = .02-STEP*smooth(seg(t, .25, .98)); z = ANK+.46*math.sin(PI*min(1, t*1.0))**.8 if 0 < t < 1 else ANK; fwd = smooth(seg(t, .35, 1.)); set_ = seg(f, f1, f1+8); dip = math.sin(PI*set_)*.05 if set_ < 1 else 0
    m.pose(f, root=(-.16*w*(1-.6*fwd), -.40*fwd, 2.20-.05*w-.07*fwd-dip), lean=.05*w, roll=-.035*w*(1-fwd), footL=(y, z, (.30*math.sin(PI*t) if t < .7 else .30*math.sin(PI*t)*-.3)), footR=(.02, ANK, 0), torso=(.04*w+dip*.6, 0, -.10*fwd), head=(.16, 0, .05*fwd), shoL=(.28*fwd, 0, 0), shoR=(-.34*fwd, 0, 0), elbL=.5, elbR=.65, grip=.5)
    return t
def on_all():
    for nm, st in (("core", 5), ("strip", 2.4), ("eye", 1.0), ("eyecore", 9)): MATS[nm].node_tree.nodes["E"].inputs[1].default_value = st
def night_rig():
    for nm in ("cyan", "purple", "blueglow", "lampglow"): MATS[nm].node_tree.nodes["E"].inputs[1].default_value *= .45
    point("corel", (0, -1.25, 3.05), (.05, .42, 1.), 15, .15); point("eyel", (0, -1.0, 3.95), (.04, .35, 1.), 14, .08); area("ringl", (0, -.2, .3), (0, 0, 3), (.05, .45, 1.), 28, 2.4); area("rimk", (-3.6, 3.6, 4.6), (0, -.6, 2.4), (.22, .40, 1.), 420, 1.2); area("rimw", (3.8, 2.6, 3.4), (0, -.4, 2.4), (1., .35, .10), 220, 1.); area("keyw", (3.4, -5.2, 3.2), (0, -.6, 1.4), (1., .55, .28), 130, 1.)
def dust(at, f0, n=30):
    r = random.Random(2); mt = soft("dust", (.10, .17, .34), .22); a = mt.node_tree.nodes["A"].inputs[1]
    for f in range(f0-1, f0+26): a.default_value = 0 if f < f0 else .30*(1-seg(f, f0, f0+25))**1.4; a.keyframe_insert("default_value", frame=f)
    for i in range(n):
        an = r.uniform(0, 2*PI); sp = r.uniform(.5, 1.25); o = ball("puff", .13, at, None, mt, (1, 1, .7), 16, 10); d = Vector((math.cos(an)*.32, math.sin(an)*.45, 0))
        for f in range(f0-1, f0+26, 2): t = max(0, f-f0)/24; key(o, f, location=Vector(at)+d*(1+sp*2.2*out(t, 3))+Vector((0, 0, .04+.22*t*r.uniform(.8, 1.2))), scale=(.4+1.9*out(t, 2)*sp,)*3)
def s10(N):
    W, L, m = base("night", pose=False); on_all(); night_rig(); F1 = 32; c = camera(24, 5.6); at = (HIPX, .02-STEP-.1, .02); dust(at, F1)
    r = random.Random(8); bits = [(ball("bit", r.uniform(.006, .014), (0, 0, 0), None, "silver", seg=6, rings=4), r.uniform(0, 2*PI), r.uniform(.4, 1.1), r.uniform(1.2, 2.4)) for _ in range(24)]
    loc = (-1.02, -2.25, 0); rz = PI-.35; k = Kid(loc, rz)
    for f in range(1, N+1):
        step_pose(m, f, 3, F1); h = max(0, f-F1); sh = .045*math.exp(-h/4.5) if f >= F1 else 0; s_ = shake(f, sh, 1)
        for o, a, v, u in bits: t = h/24; key(o, f, location=(at[0]+math.cos(a)*(.3+v*t), at[1]+math.sin(a)*(.4+v*t), max(.01, .015+u*t-4.9*t*t)))
        j = max(0, math.sin(min(PI, h*.5)))*.05; k.pose(f, hips=(0, 0, .60+j*.6), head=(-.45, 0, 0), look=(0, .5), lean=-.06, handR=(-.22, -.12, .66), handL=(.22, -.12, .66), footR=(-.09, .02, j), footL=(.09, 0, j), open_=.6, brow=1)
        q = smooth(f/N); cam(c, f, tuple(a+b for a, b in zip(mix((1.95, -4.05, .30), (1.72, -4.15, .36), q), s_)), mix((.10, -.45, 1.62), (.12, -.65, 1.66), q), mix(20.5, 21, q), focus=(.4, -.9, 1.0), roll=s_[0]*.35)
    setup(N, haze_amt=.24, haze=(.05, .12, .38), bloom=.7, ambient=.18, blur=.5)

# ------------------------------------------------------------------ 11. his face
def s11(N):
    W, L, m = base("night", pose=False); on_all(); night_rig(); [step_pose(m, 1, -60, -20)]; loc = (-.05, -3.7, 0); rz = PI; k = Kid(loc, rz)
    area("bl", (.55, -2.2, 2.3), (-.05, -3.7, 1.1), (.10, .38, 1.), 30, .7); area("wl", (-1.2, -2.5, 1.5), (-.05, -3.7, 1.1), (1., .62, .38), 26, .6); area("rl", (.9, -5.2, 2.0), (-.05, -3.7, 1.15), (.50, .16, 1.), 60, .6); c = camera(55, 2.4)
    for f in range(1, N+1):
        g = smooth(seg(f, 3, 12)); sh = shake(f, .006*math.exp(-f/5), 3); h = .01*math.exp(-f/5)*math.sin(f*2)
        k.pose(f, hips=(0, 0, .60+h), head=(-.20-.10*g, .04*g, -.05), look=(.12, .55), handR=(-.10, -.20, .90+.05*g), handL=(.10, -.20, .90+.05*g), open_=.45+.65*g, brow=.5+.7*g, smile=1.4)
        cam(c, f, tuple(a+b for a, b in zip(mix((.34, -2.62, 1.16), (.26, -2.78, 1.17), f/N), sh)), (-.05, -3.7, 1.12), 50, focus=(-.05, -3.56, 1.14))
    setup(N, haze_amt=.2, haze=(.05, .12, .38), bloom=.6, ambient=.18)

# ------------------------------------------------------------------ 12. the two of them
def s12(N):
    W, L, m = base("night", pose=False); on_all(); night_rig(); loc = (-1.20, -1.55, 0); rz = 1.45; k = Kid(loc, rz); T = Local(loc, rz)
    for nm, q in (("cyan", 1.8), ("purple", 2.), ("blueglow", 1.8), ("lampglow", 1.4)): MATS[nm].node_tree.nodes["E"].inputs[1].default_value *= q
    area("kw", (-3.8, -4.6, 2.6), (-.9, -1.2, .9), (1., .62, .36), 170, .9); MATS["beamm"].node_tree.nodes["S"].inputs[1].default_value = .05; c = camera(26)
    for f in range(1, N+1):
        step_pose(m, 1, -60, -20) if f == 1 else None; b = math.sin(f*.09)
        m.pose(f, root=(-.06, -.40, 2.08+.012*b), lean=.05, footL=(.02-STEP, ANK, 0), footR=(.02, ANK, 0), torso=(.03, 0, .10), head=(.22, 0, -.22+.02*b), shoL=(.20, 0, 0), shoR=(-.18, 0, 0), elbL=.5, elbR=.55)
        k.pose(f, head=(-.36, 0, .30+.05*b), look=(.2, .5), handL=(.20, -.30, .84), handR=(-.20, -.02, .54), smile=1.5, lean=-.03); q = smooth(f/(N+14)); cam(c, f, mix((1.05, -5.7, 1.05), (1.55, -6.75, 1.45), q), mix((.75, 0, 2.12), (1.15, 0, 2.28), q), mix(24, 22.5, q))
    setup(N, haze_amt=.24, haze=(.05, .12, .38), bloom=.7, ambient=.2, blur=.3)

if __name__ == "__main__":
    shot, mode = sys.argv[1:3]
    if shot[0] in "ab": import more; SHOTS.update(more.shots.SHOTS); globals().update({k: getattr(more, k) for k in SHOTS if hasattr(more, k)})
    N = SHOTS[shot]; globals()[shot](N); s = bpy.context.scene
    if mode == "preview":
        s.render.resolution_percentage = int(sys.argv[4]); s.cycles.samples = 6; s.cycles.adaptive_threshold = .1
        for f in map(int, sys.argv[5].split(",")): s.frame_set(f); s.render.filepath = f"{sys.argv[3]}/{shot}_{f:04d}.jpg"; t = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", shot, f, round(time.time()-t, 1), flush=True)
    elif mode == "animatic":
        s.render.resolution_percentage = 25; s.cycles.samples = 3; s.cycles.adaptive_threshold = .2; os.makedirs(sys.argv[3], exist_ok=True)
        for f in range(1, N+1, 2): s.frame_set(f); s.render.filepath = f"{sys.argv[3]}/{shot}_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
    elif mode == "render":
        d = sys.argv[3]; os.makedirs(d, exist_ok=True)
        for f in range(int(sys.argv[4]), int(sys.argv[5])+1):
            p = f"{d}/{shot}_{f:04d}.jpg"
            if os.path.exists(p) and os.path.getsize(p) > 20000: continue
            t = time.time(); s.frame_set(f); s.render.filepath = p[:-4]+".part.jpg"; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+".part.jpg", p); print("FRAME", shot, f, round(time.time()-t, 1), flush=True)
    elif mode == "save": bpy.ops.file.pack_all() if len(sys.argv) > 4 else None; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[3]), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    elif mode == "track": track(N, POINTS, sys.argv[3])
