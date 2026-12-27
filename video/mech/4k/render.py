"""Vyrenderuje všetky scény v 4K na grafickej karte. Dá sa kedykoľvek zastaviť, nabudúce pokračuje.
blender -b -P render.py            celý film
blender -b -P render.py -- test    jedna skúšobná snímka z každej scény"""
import bpy, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
TEST = "test" in ARG; PCT = int(next((a[4:] for a in ARG if a.startswith("pct=")), 200)); SAMPLES = int(next((a[8:] for a in ARG if a.startswith("samples=")), 128))
ORDER = "a01 a02 a03 s01 s02 b01 s03 s04 s05 s06 s07 s08 s09 s10 b02 s11 s12".split(); OUT = os.path.join(HERE, "test" if TEST else "frames"); os.makedirs(OUT, exist_ok=True)
if bpy.app.version < (5, 3, 0): sys.exit("Treba Blender 5.3 alebo novsi, toto je "+bpy.app.version_string)

def gpu():
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try: p.compute_device_type = kind; p.refresh_devices()
        except Exception: continue
        d = [x for x in p.devices if x.type == kind]
        if d:
            for x in p.devices: x.use = x.type == kind
            print("Graficka karta:", ", ".join(x.name for x in d), kind, flush=True); return kind
    print("POZOR: graficka karta sa nenasla, renderuje procesor a bude to trvat velmi dlho.", flush=True); return None

times = []
for shot in ORDER:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "scenes", shot+".blend")); kind = gpu(); s = bpy.context.scene; r = s.render; c = s.cycles
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, PCT; c.device = "GPU" if kind else "CPU"
    c.samples = SAMPLES; c.adaptive_threshold = .02; c.max_bounces = 6; c.glossy_bounces = 3; c.diffuse_bounces = 2; c.denoising_prefilter = "ACCURATE"; c.denoising_use_gpu = bool(kind); r.image_settings.quality = 97
    n = s.frame_end
    for f in ([n//2] if TEST else range(1, n+1)):
        p = os.path.join(OUT, f"{shot}_{f:04d}.jpg")
        if os.path.exists(p) and not TEST: continue
        t = time.time(); part = p[:-4]+".part.jpg"; s.frame_set(f); r.filepath = part; bpy.ops.render.render(write_still=True); os.replace(part, p); times.append(time.time()-t)
        have = len([x for x in os.listdir(OUT) if x.endswith(".jpg") and ".part" not in x]); left = (17 if TEST else 960)-have; q = sorted(times[-60:]); m = q[len(q)//2]
        print(f">>> {shot} {f}/{n}   hotovo {have}   {times[-1]:.0f} s na snimku   zostava asi {left*m/3600:.1f} h", flush=True)
if TEST: print(f">>> Test hotovy, pozri priecinok test. Cely film potrva asi {960*sum(times)/len(times)/3600:.1f} h.")
