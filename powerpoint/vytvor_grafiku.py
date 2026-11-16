"""Vyrenderuje 3D prvky: pozadie, modrú sklenenú vlnu, molekuly O2 a CO2."""
import numpy as np
from PIL import Image, ImageFilter
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grafika")
os.makedirs(OUT, exist_ok=True)


def sphere(size, base, light=(-0.45, -0.55, 0.7)):
    """Lesklá 3D guľa (RGBA)."""
    s = size
    y, x = np.mgrid[0:s, 0:s].astype(float)
    cx = cy = (s - 1) / 2
    r = s / 2 - 1
    nx, ny = (x - cx) / r, (y - cy) / r
    d2 = nx ** 2 + ny ** 2
    mask = d2 <= 1
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    L = np.array(light) / np.linalg.norm(light)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    # odlesk
    H = L + np.array([0, 0, 1.0])
    H /= np.linalg.norm(H)
    spec = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1) ** 40
    rim = (1 - nz) ** 3  # svetlý okraj (sklenený dojem)
    base = np.array(base, float)
    col = base[None, None, :] * (0.35 + 0.75 * diff[..., None])
    col += 255 * (0.85 * spec[..., None] + 0.35 * rim[..., None])
    col = np.clip(col, 0, 255)
    a = np.where(mask, 255, 0).astype(float)
    # vyhladenie okraja
    edge = np.clip((1 - np.sqrt(d2)) * r, 0, 1)
    a = a * edge
    img = np.dstack([col, a]).astype(np.uint8)
    return Image.fromarray(img, "RGBA")


def glow(img, color, radius=40, strength=0.55):
    pad = radius * 2
    W, H = img.size
    canvas = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    alpha = img.split()[3]
    g = Image.new("RGBA", canvas.size, color + (0,))
    ga = Image.new("L", canvas.size, 0)
    ga.paste(alpha, (pad, pad))
    ga = ga.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(v * strength))
    g.putalpha(ga)
    canvas = Image.alpha_composite(canvas, g)
    canvas.alpha_composite(img, (pad, pad))
    return canvas


def molecule(parts, w, h, glow_col):
    """parts = [(cx, cy, d, rgb)] – guľky zoradené zozadu dopredu."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for cx, cy, d, rgb in parts:
        sp = sphere(d, rgb)
        im.alpha_composite(sp, (int(cx - d / 2), int(cy - d / 2)))
    return glow(im, glow_col, 45, 0.6)


# O2 – dve modré gule
o2 = molecule([(330, 300, 380, (14, 170, 150)), (600, 300, 380, (30, 200, 175))], 930, 600, (25, 210, 180))
o2.save(os.path.join(OUT, "o2.png"))
# CO2 – tmavý uhlík v strede, dve koralové gule
co2 = molecule([(250, 260, 300, (255, 110, 80)), (790, 260, 300, (255, 110, 80)),
                (520, 260, 340, (70, 78, 92))], 1040, 520, (255, 107, 91))
co2.save(os.path.join(OUT, "co2.png"))

# --- pozadie: jemný svetlý prechod + rozmazané modré škvrny ---
W, H = 1920, 1080
y, x = np.mgrid[0:H, 0:W].astype(float)
t = (x / W * 0.6 + y / H * 0.4)
c1, c2 = np.array([246, 250, 248.]), np.array([226, 241, 236.])
bg = c1 * (1 - t[..., None]) + c2 * t[..., None]
img = Image.fromarray(bg.astype(np.uint8), "RGB").convert("RGBA")
blobs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
from PIL import ImageDraw
d = ImageDraw.Draw(blobs)
d.ellipse((1250, -250, 2150, 650), fill=(90, 210, 185, 60))
d.ellipse((-300, 650, 500, 1350), fill=(255, 170, 140, 45))
blobs = blobs.filter(ImageFilter.GaussianBlur(160))
img = Image.alpha_composite(img, blobs)
img.convert("RGB").save(os.path.join(OUT, "pozadie.jpg"), quality=92)

# --- abstraktná sklenená vlna (3D stuha) ---
W, H = 1400, 1100
wave = Image.new("RGBA", (W, H), (0, 0, 0, 0))
layers = 26
for i in range(layers):
    k = i / (layers - 1)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    pts = []
    for px in np.linspace(-50, W + 50, 220):
        u = px / W
        py = (H * 0.5 + 260 * np.sin(u * 5.2 + k * 1.6) * (0.55 + 0.45 * np.cos(u * 2.4))
              + (k - 0.5) * 380 * (1 - u * 0.6))
        pts.append((px, py))
    # farba: od tmavomodrej po svetlú
    col = (int(20 + 90 * k), int(70 + 120 * k), int(220 + 35 * k), 200)
    dd.line(pts, fill=col, width=int(26 + 20 * np.sin(k * 3.14)), joint="curve")
    hl = [(px, py - 8) for px, py in pts]
    dd.line(hl, fill=(235, 245, 255, 170), width=3, joint="curve")
    wave = Image.alpha_composite(wave, lay.filter(ImageFilter.GaussianBlur(1.2)))
wave = glow(wave, (61, 139, 253), 50, 0.35)
wave.save(os.path.join(OUT, "vlna.png"))
print("hotovo")

# --- hero karta: modrý prechod + svetlá 3D stuha ---
W, H = 1300, 1100
y, x = np.mgrid[0:H, 0:W].astype(float)
t = np.clip(x / W * 0.5 + y / H * 0.5, 0, 1)
a1, a2 = np.array([7, 45, 55.]), np.array([20, 165, 145.])
hero = Image.fromarray((a1 * (1 - t[..., None]) + a2 * t[..., None]).astype(np.uint8), "RGB").convert("RGBA")
for i in range(34):
    k = i / 33
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    pts = []
    for px in np.linspace(-80, W + 80, 260):
        u = px / W
        py = (H * 0.52 + 230 * np.sin(u * 4.6 + k * 1.9) * (0.6 + 0.4 * np.cos(u * 2.2 + 0.4))
              + (k - 0.5) * 520 * (1 - u * 0.7))
        pts.append((px, py))
    light = int(150 + 105 * k)
    dd.line(pts, fill=(light - 90, min(255, light - 5), light - 20, 150), width=int(22 + 26 * np.sin(k * 3.14)), joint="curve")
    dd.line([(px, py - 10) for px, py in pts], fill=(225, 255, 245, 200), width=3, joint="curve")
    hero = Image.alpha_composite(hero, lay.filter(ImageFilter.GaussianBlur(1.5)))
shine = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shine).ellipse((-200, -300, 700, 500), fill=(255, 255, 255, 60))
hero = Image.alpha_composite(hero, shine.filter(ImageFilter.GaussianBlur(120)))
hero.convert("RGB").save(os.path.join(OUT, "hero.jpg"), quality=92)
print("hero ok")
