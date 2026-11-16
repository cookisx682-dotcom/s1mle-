"""Prezentácia „Dýchanie živočíchov“ (str. 26–27) – príbeh molekuly kyslíka.
Spustenie:  python3 vytvor_grafiku.py && python3 vytvor_prezentaciu.py
"""
import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from lxml import etree
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animacie import Anim, morph  # noqa: E402

G = os.path.join(HERE, "grafika")
TEMP = os.path.join(HERE, "grafika", "_orez")
os.makedirs(TEMP, exist_ok=True)
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

# ---------- paleta „dych oceánu“ ----------
INK = RGBColor(0x0B, 0x2E, 0x36)      # tmavá petrolejová
BODY = RGBColor(0x3E, 0x55, 0x5B)
MUTED = RGBColor(0x7C, 0x92, 0x96)
AQUA = RGBColor(0x14, 0xB8, 0x9C)     # kyslík O2
AQUA_D = RGBColor(0x0E, 0x8C, 0x78)
CORAL = RGBColor(0xFF, 0x70, 0x52)    # oxid uhličitý CO2
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xE4, 0xF4, 0xEF)
SOFT_C = RGBColor(0xFF, 0xEC, 0xE6)
LINE = RGBColor(0xD9, 0xE6, 0xE2)
FONT, FONT_B = "Segoe UI", "Segoe UI Semibold"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]

NAV = ["Úvod", "Difúzia", "Bezstavovce", "Ryby", "Pľúca", "Triky", "Výmena", "Fakty"]


# ---------- pomocné funkcie ----------
def hexc(c):
    return str(c)


def effects(shp, shadow=True, glow=None):
    spPr = shp._element.spPr
    old = spPr.find(A + "effectLst")
    if old is not None:
        spPr.remove(old)
    eff = etree.SubElement(spPr, A + "effectLst")
    if glow:
        col, rad, alpha = glow
        g = etree.SubElement(eff, A + "glow", rad=str(int(rad * 12700)))
        c = etree.SubElement(g, A + "srgbClr", val=hexc(col))
        etree.SubElement(c, A + "alpha", val=str(alpha * 1000))
    if shadow:
        s = etree.SubElement(eff, A + "outerShdw", blurRad="457200", dist="114300", dir="5400000",
                             algn="t", rotWithShape="0")
        c = etree.SubElement(s, A + "srgbClr", val="0B2E36")
        etree.SubElement(c, A + "alpha", val="14000")


def alpha(shp, pct):
    clr = shp._element.spPr.find(A + "solidFill").find(A + "srgbClr")
    etree.SubElement(clr, A + "alpha", val=str(int(pct * 1000)))


def box(sl, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line=None, name=None, radius=0.1):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb, s.line.width = line[0], Pt(line[1])
    else:
        s.line.fill.background()
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if name:
        s.name = name
    effects(s, shadow=False)
    return s


def text(sl, x, y, w, h, t, size=18, color=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, italic=False, spacing=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.02)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, ln in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.space_after = Pt(spacing)
        r = p.add_run()
        r.text = ln
        f = r.font
        f.size, f.color.rgb, f.italic = Pt(size), color, italic
        f.name = FONT_B if bold else FONT
    return tb


def label(shp, t, size=14, color=WHITE, bold=True):
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = t
    r.font.size, r.font.color.rgb = Pt(size), color
    r.font.name = FONT_B if bold else FONT
    return shp


def crop(path, w, h, fx=0.5, fy=0.5, trim=None):
    """Oreže obrázok na pomer w:h (fx/fy = kam sa sústrediť)."""
    im = Image.open(path).convert("RGB")
    if trim:
        im = im.crop(trim)
    W, H = im.size
    r = w / h
    if W / H > r:
        nw = int(H * r)
        x0 = int((W - nw) * fx)
        im = im.crop((x0, 0, x0 + nw, H))
    else:
        nh = int(W / r)
        y0 = int((H - nh) * fy)
        im = im.crop((0, y0, W, y0 + nh))
    out = os.path.join(TEMP, f"{os.path.splitext(os.path.basename(path))[0]}_{w:.2f}x{h:.2f}.jpg")
    im.save(out, quality=92)
    return out


def pic(sl, path, x, y, w=None, h=None, rounded=True, radius=9000, shadow=True, name=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    p = sl.shapes.add_picture(path, Inches(x), Inches(y), **kw)
    if rounded:
        geom = p._element.spPr.find(A + "prstGeom")
        geom.set("prst", "roundRect")
        av = geom.find(A + "avLst")
        if av is None:
            av = etree.SubElement(geom, A + "avLst")
        etree.SubElement(av, A + "gd", name="adj", fmla=f"val {radius}")
    if shadow:
        effects(p, shadow=True)
    if name:
        p.name = name
    return p


def photo(sl, path, x, y, w, h, fx=0.5, fy=0.5, trim=None, radius=9000, name=None):
    return pic(sl, crop(path, w, h, fx, fy, trim), x, y, w, h, radius=radius, name=name)


def arrow(sl, x1, y1, x2, y2, color, width=2.5):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb, c.line.width = color, Pt(width)
    ln = c.line._get_or_add_ln()
    etree.SubElement(ln, A + "tailEnd", type="triangle", w="med", len="med")
    return c


def dot(sl, x, y, d, color, glow=True):
    s = box(sl, x, y, d, d, color, MSO_SHAPE.OVAL)
    if glow:
        effects(s, shadow=False, glow=(color, d * 72 * 0.6, 55))
    return s


# ---------- šablóna slajdu ----------
LX, LY, LW, LH = 0.55, 0.5, 6.3, 5.8          # ľavá karta (obrázok)
RX, RY, RW, RH = 7.1, 0.5, 5.68, 5.8           # pravá „sklenená“ karta


def slide(nav_i, mascot=(0.0, 0.0, 0), num=None):
    sl = prs.slides.add_slide(BLANK)
    pic(sl, os.path.join(G, "pozadie.jpg"), 0, 0, 13.333, 7.5, rounded=False, shadow=False, name="bg")
    morph(sl)
    # pravá karta
    card = box(sl, RX, RY, RW, RH, WHITE, name="!!card", radius=0.07)
    alpha(card, 78)
    effects(card, shadow=True)
    # navigácia dole
    bar = box(sl, 0.55, 6.6, 12.23, 0.62, INK, name="!!nav", radius=0.5)
    seg = 12.23 / len(NAV)
    pill = box(sl, 0.55 + nav_i * seg + 0.07, 6.67, seg - 0.14, 0.48, AQUA, name="!!navpill", radius=0.5)
    effects(pill, shadow=False, glow=(AQUA, 10, 45))
    for i, n in enumerate(NAV):
        text(sl, 0.55 + i * seg, 6.6, seg, 0.62, n, 12, WHITE if i == nav_i else RGBColor(0x9F, 0xBC, 0xBE),
             bold=(i == nav_i), align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    # svietiaca bodka v rohu karty
    gd = dot(sl, RX + RW - 0.62, RY + 0.42, 0.26, AQUA)
    gd.name = "!!dot"
    if num:
        text(sl, RX + RW - 1.3, RY + RH - 0.5, 0.9, 0.35, f"{num:02d} / 11", 10, MUTED, align=PP_ALIGN.RIGHT)
    return sl, gd


def heading(sl, kicker, title, size=34):
    k = text(sl, RX + 0.5, RY + 0.42, 4.2, 0.35, kicker.upper(), 11, AQUA_D, bold=True)
    t = text(sl, RX + 0.48, RY + 0.78, 4.8, 1.3, title, size, INK, bold=True)
    return k, t


def story(sl, line, rot=0, y=None):
    """Hovoriaca molekula O₂ – hlavná postava príbehu (Morph ju presúva medzi slajdmi)."""
    y = y if y is not None else RY + RH - 1.35
    m = pic(sl, os.path.join(G, "o2.png"), RX + 0.35, y - 0.05, w=1.25, rounded=False, shadow=False, name="!!o2")
    m.rotation = rot
    st = text(sl, RX + 1.7, y + 0.02, RW - 2.2, 0.85, line, 13.5, AQUA_D, italic=True, anchor=MSO_ANCHOR.MIDDLE)
    return m, st


def points(sl, items, y0=None, gap=0.62, size=17, w=4.75):
    y0 = y0 if y0 is not None else RY + 2.0
    out = []
    for i, it in enumerate(items):
        d = box(sl, RX + 0.52, y0 + i * gap + 0.13, 0.11, 0.11, AQUA, MSO_SHAPE.OVAL)
        t = text(sl, RX + 0.78, y0 + i * gap, w, gap, it, size, BODY)
        out.append((d, t))
    return out


def card_in(a, k, t, pts=(), st=None, mascot=None, gd=None, base=0):
    a.rise(k, base).rise(t, base + 120, 800)
    for i, (d, tx) in enumerate(pts):
        a.pop(d, base + 450 + i * 180, 350).rise(tx, base + 420 + i * 180)
    if st is not None:
        a.fade(st, base + 700 + len(pts) * 180, 700)
    if gd is not None:
        a.pulse(gd, base + 900, 1400, repeat="indefinite", scale=135)
    if mascot is not None:
        a.path(mascot, 0, -0.08, base + 300, 1600, repeat="indefinite", appear=False,
               pts=[(0, -0.08), (0, 0)])


# =====================================================================
# 1 · ÚVOD
# =====================================================================
s, gd = slide(0, num=1)
hero = pic(s, crop(os.path.join(G, "hero.jpg"), LW, LH), LX, LY, LW, LH, name="!!left")
big = pic(s, os.path.join(G, "o2.png"), LX + 1.0, LY + 1.4, w=4.3, rounded=False, shadow=False, name="!!o2")
k, t = heading(s, "Biológia · str. 26 – 27", "Dýchanie\nživočíchov", 44)
sub = text(s, RX + 0.5, RY + 2.75, 4.7, 1.2,
           "Som molekula kyslíka.\nPoď so mnou až do bunky.", 18, BODY)
a = Anim(s)
a.step("auto").fade(hero, 0, 900).pop(big, 400, 900)
a.rise(k, 600).rise(t, 750, 900).rise(sub, 1100, 900).pulse(gd, 1400, 1400, repeat="indefinite", scale=135)
a.path(big, 0, 0, 1400, 3000, repeat="indefinite", appear=False, pts=[(0, -0.18), (0, 0)])
a.build()

# =====================================================================
# 2 · PREČO DÝCHAME
# =====================================================================
s, gd = slide(0, num=2)
left = box(s, LX, LY, LW, LH, WHITE, name="!!left", radius=0.06)
effects(left)
cell = box(s, LX + 1.55, LY + 1.1, 3.2, 3.2, SOFT, MSO_SHAPE.OVAL, line=(AQUA, 2.5))
nuc = box(s, LX + 2.65, LY + 2.2, 1.0, 1.0, RGBColor(0xC6, 0xEA, 0xE1), MSO_SHAPE.OVAL)
cl = text(s, LX, LY + 4.45, LW, 0.4, "bunka", 13, MUTED, align=PP_ALIGN.CENTER)
o2m = pic(s, os.path.join(G, "o2.png"), LX + 0.2, LY + 0.25, w=1.3, rounded=False, shadow=False)
en = box(s, LX + 2.15, LY + 2.45, 2.0, 0.5, AQUA, radius=0.5)
label(en, "⚡ energia", 15)
effects(en, shadow=False, glow=(AQUA, 14, 50))
co2m = pic(s, os.path.join(G, "co2.png"), LX + 2.45, LY + 3.2, w=1.4, rounded=False, shadow=False)
k, t = heading(s, "Kapitola 1", "Prečo dýchame?")
pts = points(s, ["Prijímame kyslík (O₂)", "V bunke uvoľní z živín energiu",
                 "Vylučujeme oxid uhličitý (CO₂)"])
m, st = story(s, "„Bez kyslíka by bunka nemala energiu.“", rot=15)
a = Anim(s)
a.step("auto").pop(cell, 0, 700).pop(nuc, 300).fade(cl, 400)
card_in(a, k, t, (), None, None, gd, 200)
a.fade(m, 600).fade(st, 900)
a.step("click").rise(pts[0][0]).rise(pts[0][1])
a.path(o2m, 0, 0, 200, 1500, pts=[(1.0, 0.9), (2.0, 2.25)], vanish=True)
a.step("click").rise(pts[1][0]).rise(pts[1][1]).pop(en, 200, 600).pulse(en, 900, 700, repeat="3")
a.step("click").rise(pts[2][0]).rise(pts[2][1])
a.path(co2m, 0, 0, 200, 1700, pts=[(1.3, -1.5), (2.6, -3.0)])
a.build()

# =====================================================================
# 3 · DIFÚZIA
# =====================================================================
s, gd = slide(1, num=3)
left = box(s, LX, LY, LW, LH, WHITE, name="!!left", radius=0.06)
effects(left)
top = box(s, LX + 0.45, LY + 0.45, LW - 0.9, 1.9, SOFT, radius=0.12)
mem = box(s, LX + 0.45, LY + 2.5, LW - 0.9, 0.5, None, line=(CORAL, 2.25), radius=0.5)
mlab = text(s, LX + 0.45, LY + 2.5, LW - 0.9, 0.5, "membrána bunky", 12, CORAL,
            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
bot = box(s, LX + 0.45, LY + 3.15, LW - 0.9, 2.2, SOFT_C, radius=0.12)
tl = text(s, LX + 0.65, LY + 0.55, 3, 0.35, "vonku: veľa O₂", 12, AQUA_D, bold=True)
bl = text(s, LX + 0.65, LY + 4.9, 3, 0.35, "v bunke: málo O₂", 12, CORAL, bold=True)
import random
random.seed(7)
stat = [dot(s, LX + 0.8 + (i % 6) * 0.85 + random.random() * 0.25,
            LY + 1.05 + (i // 6) * 0.5 + random.random() * 0.15, 0.2, AQUA, glow=False) for i in range(12)]
movers = [dot(s, LX + 1.0 + i * 1.2, LY + 1.2, 0.24, AQUA) for i in range(4)]
k, t = heading(s, "Kapitola 2", "Difúzia")
p1 = text(s, RX + 0.5, RY + 2.0, 4.8, 1.3,
          "Plyny prenikajú z miesta s vyššou koncentráciou na miesto s nižšou.", 18, BODY)
p2 = text(s, RX + 0.5, RY + 3.25, 4.8, 0.9, "Cez cytoplazmatickú membránu.", 16, MUTED)
m, st = story(s, "„Idem tam, kde je ma menej.“", rot=-20)
a = Anim(s)
a.step("auto").fade(top, 0).fade(mem, 200).fade(mlab, 300).fade(bot, 400).fade(tl, 500).fade(bl, 600)
for i, d in enumerate(stat):
    a.pop(d, 600 + i * 50, 300)
card_in(a, k, t, (), st, None, gd, 300)
a.step("click").rise(p1)
for i, mv in enumerate(movers):
    a.path(mv, 0, 2.6 + (i % 2) * 0.5, 300 + i * 350, 1700)
a.step("click").rise(p2)
a.build()

# =====================================================================
# 4 · BEZSTAVOVCE
# =====================================================================
s, gd = slide(2, num=4)
cw = (LW - 0.3) / 3
imgs = [(os.path.join(HERE, "od_teba", "dazdovka.png"), 0.35, "povrch tela"),
        (os.path.join(HERE, "web", "larva.jpg"), 0.5, "žiabre"),
        (os.path.join(HERE, "web", "vzdusnice.jpg"), 0.4, "vzdušnice")]
strips, chips = [], []
for i, (pth, fx, lab) in enumerate(imgs):
    x = LX + i * (cw + 0.15)
    p = photo(s, pth, x, LY, cw, LH, fx=fx, radius=12000, name="!!left" if i == 0 else None)
    c = box(s, x + 0.2, LY + LH - 0.75, cw - 0.4, 0.48, WHITE, radius=0.5)
    alpha(c, 88)
    label(c, lab, 13, INK)
    strips.append(p)
    chips.append(c)
k, t = heading(s, "Kapitola 3", "Bezstavovce")
pts = points(s, ["Povrch tela – dážďovka, jednobunkovce",
                 "Žiabre – vodné bezstavovce",
                 "Vzdušnice – hmyz, rúrky vedú O₂ priamo k bunkám"], gap=0.85, size=16)
m, st = story(s, "„Do dážďovky vkĺznem rovno cez kožu.“", rot=-45)
a = Anim(s)
a.step("auto")
for i, (p, c) in enumerate(zip(strips, chips)):
    a.wipe(p, i * 250, 800, "up").pop(c, 600 + i * 250, 450)
card_in(a, k, t, pts, st, None, gd, 400)
a.build()

# =====================================================================
# 5 · RYBY
# =====================================================================
s, gd = slide(3, num=5)
left = box(s, LX, LY, LW, LH, WHITE, name="!!left", radius=0.06)
effects(left)
fish = pic(s, crop(os.path.join(HERE, "od_teba", "ryba.jpg"), 5.6, 3.9), LX + 0.35, LY + 0.3, 5.6, 3.9,
           shadow=False, radius=6000)
chips_f = []
for i, (n, col) in enumerate([("voda", SOFT), ("žiabre", RGBColor(0xC6, 0xEA, 0xE1)), ("krv", SOFT_C)]):
    c = box(s, LX + 0.45 + i * 2.0, LY + 4.55, 1.6, 0.6, col, radius=0.5)
    label(c, n, 14, INK)
    chips_f.append(c)
ar = [arrow(s, LX + 2.08 + i * 2.0, LY + 4.85, LX + 2.42 + i * 2.0, LY + 4.85, MUTED, 2) for i in range(2)]
o2f = dot(s, LX + 1.12, LY + 4.2, 0.26, AQUA)
co2f = dot(s, LX + 5.1, LY + 4.2, 0.26, CORAL)
bubs = [box(s, LX + 4.4 + (i % 2) * 0.5, LY + 3.4, 0.16 + (i % 3) * 0.07, 0.16 + (i % 3) * 0.07, WHITE,
            MSO_SHAPE.OVAL, line=(AQUA, 1.5)) for i in range(4)]
k, t = heading(s, "Kapitola 4", "Ryby dýchajú\nžiabrami")
pts = points(s, ["O₂ prechádza z vody do krvi", "Červené krvinky ho roznesú",
                 "CO₂ odchádza z krvi do vody"], y0=RY + 2.35)
m, st = story(s, "„Ponáram sa do vody a cez žiabre idem do krvi.“", rot=-90)
a = Anim(s)
a.step("auto").fade(fish, 0, 900)
for i, b in enumerate(bubs):
    a.path(b, 0.15 * (i % 2), -3.0, 500 + i * 650, 3000, repeat="indefinite", vanish=True)
for i, c in enumerate(chips_f):
    a.pop(c, 500 + i * 300, 450)
a.wipe(ar[0], 800, 300).wipe(ar[1], 1100, 300)
card_in(a, k, t, (), st, None, gd, 300)
a.step("click").rise(pts[0][0]).rise(pts[0][1]).path(o2f, 4.0, 0, 200, 1800)
a.step("click").rise(pts[1][0]).rise(pts[1][1]).pulse(chips_f[2], 200, 500, repeat="3")
a.step("click").rise(pts[2][0]).rise(pts[2][1]).path(co2f, -4.0, 0, 200, 1800)
a.build()

# =====================================================================
# 6 · SUCHOZEMSKÉ STAVOVCE
# =====================================================================
s, gd = slide(4, num=6)
horse = photo(s, os.path.join(HERE, "od_teba", "kon.jpg"), LX, LY, LW, LH, fx=0.3, name="!!left")
k, t = heading(s, "Kapitola 5", "Suchozemské\nstavovce")
pts = points(s, ["Kyslík berú zo vzduchu", "Vzduch ide dýchacími cestami do pľúc",
                 "Dýchanie riadi centrum v mozgu"], y0=RY + 2.35)
m, st = story(s, "„Teraz letím vzduchom, rovno do nosa.“", rot=-130)
a = Anim(s)
a.step("auto").fade(horse, 0, 900)
card_in(a, k, t, pts, st, None, gd, 300)
a.build()

# =====================================================================
# 7 · CESTA VZDUCHU
# =====================================================================
s, gd = slide(4, num=7)
lungs = photo(s, os.path.join(HERE, "od_teba", "pluca.jpg"), LX, LY, LW, LH, name="!!left")
k, t = heading(s, "Kapitola 5", "Cesta vzduchu")
steps = ["nosová dutina", "nosohltan", "hrtan", "priedušnica", "priedušky", "pľúca"]
chips_p = []
for i, n in enumerate(steps):
    last = i == len(steps) - 1
    c = box(s, RX + 1.05, RY + 1.6 + i * 0.46, 3.0, 0.38, AQUA if last else WHITE, radius=0.5,
            line=None if last else (LINE, 1))
    label(c, n, 13, WHITE if last else INK, bold=last)
    chips_p.append(c)
rail = box(s, RX + 0.72, RY + 1.75, 0.04, 2.35, LINE, MSO_SHAPE.RECTANGLE)
air = dot(s, RX + 0.6, RY + 1.65, 0.28, AQUA)
m, st = story(s, "„Ešte kúsok… a som v pľúcnom mechúriku!“", rot=-170)
a = Anim(s)
a.step("auto").fade(lungs, 0, 900).rise(k, 200).rise(t, 300).wipe(rail, 500, 700, "up").fade(st, 800)
a.pulse(gd, 900, 1400, repeat="indefinite", scale=135)
a.step("click").fade(air, 0, 300).path(air, 0, 2.3, 0, 3300, appear=False)
for i, c in enumerate(chips_p):
    a.slide_in(c, 100 + i * 560, 450)
a.pulse(chips_p[-1], 3500, 600, repeat="2")
a.build()

# =====================================================================
# 8 · TRIKY: KOŽA A VZDUŠNÉ VAKY
# =====================================================================
s, gd = slide(5, num=8)
hw = (LW - 0.2) / 2
frog = photo(s, os.path.join(HERE, "od_teba", "zaba.jpg"), LX, LY, hw, LH, fx=0.55, radius=11000, name="!!left")
bird = photo(s, os.path.join(HERE, "od_teba", "vtak.jpg"), LX + hw + 0.2, LY, hw, LH, fx=0.45, radius=11000)
c1 = box(s, LX + 0.2, LY + LH - 0.75, hw - 0.4, 0.48, WHITE, radius=0.5); alpha(c1, 88); label(c1, "kožné dýchanie", 13, INK)
c2 = box(s, LX + hw + 0.4, LY + LH - 0.75, hw - 0.4, 0.48, WHITE, radius=0.5); alpha(c2, 88); label(c2, "vzdušné vaky", 13, INK)
k, t = heading(s, "Kapitola 6", "Šikovné triky")
h1 = text(s, RX + 0.5, RY + 1.85, 4.8, 0.4, "Obojživelníky", 18, INK, bold=True)
b1 = text(s, RX + 0.5, RY + 2.25, 4.8, 0.7, "dýchajú aj kožou, v zime vydržia dlho pod vodou", 15, BODY)
h2 = text(s, RX + 0.5, RY + 3.05, 4.8, 0.4, "Vtáky", 18, INK, bold=True)
b2 = text(s, RX + 0.5, RY + 3.45, 4.8, 0.7, "vzdušné vaky: zásoba vzduchu, ľahšie telo, chladenie", 15, BODY)
m, st = story(s, "„Do žaby sa dostanem aj cez kožu!“", rot=-200)
a = Anim(s)
a.step("auto").slide_in(frog, 0, 800, "left").pop(c1, 600)
card_in(a, k, t, (), st, None, gd, 200)
a.rise(h1, 500).rise(b1, 650)
a.step("click").slide_in(bird, 0, 800, "right").pop(c2, 500).rise(h2, 300).rise(b2, 450)
a.build()

# =====================================================================
# 9 · VONKAJŠIE A VNÚTORNÉ DÝCHANIE
# =====================================================================
s, gd = slide(6, num=9)
left = box(s, LX, LY, LW, LH, WHITE, name="!!left", radius=0.06)
effects(left)
nodes = []
for i, (n, col) in enumerate([("vzduch", SOFT), ("krv", SOFT_C), ("bunka", RGBColor(0xC6, 0xEA, 0xE1))]):
    c = box(s, LX + 0.5 + i * 1.95, LY + 0.9, 1.5, 1.5, col, MSO_SHAPE.OVAL)
    label(c, n, 16, INK)
    nodes.append(c)
arw = [arrow(s, LX + 2.05 + i * 1.95, LY + 1.65, LX + 2.4 + i * 1.95, LY + 1.65, INK, 2) for i in range(2)]
e1 = box(s, LX + 0.4, LY + 2.95, 2.65, 2.5, SOFT, radius=0.1)
e1t = text(s, LX + 0.6, LY + 3.1, 2.3, 2.2, ["Vonkajšie", "v pľúcnych mechúrikoch", "vzduch ⇄ krv"], 14, BODY, spacing=4)
e2 = box(s, LX + 3.25, LY + 2.95, 2.65, 2.5, RGBColor(0xDC, 0xF2, 0xEC), radius=0.1)
e2t = text(s, LX + 3.45, LY + 3.1, 2.3, 2.2, ["Vnútorné", "v tkanivách", "krv ⇄ bunky → energia"], 14, BODY, spacing=4)
for tb in (e1t, e2t):
    r = tb.text_frame.paragraphs[0].runs[0]
    r.font.name, r.font.size, r.font.color.rgb = FONT_B, Pt(18), INK
trav = dot(s, LX + 1.11, LY + 0.5, 0.28, AQUA)
back = dot(s, LX + 5.01, LY + 0.5, 0.28, CORAL)
k, t = heading(s, "Kapitola 7", "Vonkajšie\na vnútorné")
pts = points(s, ["Vonkajšie: výmena medzi vzduchom a krvou", "Vnútorné: výmena medzi krvou a bunkami",
                 "CO₂ ide späť do pľúc a von"], y0=RY + 2.35, gap=0.8, size=16)
m, st = story(s, "„Cieľ! Som v bunke a mením sa na energiu.“", rot=-240)
a = Anim(s)
a.step("auto")
for i, n in enumerate(nodes):
    a.pop(n, i * 300, 500)
a.wipe(arw[0], 400, 300).wipe(arw[1], 700, 300)
card_in(a, k, t, (), st, None, gd, 200)
a.step("click").rise(e1).rise(e1t, 200).rise(pts[0][0]).rise(pts[0][1])
a.path(trav, 1.95, 0, 300, 1300)
a.step("click").rise(e2).rise(e2t, 200).rise(pts[1][0]).rise(pts[1][1])
a.path(trav, 1.95, 0, 300, 1300, appear=False).pulse(nodes[2], 1500, 500, repeat="2")
a.step("click").rise(pts[2][0]).rise(pts[2][1]).path(back, -3.9, 0, 200, 2000)
a.build()

# =====================================================================
# 10 · ZAUJÍMAVOSTI
# =====================================================================
s, gd = slide(7, num=10)
dolph = photo(s, os.path.join(HERE, "od_teba", "delfin.jpg"), LX, LY, LW, 3.0, fx=0.45, fy=0.3, name="!!left")
dl = box(s, LX + 0.25, LY + 2.35, 3.6, 0.45, WHITE, radius=0.5); alpha(dl, 88)
label(dl, "delfíny dýchajú pľúcami", 13, INK)
panel = box(s, LX, LY + 3.2, LW, 2.6, WHITE, radius=0.08)
effects(panel)
ptitle = text(s, LX + 0.35, LY + 3.35, 4, 0.4, "Zloženie vzduchu", 14, MUTED, bold=True)
a = Anim(s)
a.step("auto").fade(dolph, 0, 900).pop(dl, 500).rise(panel, 200).fade(ptitle, 500)
for i, (n, v, col, val) in enumerate([("dusík", 78, MUTED, "78 %"), ("kyslík", 21, AQUA, "21 %"),
                                      ("CO₂", 0.4, CORAL, "0,03 %")]):
    y = LY + 3.85 + i * 0.6
    nl = text(s, LX + 0.35, y, 1.0, 0.4, n, 14, INK, anchor=MSO_ANCHOR.MIDDLE)
    tr = box(s, LX + 1.35, y + 0.1, 3.7, 0.22, LINE, radius=0.5)
    br = box(s, LX + 1.35, y + 0.1, max(0.12, 3.7 * v / 78), 0.22, col, radius=0.5)
    if col == AQUA:
        effects(br, shadow=False, glow=(AQUA, 8, 45))
    vl = text(s, LX + 5.15, y, 1.0, 0.4, val, 14, col if col != MUTED else INK, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    d = 700 + i * 400
    a.fade(nl, d).fade(tr, d).wipe(br, d + 100, 1100, "left").pop(vl, d + 900, 400)
k, t = heading(s, "Kapitola 8", "Vedel si, že…")
pts = points(s, ["Delfíny a veľryby musia chodiť na hladinu dýchať",
                 "Dážďovky dýchajú pôdny vzduch",
                 "Vo vzduchu je len 21 % kyslíka"], y0=RY + 1.95, gap=0.85, size=16)
m, st = story(s, "„Nás kyslíkov je vo vzduchu asi pätina.“", rot=-300)
card_in(a, k, t, (), st, None, gd, 400)
for d_, tx in pts:
    a.step("click").pop(d_, 0, 350).rise(tx, 0)
a.build()

# =====================================================================
# 11 · ZHRNUTIE
# =====================================================================
s, gd = slide(7, num=11)
hero = pic(s, crop(os.path.join(G, "hero.jpg"), LW, LH, fx=0.8), LX, LY, LW, LH, name="!!left")
co2b = pic(s, os.path.join(G, "co2.png"), LX + 1.2, LY + 3.2, w=3.8, rounded=False, shadow=False)
k, t = heading(s, "Zhrnutie", "Každý dýcha\npo svojom")
names = ["povrch tela", "žiabre", "vzdušnice", "pľúca", "koža", "vzdušné vaky"]
chs = []
for i, n in enumerate(names):
    c = box(s, RX + 0.5 + (i % 2) * 2.4, RY + 2.25 + (i // 2) * 0.65, 2.2, 0.5,
            AQUA if i % 3 == 0 else (INK if i % 3 == 1 else CORAL), radius=0.5)
    label(c, n, 13)
    chs.append(c)
m = pic(s, os.path.join(G, "o2.png"), LX + 1.3, LY + 0.6, w=3.6, rounded=False, shadow=False, name="!!o2")
m.rotation = -360
thx = text(s, RX + 0.5, RY + 4.45, 4.8, 0.6, "Ďakujem za pozornosť!", 22, INK, bold=True)
a = Anim(s)
a.step("auto").fade(hero, 0, 800).pop(co2b, 600, 800)
a.path(m, 0, 0, 1200, 3000, repeat="indefinite", appear=False, pts=[(0, -0.15), (0, 0)])
a.rise(k, 300).rise(t, 450, 800).pulse(gd, 900, 1400, repeat="indefinite", scale=135)
for i, c in enumerate(chs):
    a.pop(c, 800 + i * 150, 450)
a.step("click").rise(thx)
for i, c in enumerate(chs):
    a.pulse(c, 300 + i * 120, 500, scale=108)
a.build()

out = os.path.join(HERE, "Dychanie_zivocichov.pptx")
prs.save(out)
print("Uložené:", out)
