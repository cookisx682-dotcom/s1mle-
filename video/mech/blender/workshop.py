"""The workshop: 14 x 13 x 7 m. Mech stands at the origin, desk on the left wall, round window behind the mech."""
from lib import *

import os
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
DESK = (-5.75, -.6, .78)

def floor_mat():
    m = pbr("floor", (.020, .030, .075), .25, .22, coat=.6, noise=.10, nscale=1.6); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N = nt.nodes.new
    co = N("ShaderNodeTexCoord"); br = N("ShaderNodeTexBrick"); br.offset = 0; br.inputs["Scale"].default_value = 1; br.inputs["Mortar Size"].default_value = .008; br.inputs["Brick Width"].default_value = 1.4; br.inputs["Row Height"].default_value = 1.4
    br.inputs["Color1"].default_value = (.022, .034, .085, 1); br.inputs["Color2"].default_value = (.030, .044, .10, 1); br.inputs["Mortar"].default_value = (.003, .004, .01, 1)
    nt.links.new(co.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])

def window_mat():
    m = bpy.data.materials.new("nightsky"); nt = m.node_tree or (setattr(m, "use_nodes", True) or m.node_tree); nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord"); sep = N("ShaderNodeSeparateXYZ"); r = N("ShaderNodeValToRGB"); e = N("ShaderNodeEmission"); e.name = "E"; o = N("ShaderNodeOutputMaterial")
    L(tc.outputs["Generated"], sep.inputs[0]); L(sep.outputs[2], r.inputs[0]); c = r.color_ramp
    c.elements[0].color = (.42, .10, .55, 1); c.elements[0].position = .08; c.elements[1].color = (.004, .02, .12, 1); c.elements[1].position = .95; x = c.elements.new(.42); x.color = (.03, .16, .62, 1)
    L(r.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.0; L(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; MATS["nightsky"] = m

def workshop(desk=True, right=True, beams=True):
    rnd = random.Random(11); floor_mat(); window_mat(); g = empty("workshop"); W = {"root": g}
    pbr("wall", (.022, .040, .12), .3, .5, noise=.12, nscale=3); pbr("wall2", (.034, .060, .17), .35, .42, noise=.1, nscale=3); pbr("trim", (.10, .13, .22), .9, .4)
    pbr("yellow", (1., .48, .02), .1, .45); pbr("teal", (.0, .36, .45), .1, .4); pbr("violet", (.22, .05, .55), .1, .4); pbr("wood", (.16, .065, .025), 0, .5, noise=.15, nscale=14); pbr("paper", (.86, .84, .78), 0, .8)
    box("floor", (14, 13, .1), (0, -.75, -.05), g, "floor", 0)
    box("ceil", (14, 13, .1), (0, -.75, 7.05), g, "wall", 0)
    # ---- back wall with round window
    cz, R = 3.35, 2.35
    for i in range(10):
        for j in range(5):
            x = -6.3+i*1.4; z = .7+j*1.4
            if math.hypot(x, z-cz) < R+.55: continue
            box("panel", (1.36, .16+rnd.choice((0, .05, .1)), 1.36), (x, 5.62, z), g, rnd.choice(("wall", "wall2", "wall")), .03)
    box("backing", (14, .1, 7), (0, 5.95, 3.5), g, "wall", 0)
    cyl("sky", R+.05, .02, 'y', (0, 5.72, cz), g, "nightsky", 64, bevel=0); ring("frame", R+.38, R-.02, .5, 'y', (0, 5.5, cz), g, "trim", 64, .03); ring("framein", R+.02, R-.05, .30, 'y', (0, 5.36, cz), g, "purple", 64, 0); ring("frame2", R+.62, R+.36, .30, 'y', (0, 5.52, cz), g, "orange", 64, .02)
    bolts(24, R+.49, 'y', (0, 5.36, cz), g, "silver", .035)
    for a in (0, PI/3, 2*PI/3): box("strut", (2*R, .10, .055), (0, 5.62, cz), g, "dark", .01, rot=(0, a+.52, 0))
    for i in range(26):      # skyline
        x = -2.3+i*.18; h = rnd.uniform(.25, 1.0)
        if abs(x) < R-.1: b = -math.sqrt(R*R-x*x); box("tower", (.15, .02, h+.5), (x, 5.70, cz+max(b, -1.9)+h/2-.05), g, "rubber", 0); [box("lit", (.025, .01, .03), (x+rnd.uniform(-.04, .04), 5.685, cz+max(b, -1.9)+rnd.uniform(.1, h)), g, rnd.choice(("orangeglow", "cyan", "cyan")), 0) for _ in range(3)]
    ball("moon", .26, (1.05, 5.68, cz+1.15), g, glow("moonm", (.55, .75, 1.), 3), (1, .1, 1))
    # ---- neon
    for s in (-1, 1):
        box("neonv", (.05, .05, 5.6), (s*3.55, 5.42, 3.3), g, "cyan", 0); box("neonv2", (.04, .04, 4.4), (s*5.9, 5.42, 3.6), g, "purple", 0); box("neonh", (3.0, .04, .04), (s*5.2, 5.44, .42), g, "orangeglow", 0)
        box("sidebase", (.04, 12, .04), (s*6.86, -.8, .30), g, "cyan" if s < 0 else "purple", 0); box("sidetop", (.05, 12, .05), (s*6.8, -.8, 5.4), g, "blueglow", 0)
    # ---- side + front walls
    for s in (-1, 1):
        for i in range(9):
            for j in range(5): box("spanel", (.14+rnd.choice((0, .06)), 1.36, 1.36), (s*7.0, -6.4+i*1.4, .7+j*1.4), g, rnd.choice(("wall", "wall2")), .03)
    box("front", (14, .2, 7), (0, -7.25, 3.5), g, "wall", 0)
    for i in range(8): box("door", (8.4, .12, .62), (0, -7.08, .35+i*.66), g, "wall2" if i % 2 else "wall", .05)
    for s in (-1, 1): box("doorneon", (.06, .06, 5.4), (s*4.4, -6.98, 2.7), g, "cyan", 0); box("dfr", (.4, .3, 5.6), (s*4.75, -7.0, 2.8), g, "orange", .04)
    box("doorneont", (8.8, .06, .06), (0, -6.98, 5.45), g, "purple", 0)
    # ---- platform
    ring("plat1", 1.98, 1.90, .012, 'z', (0, 0, .006), g, "strip", 96, 0); ring("plat2", 2.35, 2.02, .010, 'z', (0, 0, .004), g, "steel", 96, 0)
    for i in range(32): a = i*2*PI/32; box("hazard", (.13, .30, .014), (2.185*math.cos(a), 2.185*math.sin(a), .006), g, "orange", 0, rot=(0, 0, a+PI/2+.6))
    for s in (-1, 1): box("fline", (.035, 5.0, .010), (s*2.75, -4.4, .004), g, "strip", 0); 
    # ---- gantry
    for s in (-1, 1):
        box("rail", (.22, 11, .30), (s*3.3, -.6, 6.25), g, "yellow", .03); box("railb", (.34, 11, .05), (s*3.3, -.6, 6.08), g, "yellow", .01)
        for y in (-5, -1.8, 1.4, 4.6): box("hang", (.12, .12, .75), (s*3.3, y, 6.7), g, "steel", .02)
    box("bridge", (6.8, .34, .26), (0, .9, 5.94), g, "yellow", .03); box("trolley", (.7, .5, .3), (0, .9, 5.72), g, "dark", .04)
    for x in (-.85, .85):
        cyl("chain", .014, .9, 'z', (x*.35, .9, 5.2), g, "steel", 8, bevel=0)
    # ---- ceiling lamps + hanging cables
    for x in (-4.9, 0, 4.9):
        for y in (-4.2, 2.6): box("lampb", (.34, 2.2, .10), (x, y, 6.86), g, "dark", .02); box("lampg", (.20, 2.0, .02), (x, y, 6.80), g, glow("lampglow", (.55, .80, 1.), 4), 0)
    for i in range(9):
        x = rnd.uniform(-6, 6); y = rnd.uniform(1.5, 5); q = rnd.uniform(.8, 2); tube("hcable", [(x, y, 7), (x+q*.5, y, 5.9-q*.4), (x+q, y+.2, 7)], .03, g, rnd.choice(("rubber", "orange", "blue")))
    # ---- scaffold either side of the mech
    for s in (-1, 1):
        x0 = s*2.75
        for dx in (-.35, .35):
            for y in (.5, 1.9): cyl("post", .032, 3.0, 'z', (x0+dx, y, 1.5), g, "orange", 14, bevel=0)
        for z in (1.45, 2.9): box("deck", (.86, 1.6, .05), (x0, 1.2, z), g, "steel", .008); box("deckl", (.02, 1.5, .02), (x0-s*.44, 1.2, z), g, "cyan", 0)
        for i in range(10): cyl("rung", .016, .66, 'x', (x0, .5, .25+i*.29), g, "silver", 10, bevel=0)
        for y in (.5, 1.9): cyl("railp", .02, .9, 'z', (x0+s*.35, y, 3.35), g, "orange", 10, bevel=0)
        cyl("handr", .02, 1.4, 'y', (x0+s*.35, 1.2, 3.8), g, "orange", 10, bevel=0)
    # ---- shelves with bins (back left / back right) and crates
    cols = ["orange", "blue", "teal", "yellow", "violet", "white", "blue"]
    for s in (-1, 1):
        x0 = s*5.35
        for x in (-1.0, 1.0): box("spost", (.06, .5, 2.7), (x0+x, 4.95, 1.35), g, "steel", .008)
        for j in range(4):
            z = .35+j*.72; box("shelf", (2.1, .52, .04), (x0, 4.95, z), g, "steel", .006)
            x = -.85
            while x < .85:
                w = rnd.choice((.26, .34, .20)); h = rnd.uniform(.16, .34); t = rnd.random()
                if t < .7: box("bin", (w, .38, h), (x0+x+w/2-.05, 4.90, z+.02+h/2), g, rnd.choice(cols), .02, top=(1.0, 1.08))
                elif t < .85: cyl("spool", .15, .16, 'y', (x0+x+.1, 4.88, z+.18), g, rnd.choice(("copper", "teal", "orange")), 24)
                else: gear("sgear", .02, 14, .06, 'y', (x0+x+.1, 4.85, z+.19), g, "silver")
                x += w+.05
    for x, y, sz, c, r in ((4.2, 3.6, .62, "blue", .3), (4.15, 3.62, .42, "orange", .8), (-4.2, 3.8, .66, "violet", -.2), (5.9, -5.2, .8, "teal", .2), (-5.8, -5.6, .85, "orange", .5), (-4.9, -5.9, .55, "blue", .1)):
        z = sz/2 if c != "orange" or sz > .5 else .62+sz/2; e = empty("crate", g, (x, y, z), (0, 0, r)); box("cr", (sz, sz, sz*.9), (0, 0, -.05*sz), e, c, .03); box("crb", (sz*1.03, sz*1.03, sz*.10), (0, 0, .02), e, "dark", .01); box("crl", (sz*.3, sz*1.05, .03), (0, 0, sz*.22), e, "strip", 0)
    # ---- right wall: tool chest, robot arm, 3D printer, spare arm
    if right:
        t = empty("chest", g, (6.35, 1.6, 0)); box("ch", (.75, 1.6, 1.0), (0, 0, .56), t, "orange", .03)
        for j in range(5): box("dr", (.03, 1.48, .15), (-.385, 0, .20+j*.175), t, "orange", .008); box("hd", (.03, 1.1, .02), (-.41, 0, .245+j*.175), t, "silver", .006)
        for y in (-.6, .6): cyl("wh", .07, .06, 'y', (0, y, .06), t, "rubber")
        box("top", (.8, 1.66, .05), (0, 0, 1.08), t, "carbon", .01); cyl("mug", .05, .12, 'z', (-.1, .5, 1.16), t, "cyan"); box("tb", (.3, .5, .24), (0, -.35, 1.22), t, "blue", .03)
        p = empty("printer", g, (6.2, -1.3, 0)); box("pb", (1.0, 1.0, .9), (0, 0, .45), p, "dark", .03); [box("pp", (.06, .06, 1.1), (a*.45, b*.45, 1.45), p, "silver", .01) for a in (-1, 1) for b in (-1, 1)]; box("pt", (1.0, 1.0, .08), (0, 0, 2.0), p, "dark", .02); box("pbed", (.7, .7, .03), (0, 0, 1.05), p, "steel", .005); box("pgl", (.02, .8, .03), (-.5, 0, .98), p, "orangeglow", 0)
        gear("pgear", .03, 18, .16, 'z', (0, 0, 1.15), p, "orangeglow"); box("phead", (.14, .16, .14), (.1, 0, 1.4), p, "blue", .02); cyl("pbar", .015, .9, 'y', (.1, 0, 1.45), p, "silver", 10)
        a = empty("robarm", g, (4.7, -2.9, 0), (0, 0, 2.6)); cyl("ab", .32, .3, 'z', (0, 0, .15), a, "dark", bevel=.03); cyl("ab2", .24, .3, 'z', (0, 0, .42), a, "orange", bevel=.03); a1 = empty("a1", a, (0, 0, .62), (.35, 0, 0)); cyl("aj", .17, .34, 'x', (0, 0, 0), a1, "steel"); box("al", (.18, .2, 1.05), (0, 0, .55), a1, "orange", .04, top=(.8, .8)); a2 = empty("a2", a1, (0, 0, 1.12), (1.35, 0, 0)); cyl("aj", .13, .30, 'x', (0, 0, 0), a2, "steel"); box("al", (.14, .16, .85), (0, 0, .42), a2, "white", .03, top=(.75, .75)); a3 = empty("a3", a2, (0, 0, .9), (.8, 0, 0)); cyl("aj", .09, .2, 'x', (0, 0, 0), a3, "steel"); cyl("tip", .04, .3, 'z', (0, 0, .18), a3, "silver", r2=.015); ball("tg", .02, (0, 0, .34), a3, "cyan")
        W["arm"] = (a, a1, a2, a3)
    # pipes and posters
    for i, c in enumerate(("orange", "steel", "teal")):
        tube("pipe", [(-6.72, -6.5, 4.5+i*.16), (-6.72, 0, 4.5+i*.16), (-6.72, 4.9, 4.5+i*.16)], .05, g, c); tube("pipe", [(6.72, -6.5, 4.5+i*.16), (6.72, 0, 4.5+i*.16), (6.72, 4.9, 4.5+i*.16)], .05, g, c)
        for y in (-5, -2.5, 0, 2.5): 
            for q in (-1, 1): ring("flange", .075, .045, .06, 'y', (q*6.72, y, 4.5+i*.16), g, "silver", 20, 0)
    for k_, (x, y, z, rz) in enumerate(((-6.76, 2.35, 2.35, -PI/2), (-6.76, -3.35, 2.35, -PI/2), (6.76, .2, 2.9, PI/2), (6.76, 3.6, 2.5, PI/2))):
        e = empty("poster", g, (x, y, z), (0, 0, -rz)); monitor(e, (0, 0, 0), 0, screen("poster%d" % (k_ % 3), ASSETS+"/poster%d.png" % (k_ % 3), strength=.42), .95, 1.35, stand=False)
    # floor cables
    for pts, c in (([(-5.2, .8, .03), (-4, 1.6, .03), (-2.9, .3, .03), (-1.5, .6, .03), (-.6, .4, .03)], "orange"), ([(5.8, 1.0, .03), (4.4, .6, .03), (3.6, -.6, .03), (2.2, -.1, .03), (.8, .5, .03)], "rubber"), ([(-6, -3, .03), (-4.4, -2.2, .03), (-3.2, -3.0, .03), (-2.9, -4.6, .03), (-4, -6, .03)], "blue")): tube("fcable", pts, .028, g, c)
    # ---- desk
    if desk:
        d = W["desk"] = empty("desk", g, (DESK[0], DESK[1], 0))
        box("dtop", (1.25, 3.2, .06), (0, 0, .75), d, "carbon", .015); box("dedge", (.02, 3.1, .02), (.63, 0, .75), d, "cyan", 0)
        for y in (-1.45, 1.45): box("dleg", (1.0, .08, .72), (0, y, .36), d, "steel", .015)
        box("dcab", (.8, .55, .6), (-.1, 1.1, .36), d, "blue", .02); [box("ddr", (.02, .48, .15), (.31, 1.1, .18+i*.18), d, "orange", .006) for i in range(3)]
        # pegboard
        box("peg", (.05, 3.4, 1.35), (-1.02, 0, 2.45), d, "wall2", .02); 
        for i in range(9):
            y = -1.5+i*.375; c = rnd.choice(("orange", "silver", "yellow", "teal")); t = i % 3
            if t == 0: box("wr", (.02, .05, .46), (-.97, y, 2.45), d, "silver", .008); ring("wrh", .062, .034, .022, 'x', (-.97, y, 2.71), d, "silver"); ring("wrh", .05, .026, .022, 'x', (-.97, y, 2.19), d, "silver")
            elif t == 1: cyl("sd", .032, .20, 'z', (-.95, y, 2.6), d, c, 14); cyl("sds", .009, .28, 'z', (-.95, y, 2.36), d, "silver", 8, bevel=0)
            else: box("ham", (.04, .20, .07), (-.95, y, 2.70), d, "steel", .01); cyl("hh", .018, .42, 'z', (-.95, y, 2.46), d, c, 12)
        # lamp
        l = empty("lamp", d, (-.35, -1.25, .78)); cyl("lb", .11, .03, 'z', (0, 0, .015), l, "orange"); tube("larm", [(0, 0, .02), (-.05, 0, .38), (.10, .22, .66), (.22, .42, .62)], .013, l, "silver"); cyl("lh", .10, .13, 'z', (.24, .46, .60), l, "orange", r2=.05, rot=(-.35, .25, 0)); cyl("lg", .075, .01, 'z', (.235, .475, .545), l, glow("lampwarm", (1., .55, .20), 5), rot=(-.35, .25, 0), bevel=0)
        cyl("pens", .045, .12, 'z', (-.4, .55, .84), d, "teal"); [cyl("pen", .007, .19, 'z', (-.4+.02*math.cos(i*2), .55+.02*math.sin(i*2), .91), d, ("orange", "yellow", "blue", "violet")[i], 8, bevel=0, rot=(.12*math.sin(i), .1*math.cos(i*3), 0)) for i in range(4)]
        cyl("mug", .042, .10, 'z', (-.15, -1.05, .83), d, "blue"); gear("dg", .008, 16, .02, 'z', (.35, .75, .79), d, "brass"); gear("dg", .006, 14, .02, 'z', (.22, .82, .79), d, "silver"); box("book", (.22, .30, .05), (-.35, 1.0, .805), d, "violet", .006, rot=(0, 0, .2)); box("book", (.20, .28, .04), (-.34, 1.0, .85), d, "orange", .006, rot=(0, 0, -.1))
    if beams:
        for x, y in ((-4.9, 2.6), (4.9, 2.6), (0, 2.6)): cyl("beam", 1.5, 6.4, 'z', (x, y, 3.6), g, beam("beamm", (.25, .55, 1.), .035), 48, r2=.35, bevel=0)
    return W

def monitor(parent, loc, rz, m, w=1.10, h=.62, stand=True):
    """Screen whose picture faces local -Y."""
    e = empty("monitor", parent, loc, (0, 0, rz)); box("mb", (w+.05, .045, h+.05), (0, .028, 0), e, "dark", .012); box("mbk", (w*.5, .06, h*.5), (0, .07, 0), e, "steel", .02)
    o = mesh("mscreen", [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], None, e, smooth=False); uv = o.data.uv_layers.new()
    for l, c in zip(o.data.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): pass
    for l in o.data.loops: uv.data[l.index].uv = ((0, 0), (1, 0), (1, 1), (0, 1))[l.vertex_index]
    o.data.materials.append(mat(m))
    if stand: cyl("mst", .022, .3, 'z', (0, .08, -h/2-.10), e, "silver"); box("mft", (.30, .20, .015), (0, .06, -h/2-.115), e, "dark", .006)
    return e

def lights(kind="build"):
    """Named light rigs so all shots share one look."""
    L = {}
    if kind == "build":
        L["key"] = area("key", (-3.6, -5.5, 5.8), (0, 0, 2), (1., .80, .62), 520, 2.2); L["rim"] = area("rim", (4.6, 3.8, 5.4), (0, 0, 2.4), (.10, .50, 1.), 900, 1.6); L["rim2"] = area("rim2", (-4.6, 4.2, 4.2), (0, 0, 2), (.45, .12, 1.), 520, 1.4)
        L["orange"] = area("orange", (5.6, -1.5, 1.6), (0, 0, 1.6), (1., .32, .06), 260, 1.2); L["top"] = area("top", (0, .4, 6.6), (0, 0, 0), (.62, .82, 1.), 420, 4.5); L["fill"] = area("fill", (0, -6.6, 3), (0, 0, 2), (.30, .48, 1.), 160, 4)
        L["wall"] = area("wallw", (0, 3.4, 6.4), (0, 5.6, 2.6), (.22, .45, 1.), 260, 6, 1); L["deskw"] = area("deskw", (-3.9, -.6, 4.4), (-6.6, -.6, 1.6), (.35, .55, 1.), 130, 2.4)
    if kind == "night":
        L["moon"] = area("moon", (0, 5.2, 3.4), (0, 0, .5), (.22, .42, 1.), 420, 3.6); L["top"] = area("top", (0, .4, 6.6), (0, 0, 0), (.30, .50, 1.), 90, 4.5)
        L["wall"] = area("wallw", (0, 3.4, 6.4), (0, 5.6, 2.6), (.22, .35, 1.), 110, 6, 1); L["deskw"] = area("deskw", (-3.9, -.6, 4.4), (-6.6, -.6, 1.6), (.30, .35, 1.), 45, 2.4)
    return L
