# Vyrobí všetky 3D modely pre Deň 1. Spustenie: python modely.py <kam_ulozit>   (pip install bpy)
import bpy, sys, math, random
from mathutils import Vector
OUT = sys.argv[-1].rstrip("/") + "/"
random.seed(3)
MATS = {}

def mat(hexa, rough=0.75, glow=0):
    if hexa in MATS: return MATS[hexa]
    c = [int(hexa[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]
    m = bpy.data.materials.new(hexa); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough
    if glow: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = glow
    MATS[hexa] = m
    return m

def fin(col, smooth=True, bevel=0, **k):
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.clear(); o.data.materials.append(mat(col, **k))
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
        bpy.ops.object.modifier_apply(modifier="b")
    if smooth: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return o

def box(col, loc, size, rot=(0, 0, 0), bevel=0.02, **k):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); bpy.context.object.scale = size
    return fin(col, bevel=bevel, **k)

def ball(col, loc, size, rot=(0, 0, 0), seg=24, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc, rotation=rot)
    bpy.context.object.scale = size
    return fin(col, **k)

def cone(col, a, b, r1, r2, seg=20, bevel=0, **k):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=(b - a).length, location=(a + b) / 2, rotation=(b - a).to_track_quat("Z", "Y").to_euler())
    return fin(col, bevel=bevel, **k)

def ring(col, loc, r, t):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=r, minor_radius=t, major_segments=36, minor_segments=8)
    return fin(col)

def mesh(col, verts, faces, **k):
    m = bpy.data.meshes.new("m"); m.from_pydata(verts, [], faces); m.update()
    o = bpy.data.objects.new("m", m); bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    return fin(col, **k)

def save(name):
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    if len(bpy.context.selected_objects) > 1: bpy.ops.object.join()
    o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.export_scene.gltf(filepath=OUT + name + ".glb", export_format="GLB", use_selection=True)
    print(name, len(o.data.polygons)); bpy.ops.object.delete()

bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete()

# --- PARADAJKA
o = ball("d9362b", (0, 0, 0), (1, 1, 1), seg=40, rough=0.35)
for v in o.data.vertices:
    a = math.atan2(v.co.y, v.co.x); r = math.hypot(v.co.x, v.co.y)
    f = 0.42 * (1 + 0.05 * math.cos(5 * a) * r)
    v.co = Vector((v.co.x * f, v.co.y * f, v.co.z * 0.34 - (0.09 * max(0, 1 - r * 2.2) if v.co.z > 0 else 0)))
for i in range(5):
    a = i * math.tau / 5 + .3
    cone("3f8f3a", (0, 0, .27), (math.cos(a) * .27, math.sin(a) * .27, .3), .055, .0, seg=8)
cone("3f8f3a", (0, 0, .24), (.03, 0, .42), .035, .025, seg=8)
save("paradajka")

# --- SYR
A, B, H = .8, .3, .4
o = mesh("ffc93c", [(-.4, 0, -.2), (.4, -B, -.2), (.4, B, -.2), (-.4, 0, .2), (.4, -B, .2), (.4, B, .2)], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], bevel=.025, rough=.5)
for l, r in (((.1, -.19, .02), .075), ((.28, -.25, -.08), .05), ((-.1, -.12, -.07), .055), ((.41, .1, .04), .09), ((.41, -.12, -.07), .06), ((.2, .05, .22), .085), ((-.08, 0, .21), .05), ((.1, .19, .03), .07), ((-.12, .1, -.06), .045)):
    c = ball("e39a1f", l, (r, r, r), seg=16)
    m = o.modifiers.new("d", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; m.solver = "EXACT"; m.material_mode = "TRANSFER"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="d"); bpy.data.objects.remove(c)
save("syr")

# --- CHLIEB
o = ball("c07a3a", (0, 0, 0), (1, 1, 1), seg=40, rough=.8)
for v in o.data.vertices:
    p = v.co.copy(); s = lambda x, n: math.copysign(abs(x) ** n, x)
    v.co = Vector((s(p.x, .8) * .5, s(p.y, .75) * .27, (s(p.z, .8) * .25 if p.z > 0 else s(p.z, .5) * .15)))
for x in (-.25, 0, .25):
    ball("f3cf94", (x, 0, .235 - abs(x) * .16), (.055, .19, .05), rot=(0, abs(x) and math.copysign(.3, x), .45), seg=16)
save("chlieb")

# --- SALAT
ball("b9dd6a", (0, 0, .02), (.27, .27, .25), seg=20)
def leaf(col, az, rad, topa, w, tilt):
    V, F, n, m = [], [], 14, 9
    for j in range(m + 1):
        t = j / m; pol = math.pi - .25 - t * (math.pi - .25 - topa)
        for i in range(n + 1):
            u = i / n * 2 - 1; a = az + u * w * math.sin(.35 + t * 2.2)
            r = rad + t ** 3 * tilt + .022 * math.sin(i * 2.1 + az * 3) * t * t + .03 * abs(u) ** 3
            V.append((r * math.sin(pol) * math.cos(a), r * math.sin(pol) * math.sin(a), r * math.cos(pol) * .85))
    for j in range(m):
        for i in range(n): k = j * (n + 1) + i; F.append((k, k + 1, k + n + 2, k + n + 1))
    o = mesh(col, V, F); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .018; bpy.ops.object.modifier_apply(modifier="s")
    bpy.ops.object.shade_smooth()
for i in range(5): leaf("8fce4e", i * math.tau / 5, .29, .55, .75, .05)
for i in range(6): leaf("5fae3c", i * math.tau / 6 + .4, .335, .95, .7, .12)
save("salat")

# --- KUCHYNA (predok smeruje na -Y, v Godote +Z)
box("f0d9b0", (0, 0, 2), (6, 4, 4), bevel=.05)
box("b98a5a", (0, 0, .2), (6.12, 4.12, .4))
for x in (-2.98, 2.98):
    for y in (-1.98, 1.98): box("fff4de", (x, y, 2), (.22, .22, 4))
mesh("b23a3a", [(-3.5, -2.6, 3.9), (3.5, -2.6, 3.9), (3.5, 2.6, 3.9), (-3.5, 2.6, 3.9), (-2.9, 0, 5.4), (2.9, 0, 5.4)], [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], bevel=.08)
box("9c4a3c", (1.8, .7, 5.1), (.6, .6, 1.5)); box("6e3329", (1.8, .7, 5.85), (.76, .76, .18))
box("fff4de", (0, -2.03, 1.1), (1.4, .1, 2.25)); box("7a4a2b", (0, -2.09, 1.08), (1.15, .1, 2.1))
for z in (.65, 1.55): box("935c37", (0, -2.14, z), (.8, .06, .65))
ball("ffcd45", (.42, -2.2, 1.05), (.07, .07, .07), seg=12, rough=.3)
box("a9a49a", (0, -2.5, .08), (1.8, 1, .16)); 
for x in (-1.9, 1.9):
    box("fff4de", (x, -2.02, 1.65), (1.35, .12, 1.2)); box("ffdf8a", (x, -2.06, 1.65), (1.13, .1, .98), glow=.35)
    box("fff4de", (x, -2.12, 1.65), (.07, .06, 1)); box("fff4de", (x, -2.12, 1.65), (1.15, .06, .07))
    box("8a5535", (x, -2.22, .9), (1.45, .34, .26))
    for i in range(6): ball(["e8505b", "ffcd45", "ffffff"][i % 3], (x - .55 + i * .22, -2.24, 1.12), (.1, .1, .1), seg=10)
    for i in range(6): ball("4f9a3f", (x - .5 + i * .2, -2.24, 1.03), (.11, .13, .07), seg=10)
for i in range(10):
    box("d8343f" if i % 2 else "fdf6e6", (-2.7 + i * .6, -2.5, 2.68), (.6, 1.15, .07), rot=(.42, 0, 0), bevel=.01)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.3, depth=.05, location=(-2.7 + i * .6, -3.02, 2.44), rotation=(math.pi / 2, 0, 0)); fin("d8343f" if i % 2 else "fdf6e6")
box("4a2a1c", (0, -2.08, 3.42), (3, .14, .72), bevel=.05)
bpy.ops.object.text_add(location=(0, -2.16, 3.42), rotation=(math.pi / 2, 0, 0)); t = bpy.context.object
t.data.body = "KUCHYŇA"; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"; t.data.size = .52; t.data.extrude = .03; t.data.offset = .008
bpy.ops.object.convert(target="MESH"); fin("ffcd45", smooth=False, glow=.3)
save("kuchyna")

# --- STROM
cone("7a4a2b", (0, 0, 0), (0, 0, 1.6), .2, .13, seg=10)
for c, l, r in (("4f9a3f", (0, 0, 2.3), 1.0), ("5cab49", (.55, .2, 2.0), .68), ("458a37", (-.55, -.15, 1.95), .7), ("6cbc55", (.05, -.1, 3.0), .68)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=l); o = bpy.context.object
    for v in o.data.vertices: v.co *= random.uniform(.9, 1.08)
    fin(c, smooth=False)
save("strom")

# --- PLOT okolo celeho sveta 30x30
for i in range(20):
    p = -14.25 + i * 1.5
    for x, y in ((p, -14.8), (p, 14.8), (-14.8, p), (14.8, p)): box("fdf6e6", (x, y, .5), (.16, .16, 1), bevel=0)
for z in (.4, .78):
    for s in (-14.8, 14.8): box("eadfc8", (0, s, z), (29.6, .07, .13), bevel=0); box("eadfc8", (s, 0, z), (.07, 29.6, .13), bevel=0)
save("plot")

# --- RUKY S KOSIKOM (0,0,0 = kamera, +Y dopredu)
C = Vector((0, .78, -.52))
bpy.ops.mesh.primitive_cone_add(vertices=36, radius1=.2, radius2=.29, depth=.34, end_fill_type="NOTHING", location=C)
o = bpy.context.object; s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .02; bpy.ops.object.modifier_apply(modifier="s"); fin("b0713c")
bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=.2, depth=.02, location=C + Vector((0, 0, -.15))); fin("6b3f22")
for i in range(7): ring("c98a4c" if i % 2 else "9a5f30", C + Vector((0, 0, -.15 + i * .046)), .205 + i * .0125, .019)
ring("d9a062", C + Vector((0, 0, .175)), .293, .027)
for m in (-1, 1):
    P = lambda x, y, z: (m * x, y, z)
    cone("fbf7ee", P(.52, .12, -.62), P(.36, .6, -.43), .1, .075)
    cone("ded6c6", P(.375, .555, -.448), P(.35, .63, -.418), .088, .086, bevel=.01)
    ball("e59a68", P(.325, .7, -.385), (.062, .085, .05), rot=(.25, 0, m * .25))
    for i in range(4):
        y = .655 + i * .042
        cone("e59a68", P(.325, y, -.36), P(.27, y + .012, -.315), .025, .024, seg=12); ball("e59a68", P(.27, y + .012, -.315), (.024,) * 3, seg=12)
        cone("e59a68", P(.27, y + .012, -.315), P(.235, y + .012, -.365), .024, .021, seg=12); ball("e59a68", P(.235, y + .012, -.365), (.021,) * 3, seg=12)
    cone("e59a68", P(.32, .66, -.4), P(.265, .58, -.4), .028, .024, seg=12); ball("e59a68", P(.265, .58, -.4), (.024,) * 3, seg=12)
save("ruky")
