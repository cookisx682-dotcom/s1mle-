"""Spojí snímky, popisy a zvuk do MY_FIRST_MECH_4K.mp4.   blender -b -P join.py"""
import bpy, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ARG = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []; PCT = int(next((a[4:] for a in ARG if a.startswith("pct=")), 100))
E = [("a01", 1, 48), ("a02", 1, 36), ("a03", 1, 48), ("s01", 1, 72), ("s02", 1, 60), ("b01", 1, 60), ("s03", 1, 60), ("s04", 1, 84), ("s05", 1, 60), ("s06", 1, 48), ("s07", 1, 84), ("s08", 1, 48), ("s09", 1, 72), ("s10", 1, 24), ("b02", 1, 48), ("s10", 25, 48), ("s11", 1, 24), ("s12", 1, 60)]
files = [f"{s}_{f:04d}.jpg" for s, a, b in E for f in range(a, b+1)]; fr = os.path.join(HERE, "frames"); miss = [f for f in files if not os.path.exists(os.path.join(fr, f))]
if miss: sys.exit(f"Chyba este {len(miss)} snimok (prva: {miss[0]}). Pusti najprv render.")
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; r = s.render; s.frame_start, s.frame_end = 1, 960; r.fps = 24; r.resolution_x, r.resolution_y, r.resolution_percentage = 3840, 2160, PCT
s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"; s.sequencer_colorspace_settings.name = "sRGB"
S = s.sequence_editor_create().strips
def images(name, folder, names, ch, start, blend):
    q = S.new_image(name, os.path.join(folder, names[0]), ch, start, fit_method="FIT")
    for n in names[1:]: q.elements.append(n)
    q.blend_type = blend; q.right_handle = start+len(names) if hasattr(q, "right_handle") else None; return q
images("film", fr, files, 1, 1, "REPLACE")
runs = []
for n in sorted(int(os.path.basename(p)[:-4]) for p in glob.glob(os.path.join(HERE, "labels", "*.png"))):
    if runs and n == runs[-1][-1]+1: runs[-1].append(n)
    else: runs.append([n])
for i, k in enumerate(runs): images(f"popis{i}", os.path.join(HERE, "labels"), [f"{n:04d}.png" for n in k], 2, k[0], "ALPHA_OVER")
S.new_sound("zvuk", os.path.join(HERE, "score.wav"), 3, 1)
r.use_sequencer = True; r.use_compositing = False; im = r.image_settings
if hasattr(im, "media_type"): im.media_type = "VIDEO"
im.file_format = "FFMPEG"; g = r.ffmpeg; g.format = "MPEG4"; g.codec = "H264"; g.constant_rate_factor = "HIGH"; g.ffmpeg_preset = "GOOD"; g.gopsize = 24; g.audio_codec = "AAC"; g.audio_bitrate = 320; g.audio_mixrate = 48000
r.filepath = os.path.join(HERE, "MY_FIRST_MECH_4K.mp4"); r.use_file_extension = False; bpy.ops.render.render(animation=True); print(">>> Hotovo:", r.filepath)
