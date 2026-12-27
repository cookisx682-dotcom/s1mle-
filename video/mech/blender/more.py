"""The inventions before the mech (calculator, rover, cardboard prototype) and the two stop-time shots. Same usage as shots.py."""
import shots; from shots import *
ST = 24                                            # frame of s10 where time stops
CX, CY = -5.46, -.60                               # where things stand on the desk

def text(s, size, loc, parent, m, rot=(0, 0, 0)):
    c = bpy.data.curves.new("txt", 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .0006; c.materials.append(mat(m)); return link(bpy.data.objects.new("txt", c), parent, loc, rot)

class Calc:
    """Pocket calculator, 16 x 25 cm, x right, y up, z out of the desk; layers in .l"""
    def __init__(s, loc=(0, 0, 0), rz=0., parent=None):
        pbr("board", (.004, .10, .16), .2, .35, coat=.6); glow("lcd", (.10, .75, 1.), 1.1); pbr("lcdink", (.0, .015, .05), 0, .4); pbr("cell", (.02, .03, .12), .2, .12, coat=1.)
        s.b = empty("calc", parent, loc, (0, 0, rz)); s.l = {n: empty("l_"+n, s.b, (0, 0, z)) for n, z in (("back", .006), ("bat", .013), ("pcb", .017), ("keys", .024), ("face", .026))}; l = s.l
        box("cb", (.160, .250, .012), (0, 0, 0), l["back"], "navy", .008); [cyl("cs", .005, .004, 'z', (x*.068, y*.113, .007), l["back"], "brass", 6, bevel=.001) for x in (-1, 1) for y in (-1, 1)]
        cyl("bt", .0085, .062, 'x', (-.012, .075, -.002), l["bat"], "orange", 24, bevel=.003); cyl("bt2", .0087, .014, 'x', (-.032, .075, -.002), l["bat"], "copper", 24, bevel=.002); cyl("bn", .003, .006, 'x', (.022, .075, -.002), l["bat"], "silver", 16, bevel=.001)
        p = l["pcb"]; box("cp", (.146, .234, .003), (0, 0, 0), p, "board", .001); box("chip", (.036, .036, .006), (0, -.01, .004), p, "black", .002); ring("chipr", .011, .009, .001, 'z', (0, -.01, .0075), p, "strip", 24, 0)
        for i in range(8):
            for q in (-1, 1): x = q*.021; y = -.024+i*.004; tube("tr", [(x, y, .0022), (q*.040, y+(i-3.5)*.006, .0022), (q*.066, y+(i-3.5)*.016, .0022)], .0007, p, "copper" if i % 3 else "strip", 1)
        r = random.Random(3); [box("smd", (.008, .005, .004), (r.uniform(-.06, .06), r.choice((-.09, -.075, .055, .07)), .003), p, r.choice(("brass", "orange", "white")), .001) for _ in range(12)]
        s.keys = {}
        for i, row in enumerate(("789/", "456x", "123-", "0.=+")):
            for j, ch in enumerate(row):
                e = empty("key", l["keys"], (-.054+j*.036, .020-i*.034, 0)); m = "orange" if ch == "=" else "blue" if ch in "/x-+" else "white"; box("kc", (.029, .026, .018), (0, 0, .006), e, m, .004, top=(.86, .86)); text(ch, .019, (0, .001, .0154), e, "navy" if m == "white" else "white"); s.keys[ch] = e
        f = l["face"]; pbr("shellc", (1., .20, .015), .1, .34, coat=.7)
        for sz, lo in (((.160, .012, .012), (0, -.119, 0)), ((.160, .012, .012), (0, .119, 0)), ((.012, .250, .012), (-.074, 0, 0)), ((.012, .250, .012), (.074, 0, 0)), ((.150, .010, .012), (0, .042, 0))): box("cf", sz, lo, f, "shellc", .003)
        box("cfd", (.150, .072, .006), (0, .080, -.002), f, "dark", .002); box("lcd", (.128, .036, .003), (0, .070, .003), f, "lcd", .001); [box("sol", (.029, .013, .003), (-.048+i*.032, .100, .003), f, "cell", .001) for i in range(4)]
        s.t = {k: text(k, .031, (.0, .069, .0052), f, "lcdink") for k in ("1+1", "1+1=2")}
    def lift(s, f, k, gap=.052):
        for i, (n, z) in enumerate((("back", .006), ("bat", .013), ("pcb", .017), ("keys", .024), ("face", .026))): key(s.l[n], f, location=(0, 0, z+gap*i*k))

def desk_light():
    area("lampl", (-6.02, -1.24, 1.42), (CX, CY, .78), (1., .60, .28), 24, .16); area("cool", (-5.7, .5, 1.5), (CX, CY, .85), (.08, .42, 1.), 16, .35); point("bounce", (-5.45, -.95, 1.22), (1., .62, .34), 2.6, .15)

# ------------------------------------------------------------------ it starts with a calculator
def a01(N):
    W, L, _ = base("night", mech=False); stool_monitors(W, kb=False); loc = (-4.80, -.86, 0); k = Kid(loc, FACE_L); T = Local(loc, FACE_L); desk_light()
    q = Calc((CX, CY, .782), PI/2); c = camera(50, 3.2); eq = Vector((CX+.080, CY+.018, .845))
    for f in range(1, N+1):
        pr = max(0, 1-abs(f-9)/3.2); key(q.keys["="], f, location=(.018, -.082, -.006*smooth(pr))); on = f >= 9
        for n, o in q.t.items(): o.hide_render = (n == "1+1=2") != on; o.keyframe_insert("hide_render", frame=f)
        e = smooth(seg(f, 16, 32)); q.lift(f, e); key(q.b, f, location=(CX, CY, .782+.035*e), rotation_euler=(0, 0, PI/2+.0*e))
        h = Vector((eq.x+.074, eq.y+.072, eq.z+.075-.032*smooth(pr))); aw = smooth(seg(f, 12, 22)); h = h.lerp(Vector((-5.16, -.98, 1.0)), aw)
        k.pose(f, hips=(0, -.02, .60), lean=.26, head=(.22, 0, .05), handR=T(*h), handL=T(-5.20, -1.10, .84), smile=1.3)
        g = smooth(seg(f, 10, N+6)); a = mix(.62, 1.12, g); d = mix(.62, .80, g); p = (CX+d*math.cos(a), CY+d*math.sin(a)*.95, mix(1.20, 1.16, g)); cam(c, f, p, mix((CX, CY-.01, .80), (CX, CY, .905), smooth(seg(f, 12, 32))), mix(46, 37, g))
    setup(N, haze_amt=.14, ambient=.24)

# ------------------------------------------------------------------ the calculator learns to drive
def rover(loc):
    e = empty("rover", None, loc); q = Calc((0, 0, .062), 0, e); q.b.rotation_euler = (0, 0, 0); body = q.b
    for o in q.t.values(): o.hide_render = True
    for x in (-1, 1): ball("eyeb", .0085, (x*.026, .070, .0045), q.l["face"], "lcdink", (1, 1.25, .25))
    tube("mouthr", [(-.012, .060, .005), (0, .056, .005), (.012, .060, .005)], .0016, q.l["face"], "lcdink", 1)
    body.rotation_euler = (1.02, 0, 0); body.location = (0, .0, .150)                                     # leaning back, screen looks forward (-Y)
    box("chas", (.13, .22, .020), (0, .01, .062), e, "steel", .004); box("mot", (.05, .06, .036), (0, .085, .088), e, "copper", .006); wh = []
    for x in (-1, 1):
        for y in (-.075, .095):
            w = empty("wheel", e, (x*.092, y, .050)); w.rotation_mode = 'XYZ'; cyl("tyre", .050, .034, 'x', (0, 0, 0), w, "rubber", 28, bevel=.008); cyl("hub", .030, .038, 'x', (0, 0, 0), w, "orange", 6, bevel=.003); cyl("hub2", .010, .044, 'x', (0, 0, 0), w, "brass", 12, bevel=.002); [cyl("tr", .0045, .036, 'x', (0, .049*math.cos(i*PI/7), .049*math.sin(i*PI/7)), w, "dark", 6, bevel=0) for i in range(14)]; wh.append(w)
    for x, m in ((-.03, "orange"), (.0, "cyan"), (.03, "purple")): tube("wire", [(x, .085, .10), (x*1.6, .15, .17), (x*.8, .10, .22), (x*.6, .055, .20)], .0035, e, m)
    an = empty("ant", e, (.055, .10, .10)); cyl("an", .0025, .17, 'z', (0, 0, .085), an, "silver", 8, bevel=0); ball("anb", .010, (0, 0, .175), an, "orangeglow"); return e, wh, body, an
def a02(N):
    W, L, _ = base("night", mech=False); stool_monitors(W, kb=False); loc = (-4.74, -.62, 0); k = Kid(loc, FACE_L); T = Local(loc, FACE_L); desk_light(); area("facel", (-5.7, -1.3, 1.6), (-4.74, -.62, 1.1), (1., .72, .5), 10, .4)
    e, wh, body, an = rover((0, 0, 0)); c = camera(32, 2.8)
    for f in range(1, N+1):
        u = smooth(seg(f, 1, 27))*.85+.15*seg(f, 1, 27); y = mix(.18, -.60, u); st = seg(f, 25, 33); w = math.sin(st*PI*2)*(1-st); a = mix(-.12, -.95, smooth(seg(f, 14, 28)))
        key(e, f, location=(-5.50, y, .782), rotation_euler=(.05*w, 0, a)); [key(o, f, rotation_euler=(-(y-.18)/.05, 0, 0)) for o in wh]; key(body, f, rotation_euler=(1.02+.10*w, 0, 0)); key(an, f, rotation_euler=(.35*math.sin(f*.9)*(1-st*.7), 0, 0))
        g = smooth(seg(f, 16, 28)); k.pose(f, hips=(0, 0, .60+.03*abs(math.sin(f*.5))*g), lean=.16, head=(.12, 0, mix(-.40, .05, u)), look=(mix(-.5, 0, u), -.3), handR=T(-5.12, -.40, mix(.92, 1.12, g)), handL=T(-5.12, -1.0, mix(.86, 1.12, g)), smile=1.5, open_=.6*g, brow=g)
        q = f/N; cam(c, f, mix((-6.02, -1.16, .95), (-6.00, -1.04, .98), q), mix((-5.05, -.36, 1.00), (-5.05, -.62, 1.02), smooth(q)), 29, focus=mix((-5.5, -.2, .9), (-5.45, -.62, .95), q))
    setup(N, haze_amt=.16, ambient=.24, bloom=.5)

# ------------------------------------------------------------------ cardboard prototype, as tall as he is
def a03(N):
    W, L, _ = base("build", mech=False); SC = .285; m = Mech((0, 0, 0), SC); pbr("card", (.50, .27, .10), 0, .82, bump=.3, nscale=30); pbr("card2", (.33, .16, .055), 0, .85, bump=.3, nscale=30)
    for o in m.base.children_recursive:
        if o.data and o.data.materials: nm = o.data.materials[0].name; o.data.materials[0] = MATS[{"blue": "card", "navy": "card2", "white": "card", "orange": "orange", "core": "strip"}.get(nm, nm)]
    q = Calc((0, -.56, .52), 0, m.j["torso"]); q.b.rotation_euler = (PI/2, 0, 0); q.b.scale = (3.0,)*3
    for o in q.t.values(): o.hide_render = True
    loc = (-1.05, -.2, 0); rz = 1.05; k = Kid(loc, rz); area("kl", (-2.2, -4.2, 2.2), (-.6, -.8, .8), (1., .74, .5), 90, 1.); c = camera(35, 4.)
    pad = box("remote", (.12, .05, .08), (0, 0, 0), None, "dark", .012); box("rs", (.07, .004, .04), (0, -.026, 0), pad, "cyan", 0); pad.rotation_mode = 'QUATERNION'; sp = 1/17; y0 = .55
    for f in range(1, N+1):
        t = .15+f*sp; motion.walk(m, f, t, .95); y = y0-.62*.95/.6*SC*f*sp; key(m.base, f, location=(0, y, 0), rotation_euler=(.03*math.sin(f*.37), .05*math.sin(f*.37), 0))
        for n in "RL": m.spin(n, f, f*.3)
        kl = (loc[0], y-.12, 0); key(k.b, f, location=kl); p = t*2*PI; s1, s2 = math.sin(p), math.sin(p+PI); k.pose(f, hips=(0, 0, .59+.012*math.cos(2*p)), lean=-.05, head=(-.05, 0, .12), look=(.2, 0), handR=(-.075, -.27, .86), handL=(.075, -.27, .86), footR=(-.085+.0, .11*s1, .06*max(0, math.cos(p))), footL=(.085, .11*s2, .06*max(0, -math.cos(p))), smile=1.4, open_=.35*smooth(seg(f, 10, 20)), brow=.8)
        M = Matrix.Translation(kl) @ Matrix.Rotation(rz, 4, 'Z'); key(pad, f, location=M @ Vector((0, -.30, .85)), rotation_quaternion=(M.to_quaternion() @ Euler((-.5, 0, PI)).to_quaternion()))
        g = f/N; cam(c, f, mix((1.35, y0-2.35, .42), (.65, y-2.45, .62), smooth(g)), (mix(-.30, -.42, g), y, .74), 33, focus=(-.1, y-.15, .8))
    setup(N, haze_amt=.10, blur=.5)

# ------------------------------------------------------------------ through his eyes: the model steps out, stops, and is his to look at
def b01(N):
    W, L, _ = base("night", mech=False); stool_monitors(W, screen("cad", ASSETS+"/cad.png", strength=.8), screen("cad", ASSETS+"/cad.png"), kb=False); loc = (-4.42, -.60, 0); k = Kid(loc, FACE_L); T = Local(loc, FACE_L)
    for o in [k.headj]+list(k.headj.children_recursive): o.hide_render = True
    for o in k.chest.children:
        if o.name.split(".")[0] in ("torso", "hoodroll", "string", "logo", "pocket", "hem"): o.hide_render = True
    holo("holo", (.01, .36, 1.), 1.7); holo("holo2", (1., .20, .01), 1.8); ctr = (-5.52, -.60); SC = .122
    cyl("proj", .20, .035, 'z', (*ctr, .80), None, "dark", 48, bevel=.01); ring("projr", .185, .165, .008, 'z', (*ctr, .820), None, "strip", 48, 0); ring("projr2", .12, .11, .008, 'z', (*ctr, .820), None, "orangeglow", 48, 0)
    H = Mech((*ctr, .84), SC); M = Mech((*ctr, .84), SC); H.pose(1); M.pose(1); OUT = (-5.02, -.60, .90); F0 = 22
    for o in H.base.children_recursive:
        if o.data and o.data.materials: nm = o.data.materials[0].name; o.data.materials[0] = MATS["holo2" if nm in ("orange", "copper", "white") else "holo"]
        if any(q in o.name for q in ("wind", "statcore", "magnet", "bolt", "vent", "seam", "pin", "grill")): o.hide_render = True; o["off"] = 1
    for root, a, b in ((H, False, True), (M, True, False)):
        for o in root.base.children_recursive:
            if o.type != 'EMPTY' and not o.get("off"):
                o.hide_render = a; o.keyframe_insert("hide_render", frame=1); o.hide_render = b; o.keyframe_insert("hide_render", frame=F0)
    hal = ring("halo", .30, .285, .004, 'z', (0, 0, 0), None, "cyan", 96, 0); r = random.Random(5); mot = [(ball("mote", r.uniform(.0016, .0036), (0, 0, 0), None, "cyan" if i % 3 else "orangeglow", seg=8, rings=5), Vector((r.gauss(0, .16), r.gauss(0, .22), r.uniform(.0, .62)))) for i in range(70)]
    pl = point("holol", (0, 0, 0), (.08, .50, 1.), 4, .12); area("mk", (-4.5, -1.5, 1.9), (*OUT[:2], 1.2), (1., .74, .5), 15, .5); area("mr", (-5.7, .35, 1.6), (*OUT[:2], 1.2), (.10, .45, 1.), 24, .5); c = camera(24, 5.6)
    for f in range(1, N+1):
        go = back(seg(f, 6, F0+4), .9); p = Vector(mix((*ctr, .84), OUT, go)); fr = smooth(seg(f, 26, 32)); ang = PI/2+.25-1.3*(1-smooth(seg(f, 1, 27)))
        for R in (H, M): key(R.base, f, location=p, rotation_euler=(0, 0, ang))
        ex = smooth(seg(f, 31, 41))-smooth(seg(f, 52, 60))*.0; M.explode(f, 1-.30*ex, stagger=False, amount=0) if False else [key(o, f, location=h+d*.34*ex) for o, d, _, h in M.parts]
        key(hal, f, location=p+Vector((0, 0, .57*seg(f, F0-8, F0+4))), scale=(1, 1, 1) if f < F0+6 else (max(.001, 1-(f-F0-6)/5),)*3); key_power(pl, f, 4+16*max(0, 1-abs(f-F0)/4)); key(pl, f, location=p+Vector((.15, .0, .4)))
        bl = out(seg(f, F0-3, 30), 3); [key(o, f, location=p+Vector((v.x*bl, v.y*(.3+.7*bl), v.z)), scale=(max(.001, bl),)*3) for o, v in mot]
        pull = smooth(seg(f, 5, 22)); op = smooth(seg(f, 30, 41)); hy = .15+.10*(1-pull)+.13*op; hx = mix(-5.02, -4.86, pull); hz = mix(.98, 1.05, pull)+.05*op
        k.pose(f, hips=(0, .04, .60), lean=.05, handR=T(hx, -.60+hy, hz), handL=T(hx, -.60-hy, hz), poleR=(-.7, .4, -.8), poleL=(.7, .4, -.8))
        o1 = smooth(seg(f, 34, N+2)); a = mix(0, .80, o1); d = mix(.80, .82, o1); rel = Matrix.Rotation(a, 4, "Z") @ Vector((loc[0]-OUT[0], loc[1]-OUT[1], 0)); key(k.b, f, location=(OUT[0]+rel.x, OUT[1]+rel.y, .06*o1), rotation_euler=(0, 0, FACE_L+a)); eye = (OUT[0]+d*math.cos(a), OUT[1]+d*math.sin(a), 1.28+.006*math.sin(f*.4)+.06*o1); cam(c, f, eye, mix((-5.45, -.60, 1.08), (OUT[0], OUT[1], 1.165), smooth(seg(f, 4, 24))), mix(24, 22, o1), focus=p+Vector((.05, 0, .35)))
    setup(N, haze_amt=.16, ambient=.26, bloom=.6)

# ------------------------------------------------------------------ time stops in the middle of the first step
def b02(N):
    W, L, m = base("night", pose=False); on_all(); night_rig(); step_pose(m, 1, 3, 32) if False else None
    step_pose(m, ST, 3, 32); loc = (-1.02, -2.25, 0); k = Kid(loc, PI-.35); k.pose(ST, hips=(0, 0, .60), head=(-.45, 0, 0), look=(0, .5), lean=-.06, handR=(-.22, -.12, .66), handL=(.22, -.12, .66), footR=(-.09, .02, 0), footL=(.09, 0, 0), open_=.6, brow=1)
    r = random.Random(11); at = Vector((HIPX, -.75, .9)); area("frz", (.2, -4.6, 5.2), (0, -.6, 2), (.30, .60, 1.), 160, 2.)
    for i in range(110): d = Vector((r.gauss(0, 1.15), r.gauss(-.3, .9), r.uniform(-.8, 2.6))); ball("fz", r.uniform(.006, .016), at+d, None, ("cyan", "orangeglow", "silver")[i % 3], seg=8, rings=5)
    c = camera(24, 5.6); T0 = Vector((.111, -.55, 1.64)); q0 = ST/48; p0 = Vector(mix((1.95, -4.05, .30), (1.72, -4.15, .36), smooth(q0)))
    r0 = math.hypot(p0.x-0, p0.y+.5); a0 = math.atan2(p0.y+.5, p0.x)
    for f in range(1, N+1):
        g = seg(f, 1, N); e = smooth(g)*.75+.25*g; a = a0-1.62*e; rad = mix(r0, 5.7, smooth(min(1, g*1.8))); p = (rad*math.cos(a), -.5+rad*math.sin(a), p0.z+1.75*math.sin(PI*.62*e)); cam(c, f, p, mix(tuple(T0), (0, -.55, 2.12), smooth(g)), mix(20.8, 23, smooth(g)), focus=(.2, -.9, 1.6))
    setup(N, haze_amt=.24, haze=(.05, .12, .38), bloom=.7, ambient=.20, blur=.3)

shots.SHOTS.update(a01=48, a02=36, a03=48, b01=60, b02=48)
