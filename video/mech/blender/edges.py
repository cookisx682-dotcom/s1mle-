"""Exports visible feature edges of the real mech, so the sketch and the simulation show exactly the same design."""
import sys, json; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from mech import *; from mathutils.bvhtree import BVHTree
import motion
reset(); palette(); m = Mech(); m.pose(1); m.spin("L", 1, 0); m.spin("R", 1, 0)
bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
objs = [o for o in m.base.children_recursive if o.type == 'MESH' and max(o.dimensions) > .085 and not any(k in o.name for k in ("wind", "statcore", "magnet", "gear", "pin", "shaft", "rot", "bolt", "seam", "vent", "ulna", "femur", "tibia", "humerus"))]
data = []
for o in objs:
    me = o.data; pn = [p.normal for p in me.polygons]; ek = {}
    for p in me.polygons:
        for k in p.edge_keys: ek.setdefault(k, []).append(p.index)
    round_ = len(me.vertices) > 40
    E_ = [k for k, ps in ek.items() if len(ps) < 2 or pn[ps[0]].angle(pn[ps[1]], 0) > .42]
    data.append((o, E_, [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]))
def lines(view, parts=3, occl=True):
    bpy.context.view_layer.update(); V = []; F = []; W = []
    for o, E_, vs, ps in data:
        M = o.matrix_world; w = [M @ v for v in vs]; W.append(w); n = len(V); V += w; F += [tuple(i+n for i in p) for p in ps]
    t = BVHTree.FromPolygons(V, F) if occl else None; d = Vector(view).normalized(); right = Vector((0, 0, 1)).cross(d).normalized(); up = d.cross(right); res = []
    for (o, E_, vs, ps), w in zip(data, W):
        for a, b in E_:
            A, B = w[a], w[b]; run = None
            for q in range(parts):
                p0, p1 = A.lerp(B, q/parts), A.lerp(B, (q+1)/parts); mid = (p0+p1)/2
                vis = t.ray_cast(mid+d*.012, d)[0] is None
                if vis: run = [run[0], p1] if run else [p0, p1]
                if (not vis or q == parts-1) and run:
                    res.append([round(x, 3) for x in (run[0].dot(right), run[0].dot(up), run[1].dot(right), run[1].dot(up))]); run = None
    return res
A = __file__.rsplit("/", 1)[0]+"/../assets/"
out = {"front": lines((0, -1, .02)), "side": lines((1, 0, .02)), "iso": lines((.62, -.75, .22))}
print({k: len(v) for k, v in out.items()})
sim = []
for i in range(42):     # 1.75 s of simulation at 24 fps: two walk cycles, last part used for the fall
    motion.walk(m, 1, i/24*1.35, amp=1.0); sim.append(lines((.80, -.60, .16), 1))
fall = []
for i in range(14):
    motion.walk(m, 1, (18+i*.5)/24*1.35, amp=1.0); m.base.rotation_euler = (-(i/13)**2*1.45, 0, 0); m.base.location = (0, 0, .0); fall.append(lines((.80, -.60, .16), 1))
out.update(sim=sim, fall=fall); json.dump(out, open(A+"lines.json", "w"))
