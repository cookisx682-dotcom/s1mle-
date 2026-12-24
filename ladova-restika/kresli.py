# Nakreslí všetky obrázky do hry. Spustenie: python kresli.py <priečinok>   (pip install pillow)
from PIL import Image, ImageDraw
import random, math, sys
OUT = sys.argv[1].rstrip('/') + '/'
random.seed(7)
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def new(w, h):
    i = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(i); d.fontmode = '1'; return i, d
def outline(i, c='#1b1a33'):
    o = i.copy(); p = i.load(); q = o.load()
    for y in range(i.height):
        for x in range(i.width):
            if p[x, y][3] == 0 and any(0 <= x+a < i.width and 0 <= y+b < i.height and p[x+a, y+b][3] for a, b in ((1,0),(-1,0),(0,1),(0,-1))): q[x, y] = rgb(c) + (255,)
    return o
def sheet(name, frames):
    w, h = frames[0].size; s = Image.new('RGBA', (w * len(frames), h))
    for n, f in enumerate(frames): s.paste(f, (n * w, 0))
    s.save(OUT + name + '.png')

# POTAPAC 40x24, pozera doprava, 2 kroky
def diver(k):
    i, d = new(40, 24); a = 2 if k else -2
    d.line([13, 13, 6, 13 - a], fill='#c8451f', width=4); d.line([13, 15, 6, 16 + a], fill='#e8622a', width=4)
    d.polygon([(6, 11 - a), (1, 8 - a * 2), (2, 14 - a)], fill='#ffd23f'); d.polygon([(6, 15 + a), (1, 14 + a * 2), (2, 20 + a)], fill='#f2a91c')
    d.rounded_rectangle([12, 9, 26, 18], 4, fill='#f0702e'); d.rectangle([14, 16, 24, 18], fill='#c8451f'); d.line([14, 10, 24, 10], fill='#ff9a52')
    d.rounded_rectangle([12, 4, 23, 8], 2, fill='#4fb3bf'); d.line([13, 5, 21, 5], fill='#a5e6e4'); d.rectangle([16, 4, 17, 8], fill='#2c6e8a')
    d.line([20, 15, 27, 19], fill='#ff9a52', width=3); d.rectangle([27, 18, 29, 20], fill='#3b3a5c')
    d.ellipse([24, 6, 34, 17], fill='#f3b78b'); d.rectangle([25, 14, 33, 18], fill='#e9e4dc'); d.rectangle([27, 18, 32, 19], fill='#cfc7bd')
    d.pieslice([23, 2, 34, 13], 180, 360, fill='#d8343f'); d.rectangle([23, 7, 34, 8], fill='#f7f3e8'); d.ellipse([26, 0, 29, 3], fill='#f7f3e8')
    d.rounded_rectangle([29, 9, 35, 13], 1, fill='#8fe3f0'); d.point([(31, 10), (30, 10)], fill='#ffffff'); d.rectangle([32, 11, 32, 12], fill='#1b1a33'); d.line([24, 11, 28, 11], fill='#3b3a5c')
    return outline(i)
sheet('potapac', [diver(0), diver(1)])

# RYBY 32x20, pozeraju doprava, 2 kroky chvosta
def fish(k, body, belly, fin, back, L, H, kind):
    i, d = new(32, 20); cx, cy = 17, 10; x0 = cx - L // 2; x1 = cx + L // 2; t = 1 if k else 0
    d.polygon([(x0 + 3, cy), (x0 - 4 + t * 2, cy - 5 + t), (x0 - 2 + t, cy), (x0 - 4 + t * 2, cy + 5 - t)], fill=fin)
    d.polygon([(cx - 4, cy - H // 2 + 1), (cx - 1, cy - H // 2 - 3), (cx + 4, cy - H // 2 + 1)], fill=fin)
    d.ellipse([x0, cy - H // 2, x1, cy + H // 2], fill=body)
    p = i.load()
    for x in range(x0, x1 + 1):
        for y in range(cy - H // 2, cy + H // 2 + 1):
            if p[x, y][3] and p[x, y][:3] == rgb(body):
                if y > cy + H // 5: p[x, y] = rgb(belly) + (255,)
                elif y < cy - H // 4: p[x, y] = rgb(back) + (255,)
    if kind == 'ostriez':
        for x in range(x0 + 5, x1 - 5, 4): d.line([x, cy - H // 2 + 2, x, cy + 1], fill='#3c6b2f')
    if kind == 'pstruh':
        for _ in range(12): d.point((random.randrange(x0 + 4, x1 - 5), random.randrange(cy - 3, cy + 2)), fill='#c2384a')
    if kind == 'sumec':
        d.line([x1 - 2, cy + 1, x1 + 2, cy + 5], fill=fin); d.line([x1 - 4, cy + 2, x1 - 3, cy + 7], fill=fin)
    d.polygon([(cx, cy + 1), (cx - 4, cy + 4 + t), (cx + 1, cy + 3)], fill=fin)
    d.rectangle([x1 - 5, cy - 2, x1 - 4, cy - 1], fill='#ffffff'); d.point((x1 - 4, cy - 1), fill='#1b1a33')
    return outline(i)
def both(n, *a):
    f = []
    for k in (0, 1): random.seed(5); f.append(fish(k, *a, n))
    sheet(n, f)
both('ostriez', '#8dbb4a', '#e6e3a0', '#e8622a', '#5d8f3a', 16, 9)
both('pstruh', '#9fb8c9', '#f6d3c8', '#e58a7b', '#5f7f9c', 20, 9)
both('sumec', '#6b5b7d', '#c9b8c4', '#4a3d5e', '#4f4263', 24, 11)
random.seed(7)

i, d = new(5, 5); d.ellipse([0, 0, 4, 4], outline='#bfeef5'); d.point((1, 1), fill='#ffffff'); i.save(OUT + 'bublina.png')
R = 128; i = Image.new('RGBA', (R * 2, R * 2)); p = i.load()
for y in range(R * 2):
    for x in range(R * 2):
        v = max(0, 1 - math.hypot(x - R + .5, y - R + .5) / R); v = round(v ** 1.3 * 7) / 7; p[x, y] = (255, 255, 255, int(255 * v))
i.save(OUT + 'svetlo.png')

# SVET 960x720
W, H, ICE = 960, 720, 150
B = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
i = Image.new('RGB', (W, H)); p = i.load(); d = ImageDraw.Draw(i)
def ramp(cols, t, x, y):
    t = max(0, min(.9999, t)) * (len(cols) - 1); k = int(t); return cols[min(len(cols) - 1, k + (1 if (t - k) * 16 > B[y % 4][x % 4] else 0))]
sky = [rgb(c) for c in ('#5b5a94', '#8a74a8', '#c98fa8', '#f0b59c', '#fbd9a8')]
sea = [rgb(c) for c in ('#3fa7b5', '#2f8aa3', '#256f91', '#1f567c', '#1b4168', '#172f55', '#142244')]
for y in range(H):
    for x in range(W): p[x, y] = ramp(sky, y / 125, x, y) if y < ICE else ramp(sea, (y - ICE) / (H - ICE), x, y)
def ridge(base, amp, col, seed, snow=None):
    random.seed(seed); pts = [(x, base - random.randint(0, amp)) for x in range(-40, W + 80, 45)]
    d.polygon([(-40, ICE)] + pts + [(W + 80, ICE)], fill=col)
    if snow:
        for (x, y) in pts:
            if y < base - amp * .55: d.polygon([(x, y), (x - 11, y + 13), (x - 4, y + 10), (x, y + 16), (x + 5, y + 9), (x + 11, y + 13)], fill=snow)
ridge(100, 62, '#8a83b0', 3, '#f3e6ee'); ridge(122, 34, '#6a6a9c', 9)
random.seed(4)
for _ in range(75):
    x = random.randrange(W); h = random.randint(16, 34)
    if 330 < x < 640: continue
    d.rectangle([x, 138, x + 1, 143], fill='#3a2c3f')
    for k in range(4): r = 2 + k * 2; y = 141 - h + k * h // 5; d.polygon([(x, y), (x - r, y + h // 4), (x + r, y + h // 4)], fill='#2d4a5e'); d.line([x - 1, y + 1, x - r + 1, y + h // 4 - 1], fill='#e8eef8')
d.rectangle([0, 138, W, ICE + 1], fill='#eef3fb')
for x in range(W): d.line([x, 138 + int(2 * math.sin(x / 17) + 1.5 * math.sin(x / 7)), x, 142], fill='#eef3fb')
# chata RESTIKA
d.rectangle([345, 96, 433, 141], fill='#1b1a33'); d.rectangle([347, 98, 431, 140], fill='#a8623a')
for y in range(104, 140, 6): d.line([347, y, 431, y], fill='#7d4429')
d.polygon([(335, 100), (389, 64), (443, 100)], fill='#1b1a33'); d.polygon([(340, 97), (389, 66), (438, 97)], fill='#f4f7fd'); d.polygon([(348, 98), (389, 74), (430, 98)], fill='#7d4429')
d.rectangle([414, 58, 423, 84], fill='#1b1a33'); d.rectangle([416, 60, 421, 86], fill='#6e4a55'); d.rectangle([413, 56, 424, 59], fill='#f4f7fd')
for k, (x, y, r) in enumerate(((421, 48, 4), (426, 39, 6), (434, 27, 8), (446, 14, 10))): d.ellipse([x - r, y - r, x + r, y + r], fill='#d9c3cf')
for x in (354, 402): d.rectangle([x, 108, x + 22, 126], fill='#1b1a33'); d.rectangle([x + 2, 110, x + 20, 124], fill='#ffd873'); d.line([x + 11, 110, x + 11, 124], fill='#1b1a33'); d.line([x + 2, 117, x + 20, 117], fill='#1b1a33'); d.rectangle([x - 1, 126, x + 23, 128], fill='#f4f7fd')
d.rectangle([381, 110, 397, 140], fill='#1b1a33'); d.rectangle([383, 112, 395, 140], fill='#c43d3d'); d.rectangle([392, 126, 393, 127], fill='#ffd873')
d.rectangle([365, 84, 413, 95], fill='#1b1a33'); d.rectangle([366, 85, 412, 94], fill='#2c6e8a')
F = {'R':'110101110101101','E':'111100110100111','S':'111100111001111','T':'111010010010010','I':'111010010010111','K':'101101110101101','A':'010101111101101'}
for n, c in enumerate('RESTIKA'):
    for j, b in enumerate(F[c]):
        if b == '1': d.rectangle([370 + n * 6 + j % 3, 87 + j // 3, 370 + n * 6 + j % 3, 87 + j // 3], fill='#fff3c9')
# rybky na snure
d.line([441, 104, 441, 141], fill='#1b1a33'); d.line([470, 104, 470, 141], fill='#1b1a33'); d.line([441, 106, 470, 106], fill='#1b1a33')
for x in (446, 454, 462): d.ellipse([x, 109, x + 4, 119], fill='#9fb8c9', outline='#1b1a33'); d.polygon([(x + 2, 118), (x, 123), (x + 4, 123)], fill='#e58a7b')
# lad a diera
d.rectangle([0, ICE, W, ICE + 16], fill='#bfe4f2'); d.rectangle([0, ICE, W, ICE + 2], fill='#ffffff'); d.rectangle([0, ICE + 11, W, ICE + 16], fill='#8cc7de')
random.seed(8)
for _ in range(60): x = random.randrange(W); y = random.randrange(ICE + 4, ICE + 12); d.line([x, y, x + random.randint(3, 9), y + random.choice([-2, 0, 2])], fill='#e4f6fc')
for x in range(0, W, 7): h = random.choice([0, 0, 2, 4, 7]); d.polygon([(x, ICE + 16), (x + 5, ICE + 16), (x + 2, ICE + 16 + h)], fill='#8cc7de')
hx0, hx1 = 484, 556
d.rectangle([hx0, ICE - 1, hx1, ICE + 26], fill='#3fa7b5'); d.rectangle([hx0, ICE + 3, hx1, ICE + 4], fill='#a9e4e6')
for x in (hx0 - 5, hx1): d.rectangle([x, ICE - 9, x + 5, ICE + 14], fill='#1b1a33'); d.rectangle([x + 1, ICE - 8, x + 4, ICE + 13], fill='#a8623a')
for x in (544, 552): d.line([x, ICE - 8, x, ICE + 22], fill='#7d4429')
for y in range(ICE - 4, ICE + 22, 5): d.line([544, y, 552, y], fill='#c98a5a')
# luce svetla z diery
q = i.load()
for a, b, w in ((-.55, 300, 13), (-.18, 430, 20), (.22, 390, 15), (.6, 260, 11)):
    for y in range(ICE + 5, ICE + b):
        t = (y - ICE) / b; c = 520 + a * (y - ICE)
        for x in range(int(c - w - t * 16), int(c + w + t * 16)):
            if 0 <= x < W and (1 - t) * 11 > B[y % 4][x % 4]: q[x, y] = tuple(min(255, v + 20) for v in q[x, y])
# skaly v dialke
def cliff(side, col, wid, seed):
    random.seed(seed); pts = []; x = wid
    for y in range(230 + seed * 6, H, 22): x += random.randint(-9, 15); pts.append((x if side else W - x, y))
    e = 0 if side else W; d.polygon([(e, pts[0][1] - 40)] + pts + [(pts[-1][0], H), (e, H)], fill=col)
    for (x, y) in pts[1:]: d.line([x + (-10 if side else 10), y, x + (-2 if side else 2), y], fill=tuple(v + 14 for v in rgb(col)))
cliff(1, '#1d4a6e', 95, 2); cliff(0, '#1d4a6e', 110, 5); cliff(1, '#16325a', 45, 8); cliff(0, '#16325a', 55, 11)
# to, co spi: obrovska hlava v tme
d.ellipse([560, 560, 940, 860], fill='#101a3a'); d.ellipse([520, 640, 720, 840], fill='#101a3a')
for k in range(7): x = 700 + k * 30; y = 566 + abs(k - 2) * 5; d.polygon([(x, y + 14), (x + 12, y - 20), (x + 22, y + 14)], fill='#101a3a')
d.arc([600, 628, 668, 668], 10, 170, fill='#3d5a8c', width=2)
for x in (612, 626, 640, 654): d.line([x, 666, x - 2, 671], fill='#3d5a8c')
for x in range(545, 690, 12): d.polygon([(x, 694), (x + 8, 694), (x + 4, 704)], fill='#2a3f6c')
# dno
random.seed(12)
for x in range(W): h = int(700 + 7 * math.sin(x / 60) + 3 * math.sin(x / 17)); d.line([x, h, x, H], fill='#2b2f55'); d.line([x, h, x, h + 1], fill='#4a5080')
for _ in range(16):
    x = random.randrange(W); r = random.randint(5, 16); d.ellipse([x - r, 706 - r, x + r, 706 + r], fill='#232748'); d.arc([x - r + 2, 708 - r, x + r - 2, 704 + r], 200, 300, fill='#4a5080')
for _ in range(46):
    x = random.randrange(W); h = random.randint(18, 64); c = random.choice(['#1f6b62', '#2a8570', '#184f58'])
    for y in range(h): X = x + int(3 * math.sin(y / 8 + x)); d.line([X, 706 - y, X + (2 if y < h * .7 else 1), 706 - y], fill=c)
# potopena lodka
d.polygon([(250, 672), (352, 688), (336, 708), (268, 704)], fill='#1b1a33'); d.polygon([(254, 675), (348, 690), (334, 706), (270, 702)], fill='#6e4433')
for y in (683, 692): d.line([262, y, 340, y + 8], fill='#4d2e28')
d.line([300, 682, 316, 636], fill='#4d2e28', width=3); d.line([313, 646, 334, 654], fill='#4d2e28', width=2)
i.save(OUT + 'pozadie.png')
