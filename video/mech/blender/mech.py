"""The mech: jointed, ~4.2 m tall, faces -Y. Every joint is an empty; armour parts remember an explode direction."""
from lib import *

L1, L2, ANK = .95, .95, .42      # thigh, shin, ankle height
HIPX = .52

class Mech:
    def __init__(self, loc=(0, 0, 0), scale=1.):
        self.parts = []; self.j = {}
        self.base = empty("mech", None, loc); self.base.scale = (scale,)*3
        J = self.j
        J["root"] = empty("j_root", self.base, (0, 0, 2.24))
        self.pelvis(); self.torso(); self.head()
        for s, n in ((-1, "R"), (1, "L")): self.leg(s, n); self.arm(s, n)

    def add(self, o, d, order):
        """register an armour/structure part for the assembly animation"""
        self.parts.append((o, Vector(d), order, o.location.copy())); return o

    # -------------------------------------------------------------- body
    def pelvis(self):
        r = self.j["root"]
        self.add(prism("pelvis", [(-.26, -.16), (-.32, .08), (-.2, .24), (.22, .24), (.32, .04), (.2, -.2)], .62, (0, 0, 0), r, "navy", taper=.8), (0, -.4, -.9), 0)
        self.add(prism("crotch", [(-.31, .10), (-.39, -.06), (-.24, -.38), (-.12, -.34), (-.16, .1)], .26, (0, 0, 0), r, "orange", taper=.7), (0, -1.6, -.2), 5)
        cyl("hipaxle", .11, 1.0, 'x', (0, 0, 0), r, "silver")
        cyl("waist", .24, .3, 'z', (0, 0, .33), r, "rubber"); [ring("wr", .265, .2, .035, 'z', (0, 0, .25+i*.07), r, "steel") for i in range(3)]
        for s in (-1, 1): box("skirt", (.05, .34, .30), (s*.335, -.0, .02), r, "steel", rot=(0, s*.2, 0))

    def torso(self):
        t = self.j["torso"] = empty("j_torso", self.j["root"], (0, 0, .46)); A = self.add
        A(box("spine", (.5, .42, .8), (0, .02, .45), t, "dark", .03), (0, .9, .6), 0)
        A(prism("abdomen", [(-.34, -.02), (-.42, .2), (-.3, .3), (.3, .3), (.34, .1), (.26, -.04)], .58, (0, 0, 0), t, "carbon", taper=.85), (0, -1.2, 0), 3)
        for i in range(3): box("abline", (.40, .02, .018), (0, -.40+.012*i, .08+.055*i), t, "strip", 0)
        # chest: centre block + two pectoral plates
        A(prism("chest", [(-.44, .24), (-.56, .5), (-.46, .86), (-.2, 1.0), (.34, .98), (.44, .6), (.32, .22)], .62, (0, 0, 0), t, "navy", taper=.92), (0, -.2, 1.4), 2)
        for s in (-1, 1):
            A(prism("pec", [(-.46, .30), (-.60, .52), (-.52, .84), (-.24, 1.02), (.30, 1.0), (.36, .55), (.2, .28)], .34, (s*.42, 0, 0), t, "blue", taper=.74), (s*1.5, -.8, .5), 6)
            A(prism("pecfin", [(-.63, .56), (-.61, .66), (-.42, .98), (-.36, .96), (-.55, .62)], .13, (s*.40, -.015, .0), t, "orange", .008), (s*.9, -1.6, .8), 8)
            A(box("collar", (.30, .42, .10), (s*.36, .02, 1.05), t, "white", .025, rot=(0, s*.32, 0)), (s*.7, 0, 1.6), 7)
            for i in range(4): box("vent", (.20, .03, .018), (s*.42, -.535+.02*i, .40-.035*i), t, "black", .004)
            for z in (.56, .74): box("seam", (.24, .012, .008), (s*.43, -.612 if z < .6 else -.578, z), t, "black", 0, rot=(-.3, 0, 0))
            for q in (.33, .52): cyl("pbolt", .013, .02, 'y', (s*q, -.592, .66), t, "silver", 6, bevel=0)
            box("sideline", (.012, .26, .025), (s*.592, -.1, .62), t, "strip", 0)
            # back thrusters / cooling
            A(cyl("tank", .13, .62, 'z', (s*.27, .52, .62), t, "silver", bevel=.03), (s*.6, 1.6, .2), 4)
            ring("tankband", .138, .12, .05, 'z', (s*.27, .52, .75), t, "orange"); ring("tankglow", .137, .12, .02, 'z', (s*.27, .52, .5), t, "strip")
            cyl("exh", .06, .34, 'z', (s*.5, .46, 1.06), t, "steel", r2=.075, rot=(-.35, 0, 0))
            tube("hose", [(s*.2, .42, .35), (s*.42, .55, .2), (s*.3, .3, -.05), (s*.2, .2, -.2)], .022, t, "rubber")
        A(box("backpack", (.34, .24, .66), (0, .50, .60), t, "carbon", .03), (0, 1.8, .4), 4)
        # reactor
        c = self.j["core"] = empty("core", t, (0, -.555, .56), (-.18, 0, 0))
        A(ring("corering", .175, .115, .09, 'y', (0, .0, 0), c, "silver"), (0, -2, 0), 9)
        ring("corering2", .118, .10, .10, 'y', (0, -.012, 0), c, "dark"); cyl("coreglow", .10, .05, 'y', (0, -.005, 0), c, "core")
        for i in range(6): a = i*PI/3; box("corefin", (.012, .03, .085), (.062*math.sin(a), -.04, .062*math.cos(a)), c, "steel", .002, rot=(0, a, 0))
        bolts(8, .146, 'y', (0, -.048, 0), c, size=.011)

    def head(self):
        h = self.j["head"] = empty("j_head", self.j["torso"], (0, -.06, 1.08)); A = self.add
        cyl("neck", .10, .2, 'z', (0, .02, .02), h, "rubber"); ring("neckring", .135, .09, .05, 'z', (0, .02, .06), h, "steel")
        A(prism("skull", [(-.20, .12), (-.27, .24), (-.22, .42), (-.06, .52), (.16, .50), (.25, .34), (.2, .12)], .40, (0, 0, 0), h, "white", taper=.72), (0, 0, 1.7), 9)
        prism("visor", [(-.278, .235), (-.262, .345), (-.20, .37), (-.1, .36), (-.1, .22)], .35, (0, 0, 0), h, "black", .012, taper=.8)
        for s in (-1, 1):
            e = prism("eye", [(-.292, .262), (-.286, .322), (-.25, .33), (-.25, .262)], .088, (s*.078, 0, 0), h, "eye", .006)
            box("eyecore", (.054, .010, .014), (s*.078, -.291, .293), h, "eyecore", .003, rot=(-.1, 0, 0))
            cyl("ear", .10, .07, 'x', (s*.205, .02, .31), h, "blue"); ring("earring", .072, .056, .08, 'x', (s*.207, .02, .31), h, "strip"); cyl("earcap", .04, .1, 'x', (s*.205, .02, .31), h, "silver")
            box("cheek", (.06, .14, .09), (s*.125, -.21, .17), h, "blue", .012, rot=(.25, 0, s*.22))
        A(prism("jaw", [(-.27, .09), (-.29, .2), (-.12, .2), (-.08, .06)], .17, (0, 0, 0), h, "orange", .012, taper=.8), (0, -1.6, .6), 9)
        for i in range(3): box("grill", (.10, .012, .010), (0, -.289+.003*i, .115+.024*i), h, "black", 0)
        A(prism("crest", [(-.25, .40), (-.16, .56), (.12, .58), (.14, .48), (-.1, .46)], .055, (0, 0, 0), h, "orange", .010), (0, 0, 1.2), 10)
        cyl("ant", .010, .34, 'z', (.21, .08, .52), h, "silver", seg=10, rot=(-.25, .12, 0), bevel=0); ball("antglow", .018, (.232, .122, .69), h, "orangeglow", seg=12, rings=8)
        l = self.j["lidar"] = empty("lidar", h, (0, .04, .52)); cyl("lid", .062, .06, 'z', (0, 0, .02), l, "black"); cyl("lidtop", .066, .02, 'z', (0, 0, .06), l, "silver"); box("lideye", (.05, .012, .03), (0, -.06, .02), l, "strip", 0)

    # -------------------------------------------------------------- limbs
    def leg(self, s, n):
        J = self.j; A = self.add
        h = J["hip"+n] = empty("j_hip"+n, J["root"], (s*HIPX, 0, 0))
        cyl("hipball", .20, .24, 'x', (0, 0, 0), h, "steel", bevel=.02); A(cyl("hipcap", .215, .09, 'x', (s*.15, 0, 0), h, "orange", bevel=.02), (s*1.6, 0, 0), 7)
        ring("hipglow", .13, .105, .02, 'x', (s*.197, 0, 0), h, "strip"); bolts(6, .16, 'x', (s*.2, 0, 0), h)
        A(box("femur", (.17, .20, .58), (0, .02, -.38), h, "silver", .02), (s*.5, .9, -.1), 0)
        A(prism("thigh", [(-.24, -.12), (-.35, -.42), (-.27, -.72), (.06, -.76), (.19, -.45), (.15, -.12)], .40, (0, 0, 0), h, "blue", taper=.78), (s*1.1, -1.0, 0), 4)
        A(prism("thighplate", [(-.33, -.24), (-.385, -.42), (-.32, -.64), (-.2, -.64), (-.2, -.24)], .22, (0, 0, 0), h, "white", .014, taper=.85), (0, -1.8, 0), 6)
        for q in (-1, 1):
            for z in (-.28, -.60): cyl("tb", .012, .02, 'y', (q*.075, -.355 if z > -.4 else -.352, z), h, "steel", 6, bevel=0)
        for z in (-.30, -.56): box("tseam", (.012, .30, .008), (s*.187, -.08, z), h, "black", 0)
        box("thighline", (.09, .02, .20), (0, -.375, -.43), h, "strip", 0); box("tside", (.02, .16, .26), (s*.205, -.08, -.42), h, "carbon", .008)
        for q in (-1, 1): self.piston((q*.10, .20, -.12), (q*.10, .235, -.74), h)
        k = J["knee"+n] = empty("j_knee"+n, h, (0, 0, -L1)); self.knee(k, s, n)
        A(box("tibia", (.17, .18, .58), (0, .03, -.56), k, "silver", .02), (s*.5, .9, -.1), 0)
        A(prism("shin", [(-.20, -.16), (-.36, -.32), (-.33, -.62), (-.21, -.84), (.14, -.84), (.29, -.48), (.19, -.18)], .43, (0, 0, 0), k, "blue", taper=.76), (s*1.2, -.9, 0), 3)
        A(prism("shinplate", [(-.345, -.22), (-.41, -.36), (-.36, -.66), (-.26, -.80), (-.18, -.76), (-.2, -.24)], .24, (0, 0, 0), k, "navy", .014, taper=.8), (0, -1.8, -.1), 5)
        A(prism("kneeguard", [(-.24, .20), (-.37, .06), (-.39, -.12), (-.30, -.30), (-.20, -.26), (-.25, 0), (-.17, .16)], .28, (0, 0, 0), k, "orange", .014, taper=.72), (0, -1.5, .7), 7)
        for z in (-.36, -.66): box("sseam", (.012, .36, .009), (s*.200, -.04, z), k, "black", 0); 
        for z in (-.42, -.58): cyl("sb", .014, .02, 'x', (s*.208, -.14, z), k, "silver", 6, bevel=0); cyl("sb", .014, .02, 'x', (s*.208, .08, z), k, "silver", 6, bevel=0)
        box("shinline", (.035, .02, .30), (0, -.385, -.50), k, "strip", 0, rot=(-.12, 0, 0))
        for i in range(4): box("calfvent", (.26, .02, .018), (0, .262-.012*i, -.44-.045*i), k, "black", 0)
        for q in (-1, 1): self.piston((q*.17, .15, -.22), (q*.13, .12, -.84), k, .024)
        tube("legcable", [(s*.1, .2, .1), (s*.2, .3, -.1), (s*.16, .28, -.4), (s*.1, .2, -.75)], .016, k, "rubber")
        a = J["ankle"+n] = empty("j_ankle"+n, k, (0, 0, -L2))
        cyl("ankle", .13, .30, 'x', (0, 0, 0), a, "steel"); cyl("anklecap", .075, .33, 'x', (0, 0, 0), a, "orange")
        A(prism("foot", [(-.56, -.35), (-.52, -.24), (-.22, -.06), (.13, -.05), (.32, -.2), (.34, -.35)], .46, (0, 0, 0), a, "blue", taper=.84), (0, -.8, -.25), 1)
        A(prism("toe", [(-.66, -.36), (-.64, -.27), (-.44, -.18), (-.38, -.36)], .40, (0, 0, 0), a, "white", .016, taper=.8), (0, -1.3, 0), 2)
        A(prism("instep", [(-.44, -.17), (-.22, -.02), (-.06, -.02), (-.1, -.12), (-.4, -.24)], .20, (0, 0, .012), a, "orange", .012), (0, -.9, .6), 6)
        for y, d in ((-.46, .34), (-.06, .30), (.25, .16)): box("sole", (.44, d, .08), (0, y, -.38), a, "rubber", .014)
        for q in (-1, 1): box("footline", (.012, .30, .02), (q*.226, -.1, -.23), a, "strip", 0)

    def piston(self, a, b, parent, r=.03):
        a, b = Vector(a), Vector(b); d = b-a; e = empty("piston", parent, a); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = d.to_track_quat('Z', 'Y'); L = d.length
        cyl("pc", r, L*.55, 'z', (0, 0, L*.30), e, "dark", 16); cyl("pr", r*.55, L*.5, 'z', (0, 0, L*.75), e, "silver", 12); ring("pg", r*1.15, r*.5, .02, 'z', (0, 0, L*.575), e, "orange", 16, .002)
        for z in (0, L): cyl("pe", r*1.1, r*2.2, 'x', (0, 0, z), e, "steel", 12)

    def knee(self, k, s, n):
        """The knee actuator: motor -> planetary gearbox -> shin. All parts are real and turn at the right ratios."""
        g = self.j["act"+n] = empty("actuator"+n, k)     # stays with the shin
        M = .0095; self.gear = {} if not hasattr(self, "gear") else self.gear
        ring("housing", .245, .222, .30, 'x', (0, 0, 0), g, "steel"); 
        for q in (-1, 1): ring("hrim", .255, .215, .03, 'x', (q*.15, 0, 0), g, "silver")
        cov = empty("cover"+n, g, (s*.0, 0, 0)); cyl("coverplate", .222, .05, 'x', (s*.165, 0, 0), cov, "navy", bevel=.014)
        ring("coverglow", .165, .145, .02, 'x', (s*.188, 0, 0), cov, "strip"); cyl("covercap", .09, .05, 'x', (s*.19, 0, 0), cov, "silver", bevel=.01); bolts(8, .195, 'x', (s*.193, 0, 0), cov)
        gb = empty("gearbox"+n, g, (s*.085, 0, 0))
        rg = gear("ringgear", M, 42, .06, 'x', (0, 0, 0), gb, "silver", internal=True, outer=.221)
        sun = empty("sun"+n, gb); so = gear("sungear", M, 12, .075, 'x', (0, 0, 0), sun, "orange", hole=.35)
        car = empty("carrier"+n, gb); pl = []
        for i in range(3):
            a = i*2*PI/3; r = M*(12+15)/2; p = empty("planet", car, (0, r*math.cos(a), r*math.sin(a))); gear("planetgear", M, 15, .055, 'x', (0, 0, 0), p, "brass", hole=.3); cyl("pin", .020, .085, 'x', (0, 0, 0), p, "silver", 16); pl.append(p)
        mo = empty("motor"+n, g, (-s*.05, 0, 0))
        for i in range(12):
            a = i*2*PI/12; c = empty("coil", mo, (0, .155*math.cos(a), .155*math.sin(a)), (a, 0, 0))
            box("statcore", (.13, .085, .034), (0, 0, 0), c, "dark", .004); [cyl("wind", .0095, .15, 'x', (0, -.03+.02*q, z), c, "copper", 8, bevel=0) for q in range(4) for z in (-.024, .024)]
        ro = empty("rotor"+n, mo); cyl("rot", .098, .13, 'x', (0, 0, 0), ro, "steel")
        for i in range(8): a = i*PI/4; box("magnet", (.125, .012, .058), (0, .100*math.cos(a), .100*math.sin(a)), ro, "blue" if i % 2 else "orange", .003, rot=(a+PI/2, 0, 0)).rotation_euler = (a-PI/2, 0, 0)
        cyl("shaft", .024, .42, 'x', (s*.02, 0, 0), ro, "silver", 20)
        self.gear[n] = dict(sun=sun, car=car, planets=pl, rotor=ro, cover=cov, box=gb, motor=mo, s=s)

    def spin(self, n, f, a):
        """turn the motor by angle a (rad); gears follow with real ratios (sun 12, planet 15, ring 42)"""
        g = self.gear[n]; c = a*12/54
        key(g["rotor"], f, rotation_euler=(a, 0, 0)); key(g["sun"], f, rotation_euler=(a, 0, 0)); key(g["car"], f, rotation_euler=(c, 0, 0))
        for i, p in enumerate(g["planets"]): key(p, f, rotation_euler=(self.phase(i)-(a-c)*12/15, 0, 0))
    @staticmethod
    def phase(i): return i*2*PI/3

    def arm(self, s, n):
        J = self.j; A = self.add
        q = J["sho"+n] = empty("j_sho"+n, J["torso"], (s*.78, .02, .74))
        cyl("shoball", .17, .26, 'x', (-s*.05, 0, 0), q, "steel", bevel=.02)
        A(prism("pauldron", [(-.30, -.12), (-.33, .12), (-.18, .33), (.2, .33), (.34, .12), (.28, -.12)], .40, (s*.13, 0, .02), q, "blue", .03, taper=.72), (s*1.8, 0, .7), 5)
        A(prism("paulstripe", [(-.342, -.06), (-.355, .13), (-.19, .355), (-.13, .345), (-.27, .10), (-.28, -.06)], .16, (s*.13, 0, .02), q, "orange", .008), (s*1.4, -1.2, .8), 8)
        ring("paulglow", .085, .068, .02, 'x', (s*.325, 0, .08), q, "strip"); cyl("paulcap", .06, .03, 'x', (s*.325, 0, .08), q, "silver")
        A(box("humerus", (.16, .17, .50), (s*.05, 0, -.36), q, "silver", .02), (s*.9, .7, 0), 1)
        A(prism("upper", [(-.17, -.20), (-.19, -.42), (-.12, -.52), (.12, -.52), (.17, -.38), (.15, -.2)], .27, (s*.05, 0, 0), q, "navy", taper=.8), (s*1.4, -.5, 0), 4)
        tube("armcable", [(s*.05, .12, -.1), (s*.05, .24, -.3), (s*.05, .18, -.6)], .018, q, "rubber")
        e = J["elb"+n] = empty("j_elb"+n, q, (s*.05, 0, -.62))
        cyl("elbow", .115, .30, 'x', (0, 0, 0), e, "steel"); cyl("elbcap", .08, .34, 'x', (0, 0, 0), e, "orange"); ring("elbglow", .05, .035, .35, 'x', (0, 0, 0), e, "strip")
        A(box("ulna", (.14, .14, .5), (0, 0, -.32), e, "silver", .02), (s*.9, .7, -.2), 1)
        A(prism("fore", [(-.15, -.10), (-.23, -.26), (-.22, -.56), (-.14, -.66), (.14, -.66), (.22, -.40), (.15, -.12)], .33, (0, 0, 0), e, "blue", taper=.76), (s*1.5, -.6, -.2), 5)
        A(prism("foreplate", [(-.225, -.22), (-.27, -.32), (-.25, -.56), (-.16, -.6), (-.16, -.22)], .18, (0, 0, 0), e, "white", .012, taper=.8), (0, -1.6, 0), 7)
        box("foreline", (.012, .03, .26), (s*.166, -.02, -.4), e, "strip", 0); self.piston((0, .17, -.1), (0, .15, -.62), e, .022)
        w = J["wri"+n] = empty("j_wri"+n, e, (0, 0, -.72)); cyl("wrist", .08, .12, 'z', (0, 0, .02), w, "rubber"); ring("wring", .095, .07, .03, 'z', (0, 0, .03), w, "orange")
        A(box("palm", (.20, .13, .18), (0, 0, -.12), w, "dark", .025), (s*.4, 0, -1.1), 2); box("knuckle", (.21, .10, .05), (0, -.03, -.19), w, "silver", .012)
        J["fing"+n] = []
        for i in range(4):
            x = -.075+i*.05 if i < 3 else 0
            f1 = empty("f1", w, (x*1.25, -.01, -.215) if i < 3 else (-s*.10, -.05, -.10), (0, 0, 0) if i < 3 else (0, s*.7, 0)); box("fa", (.046, .058, .11), (0, 0, -.055), f1, "blue", .01)
            f2 = empty("f2", f1, (0, 0, -.115)); cyl("fj", .026, .05, 'x', (0, 0, 0), f2, "silver", 12); box("fb", (.042, .05, .09), (0, 0, -.05), f2, "steel", .012, top=(1.1, 1.1)); J["fing"+n].append((f1, f2))

    # -------------------------------------------------------------- posing
    def leg_ik(self, n, y, z, pitch=0., hip=(0, 2.24), lean=0.):
        """foot (ankle) at y,z in mech space; returns joint angles about X (knee bends forward)"""
        dy, dz = y-hip[0], z-hip[1]; d = min(math.hypot(dy, dz), L1+L2-1e-4)
        base = math.atan2(-dy, -dz)                                    # angle of the leg line from straight down, + = foot forward (-Y)
        a = math.acos(clamp((L1*L1+d*d-L2*L2)/(2*L1*d), -1, 1)); b = math.acos(clamp((L1*L1+L2*L2-d*d)/(2*L1*L2), -1, 1))
        hipa = -(base+a); knee = PI-b                                  # rotation about +X: negative swings -Z toward -Y
        return hipa-lean, knee, -(hipa+knee)+pitch

    def pose(self, f, root=(0, 0, 2.24), lean=0., roll=0., yaw=0., footR=(.02, ANK, 0), footL=(.02, ANK, 0), torso=(0, 0, 0), head=(0, 0, 0),
             shoR=(0, 0, 0), shoL=(0, 0, 0), elbR=.45, elbL=.45, grip=.5):
        J = self.j; key(J["root"], f, location=root, rotation_euler=(lean, roll, yaw))
        for n, ft in (("R", footR), ("L", footL)):
            h, k, a = self.leg_ik(n, ft[0], ft[1], ft[2], (root[1], root[2]), lean)
            key(J["hip"+n], f, rotation_euler=(h, -roll, 0)); key(J["knee"+n], f, rotation_euler=(k, 0, 0)); key(J["ankle"+n], f, rotation_euler=(a, 0, 0))
        key(J["torso"], f, rotation_euler=torso); key(J["head"], f, rotation_euler=head)
        key(J["shoR"], f, rotation_euler=(shoR[0], .16+shoR[1], shoR[2])); key(J["shoL"], f, rotation_euler=(shoL[0], -.16+shoL[1], shoL[2]))
        key(J["elbR"], f, rotation_euler=(-elbR, 0, 0)); key(J["elbL"], f, rotation_euler=(-elbL, 0, 0))
        for n in "RL":
            for i, (a, b) in enumerate(J["fing"+n]): key(a, f, rotation_euler=(-grip*.8 if i < 3 else -.2, a.rotation_euler[1], 0)); key(b, f, rotation_euler=(-grip*1.1, 0, 0))

    def explode(self, f, k, stagger=True, span=10., amount=1.):
        """k: 0 = fully apart, 1 = assembled. Inner parts arrive first."""
        for i, (o, d, order, home) in enumerate(self.parts):
            t = smooth(clamp(k*(1+order/span*1.2)-order/span*1.2)) if stagger else smooth(k)
            t = clamp((k-order*.062)/.36); t = out(t, 2.6)
            key(o, f, location=home+d*amount*(1-t))
