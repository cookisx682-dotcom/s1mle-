# Nakreslí všetky obrázky do hry. Spustenie: python kresli.py <priečinok>   (pip install pillow)
from PIL import Image, ImageDraw
import random, math, sys
OUT = sys.argv[1].rstrip('/') + '/'
K = '#231a2b'
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def new(w, h):
    i = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(i); d.fontmode = '1'; return i, d
def outline(i, c=K):
    o = i.copy(); p = i.load(); q = o.load()
    for y in range(i.height):
        for x in range(i.width):
            if p[x, y][3] == 0 and any(0 <= x+a < i.width and 0 <= y+b < i.height and p[x+a, y+b][3] for a, b in ((1,0),(-1,0),(0,1),(0,-1))): q[x, y] = rgb(c) + (255,)
    return o
def sheet(name, frames):
    w, h = frames[0].size; s = Image.new('RGBA', (w * len(frames), h))
    for n, f in enumerate(frames): s.paste(f, (n * w, 0))
    s.save(OUT + name + '.png')
F = {'J':'001001001101111','U':'101101101101111','S':'111100111001111','T':'111010010010010','G':'111100101101111','R':'110101110101101','O':'111101101101111','W':'101101101111101','V':'101101101101010','Y':'101101010010010','K':'101101110101101','P':'111101111100100',' ':'0'*15}
def text(d, x, y, s, c, z=1):
    for n, ch in enumerate(s):
        for j, b in enumerate(F[ch]):
            if b == '1': X = x + (n * 4 + j % 3) * z; Y = y + j // 3 * z; d.rectangle([X, Y, X + z - 1, Y + z - 1], fill=c)

# FARMAR 28x40, 4 kroky
def man(k):
    i, d = new(28, 40); s = (0, 4, 0, -4)[k]; b = 1 if k % 2 else 0
    for o, c in ((-s, '#2f3f66'), (s, '#3f5488')):
        d.line([13, 27, 13 + o, 35], fill=c, width=5); d.rectangle([10 + o, 34, 18 + o, 38], fill='#6b4229'); d.rectangle([10 + o, 38, 18 + o, 38], fill='#3d2618')
    d.line([10, 19 + b, 8 - s // 2, 27 + b], fill='#a3242f', width=4)
    d.rounded_rectangle([7, 16 + b, 19, 29], 3, fill='#d13a3f')
    for x in (10, 14, 18): d.line([x, 16 + b, x, 28], fill='#8c1f2b')
    for y in (19 + b, 23 + b): d.line([7, y, 19, y], fill='#8c1f2b')
    d.rectangle([8, 28, 18, 29], fill='#3d2618'); d.rectangle([13, 28, 15, 29], fill='#ffd23f')
    d.line([15, 19 + b, 17 + s // 2, 27 + b], fill='#e85a55', width=4); d.rectangle([16 + s // 2, 27 + b, 19 + s // 2, 29 + b], fill='#f0b48a')
    d.rectangle([8, 7 + b, 19, 14 + b], fill='#f0b48a'); d.rectangle([20, 10 + b, 21, 12 + b], fill='#e08f6a')
    d.rounded_rectangle([9, 11 + b, 20, 18 + b], 2, fill='#8a4b25'); d.rectangle([15, 13 + b, 18, 13 + b], fill='#5c2f16'); d.rectangle([8, 8 + b, 10, 14 + b], fill='#8a4b25')
    d.rectangle([16, 8 + b, 17, 10 + b], fill=K); d.rectangle([14, 6 + b, 18, 7 + b], fill='#5c2f16')
    d.pieslice([6, -1 + b, 21, 13 + b], 180, 360, fill='#f7f3e8'); d.rectangle([6, 5 + b, 21, 7 + b], fill='#d13a3f'); d.rectangle([12, 1 + b, 15, 3 + b], fill='#d13a3f'); d.point((14, b), fill='#d13a3f')
    return outline(i)
sheet('farmar', [man(k) for k in range(4)])

# ZAHON 40x40, 4 fazy
def bed(f):
    i, d = new(40, 40); d.rectangle([2, 30, 37, 38], fill='#a8623a'); d.line([2, 34, 37, 34], fill='#7d4429'); d.line([2, 30, 37, 30], fill='#c98a5a')
    d.rounded_rectangle([4, 26, 35, 31], 2, fill='#4a2f28'); 
    for x in (8, 15, 23, 30): d.point((x, 28), fill='#7a5142')
    for x in (10, 20, 30):
        if f == 0: d.rectangle([x - 1, 27, x, 27], fill='#2d1b18')
        h = (0, 4, 10, 14)[f]
        if f: d.line([x, 26, x, 26 - h], fill='#3f8f3a')
        if f == 1: d.line([x, 23, x - 2, 21], fill='#6cc24a'); d.line([x, 23, x + 2, 21], fill='#6cc24a')
        if f > 1:
            for y in range(26 - h, 25, 3):
                r = 2 + (y - 26 + h) // 4; d.line([x, y + 2, x - r, y], fill='#6cc24a'); d.line([x, y + 2, x + r, y], fill='#4fa83d')
        if f == 3: d.rectangle([x - 2, 24, x + 2, 27], fill='#f0812e'); d.line([x - 2, 24, x - 2, 26], fill='#ffb060')
    return outline(i)
sheet('zahon', [bed(f) for f in range(4)])
i, d = new(3, 3); d.rectangle([0, 0, 1, 1], fill='#ffffff'); i.save(OUT + 'vlocka.png')

# SVET 1280x270
W, H, G = 1280, 270, 222
B = [[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
i = Image.new('RGB', (W, H)); p = i.load(); d = ImageDraw.Draw(i)
sky = [rgb(c) for c in ('#4c8fc7', '#73afd9', '#a3cfe6', '#d3e8ee', '#f8e6cf')]
for y in range(G):
    for x in range(W): t = min(.9999, y / 190) * 4; k = int(t); p[x, y] = sky[k + (1 if (t - k) * 16 > B[y % 4][x % 4] else 0)]
def ridge(base, amp, col, seed, step, snow):
    random.seed(seed); pts = [(x + random.randint(-9, 9), base - random.randint(amp // 4, amp)) for x in range(-60, W + 120, step)]
    d.polygon([(-80, G)] + pts + [(W + 120, G)], fill=col)
    for n in range(1, len(pts) - 1):
        (x, y), (lx, ly), (rx, ry) = pts[n], pts[n-1], pts[n+1]
        if snow and y < ly and y < ry:
            a = lambda q, r, t: (int(q[0] + (r[0] - q[0]) * t), int(q[1] + (r[1] - q[1]) * t)); L = a((x, y), (lx, ly), .45); R = a((x, y), (rx, ry), .45)
            d.polygon([(x, y), L, (L[0] + 9, L[1] - 3), (x - 3, y + 24), (x + 6, y + 15), (R[0] - 8, R[1] + 3), R], fill=snow); d.polygon([(x, y), (x + 6, y + 15), (R[0] - 8, R[1] + 3), R], fill='#cfdcf0')
ridge(150, 105, '#7f95bd', 5, 72, '#ffffff'); ridge(172, 60, '#5f79a6', 8, 58, None)
def pine(x, y, h, c, s, w):
    d.rectangle([x - 1, y - 4, x + 1, y], fill='#4a3230')
    for k in range(5):
        t = y - h + k * h // 6; r = int((2 + k * 1.6) * w); b = t + h // 4
        d.polygon([(x, t), (x - r, b), (x + r, b)], fill=c); d.polygon([(x, t), (x - r, b), (x - r + 3, b - 1), (x, t + 5)], fill=s)
random.seed(3)
for x in range(-5, W, 13): pine(x + random.randint(-4, 4), 206, random.randint(34, 58), '#3f6a80', '#b9d3e2', 1.3)
d.rectangle([0, 200, W, H], fill='#dfe9f5')
for x in range(W): d.line([x, 200 + int(4 * math.sin(x / 41) + 2 * math.sin(x / 13)), x, 212], fill='#eef4fb')
for x in list(range(8, 250, 27)) + [505, 528, 880, 905]: pine(x + random.randint(-5, 5), 222, random.randint(70, 112), '#234f4c', '#e9f2f8', 1.9)
# drzy los nakuka spoza stromov
M = '#7a4d33'
d.rectangle([205, 172, 243, 192], fill=K); d.rectangle([206, 173, 242, 191], fill=M)
for x in (208, 216, 230, 238): d.rectangle([x - 1, 190, x + 4, 219], fill=K); d.rectangle([x, 190, x + 3, 218], fill='#5f3a27')
d.polygon([(236, 180), (246, 152), (258, 156), (246, 188)], fill=K); d.polygon([(238, 179), (247, 154), (256, 157), (244, 187)], fill=M)
d.rounded_rectangle([244, 146, 276, 163], 5, fill=K); d.rounded_rectangle([245, 147, 275, 162], 5, fill=M); d.rounded_rectangle([264, 150, 275, 162], 4, fill='#a47755')
d.rectangle([254, 150, 257, 153], fill='#ffffff'); d.rectangle([256, 151, 257, 153], fill=K); d.line([252, 148, 258, 149], fill=K); d.line([266, 159, 272, 157], fill=K); d.rectangle([272, 152, 273, 153], fill=K)
for m in (-1, 1):
    c = 249 + m * 3; d.line([c, 147, c + m * 7, 140], fill='#e2c79a', width=3); d.polygon([(c + m * 5, 143), (c + m * 22, 136), (c + m * 23, 124), (c + m * 17, 131), (c + m * 14, 122), (c + m * 10, 131), (c + m * 6, 126)], fill='#e2c79a', outline=K)
# zem
d.rectangle([0, G - 3, W, H], fill='#f7fafe')
for x in range(W): d.line([x, G - 4 + int(1.5 * math.sin(x / 19)), x, G], fill='#ffffff')
d.rectangle([0, 238, W, H], fill='#7a5142')
random.seed(6)
for x in range(W): d.line([x, 234, x, 238 + int(2.5 * math.sin(x / 9) + 2 * math.sin(x / 23))], fill='#d5e2f0')
for _ in range(190): x = random.randrange(W); y = random.randrange(245, H); d.rectangle([x, y, x + random.randint(1, 4), y + 1], fill=random.choice(['#5f3d33', '#94664f', '#6b4639']))
# chata
x0, x1 = 320, 440
d.rectangle([x0 - 1, 160, x1 + 1, G], fill=K); d.rectangle([x0, 161, x1, G - 1], fill='#a8623a')
for y in range(161, G, 9): d.rectangle([x0, y, x1, y + 1], fill='#c98a5a'); d.line([x0, y + 8, x1, y + 8], fill='#6b3a24')
for y in range(165, G, 9): d.ellipse([x0 - 5, y - 4, x0 + 3, y + 4], fill='#d9a06a', outline=K); d.ellipse([x1 - 3, y - 4, x1 + 5, y + 4], fill='#d9a06a', outline=K)
d.polygon([(304, 166), (380, 112), (456, 166)], fill=K); d.polygon([(309, 164), (380, 114), (451, 164)], fill='#ffffff'); d.polygon([(322, 165), (380, 124), (438, 165)], fill='#8a4b2c'); d.line([322, 165, 438, 165], fill=K)
d.rectangle([412, 104, 426, 142], fill=K); d.rectangle([414, 106, 424, 146], fill='#8d8a94'); d.rectangle([410, 101, 428, 106], fill='#ffffff', outline=K)
for x, y, r in ((421, 92, 5), (428, 80, 7), (439, 65, 9), (455, 48, 11)): d.ellipse([x - r, y - r, x + r, y + r], fill='#eef4fb')
d.rectangle([332, 178, 362, 203], fill=K); d.rectangle([334, 180, 360, 201], fill='#ffd873'); d.line([347, 180, 347, 201], fill=K); d.line([334, 190, 360, 190], fill=K); d.rectangle([330, 203, 364, 206], fill='#ffffff')
d.rectangle([384, 176, 410, G - 1], fill=K); d.rectangle([386, 178, 408, G - 1], fill='#3f7d6b'); d.rectangle([390, 183, 404, 196], fill='#5aa08a'); d.rectangle([403, 202, 405, 204], fill='#ffd873')
d.rectangle([358, 141, 402, 153], fill=K); d.rectangle([359, 142, 401, 152], fill='#f3dcae'); text(d, 363, 145, 'JUST GROW', '#a3242f')
d.line([470, 142, 470, G], fill=K, width=2); d.rectangle([471, 143, 497, 159], fill='#ffffff', outline=K); d.rectangle([472, 144, 477, 158], fill='#d13a3f'); d.rectangle([491, 144, 496, 158], fill='#d13a3f'); d.polygon([(484, 146), (486, 149), (489, 149), (487, 152), (488, 154), (485, 153), (484, 157), (483, 153), (480, 154), (481, 152), (479, 149), (482, 149)], fill='#d13a3f')
# sklenik
a, b = 560, 800
d.rectangle([a, 150, b, G - 1], fill='#bfe3e6')
for y in range(150, G):
    for x in range(a, b):
        if B[y % 4][x % 4] < 5: p[x, y] = rgb('#d9f1ee')
d.polygon([(a - 6, 152), (a + 26, 116), (b - 26, 116), (b + 6, 152)], fill='#a9d6df'); d.polygon([(a + 2, 150), (a + 28, 120), (a + 74, 120), (a + 48, 150)], fill='#d3eef0'); d.polygon([(a + 126, 150), (a + 144, 120), (a + 160, 120), (a + 142, 150)], fill='#d3eef0')
for n in range(7): x = a + n * 40; X = a + 26 + n * 188 // 6; d.line([x - 6 + n * 2, 152, X, 116], fill='#4e7f7a', width=2); d.line([x, 152, x, G], fill='#4e7f7a', width=3); d.line([x - 1, 152, x - 1, G], fill='#8fc0b4')
d.line([a, 184, b, 184], fill='#4e7f7a', width=2); d.line([a - 7, 152, b + 7, 152], fill='#4e7f7a', width=4); d.line([a + 24, 116, b - 24, 116], fill='#4e7f7a', width=4)
d.polygon([(a + 22, 114), (a + 60, 111), (a + 110, 113), (a + 170, 110), (b - 22, 114)], fill='#ffffff')
for x in range(a + 40, b, 40): d.line([x, 153, x, 160], fill=K); d.polygon([(x - 7, 165), (x + 7, 165), (x + 3, 160), (x - 3, 160)], fill='#d13a3f', outline=K); d.rectangle([x - 3, 166, x + 3, 168], fill='#fff0a8')
d.rectangle([a - 2, G - 8, b + 2, G - 1], fill='#7d8894'); d.line([a - 2, G - 8, b + 2, G - 8], fill='#aab4bf')
# dodavka VYKUP
v = 960
d.rounded_rectangle([v, 164, v + 78, 212], 3, fill='#e9eef2', outline=K); d.rectangle([v + 1, 196, v + 77, 203], fill='#3f7d6b'); d.polygon([(v + 77, 212), (v + 77, 172), (v + 94, 172), (v + 106, 190), (v + 112, 193), (v + 112, 212)], fill='#e9eef2', outline=K); d.polygon([(v + 82, 176), (v + 92, 176), (v + 101, 190), (v + 82, 190)], fill='#86c6dc', outline=K); d.rectangle([v + 78, 196, v + 111, 203], fill='#3f7d6b')
d.rectangle([v + 14, 172, v + 60, 192], fill='#4a3230', outline=K); d.polygon([(v + 9, 172), (v + 65, 172), (v + 69, 163), (v + 5, 163)], fill='#d13a3f', outline=K)
for n in range(4): x = v + 12 + n * 15; d.polygon([(x, 164), (x + 7, 164), (x + 8, 171), (x, 171)], fill='#f7f3e8')
d.rectangle([v + 30, 178, v + 42, 190], fill='#f0b48a'); d.rectangle([v + 28, 175, v + 44, 179], fill='#5a5f78'); d.rectangle([v + 30, 182, v + 35, 184], fill=K); d.rectangle([v + 37, 182, v + 42, 184], fill=K); d.line([v + 35, 182, v + 37, 182], fill=K); d.rectangle([v + 33, 187, v + 39, 188], fill='#5c2f16')
d.rectangle([v + 10, 191, v + 64, 194], fill='#c98a5a', outline=K)
d.rectangle([v + 16, 144, v + 60, 160], fill='#ffd23f', outline=K); text(d, v + 19, 147, 'VYKUP', K, 2)
d.line([v + 24, 160, v + 24, 164], fill=K); d.line([v + 52, 160, v + 52, 164], fill=K); d.line([v + 2, 162, v + 76, 162], fill='#ffffff', width=2)
for x in (v + 18, v + 92): d.ellipse([x - 11, 202, x + 11, 223], fill=K); d.ellipse([x - 5, 208, x + 5, 217], fill='#aab4bf')
# zamrznute jazero
d.rectangle([1120, G - 1, W, G + 11], fill='#a9dcec'); d.line([1120, G - 1, W, G - 1], fill='#ffffff'); d.rectangle([1120, G + 8, W, H], fill='#2f7f9f'); d.line([1120, G + 8, W, G + 8], fill='#6fb9cf')
for y in range(G + 9, H):
    for x in range(1120, W):
        if (y - G - 9) / 40 * 16 > B[y % 4][x % 4]: p[x, y] = rgb('#235f86')
d.polygon([(1100, G), (1120, G), (1128, H), (1100, H)], fill='#7a5142'); d.rectangle([1185, G - 1, 1213, G + 10], fill='#2f7f9f'); d.line([1185, G, 1213, G], fill='#8fd3e2')
d.rectangle([1150, 207, 1170, 210], fill='#a8623a', outline=K); d.line([1153, 210, 1150, G], fill=K, width=2); d.line([1167, 210, 1170, G], fill=K, width=2); d.line([1172, 212, 1198, 186], fill='#6b3a24', width=2); d.line([1198, 186, 1199, G + 3], fill='#f7f3e8')
i.save(OUT + 'pozadie.png')
