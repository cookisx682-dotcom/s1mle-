"""Prezentácia „Dýchanie živočíchov“ (učebnica str. 26–27) – 8 slajdov.

Štýl: biele pozadie, čierny text, nadpisy Georgia (pätkové), text Segoe UI.
Úvod: fotky sa zjavia okolo nadpisu, prechod Morph ich plynulo prenesie
na ich slajd. Na klik sa na fotkách ukážu popisky. Na konci krátky test.

Spustenie:  python3 vytvor_grafiku.py && python3 vytvor_prezentaciu.py
"""
import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animacie import Anim, morph  # noqa: E402

G = os.path.join(HERE, "grafika")
TEMP = os.path.join(G, "_orez")
os.makedirs(TEMP, exist_ok=True)

W, H = 13.333, 7.5
BLACK = RGBColor(0x0A, 0x0A, 0x0A)
BODY = RGBColor(0x3A, 0x3A, 0x3A)
GREY = RGBColor(0x8C, 0x8C, 0x8C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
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
# pomer strán fotky (rovnaký orez v úvode aj na slajde → čistý Morph)
ASPECT = {"kon": 1.5, "dazdovka": 6.2 / 2.85, "larva": 6.2 / 2.85, "ryba": 515 / 388,
          "pluca": 6.2 / 5.9, "zaba": 6.2 / 2.85, "vtak": 6.2 / 2.85, "delfin": 6.2 / 5.9}
FOCUS = {"kon": (0.3, 0.5), "dazdovka": (0.5, 0.55), "larva": (0.5, 0.45), "pluca": (0.5, 0.5),
         "zaba": (0.5, 0.3), "vtak": (0.5, 0.45), "delfin": (0.45, 0.5), "ryba": (0.5, 0.5)}

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]

_crops = {}


def cropped(key):
    """Oreže fotku na jej pomer strán; vráti (súbor, orez v zlomkoch)."""
    if key in _crops:
        return _crops[key]
    im = Image.open(FOTO[key]).convert("RGB")
    iw, ih = im.size
    r = ASPECT[key]
    fx, fy = FOCUS[key]
    cw, ch = (ih * r, ih) if iw / ih > r else (iw, iw / r)
    x0, y0 = (iw - cw) * fx, (ih - ch) * fy
    im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    out = os.path.join(TEMP, f"{key}.jpg")
    im.save(out, quality=92)
    _crops[key] = (out, (x0 / iw, y0 / ih, cw / iw, ch / ih))
    return _crops[key]


def photo(sl, key, x, y, w):
    """Vloží fotku (šírka w); vráti (tvar, funkcia: bod na pôvodnej fotke -> súradnice slajdu)."""
    path, (x0, y0, cw, ch) = cropped(key)
    h = w / ASPECT[key]
    p = sl.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    p.name = "!!foto_" + key

    def at(fx, fy):
        return x + (fx - x0) / cw * w, y + (fy - y0) / ch * h

    return p, at


def text(sl, x, y, w, h, t, size=16, color=BODY, font=SANS, align=PP_ALIGN.LEFT, spacing=None,
         anchor=MSO_ANCHOR.TOP, name=None, line=1.15):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    lines = t if isinstance(t, list) else [t]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line
        p.space_after = Pt(9 if len(lines) > 1 and font == SANS else 0)
        r = p.add_run()
        r.text = ln
        r.font.size, r.font.color.rgb, r.font.name = Pt(size), color, font
        if spacing:
            r._r.get_or_add_rPr().set("spc", str(spacing))
    if name:
        tb.name = name
    return tb


def kicker(sl, x, y, t, w=5.2, align=PP_ALIGN.LEFT):
    return text(sl, x, y, w, 0.3, t.upper(), 10.5, GREY, SANS_B, align=align, spacing=250, name="!!kicker")


def title(sl, x, y, t, size=40, w=5.4, align=PP_ALIGN.LEFT):
    n = t.count("\n") + 1
    return text(sl, x, y, w, size / 72 * 1.15 * n + 0.1, t.split("\n"), size, BLACK, SERIF, align=align,
                name="!!title", line=1.0)


def _label_shape(sl, x, y, w, h, t, fill, color, size=12):
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.5
    s.fill.solid()
    s.fill.fore_color.rgb = fill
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
    s = _label_shape(sl, x, y, w or (0.5 + len(t) * 0.095), 0.46, t, BLACK, WHITE)
    s.name = "!!pill"
    return s


def callout(sl, px, py, lx, ly, t, w=None, line_col=WHITE):
    """Popisok na fotke: bodka na mieste, čiara a biely štítok (lx, ly = bližšia hrana štítka)."""
    w = w or (0.4 + len(t) * 0.088)
    left = lx < px
    ln = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(px), Inches(py), Inches(lx), Inches(ly))
    ln.line.color.rgb, ln.line.width = line_col, Pt(1.5)
    d = 0.17
    dot = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(px - d / 2), Inches(py - d / 2), Inches(d), Inches(d))
    dot.fill.solid()
    dot.fill.fore_color.rgb = BLACK
    dot.line.color.rgb, dot.line.width = WHITE, Pt(2)
    dot.shadow.inherit = False
    lab = _label_shape(sl, lx - w if left else lx, ly - 0.19, w, 0.38, t, WHITE, BLACK)
    if line_col != WHITE:
        lab.line.color.rgb, lab.line.width = BLACK, Pt(1)
    return [ln, dot, lab]


def new_slide(num):
    sl = prs.slides.add_slide(BLANK)
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = WHITE
    morph(sl, 1500)
    if num:
        text(sl, W - 1.6, 0.45, 1.0, 0.3, f"{num:02d} / 08", 10, GREY, SANS, align=PP_ALIGN.RIGHT, name="!!num")
    return sl


def reveal(a, items, base=300, step=140):
    """Plynulé vyplávanie textov po príchode slajdu."""
    for i, it in enumerate(items):
        a.rise(it, base + i * step, 900, 0.03)


TX = 7.55                    # pravý textový stĺpec
IX, IY, IW = 0.7, 0.8, 6.2   # ľavý obrazový stĺpec

# =====================================================================
# 1 · ÚVOD – fotky sa zjavia okolo nadpisu
# =====================================================================
sl = new_slide(None)
k = kicker(sl, 0, 3.0, "Biológia  ·  str. 26 – 27", w=W, align=PP_ALIGN.CENTER)
t = title(sl, 0, 3.32, "Dýchanie živočíchov", 50, w=W, align=PP_ALIGN.CENTER)
sub = text(sl, 0, 4.3, W, 0.4, "Ako sa kyslík dostane z prostredia až do bunky", 15, GREY, SANS,
           align=PP_ALIGN.CENTER)
collage = [("kon", 0.6, 0.55, 2.4), ("dazdovka", 3.55, 0.45, 2.5), ("larva", 7.3, 0.7, 2.4),
           ("pluca", 10.45, 0.45, 1.95), ("ryba", 0.9, 4.95, 2.2), ("zaba", 3.9, 5.85, 2.5),
           ("vtak", 7.0, 5.55, 2.7), ("delfin", 10.6, 4.65, 1.9)]
a = Anim(sl)
a.step("auto").fade(k, 0, 900).rise(t, 150, 1100, 0.03).fade(sub, 500, 1000)
for i, (key, x, y, w) in enumerate(collage):
    p, _ = photo(sl, key, x, y, w)
    a.pop(p, 900 + i * 130, 900)
a.build()

# =====================================================================
# 2 · DÝCHACIE PLYNY
# =====================================================================
sl = new_slide(2)
o2 = sl.shapes.add_picture(os.path.join(G, "o2.png"), Inches(1.75), Inches(0.95), Inches(3.3))
o2.name = "!!o2"
l1 = text(sl, 1.2, 3.1, 4.4, 0.6, ["kyslík  O₂", "prijímajú ho z prostredia"], 14, BODY, SANS,
          align=PP_ALIGN.CENTER, line=1.0)
co2 = sl.shapes.add_picture(os.path.join(G, "co2.png"), Inches(1.35), Inches(4.1), Inches(4.1))
co2.name = "!!co2"
l2 = text(sl, 1.2, 6.15, 4.4, 0.6, ["oxid uhličitý  CO₂", "vylučujú ho do prostredia"], 14, BODY, SANS,
          align=PP_ALIGN.CENTER, line=1.0)
k = kicker(sl, TX, 1.5, "Dýchacie plyny")
t = title(sl, TX, 1.85, "Prečo\ndýchame?")
b = text(sl, TX, 3.4, 5.0, 2.6, [
    "Kyslík je v bunkách potrebný pri rozklade živín – uvoľňuje sa energia.",
    "Pri rozklade vzniká oxid uhličitý, ktorý živočíchy vydychujú.",
    "Plyny sa vymieňajú difúziou – z miesta s vyššou koncentráciou na miesto s nižšou.",
], 15)
pl = pill(sl, TX, 6.15, "nedostatok kyslíka ohrozuje život")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.fade(o2, 200, 900).fade(l1, 500, 800).fade(co2, 400, 900).fade(l2, 700, 800)
a.build()

# =====================================================================
# 3 · BEZSTAVOVCE
# =====================================================================
sl = new_slide(3)
p1, at1 = photo(sl, "dazdovka", IX, IY, IW)
p2, at2 = photo(sl, "larva", IX, IY + 3.05, IW)
k = kicker(sl, TX, 1.5, "Bezstavovce")
t = title(sl, TX, 1.85, "Povrch tela,\nžiabre, vzdušnice")
b = text(sl, TX, 3.4, 5.0, 2.6, [
    "Dážďovka a drobné živočíchy (nezmar) dýchajú povrchom tela.",
    "Vodné bezstavovce majú žiabre – larva podenky má vonkajšie žiabre.",
    "Hmyz dýcha vzdušnicami – rúrky privádzajú kyslík priamo k bunkám.",
], 15)
pl = pill(sl, TX, 6.15, "najjednoduchšie: povrch tela")
px, py = at1(0.5, 0.48)
c1 = callout(sl, px, py, px + 0.9, IY + 0.45, "povrch tela")
px, py = at2(0.555, 0.47)
c2 = callout(sl, px, py, px + 1.0, py - 0.6, "vonkajšie žiabre")
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 4 · RYBY
# =====================================================================
sl = new_slide(4)
p, at = photo(sl, "ryba", IX, 1.45, IW)
k = kicker(sl, TX, 1.5, "Vodné stavovce")
t = title(sl, TX, 1.85, "Ryby dýchajú\nžiabrami")
b = text(sl, TX, 3.4, 5.0, 2.6, [
    "Kyslík preniká žiabrami z vody do krvi.",
    "Červené krvinky ho roznesú do všetkých telesných tkanív.",
    "Oxid uhličitý ide opačne – z krvi do vody.",
], 15)
pl = pill(sl, TX, 6.15, "aj larvy obojživelníkov majú žiabre")
gx, gy = at(0.27, 0.46)
c = callout(sl, gx, gy, gx + 0.5, 1.2, "žiabre – kyslík ide z vody do krvi", w=3.3, line_col=BLACK)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 5 · SUCHOZEMSKÉ STAVOVCE – PĽÚCA
# =====================================================================
sl = new_slide(5)
p, at = photo(sl, "pluca", IX, IY, IW)
k = kicker(sl, TX, 1.5, "Suchozemské stavovce")
t = title(sl, TX, 1.85, "Vzduch putuje\ndo pľúc")
b = text(sl, TX, 3.4, 5.0, 2.6, [
    "Nosová dutina → nosohltan → hrtan → priedušnica → priedušky → pľúca.",
    "Plazy, vtáky a cicavce majú pľúca bohato zriasené.",
    "Dýchanie riadi centrum dýchania v mozgu.",
], 15)
pl = pill(sl, TX, 6.15, "kyslík berú zo vzduchu")
cs = []
for (fx, fy, side, lab) in [(0.5, 0.11, "r", "hrtan"), (0.5, 0.27, "l", "priedušnica"),
                            (0.57, 0.53, "r", "priedušky"), (0.33, 0.66, "l", "pľúca")]:
    px, py = at(fx, fy)
    w = 0.4 + len(lab) * 0.088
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
sl = new_slide(6)
p1, at1 = photo(sl, "zaba", IX, IY, IW)
p2, at2 = photo(sl, "vtak", IX, IY + 3.05, IW)
k = kicker(sl, TX, 1.5, "Obojživelníky a vtáky")
t = title(sl, TX, 1.85, "Koža a\nvzdušné vaky")
b = text(sl, TX, 3.4, 5.0, 2.6, [
    "Obojživelníky dýchajú aj kožou – zväčšuje sa tak príjem kyslíka. V zime vydržia pod vodou dlhší čas.",
    "Vtáky majú vzdušné vaky – zásobáreň vzduchu pri lietaní. Nadľahčujú telo.",
], 15)
pl = pill(sl, TX, 6.15, "vzdušné vaky pomáhajú aj pri termoregulácii")
px, py = at1(0.62, 0.42)
c1 = callout(sl, px, py, px + 1.0, py + 0.65, "koža – dýcha ňou")
px, py = at2(0.47, 0.57)
c2 = callout(sl, px, py, px - 0.35, py + 0.75, "vo vnútri tela: vzdušné vaky", w=2.75)
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b, pl])
a.step("click")
for sh in c1 + c2:
    a.fade(sh, 0, 600)
a.build()

# =====================================================================
# 7 · VONKAJŠIE A VNÚTORNÉ DÝCHANIE + ZAUJÍMAVOSTI
# =====================================================================
sl = new_slide(7)
p, at = photo(sl, "delfin", IX, IY, IW)
cap = text(sl, IX, IY + 5.9 + 0.12, IW, 0.3, "Delfíny a veľryby dýchajú pľúcami.", 12, GREY, SANS)
k = kicker(sl, TX, 1.1, "Podľa miesta výmeny")
t = title(sl, TX, 1.45, "Vonkajšie a\nvnútorné dýchanie")
b = text(sl, TX, 3.0, 5.0, 1.8, [
    "Vonkajšie: v pľúcnych mechúrikoch – medzi vzduchom a krvou.",
    "Vnútorné: medzi krvou a bunkami – bunky z kyslíka získajú energiu.",
], 15)
nl = text(sl, TX, 4.75, 5, 0.3, "ZLOŽENIE VZDUCHU", 10.5, GREY, SANS_B, spacing=250)
nums = []
for i, (n, l) in enumerate([("21 %", "kyslík"), ("78 %", "dusík"), ("0,03 %", "oxid uhličitý")]):
    nums.append(text(sl, TX + i * 1.7, 5.1, 1.7, 0.6, n, 26, BLACK, SERIF))
    nums.append(text(sl, TX + i * 1.7, 5.7, 1.7, 0.3, l, 11, GREY, SANS))
a = Anim(sl)
a.step("auto")
reveal(a, [k, t, b])
a.fade(cap, 700, 800)
a.step("click").fade(nl, 0, 600)
for i, n in enumerate(nums):
    a.rise(n, 100 + (i // 2) * 150, 800, 0.03)
a.build()

# =====================================================================
# 8 · KRÁTKY TEST
# =====================================================================
sl = new_slide(8)
k = kicker(sl, 0, 0.75, "Over si, čo vieš", w=W, align=PP_ALIGN.CENTER)
t = title(sl, 0, 1.05, "Krátky test", 44, w=W, align=PP_ALIGN.CENTER)
qs = [
    ("Ako sa nazývajú plyny, ktoré živočíchy prijímajú a vylučujú?", "dýchacie plyny – kyslík a oxid uhličitý"),
    ("Akým spôsobom dýcha dážďovka?", "povrchom tela"),
    ("Ako sa nazývajú dýchacie orgány hmyzu?", "vzdušnice"),
    ("Čo majú vtáky ako zásobáreň vzduchu pri lietaní?", "vzdušné vaky"),
    ("Kde prebieha vonkajšie dýchanie?", "v pľúcnych mechúrikoch – medzi vzduchom a krvou"),
]
a = Anim(sl)
a.step("auto").fade(k, 0, 800).rise(t, 150, 1000, 0.03)
answers = []
for i, (q, ans) in enumerate(qs):
    y = 2.35 + i * 0.9
    n = text(sl, 2.3, y, 0.6, 0.4, f"{i + 1}.", 20, BLACK, SERIF)
    qt = text(sl, 2.9, y, 8.4, 0.4, q, 17, BLACK, SANS)
    answers.append(text(sl, 2.9, y + 0.42, 8.4, 0.35, "→ " + ans, 14, GREY, SANS))
    a.rise(n, 600 + i * 120, 800, 0.03).rise(qt, 600 + i * 120, 800, 0.03)
for ans in answers:
    a.step("click").rise(ans, 0, 700, 0.02)
a.build()

out = os.path.join(HERE, "Dychanie_zivocichov.pptx")
prs.save(out)
print("Uložené:", out)
