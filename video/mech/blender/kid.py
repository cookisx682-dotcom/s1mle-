"""The kid: 1.35 m, big head, orange hoodie, goggles. Faces -Y."""
from lib import *

class Kid:
    def __init__(self, loc=(0, 0, 0), rz=0.):
        pbr("lidskin", (.72, .25, .12), 0, .55); pbr("skin", (.88, .37, .20), 0, .48, sss=.12); pbr("hood", (.95, .17, .012), 0, .82, bump=.25, nscale=60); pbr("hood2", (.70, .10, .008), 0, .85)
        pbr("jean", (.018, .040, .13), 0, .85, bump=.2, nscale=70); pbr("hair", (.045, .018, .008), 0, .42); pbr("eyew", (.93, .94, .96), 0, .12, coat=1.)
        pbr("iris", (.03, .20, .50), 0, .2, coat=1.); pbr("mouth", (.16, .015, .015), 0, .5); pbr("tongue", (.75, .16, .13), 0, .5); pbr("teeth", (.92, .92, .9), 0, .3); pbr("lens", (.02, .30, .42), .6, .08, coat=1.); pbr("glove", (.05, .055, .075), 0, .7)
        self.b = empty("kid", None, loc, (0, 0, rz)); b = self.b
        self.hips = empty("k_hips", b, (0, 0, .60)); h = self.hips
        ball("kpelv", .125, (0, 0, .0), h, "jean", (1.0, .82, .8))
        self.chest = empty("k_chest", h, (0, 0, .05)); c = self.chest
        # hoodie: a lathe-like body
        prof = [(.0, -.055), (.125, -.055), (.142, -.03), (.138, .02), (.142, .10), (.140, .19), (.122, .265), (.085, .315), (.055, .345), (0, .35)]
        self.lathe("torso", prof, c, "hood", (1.0, .80)); ring("hem", .146, .12, .05, 'z', (0, 0, -.045), c, "hood2").scale = (1, .80, 1)
        tube("hoodroll", [(.085, -.055, .285), (.10, .04, .325), (0, .115, .335), (-.10, .04, .325), (-.085, -.055, .285), (0, -.098, .255)], .036, c, "hood2", cyclic=True)
        box("pocket", (.15, .02, .085), (0, -.112, .045), c, "hood2", .01); 
        for s in (-1, 1): tube("string", [(s*.03, -.115, .26), (s*.036, -.135, .20), (s*.032, -.13, .15)], .0045, c, "white")
        prism("logo", [(-.006, -.03), (-.006, .03), (.006, .03), (.006, -.03)], .05, (0, -.116, .165), c, "strip", .003)
        self.headj = empty("k_head", c, (0, -.012, .305)); self.head()
        self.arms = {}; self.legs = {}
        for s, n in ((-1, "R"), (1, "L")):
            up = capsule("karm", .050, .185, c, "hood", .042, (s*.125, 0, .245)); fo = capsule("kfore", .044, .165, c, "hood", .037); ha = empty("khand", c)
            ring("cuff", .043, .03, .03, 'z', (0, 0, .012), ha, "hood2")
            ball("palm", .036, (0, 0, -.035), ha, "glove", (.9, .62, 1.1))
            for i in range(4): x = -.024+i*.016; capsule("fin", .0098, .034, ha, "glove", .0085, (x, -.004, -.062)).rotation_euler = (-.35, x*4, 0)
            capsule("thumb", .0105, .028, ha, "glove", .009, (-s*.03, -.01, -.03)).rotation_euler = (-.4, s*.75, 0)
            for o in (up, fo, ha): o.rotation_mode = 'QUATERNION'
            self.arms[n] = (s, up, fo, ha)
            th = capsule("kthigh", .070, .22, h, "jean", .056, (s*.068, 0, -.02)); sh = capsule("kshin", .055, .20, h, "jean", .048); bo = empty("kboot", h)
            box("boot", (.095, .19, .085), (0, -.032, .043), bo, "orange", .03, top=(.8, .72)); box("bsole", (.105, .20, .03), (0, -.032, .012), bo, "white", .010); cyl("bootcuff", .056, .06, 'z', (0, .012, .095), bo, "dark", bevel=.015)
            for o in (th, sh, bo): o.rotation_mode = 'QUATERNION'
            self.legs[n] = (s, th, sh, bo)

    def lathe(self, name, prof, parent, m, sc=(1, 1), seg_=32):
        v = []; f = []
        for r, z in prof: v += [(r*sc[0]*math.cos(2*PI*i/seg_), r*sc[1]*math.sin(2*PI*i/seg_), z) for i in range(seg_)]
        for k in range(len(prof)-1):
            for i in range(seg_): j = (i+1) % seg_; f.append((k*seg_+i, k*seg_+j, (k+1)*seg_+j, (k+1)*seg_+i))
        return mesh(name, v, f, m, parent, sub=1)

    def head(self):
        h = self.headj; R = .165
        cyl("kneck", .045, .09, 'z', (0, .01, .0), h, "skin", 20, bevel=0)
        # skull, sculpted sphere
        o = ball("face", R, (0, 0, .19), h, "skin", seg=48, rings=32)
        for v in o.data.vertices:
            x, y, z = v.co; t = z/R
            if t < 0: v.co.x *= 1-.16*t*t; v.co.z *= 1-.10*t*t                    # narrower jaw
            if y < 0: v.co.y *= .93
            cheek = math.exp(-((abs(x)-.075)**2+(z+.055)**2)/.0016)*(y < 0); v.co.y -= .008*cheek
        ball("nose", .0165, (0, -.158, .162), h, "skin", (1, .75, .8))
        for s in (-1, 1): ball("kear", .036, (s*.158, .012, .175), h, "skin", (.45, .8, 1.1), rot=(0, 0, s*.3))
        self.eyes = []; self.brows = []; self.lids = []
        for s in (-1, 1):
            e = empty("keye", h, (s*.060, -.122, .205)); ball("ew", .040, (0, 0, 0), e, "eyew", (.92, .8, 1.12))
            ir = empty("iris", e); cyl("ir", .0215, .004, 'y', (0, -.0318, 0), ir, "iris", 28, bevel=.001); cyl("pu", .0125, .004, 'y', (0, -.0335, 0), ir, "black", 24, bevel=0); ball("glint", .0046, (.008, -.0345, .009), ir, "white", seg=10, rings=6)
            self.eyes.append((e, ir))
            le = empty("lide", e); le.scale = (.95, .87, 1.15); lid = ball("lid", .0425, (0, 0, 0), le, "lidskin"); self.cut(lid); self.lids.append(lid)
            b = tube("brow", [(-.034, 0, -.004*s*0), (0, -.007, .010), (.034, .002, 0)], .0095, h, "hair"); b.location = (s*.062, -.151, .268); b.rotation_euler = (-.3, 0, s*.35); self.brows.append((s, b))
        self.smile = tube("smile", [(-.036, .010, .010), (-.018, -.002, -.003), (0, -.005, -.007), (.018, -.002, -.003), (.036, .010, .010)], .0042, h, "mouth"); self.smile.location = (0, -.150, .108)
        self.mouth = empty("openmouth", h, (0, -.139, .104)); ball("mo", .030, (0, 0, 0), self.mouth, "mouth", (1, .5, .95)); ball("to", .018, (0, -.009, -.013), self.mouth, "tongue", (1, .4, .5)); box("te", (.032, .006, .010), (0, -.0070, .0190), self.mouth, "teeth", .003)
        # hair: overlapping clumps swept over the skull
        rnd = random.Random(7); cap = ball("haircap", R*1.045, (0, .012, .205), h, "hair", seg=36, rings=22)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(cap.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .045-(.13 if v.co.y > .02 else .0) + (.045 if v.co.y < -.05 else 0)], context='VERTS'); bm.to_mesh(cap.data); bm.free()
        for i in range(230):
            a = rnd.uniform(0, 2*PI); t = math.acos(rnd.uniform(-.35, 1)); d = Vector((math.sin(t)*math.cos(a), math.sin(t)*math.sin(a), math.cos(t)))
            if d.y < -.25 and d.z < .55: continue
            if d.y < -.30 and abs(d.x) < .62 and d.z > .45 and rnd.random() < .97: continue
            if d.z < .02 and d.y < .25: continue
            p = d*R*1.02; tang = Vector((d.x*.5+rnd.uniform(-.35, .35), -.75 if d.z > .35 else .1, .35 if d.z > .4 else -.75)); tang = (tang-d*tang.dot(d)).normalized(); L = rnd.uniform(.07, .11); w = rnd.uniform(.026, .040)
            side = d.cross(tang).normalized(); v = []; N = 6
            for q in range(N):
                u = q/(N-1); c = p+tang*L*u+d*(.018*math.sin(u*2.6)+.004+.014*u*rnd.uniform(.3, 1)); ww = w*(1-u)**.6*(.75+.6*u) + .0008
                v += [c-side*ww, c+d*ww*.55, c+side*ww, c-d*ww*.35]
            f = [(0, 1, 2, 3)]
            for q in range(N-1):
                for m_ in range(4): n_ = (m_+1) % 4; f.append((q*4+m_, q*4+n_, q*4+4+n_, q*4+4+m_))
            mesh("clump", v, f, "hair", h, (0, .012, .195), sub=1)
        # goggles pushed up on the forehead
        g = self.gog = empty("goggles", h, (0, -.118, .325), (-.62, 0, 0))
        for s in (-1, 1): ring("gr", .046, .034, .036, 'y', (s*.05, 0, 0), g, "orange", 32, .006); cyl("gl", .036, .02, 'y', (s*.05, -.002, 0), g, "lens", 32, bevel=.004)
        box("gb", (.03, .02, .016), (0, 0, 0), g, "dark", .005)
        tube("strap", [(-.095, .012, 0), (-.165, .10, .012), (-.12, .23, .03), (0, .285, .035), (.12, .23, .03), (.165, .10, .012), (.095, .012, 0)], .011, g, "dark")

    def cut(self, o):
        """keep the upper half as an eyelid"""
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.001], context='VERTS'); bm.to_mesh(o.data); bm.free()

    # ---------------------------------------------------------- posing (targets in kid space, metres)
    @staticmethod
    def ik(a, t, l1, l2, pole):
        d = t-a; L = min(d.length, l1+l2-1e-4); u = d.normalized(); t = a+u*L
        c = (l1*l1+L*L-l2*l2)/(2*L); h = math.sqrt(max(0, l1*l1-c*c)); p = (pole-u*pole.dot(u)).normalized()
        return a+u*c+p*h, t

    def seg(self, f, o, a, b, tw=Vector((0, -1, 0))):
        d = (a-b).normalized(); y = tw-d*tw.dot(d); y = y.normalized() if y.length > .01 else Vector((0, 0, 1)); y = -y; x = y.cross(d)
        q = Matrix((x, y, d)).transposed().to_quaternion()
        if o.name in self.lastq and self.lastq[o.name].dot(q) < 0: q.negate()
        self.lastq[o.name] = q.copy(); key(o, f, location=a, rotation_quaternion=q)
    lastq = {}

    def pose(self, f, hips=(0, 0, .60), lean=0., twist=0., head=(0, 0, 0), look=(0, 0), handR=(-.20, -.06, .52), handL=(.20, -.06, .52), footR=(-.085, 0, 0), footL=(.085, 0, 0),
             smile=1., open_=0., brow=0., blink=0., poleR=(-.6, .7, -.4), poleL=(.6, .7, -.4), side=0.):
        key(self.hips, f, location=hips); key(self.chest, f, rotation_euler=(lean, side, twist)); key(self.headj, f, rotation_euler=(head[0]-lean*.6, head[1], head[2]))
        Mi = (Matrix.Translation(Vector(hips)+Vector((0, 0, .05))) @ Euler((lean, side, twist)).to_matrix().to_4x4()).inverted()
        for n, t, pl in (("R", handR, poleR), ("L", handL, poleL)):
            s, up, fo, ha = self.arms[n]; a = Vector((s*.125, 0, .245)); T = Mi @ Vector(t); e, w = self.ik(a, T, .185, .185, Vector(pl))
            self.seg(f, up, a, e); self.seg(f, fo, e, w); self.seg(f, ha, w, w+(w-e))
        for n, t in (("R", footR), ("L", footL)):
            s, th, sh, bo = self.legs[n]; a = Vector((s*.068, 0, -.02)); ank = Vector(t)+Vector((0, .012, .115))-Vector(hips); k, w = self.ik(a, ank, .25, .25, Vector((s*.15, -1, 0)))
            self.seg(f, th, a, k); self.seg(f, sh, k, w); key(bo, f, location=Vector(t)-Vector(hips), rotation_quaternion=Quaternion((0, 0, 1), -s*-.12))
        for e, ir in self.eyes: key(ir, f, rotation_euler=(-look[1]*.45, 0, look[0]*.45))
        for l in self.lids: key(l, f, rotation_euler=(-.62+blink*1.9-open_*.35, 0, 0))
        for s, b in self.brows: key(b, f, location=(s*.062, -.163+brow*.010, .262+brow*.016))
        key(self.mouth, f, scale=(max(.001, open_*.95),)*2+(max(.001, open_),)); key(self.smile, f, scale=(1, 1, smile) if open_ < .15 else (.001,)*3)
