"""Prezentácia „Regulácia tela živočíchov“ (učebnica str. 32–33) – 8 slajdov.

Rovnaký štýl ako „Dýchanie živočíchov“: tmavé pozadie so žiarou za obrázkom,
biely text, nadpisy Georgia, text Segoe UI, plynulý Morph medzi slajdmi.
Na klik sa na fotkách ukážu popisky. Na konci jednoduchý test –
jedným klikom sa ukážu všetky odpovede.

Fotky: Wikimedia Commons (zoznam a licencie v README.md).
Spustenie:  python3 vytvor_regulacia.py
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

WEB = os.path.join(HERE, "web")
FOTO = {k: os.path.join(WEB, k + ".jpg") for k in
        ["mravce", "jelen", "slimak", "nezmar", "ploskula", "pes", "ryby", "vcely", "jez", "vycvik"]}
IW = 5.6                     # šírka obrázkového stĺpca
PAIR, SINGLE = IW / 2.75, IW / 5.75
ASPECT = {"mravce": PAIR, "jelen": PAIR, "slimak": PAIR, "nezmar": PAIR, "ploskula": PAIR,
          "pes": 1.4, "ryby": PAIR, "vcely": 1.3, "jez": PAIR, "vycvik": PAIR}
FOCUS = {"mravce": (0.5, 0.55), "jelen": (0.4, 0.9), "slimak": (0.5, 0.75), "nezmar": (0.5, 0.5),
         "ploskula": (0.5, 0.5), "pes": (0.5, 0.5), "ryby": (0.5, 0.5), "vcely": (0.5, 0.5),
         "jez": (0.5, 0.55), "vycvik": (0.5, 0.45)}
PAD = {"nezmar", "ploskula"}     # nezrezať – doplniť farbou pozadia
ROT = {"nezmar": 90}             # nezmar položený na šírku
CUTOUT = set()
TITLE = "Regulácia tela živočíchov"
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
    if key in ROT:
        im = im.rotate(ROT[key], expand=True)
    iw, ih = im.size
    r = ASPECT[key]
    fx, fy = FOCUS[key]
    if key in PAD:
        # obrázok sa nezreže, doplní sa farbou okraja
        cw, ch = (iw, iw / r) if iw / ih > r else (ih * r, ih)
        x0, y0 = (iw - cw) / 2, (ih - ch) / 2
        a = np.asarray(im)
        edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
        canvas = Image.new("RGB", (int(cw), int(ch)), tuple(int(v) for v in np.median(edge, axis=0)))
        canvas.paste(im, (int(-x0), int(-y0)))
        im = canvas
    else:
        cw, ch = (ih * r, ih) if iw / ih > r else (iw, iw / r)
        x0, y0 = (iw - cw) * fx, (ih - ch) * fy
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    if key in CUTOUT:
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
    if key not in CUTOUT:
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

AMBER, VIOLET = (235, 150, 40), (140, 90, 230)

# =====================================================================
# 1 · ÚVOD
# =====================================================================
sl = new_slide(None, glow_bg("uvod", 0.5, 0.5, TEAL, 0.5, (0.5, 0.55, AMBER, 0.18)))
k = kicker(sl, 0, 2.95, "Biológia  ·  str. 32 – 33", w=W, align=PP_ALIGN.CENTER)
t = title(sl, 0, 3.28, "Regulácia tela živočíchov", 52, w=W, align=PP_ALIGN.CENTER)
sub = text(sl, 0, 4.3, W, 0.4, "Ako živočíchy riadia svoje telo a reagujú na okolie", 15, BODY, SANS,
           align=PP_ALIGN.CENTER)
collage = [("jez", 0.6, 0.6, 2.5), ("mravce", 3.55, 0.45, 2.5), ("jelen", 7.25, 0.7, 2.5),
           ("vcely", 10.5, 0.45, 2.1), ("slimak", 0.7, 5.15, 2.5), ("nezmar", 3.9, 5.85, 2.5),
           ("ploskula", 7.0, 5.65, 2.6), ("pes", 10.4, 4.75, 2.3)]
a = Anim(sl)
a.step("auto").fade(k, 0, 900).rise(t, 150, 1100, 0.03).fade(sub, 500, 1000)
for i, (key, x, y, w) in enumerate(collage):
    p, _ = photo(sl, key, x, y, w)
    a.pop(p, 900 + i * 130, 900)
a.build()

# =====================================================================
# 2 · ČO JE REGULÁCIA
# =====================================================================
sl = new_slide(2, glow_bg("uvod2", 0.25, 0.5, TEAL, 0.55, (0.25, 0.8, AMBER, 0.2)))
p1, at1 = photo(sl, "jez", IX, IY, IW)
p2, at2 = photo(sl, "slimak", IX, IY + 2.95, IW)
k = kicker(sl, TX, 0.95, "Riadenie organizmu")
t = title(sl, TX, 1.25, "Ako telo riadi\nsamo seba", 36)
b = points(sl, TX, 2.65, TW, [
    ("Regulačné (riadiace) procesy ", "umožňujú, aby organizmus fungoval ako celok."),
    ("Udržiavajú ", "vnútornú rovnováhu v tele."),
    ("Pomáhajú ", "reagovať na zmeny v prostredí."),
    ("Hormonálna regulácia – ", "informácie prenášajú chemické látky (hormóny)."),
    ("Nervová regulácia – ", "informácie vedú nervové bunky."),
])
pl = pill(sl, TX, 6.45, "2 druhy:  hormonálna  +  nervová")
px, py = at1(0.42, 0.5)
c1 = callout(sl, px, py, px + 1.2, py + 0.75, "hormonálna – zimný spánok")
px, py = at2(0.33, 0.55)
c2 = callout(sl, px, py, px + 1.3, py - 0.75, "nervová – reakcia na dotyk")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 3 · HORMONÁLNA REGULÁCIA
# =====================================================================
sl = new_slide(3, glow_bg("hormony", 0.25, 0.5, AMBER, 0.5))
p1, at1 = photo(sl, "mravce", IX, IY, IW)
p2, at2 = photo(sl, "jelen", IX, IY + 2.95, IW)
k = kicker(sl, TX, 0.95, "Hormonálna regulácia")
t = title(sl, TX, 1.25, "Správy cez hormóny")
b = points(sl, TX, 2.15, TW, [
    ("Hormóny ", "sú chemické (biologicky účinné) látky. Riadia hlavne premenu látok, rast a rozmnožovanie."),
    ("Bezstavovce ", "tvoria hormóny v nervových bunkách. Hmyzu riadia vývin a „rozhovor“ "
                     "medzi jedincami – hľadanie partnera, obranu (mravce, včely)."),
    ("Stavovce ", "tvoria hormóny v žľazách s vnútorným vylučovaním. Telové tekutiny ich "
                  "roznesú k cieľovým orgánom."),
    ("Zimný spánok ", "(sysel, jež, netopier) tiež riadia hormóny."),
], 13.5)
f = fact(sl, TX, 5.55, TW, "Vedel si?", "Väčšinu žliaz riadi podmozgová žľaza (hypofýza). Hmyz vylučuje "
                                        "aj feromóny – pachy, ktoré iní zacítia z veľkej diaľky.")
px, py = at1(0.68, 0.58)
c1 = callout(sl, px, py, px - 0.5, IY + 0.45, "hormóny = správy pre ostatné mravce", w=3.3)
px, py = at2(0.43, 0.75)
c2 = callout(sl, px, py, px + 0.9, py - 0.75, "ruju jeleňa riadia hormóny")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, f])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 4 · NERVOVÁ REGULÁCIA
# =====================================================================
ASPECT["slimak2"] = 1.45
FOTO["slimak2"] = FOTO["slimak"]
FOCUS["slimak2"] = (0.5, 0.6)
sl = new_slide(4, glow_bg("nervy", 0.25, 0.5, BLUE, 0.55))
p, at = photo(sl, "slimak2", IX, 1.75, IW)
p.name = "!!foto_slimak"
k = kicker(sl, TX, 0.95, "Nervová regulácia")
t = title(sl, TX, 1.25, "Podnet → signál")
b = points(sl, TX, 2.15, TW, [
    ("Nervová regulácia ", "mení podnety z prostredia na signály. Súvisí s dráždivosťou."),
    ("Neuróny ", "(nervové bunky) prijímajú, vedú a spracúvajú informácie."),
    ("Nervy ", "tvoria dlhé výbežky neurónov – nervové vlákna."),
    ("Zmyslové receptory ", "prijímajú podnety z okolia."),
])
pl = pill(sl, TX, 6.45, "neurón = nervová bunka")
px, py = at(0.8, 0.3)
c1 = callout(sl, px, py, px - 0.6, 1.3, "tykadlá – zachytia podnet", w=2.55)
px, py = at(0.35, 0.55)
c2 = callout(sl, px, py, px + 0.6, py + 1.55, "pri podráždení sa vtiahne do ulity", w=3.2)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 5 · NERVOVÁ SÚSTAVA BEZSTAVOVCOV
# =====================================================================
sl = new_slide(5, glow_bg("bezstavovce", 0.25, 0.5, GREEN, 0.5))
p1, at1 = photo(sl, "nezmar", IX, IY, IW)
p2, at2 = photo(sl, "ploskula", IX, IY + 2.95, IW)
k = kicker(sl, TX, 0.95, "Bezstavovce")
t = title(sl, TX, 1.25, "Štyri typy\nnervovej sústavy", 34)
b = points(sl, TX, 2.65, TW, [
    ("Rozptýlená – ", "pŕhlivce (nezmar). Sieť buniek, reaguje celé telo."),
    ("Uzlinová – ", "mäkkýše. Uzliny (gangliá) sú riadiace centrá."),
    ("Pásová – ", "ploskavce (ploskula). Z hlavnej uzliny vedú nervové pásy."),
    ("Rebríčková – ", "obrúčkavce a článkonožce (pijavica, hmyz). V každom článku "
                      "párne uzliny, priečne spojené."),
], 13.5)
pl = pill(sl, TX, 6.45, "rozptýlená → uzlinová → pásová → rebríčková")
px, py = at1(0.3, 0.45)
c1 = callout(sl, px, py, px + 1.5, py + 0.8, "nezmar – rozptýlená")
px, py = at2(0.85, 0.75)
c2 = callout(sl, px, py, px - 0.7, py - 0.75, "ploskula – pásová")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 6 · STAVOVCE
# =====================================================================
sl = new_slide(6, glow_bg("stavovce", 0.25, 0.5, VIOLET, 0.5))
p, at = photo(sl, "pes", IX, 1.6, IW)
k = kicker(sl, TX, 0.95, "Stavovce")
t = title(sl, TX, 1.25, "Mozog, miecha, nervy")
b = points(sl, TX, 2.15, TW, [
    ("Rúrková nervová sústava – ", "miecha sa vpredu rozširuje na mozog."),
    ("Mozog a miecha ", "sú ústredné orgány – riadia celé telo."),
    ("V mozgu ", "sú centrá pre činnosť orgánov a pre správanie."),
    ("Nervy ", "spájajú ústredie so všetkými časťami tela."),
])
pl = pill(sl, TX, 6.45, "ústredie = mozog + miecha")
cs = []
for (fx, fy, lx, ly, lab) in [(0.13, 0.3, IX + 0.25 + 1.0, 1.95, "mozog"),
                              (0.5, 0.38, None, 1.95, "miecha"),
                              (0.68, 0.8, None, 5.25, "nervy")]:
    px, py = at(fx, fy)
    cs += callout(sl, px, py, lx or px + 0.7, ly, lab)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for i, sh in enumerate(cs):
    a.fade(sh, (i // 3) * 220, 600)
a.build()

# =====================================================================
# 7 · REFLEXY
# =====================================================================
sl = new_slide(7, glow_bg("reflexy", 0.25, 0.5, AQUA, 0.55))
p1, at1 = photo(sl, "ryby", IX, IY, IW)
p2, at2 = photo(sl, "vycvik", IX, IY + 2.95, IW)
k = kicker(sl, TX, 0.95, "Reflexy")
t = title(sl, TX, 1.25, "Vrodené a naučené")
b = points(sl, TX, 2.15, TW, [
    ("Reflex ", "je odpoveď organizmu na podnet. Vzruch ide z receptora do ústredia "
                "a odtiaľ do svalu."),
    ("Nepodmienené reflexy ", "sú vrodené. Zložité vrodené správanie = inštinkty: stavanie "
                              "hniezda, húfy rýb, starostlivosť o mláďatá."),
    ("Podmienené reflexy ", "vznikajú učením počas života. Mláďatá napodobňujú rodičov, "
                            "pes sa naučí povely."),
], 13.5)
pl = pill(sl, TX, 6.45, "receptor → nerv → ústredie → nerv → sval")
px, py = at1(0.5, 0.5)
c1 = callout(sl, px, py, px + 0.2, IY + 0.45, "húf rýb – inštinkt (vrodený)")
px, py = at2(0.55, 0.45)
c2 = callout(sl, px, py, px + 0.7, py + 0.75, "sadne na povel – naučené")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 8 · TEST
# =====================================================================
sl = new_slide(8, glow_bg("test", 0.5, 0.15, TEAL, 0.45))
k = kicker(sl, 0, 0.7, "Over si, čo vieš", w=W, align=PP_ALIGN.CENTER)
t = title(sl, 0, 1.0, "Rýchly test", 44, w=W, align=PP_ALIGN.CENTER)
qs = [
    ("Čím sa prenášajú správy pri hormonálnej regulácii?", "hormónmi"),
    ("Ako sa volá nervová bunka?", "neurón"),
    ("Akú nervovú sústavu má nezmar?", "rozptýlenú"),
    ("Čo patrí do ústredia nervovej sústavy stavovcov?", "mozog a miecha"),
    ("Ako sa volá odpoveď organizmu na podnet?", "reflex"),
    ("Je inštinkt vrodený, alebo naučený?", "vrodený"),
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

out = os.path.join(HERE, "Regulacia_tela_zivocichov.pptx")
import datetime as _dt
cp = prs.core_properties
cp.author = cp.last_modified_by = cp.comments = cp.keywords = cp.subject = cp.category = ""
cp.title = TITLE
cp.revision = 1
cp.created = cp.modified = _dt.datetime.now()
prs.save(out)
print("Uložené:", out)
