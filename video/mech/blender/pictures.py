"""2D pictures used inside the 3D world: sketch being drawn, programming screen with simulation, posters."""
import json, math, random, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"); D = json.load(open(A+"/lines.json"))
JB = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-%s.ttf"; IN = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
F = lambda p, w, s: ImageFont.truetype(p % w, s); H = lambda s: ImageFont.truetype(A+"/Caveat-Bold.ttf", s)
def out(x): return 1-(1-max(0, min(1, x)))**2

def sketch(n=72):
    os.makedirs(A+"/sketch", exist_ok=True); W, Ht = 1680, 1188; rnd = random.Random(3)
    base = Image.new("RGB", (W, Ht), (236, 229, 211)); d = ImageDraw.Draw(base)
    for x in range(0, W, 42): d.line((x, 0, x, Ht), fill=(205, 214, 219) if x % 210 else (176, 194, 208), width=1)
    for y in range(0, Ht, 42): d.line((0, y, W, y), fill=(205, 214, 219) if y % 210 else (176, 194, 208), width=1)
    k = 228; seqs = []
    for name, cx in (("front", 470), ("side", 1130)):
        L = [(cx+a*k, 1085-b*k, cx+c*k, 1085-e*k) for a, b, c, e in D[name]]; L.sort(key=lambda l: (l[1]+l[3])/2+rnd.uniform(-60, 60)); seqs.append(L)
    dims = [((190, 128), (190, 1085)), ((178, 128), (202, 128)), ((178, 1085), (202, 1085)), ((760, 770), (905, 770)), ((885, 760), (905, 770)), ((885, 780), (905, 770)), ((1395, 560), (1240, 480)), ((1262, 478), (1240, 480)), ((1255, 500), (1240, 480)), ((1400, 220), (1205, 200)), ((1225, 190), (1205, 200)), ((1222, 214), (1205, 200))]
    notes = [((60, 20), "my first MECH !", 92, (214, 84, 20)), ((62, 560), "4.2 m", 62, (30, 60, 140)), ((742, 690), "gears here", 58, (30, 60, 140)), ((1385, 545), "motors", 60, (214, 84, 20)), ((1375, 195), "eyes = sensors", 56, (30, 60, 140)), ((1180, 40), "v.1", 70, (30, 60, 140))]
    for f in range(1, n+1):
        im = Image.new("RGB", (W*1, Ht)); im.paste(base); d = ImageDraw.Draw(im); t = f/n
        for i, L in enumerate(seqs):
            p = out((t+.42)/1.0) if i == 0 else max(0, min(1, (t+.05)/.98)); m = int(len(L)*p)
            for j, l in enumerate(L[:m]):
                r2 = random.Random(j); o = [r2.uniform(-1.0, 1.0) for _ in range(4)]; d.line([l[q]+o[q] for q in range(4)], fill=(18, 30, 78), width=5 if r2.random() < .4 else 4)
        for i, (a, b) in enumerate(dims):
            if t > .18+i*.045: d.line((*a, *b), fill=(214, 84, 20), width=7)
        for i, (pos, s, z, c) in enumerate(notes):
            m = int(len(s)*max(0, min(1, (t-(-.4 if i == 0 else .12+i*.13))/.14))); d.text(pos, s[:m], font=H(z), fill=c)
        im.save(f"{A}/sketch/s_{f:04d}.jpg", quality=93)

BG = (7, 12, 28); PN = (11, 19, 42); CY = (40, 190, 255); OR = (255, 122, 32); GR = (60, 235, 160); RD = (255, 62, 72); TX = (206, 220, 245); DM = (92, 112, 158); PU = (170, 120, 255)
KW = {"class", "def", "self", "return", "if", "import", "from", "for", "in"}
CODE = ["from mech import Robot, Leg", "", "KP = 0.8", "KD = 0.15", "", "class Walker(Robot):", "    def step(self, leg: Leg):", "        com  = self.imu.center_of_mass()", "        err  = com.x - leg.foot.x", "        fix  = KP * err + KD * self.imu.rate", "        leg.hip.torque(-fix)", "        leg.knee.move(angle=42)", "        leg.ankle.level()"]
def tokens(d, x, y, s, f):
    import re
    if s.strip().startswith("#"): d.text((x, y), s, font=f, fill=DM); return
    w = f.getlength("M")
    for m in re.finditer(r"[A-Za-z_]+|\d+\.?\d*|\S", s):
        t = m.group(); c = PU if t in KW else OR if t[0].isdigit() or t in ("KP", "KD") else CY if s[m.end():m.end()+1] == "(" else TX; d.text((x+w*m.start(), y), t, font=f, fill=c)
def ui(n=84):
    os.makedirs(A+"/ui", exist_ok=True); W, Ht = 1920, 1080; f28 = F(JB, "Medium", 31); fb = F(IN, "Bold", 30); fs = F(IN, "SemiBold", 24); big = F(IN, "Bold", 46)
    for f in range(1, n+1):
        im = Image.new("RGB", (W, Ht), BG); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 66), fill=(14, 25, 56)); d.text((34, 14), "MECH STUDIO", font=fb, fill=TX); d.text((280, 18), "walker.py", font=fs, fill=CY); d.rectangle((280, 60, 396, 66), fill=CY); d.text((430, 18), "motors.cfg", font=fs, fill=DM)
        phase = "run" if f <= 26 else "fail" if f <= 40 else "edit" if f <= 53 else "ok"
        st, sc = {"run": ("SIMULATING", CY), "fail": ("FAILED", RD), "edit": ("EDITING", OR), "ok": ("PASSED" if f > 66 else "SIMULATING", GR if f > 66 else CY)}[phase]
        d.rounded_rectangle((1640, 12, 1890, 54), 21, fill=sc); d.text((1765-fs.getlength(st)/2, 18), st, font=fs, fill=BG)
        # code
        d.rounded_rectangle((24, 88, 1030, 780), 14, fill=PN); total = sum(len(s) for s in CODE); shown = int(total*min(1, .55+f/18)); y = 112
        for i, s in enumerate(CODE):
            if i == 2 and f > 46: s = "KP = 2.4"
            elif i == 2 and f > 43: s = "KP = "
            if i == 2 and f > 40: d.rectangle((26, y-6, 1028, y+42), fill=(58, 34, 18) if f <= 53 else (14, 52, 48))
            if i == 9 and phase == "fail": d.rectangle((26, y-6, 1028, y+42), fill=(70, 16, 28))
            d.text((44, y), f"{i+1:2d}", font=f28, fill=DM); m = min(len(s), shown); shown -= m
            if m > 0: tokens(d, 106, y, s[:m], f28)
            if (i == 2 and 40 < f <= 53) or (0 < m < len(s)): 
                if f % 8 < 6: d.rectangle((108+f28.getlength(s[:m]), y, 122+f28.getlength(s[:m]), y+36), fill=OR)
            y += 50
        # simulation
        d.rounded_rectangle((1054, 88, 1896, 780), 14, fill=PN); cx, gy, k = 1475, 726, 142
        fl = (f-27)
        if phase == "run": L = D["sim"][(f-1) % 42]; c = CY; 
        elif phase in ("fail", "edit"): L = D["fall"][min(13, max(0, fl))]; c = RD if phase == "fail" else (150, 60, 80)
        else: L = D["sim"][(f-54) % 42]; c = GR if f > 66 else CY
        sh = (f*13) % 130 if phase in ("run", "ok") else 60
        for i in range(-4, 5): x = cx+i*130; d.line((x+sh, gy-8, cx+(x-cx)*1.35+sh*1.35, 776), fill=(30, 62, 120), width=2)
        for q in (gy-8, gy+14, gy+44): d.line((1058, q, 1892, q), fill=(30, 62, 120), width=2)
        for a, b, e, g in L:
            P = (cx+a*k, gy-b*k, cx+e*k, gy-g*k)
            if all(1060 < P[q] < 1890 for q in (0, 2)): d.line(P, fill=c, width=2)
        d.text((1080, 104), "SIMULATION", font=fs, fill=DM)
        if phase == "fail" and f > 32: d.rounded_rectangle((1150, 340, 1800, 450), 14, fill=RD); d.text((1475-big.getlength("BALANCE LOST")/2, 366), "BALANCE LOST", font=big, fill=(255, 255, 255))
        if f > 68: d.rounded_rectangle((1595, 104, 1874, 160), 14, fill=GR); d.text((1734-fb.getlength("STABLE")/2, 114), "STABLE", font=fb, fill=BG)
        # telemetry
        d.rounded_rectangle((24, 800, 1896, 1056), 14, fill=PN)
        for j, (nm, c2, am) in enumerate((("balance", CY, 1.), ("hip torque", OR, .8), ("knee angle", PU, .9))):
            x0 = 50+j*620; d.text((x0, 814), nm, font=fs, fill=c2); pts = []
            for i in range(140):
                u = (i/140*4+f*.11); v = math.sin(u*2.2+j)*.5+.22*math.sin(u*5.1+j*2)
                if j == 0:
                    fq = f-(139-i)*.32; bad = max(0, min(1, (fq-22)/9)) if fq < 41 else max(0, 1-(fq-41)/10); v = v*(1-bad)*.6+bad*(1.0*math.sin(fq*1.6)*(.5+bad)+.3)
                pts.append((x0+i*4.1, 950-v*70*am))
            d.line(pts, fill=RD if j == 0 and phase == "fail" else c2, width=4)
        im.save(f"{A}/ui/u_{f:04d}.jpg", quality=94)

def side():
    """second monitor: the CAD model"""
    im = Image.new("RGB", (1920, 1080), BG); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1920, 66), fill=(14, 25, 56)); d.text((34, 14), "MECH CAD", font=F(IN, "Bold", 30), fill=TX)
    for i in range(24): d.line((i*84, 66, i*84, 1080), fill=(13, 26, 58), width=2); d.line((0, 66+i*84, 1920, 66+i*84), fill=(13, 26, 58), width=2)
    for nm, cx, c in (("front", 420, CY), ("iso", 1000, OR), ("side", 1560, CY)):
        for a, b, e, g in D[nm]: d.line((cx+a*208, 1010-b*208, cx+e*208, 1010-g*208), fill=c, width=2)
    im.save(A+"/cad.png")

def posters():
    for i, (bg, fg, nm, t) in enumerate((((10, 60, 190), (255, 130, 40), "front", "MECH 01"), ((240, 96, 20), (12, 22, 60), "iso", "BUILD IT"), ((60, 20, 130), (60, 210, 255), "side", "WALK"))):
        W, Ht = 760, 1080; im = Image.new("RGB", (W, Ht), bg); d = ImageDraw.Draw(im); d.ellipse((90, 130, 670, 710), fill=tuple(min(255, int(c*1.35+18)) for c in bg))
        for a, b, e, g in D[nm]: d.line((W/2+a*180, 850-b*180, W/2+e*180, 850-g*180), fill=fg, width=3)
        f = F(IN, "Black", 128); d.text((W/2-f.getlength(t)/2, 890), t, font=f, fill=(245, 240, 230)); im.save(f"{A}/poster{i}.png")
sketch(); ui(); side(); posters()
