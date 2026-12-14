"""Prezentácia „Dýchanie živočíchov“ (učebnica str. 26–27) – 8 slajdov.

Štýl: tmavé pozadie so žiarou za obrázkom (farba podľa témy slajdu),
biely text, nadpisy Georgia, text Segoe UI. Úvod: fotky sa zjavia okolo
nadpisu, Morph ich prenesie na ich slajd a plynulo zmení farbu žiary.
Na klik sa na fotkách ukážu popisky. Na konci krátky test.

Spustenie:  python3 vytvor_grafiku.py && python3 vytvor_prezentaciu.py
"""
import os
import sys
import numpy as np
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from lxml import etree
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animacie import Anim, morph  # noqa: E402

G = os.path.join(HERE, "grafika")
TEMP = os.path.join(G, "_orez")
os.makedirs(TEMP, exist_ok=True)
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

W, H = 13.333, 7.5
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BODY = RGBColor(0xC9, 0xCD, 0xD3)
GREY = RGBColor(0x86, 0x8C, 0x96)
BLACK = RGBColor(0x0A, 0x0A, 0x0A)
ACCENT = RGBColor(0x4F, 0xD8, 0xBE)
SERIF, SANS, SANS_B = "Georgia", "Segoe UI", "Segoe UI Semibold"

FOTO = {
    "kon": os.path.join(HERE, "od_teba", "kon.jpg"),
    "dazdovka": os.path.join(HERE, "od_teba", "dazdovka.png"),
    "larva": os.path.join(HERE, "web", "larva.jpg"),
    "ryba": os.path.join(HERE, "od_teba", "ryba.jpg"),
    "pluca": os.path.join(HERE, "od_teba", "pluca.jpg"),
    "zaba": os.path.join(HERE, "od_teba", "zaba.jpg"),
    "vtak": os.path.join(HERE, "od_teba", "vtak.jpg"),
    "delfin": os.path.join(HERE, "od_teba", "delfin.jpg"),
}
IW = 5.6                     # šírka obrázkového stĺpca
PAIR, SINGLE = IW / 2.75, IW / 5.75
ASPECT = {"kon": 1.5, "dazdovka": PAIR, "larva": PAIR, "ryba": 515 / 388,
          "pluca": SINGLE, "zaba": PAIR, "vtak": PAIR, "delfin": SINGLE}
FOCUS = {"kon": (0.3, 0.5), "dazdovka": (0.5, 0.55), "larva": (0.5, 0.45), "pluca": (0.5, 0.5),
         "zaba": (0.5, 0.3), "vtak": (0.5, 0.45), "delfin": (0.45, 0.5), "ryba": (0.5, 0.5)}

TITLE = "Dýchanie živočíchov"
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]


# ---------- pozadie so žiarou ----------
def glow_bg(name, cx, cy, color, strength=0.55, second=None):
    """Tmavé pozadie, mäkká radiálna žiara v bode (cx, cy) – v zlomkoch slajdu."""
    out = os.path.join(G, f"bg_{name}.jpg")
    w, h = 1920, 1080
    y, x = np.mgrid[0:h, 0:w].astype(float)
    base = np.array([13, 14, 17.])
    top = np.array([22, 23, 28.])
    t = y / h
    img = base * t[..., None] + top * (1 - t[..., None])

    def blob(px, py, col, s, rad):
        d = np.sqrt(((x - px * w) / (w * rad)) ** 2 + ((y - py * h) / (h * rad * 1.25)) ** 2)
        g = np.exp(-d ** 2 * 2.2) * s
        return np.array(col, float)[None, None, :] * g[..., None]

    img = img + blob(cx, cy, color, strength, 0.42) + blob(cx, cy + 0.08, color, strength * 0.5, 0.75)
    if second:
        img = img + blob(*second[:2], second[2], second[3], 0.35)
    # jemná vigneta
    v = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    img = img * (1 - 0.25 * np.clip(v - 0.6, 0, 1))[..., None]
    # zrno, aby žiara nebola pruhovaná
    img = img + np.random.default_rng(1).normal(0, 1.6, img.shape)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(out, quality=93)
    return out


def bg(sl, path):
    p = sl.shapes.add_picture(path, 0, 0, Inches(W), Inches(H))
    p.name = "!!bg"
    return p


# ---------- fotky ----------
_crops = {}


def cutout_white(im):
    """Biele pozadie → priehľadné (pre rybu na tmavom pozadí)."""
    a = np.asarray(im.convert("RGB")).astype(float)
    dist = 255 * 3 - a.sum(axis=2)
    alpha = np.clip((dist - 18) / 70, 0, 1) * 255
    al = Image.fromarray(alpha.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = im.convert("RGBA")
    rgba.putalpha(al)
    return rgba


def cropped(key):
    if key in _crops:
        return _crops[key]
    im = Image.open(FOTO[key]).convert("RGB")
    iw, ih = im.size
    r = ASPECT[key]
    fx, fy = FOCUS[key]
    cw, ch = (ih * r, ih) if iw / ih > r else (iw, iw / r)
    x0, y0 = (iw - cw) * fx, (ih - ch) * fy
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    if key == "ryba":
        out = os.path.join(TEMP, f"{key}.png")
        cutout_white(im).save(out)
    else:
        out = os.path.join(TEMP, f"{key}.jpg")
        im.save(out, quality=92)
    _crops[key] = (out, (x0 / iw, y0 / ih, cw / iw, ch / ih))
    return _crops[key]


def photo(sl, key, x, y, w):
    path, (x0, y0, cw, ch) = cropped(key)
    h = w / ASPECT[key]
    p = sl.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    p.name = "!!foto_" + key
    if key != "ryba":
        geom = p._element.spPr.find(A + "prstGeom")
        geom.set("prst", "roundRect")
        av = geom.find(A + "avLst")
        if av is None:
            av = etree.SubElement(geom, A + "avLst")
        etree.SubElement(av, A + "gd", name="adj", fmla="val 5000")
        eff = etree.SubElement(p._element.spPr, A + "effectLst")
        sh = etree.SubElement(eff, A + "outerShdw", blurRad="508000", dist="152400", dir="5400000",
                              algn="t", rotWithShape="0")
        c = etree.SubElement(sh, A + "srgbClr", val="000000")
        etree.SubElement(c, A + "alpha", val="55000")

    def at(fx, fy):
        return x + (fx - x0) / cw * w, y + (fy - y0) / ch * h

    return p, at


# ---------- text ----------
def text(sl, x, y, w, h, t, size=16, color=BODY, font=SANS, align=PP_ALIGN.LEFT, spacing=None,
         name=None, line=1.15, after=0):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, ln in enumerate(t if isinstance(t, list) else [t]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(after)
        r = p.add_run()
        r.text = ln
        r.font.size, r.font.color.rgb, r.font.name = Pt(size), color, font
        if spacing:
            r._r.get_or_add_rPr().set("spc", str(spacing))
    if name:
        tb.name = name
    return tb


def points(sl, x, y, w, items, size=14):
    """Odrážky: (zvýraznené slovo, zvyšok vety). Každá odrážka = samostatný riadok."""
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(3.6))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, (lead, rest) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.18
        p.space_after = Pt(9)
        r = p.add_run()
        r.text = lead
        r.font.size, r.font.color.rgb, r.font.name = Pt(size), WHITE, SANS_B
        r = p.add_run()
        r.text = rest
        r.font.size, r.font.color.rgb, r.font.name = Pt(size), BODY, SANS
    tb.name = "!!body"
    return tb


def kicker(sl, x, y, t, w=6, align=PP_ALIGN.LEFT, color=None):
    return text(sl, x, y, w, 0.3, t.upper(), 10.5, color or ACCENT, SANS_B, align=align, spacing=260,
                name="!!kicker")


def title(sl, x, y, t, size=36, w=6.2, align=PP_ALIGN.LEFT):
    n = t.count("\n") + 1
    return text(sl, x, y, w, size / 72 * 1.12 * n + 0.1, t.split("\n"), size, WHITE, SERIF, align=align,
                name="!!title", line=1.0)


def _label(sl, x, y, w, h, t, fill, color, size=11.5, border=None):
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.5
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if border:
        s.line.color.rgb, s.line.width = border, Pt(1)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = False
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = t
    r.font.size, r.font.color.rgb, r.font.name = Pt(size), color, SANS_B
    return s


def pill(sl, x, y, t, w=None):
    s = _label(sl, x, y, w or (0.55 + len(t) * 0.092), 0.46, t, WHITE, BLACK, 12)
    s.name = "!!pill"
    return s


def callout(sl, px, py, lx, ly, t, w=None):
    """Popisok na fotke: bodka, čiara, biely štítok (lx, ly = bližšia hrana štítka)."""
    w = w or (0.4 + len(t) * 0.086)
    ln = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(px), Inches(py), Inches(lx), Inches(ly))
    ln.line.color.rgb, ln.line.width = WHITE, Pt(1.5)
    d = 0.17
    dot = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(px - d / 2), Inches(py - d / 2), Inches(d), Inches(d))
    dot.fill.solid()
    dot.fill.fore_color.rgb = BLACK
    dot.line.color.rgb, dot.line.width = WHITE, Pt(2)
    dot.shadow.inherit = False
    lab = _label(sl, lx - w if lx < px else lx, ly - 0.19, w, 0.38, t, WHITE, BLACK)
    return [ln, dot, lab]


def fact(sl, x, y, w, head, body):
    """Malý rámček „Vedel si?“ – fakt z učebnice."""
    box = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.95))
    box.adjustments[0] = 0.18
    box.fill.solid()
    box.fill.fore_color.rgb = WHITE
    clr = box._element.spPr.find(A + "solidFill").find(A + "srgbClr")
    etree.SubElement(clr, A + "alpha", val="7000")
    box.line.color.rgb, box.line.width = RGBColor(0x3A, 0x3D, 0x44), Pt(0.75)
    box.shadow.inherit = False
    h = text(sl, x + 0.25, y + 0.14, w - 0.5, 0.3, head.upper(), 9.5, ACCENT, SANS_B, spacing=220)
    b = text(sl, x + 0.25, y + 0.4, w - 0.5, 0.5, body, 12, BODY, SANS)
    return [box, h, b]


def new_slide(num, bg_path):
    sl = prs.slides.add_slide(BLANK)
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = RGBColor(13, 14, 17)
    bg(sl, bg_path)
    morph(sl, 1500)
    if num:
        text(sl, W - 1.6, 0.45, 1.0, 0.3, f"{num:02d} / 08", 10, GREY, SANS, align=PP_ALIGN.RIGHT, name="!!num")
    return sl


def reveal(a, items, base=300, step=130):
    for i, it in enumerate(items):
        if isinstance(it, list):
            for sh in it:
                a.rise(sh, base + i * step, 900, 0.03)
        else:
            a.rise(it, base + i * step, 900, 0.03)


TX, TW = 6.75, 5.95          # pravý textový stĺpec
IX, IY = 0.6, 0.85           # obrazový stĺpec

# farby žiary
TEAL, GREEN, RED, BLUE, PINK, AQUA = (40, 190, 160), (110, 170, 60), (230, 70, 50), (40, 120, 230), \
    (225, 80, 120), (30, 170, 210)

# =====================================================================
# 1 · ÚVOD
# =====================================================================
sl = new_slide(None, glow_bg("uvod", 0.5, 0.5, TEAL, 0.5, (0.5, 0.55, (200, 60, 70), 0.18)))
k = kicker(sl, 0, 2.95, "Biológia  ·  str. 26 – 27", w=W, align=PP_ALIGN.CENTER)
t = title(sl, 0, 3.28, "Dýchanie živočíchov", 52, w=W, align=PP_ALIGN.CENTER)
sub = text(sl, 0, 4.3, W, 0.4, "Ako sa kyslík dostane z prostredia až do bunky", 15, BODY, SANS,
           align=PP_ALIGN.CENTER)
collage = [("kon", 0.6, 0.55, 2.4), ("dazdovka", 3.55, 0.45, 2.5), ("larva", 7.3, 0.7, 2.4),
           ("pluca", 10.5, 0.45, 1.9), ("ryba", 0.8, 4.95, 2.3), ("zaba", 3.9, 5.85, 2.5),
           ("vtak", 7.0, 5.6, 2.7), ("delfin", 10.6, 4.6, 1.9)]
a = Anim(sl)
a.step("auto").fade(k, 0, 900).rise(t, 150, 1100, 0.03).fade(sub, 500, 1000)
for i, (key, x, y, w) in enumerate(collage):
    p, _ = photo(sl, key, x, y, w)
    a.pop(p, 900 + i * 130, 900)
a.build()

# =====================================================================
# 2 · PREČO DÝCHAME
# =====================================================================
sl = new_slide(2, glow_bg("plyny", 0.24, 0.5, TEAL, 0.6, (0.24, 0.8, (230, 90, 60), 0.25)))
o2 = sl.shapes.add_picture(os.path.join(G, "o2.png"), Inches(1.6), Inches(0.9), Inches(3.3))
o2.name = "!!o2"
l1 = text(sl, 1.05, 3.05, 4.4, 0.6, ["kyslík  O₂", "prijímajú ho z prostredia"], 13, BODY, SANS,
          align=PP_ALIGN.CENTER, line=1.05)
co2 = sl.shapes.add_picture(os.path.join(G, "co2.png"), Inches(1.2), Inches(4.0), Inches(4.1))
co2.name = "!!co2"
l2 = text(sl, 1.05, 6.05, 4.4, 0.6, ["oxid uhličitý  CO₂", "vylučujú ho do prostredia"], 13, BODY, SANS,
          align=PP_ALIGN.CENTER, line=1.05)
k = kicker(sl, TX, 0.95, "Dýchacie plyny")
t = title(sl, TX, 1.25, "Prečo dýchame?")
b = points(sl, TX, 2.15, TW, [
    ("Dýchacie plyny – ", "pri dýchaní živočíchy získavajú kyslík a vylučujú oxid uhličitý."),
    ("Kyslík ", "je v bunkách potrebný pri rozklade organických látok (živín), pričom sa uvoľňuje energia."),
    ("Oxid uhličitý ", "vzniká pri rozklade organických látok – živočíchy sa ho zbavujú vydychovaním."),
    ("Difúzia – ", "plyny prenikajú cez cytoplazmatickú membránu z miesta s vyššou koncentráciou "
                   "na miesto s nižšou."),
    ("Krv ", "a iné telové tekutiny roznesú kyslík do všetkých tkanív a buniek."),
])
pl = pill(sl, TX, 6.45, "nedostatok kyslíka v prostredí ohrozuje život")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.fade(o2, 200, 900).fade(l1, 500, 800).fade(co2, 400, 900).fade(l2, 700, 800)
a.build()

# =====================================================================
# 3 · BEZSTAVOVCE
# =====================================================================
sl = new_slide(3, glow_bg("bezstavovce", 0.25, 0.5, GREEN, 0.5))
p1, at1 = photo(sl, "dazdovka", IX, IY, IW)
p2, at2 = photo(sl, "larva", IX, IY + 2.95, IW)
k = kicker(sl, TX, 0.95, "Bezstavovce")
t = title(sl, TX, 1.25, "Povrch tela, žiabre\na vzdušnice", 34)
b = points(sl, TX, 2.65, TW, [
    ("Povrch tela – ", "jednobunkovce a drobné živočíchy (nezmar, dážďovka, drobné článkonožce)."),
    ("Žiabre – ", "vodné bezstavovce. Majú jednoduchšiu stavbu ako pri rybách; sú vonkajšie "
                  "(obrúčkavce) alebo vnútorné útvary pokožky."),
    ("Vzdušnice – ", "hmyz. Rozvetvené rúrky prechádzajú celým telom, vyúsťujú na povrch otvorom "
                     "a kyslík privádzajú priamo k bunkám."),
])
f = fact(sl, TX, 5.55, TW, "Vedel si?", "V pôde je pôdny vzduch – je veľmi dôležitý pre dýchanie dážďoviek.")
px, py = at1(0.5, 0.48)
c1 = callout(sl, px, py, px + 0.9, IY + 0.45, "povrch tela")
px, py = at2(0.555, 0.47)
c2 = callout(sl, px, py, px + 0.95, py - 0.6, "vonkajšie žiabre")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, f])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 4 · RYBY
# =====================================================================
sl = new_slide(4, glow_bg("ryby", 0.25, 0.5, RED, 0.55))
p, at = photo(sl, "ryba", IX, 1.55, IW)
k = kicker(sl, TX, 0.95, "Vodné stavovce")
t = title(sl, TX, 1.25, "Ryby dýchajú žiabrami")
b = points(sl, TX, 2.15, TW, [
    ("Ryby a larvy obojživelníkov ", "prijímajú kyslík z vody."),
    ("Žiabre ", "sú prekrvené – kyslík nimi preniká z vody do krvi."),
    ("Červené krvinky ", "prenášajú kyslík do všetkých telesných tkanív."),
    ("Oxid uhličitý ", "preniká opačne – z krvi do vody cez žiabre."),
    ("Spôsob dýchania ", "stavovcov závisí od spôsobu života a telesnej aktivity."),
])
pl = pill(sl, TX, 6.45, "dýchanie riadi centrum dýchania v mozgu")
gx, gy = at(0.27, 0.46)
c = callout(sl, gx, gy, gx + 0.4, 1.15, "žiabre – kyslík ide z vody do krvi", w=3.25)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 5 · PĽÚCA
# =====================================================================
sl = new_slide(5, glow_bg("pluca", 0.25, 0.5, BLUE, 0.55, (0.25, 0.55, PINK, 0.2)))
p, at = photo(sl, "pluca", IX, IY, IW)
k = kicker(sl, TX, 0.95, "Suchozemské stavovce")
t = title(sl, TX, 1.25, "Vzduch putuje do pľúc")
b = points(sl, TX, 2.15, TW, [
    ("Kyslík zo vzduchu ", "prijímajú cez dýchacie cesty do pľúc."),
    ("Pri nádychu ", "ide vzduch do nosovej dutiny a postupuje cez nosohltan, hrtan, priedušnicu "
                     "a priedušky do pľúc."),
    ("Obojživelníky ", "majú pľúca hladké (mloky) a málo zriasené (žaby)."),
    ("Plazy, vtáky a cicavce ", "majú pľúca bohato zriasené."),
])
pl = pill(sl, TX, 6.45, "nosová dutina → hrtan → priedušnica → pľúca")
cs = []
for (fx, fy, side, lab) in [(0.5, 0.11, "r", "hrtan"), (0.5, 0.27, "l", "priedušnica"),
                            (0.57, 0.53, "r", "priedušky"), (0.33, 0.66, "l", "pľúca")]:
    px, py = at(fx, fy)
    w = 0.4 + len(lab) * 0.086
    cs += callout(sl, px, py, IX + IW - 0.25 - w if side == "r" else IX + 0.25 + w, py - 0.3, lab, w=w)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for i, sh in enumerate(cs):
    a.fade(sh, (i // 3) * 220, 600)
a.build()

# =====================================================================
# 6 · OBOJŽIVELNÍKY A VTÁKY
# =====================================================================
sl = new_slide(6, glow_bg("triky", 0.25, 0.5, GREEN, 0.45, (0.2, 0.75, AQUA, 0.3)))
p1, at1 = photo(sl, "zaba", IX, IY, IW)
p2, at2 = photo(sl, "vtak", IX, IY + 2.95, IW)
k = kicker(sl, TX, 0.95, "Obojživelníky a vtáky")
t = title(sl, TX, 1.25, "Koža a vzdušné vaky")
b = points(sl, TX, 2.15, TW, [
    ("Kožné dýchanie – ", "obojživelníky prijímajú kyslík aj kožou, zväčšuje sa tak príjem kyslíka."),
    ("Larvy obojživelníkov ", "majú žiabre."),
    ("Vzdušné vaky – ", "vtáky ich majú ako zásobárne vzduchu pri lietaní."),
    ("Okrem toho ", "nadľahčujú telo vtáka pri lete a zúčastňujú sa na termoregulácii."),
])
f = fact(sl, TX, 5.55, TW, "Vedel si?", "V zime vydržia obojživelníky dlhšie pod vodou – kyslík "
                                        "prijímajú z vody povrchom tela.")
px, py = at1(0.62, 0.42)
c1 = callout(sl, px, py, px - 0.9, py + 0.7, "koža – dýcha ňou")
px, py = at2(0.47, 0.57)
c2 = callout(sl, px, py, px - 0.3, py + 0.7, "vnútri: vzdušné vaky", w=2.05)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, f])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 7 · VONKAJŠIE A VNÚTORNÉ DÝCHANIE
# =====================================================================
sl = new_slide(7, glow_bg("vymena", 0.25, 0.5, AQUA, 0.55))
p, at = photo(sl, "delfin", IX, IY, IW)
k = kicker(sl, TX, 0.95, "Podľa miesta výmeny")
t = title(sl, TX, 1.25, "Vonkajšie a vnútorné")
b = points(sl, TX, 2.15, TW, [
    ("Vonkajšie dýchanie – ", "výmena plynov v pľúcnych mechúrikoch medzi vzduchom a krvou. "
                              "Mechúriky sú obalené krvnými vlásočnicami."),
    ("Vnútorné dýchanie – ", "výmena plynov medzi krvou a bunkami. Kyslík prechádza z krvi "
                             "do buniek, tie ho využijú na rozklad organických látok."),
    ("Energia ", "sa uvoľňuje pri rozklade; vzniká aj oxid uhličitý, ktorý ide z buniek do krvi a s ňou do pľúc."),
], 13.5)
nl = text(sl, TX, 5.45, 5, 0.3, "VO VZDUCHU JE", 9.5, ACCENT, SANS_B, spacing=220)
nums = []
for i, (n, l) in enumerate([("21 %", "kyslíka"), ("78 %", "dusíka"), ("0,03 %", "oxidu uhličitého")]):
    nums.append(text(sl, TX + i * 1.95, 5.75, 1.9, 0.55, n, 26, WHITE, SERIF))
    nums.append(text(sl, TX + i * 1.95, 6.3, 1.9, 0.3, l, 11, GREY, SANS))
cap = callout(sl, *at(0.6, 0.38), IX + 0.25 + 2.3, IY + 0.5, "delfíny dýchajú pľúcami", w=2.3)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b])
a.step("click").fade(nl, 0, 600)
for i, n in enumerate(nums):
    a.rise(n, 100 + (i // 2) * 150, 800, 0.03)
for sh in cap:
    a.fade(sh, 300, 600)
a.build()

# =====================================================================
# 8 · KRÁTKY TEST
# =====================================================================
sl = new_slide(8, glow_bg("test", 0.5, 0.15, TEAL, 0.45))
k = kicker(sl, 0, 0.7, "Over si, čo vieš", w=W, align=PP_ALIGN.CENTER)
t = title(sl, 0, 1.0, "Krátky test", 44, w=W, align=PP_ALIGN.CENTER)
qs = [
    ("Ako sa nazývajú plyny, ktoré živočíchy prijímajú a vylučujú?", "dýchacie plyny – kyslík a oxid uhličitý"),
    ("Na čo potrebujú bunky kyslík?", "na rozklad organických látok (živín) – uvoľňuje sa energia"),
    ("Akým spôsobom dýcha dážďovka?", "povrchom tela"),
    ("Ako sa nazývajú dýchacie orgány hmyzu?", "vzdušnice"),
    ("Čo majú vtáky ako zásobáreň vzduchu pri lietaní?", "vzdušné vaky"),
    ("Kde prebieha vonkajšie dýchanie?", "v pľúcnych mechúrikoch – medzi vzduchom a krvou"),
]
a = Anim(sl)
a.step("auto").fade(k, 0, 800).rise(t, 150, 1000, 0.03)
answers = []
for i, (q, ans) in enumerate(qs):
    y = 2.05 + i * 0.83
    n = text(sl, 2.3, y, 0.6, 0.4, f"{i + 1}.", 19, ACCENT, SERIF)
    qt = text(sl, 2.9, y, 8.4, 0.4, q, 16, WHITE, SANS)
    answers.append(text(sl, 2.9, y + 0.38, 8.4, 0.35, "→ " + ans, 13, ACCENT, SANS))
    a.rise(n, 600 + i * 110, 800, 0.03).rise(qt, 600 + i * 110, 800, 0.03)
a.step("click")
for i, ans in enumerate(answers):
    a.rise(ans, i * 120, 700, 0.02)
a.build()

out = os.path.join(HERE, "Dychanie_zivocichov.pptx")
import datetime as _dt
cp = prs.core_properties
cp.author = cp.last_modified_by = cp.comments = cp.keywords = cp.subject = cp.category = ""
cp.title = TITLE
cp.revision = 1
cp.created = cp.modified = _dt.datetime.now()
prs.save(out)
print("Uložené:", out)
