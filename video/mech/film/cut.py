"""Joins rendered frames into assets/film.mp4. python cut.py <final frames> [low-resolution fallback frames]"""
import os, sys, subprocess
E = [("a01", 1, 48), ("a02", 1, 36), ("a03", 1, 48), ("s01", 1, 72), ("s02", 1, 60), ("b01", 1, 60), ("s03", 1, 60), ("s04", 1, 84), ("s05", 1, 60), ("s06", 1, 48), ("s07", 1, 84), ("s08", 1, 48), ("s09", 1, 72), ("s10", 1, 24), ("b02", 1, 48), ("s10", 25, 48), ("s11", 1, 24), ("s12", 1, 60)]
here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, "assets", "film.mp4"); from_final = n = 0; missing = []
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "24", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-g", "24", out], stdin=subprocess.PIPE)
from PIL import Image
for s, a, b in E:
    for f in range(a, b+1):
        n += 1; c = [f"{sys.argv[1]}/{s}_{f:04d}.jpg"]+([f"{sys.argv[2]}/{s}_{f-(f+1)%2:04d}.jpg"] if len(sys.argv) > 2 else []); q = next((x for x in c if os.path.exists(x)), None)
        if not q: missing.append(f"{s}_{f}"); continue
        from_final += q == c[0]; im = Image.open(q).convert("RGB"); p.stdin.write((im if im.size == (1920, 1080) else im.resize((1920, 1080), Image.LANCZOS)).tobytes())
p.stdin.close(); p.wait(); print(n, "frames,", from_final, "final, missing:", missing[:8], len(missing))
