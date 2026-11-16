"""Vytvorí prezentáciu Dýchanie živočíchov (str. 26–27) s animáciami.
Spustenie: python3 vytvor_prezentaciu.py
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from lxml import etree
import os

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "obrazky")

# ---------- farby a písmo ----------
BG = RGBColor(0xF7, 0xF9, 0xF8)
INK = RGBColor(0x1E, 0x2A, 0x32)
MUTED = RGBColor(0x6B, 0x7A, 0x85)
TEAL = RGBColor(0x12, 0xA5, 0x94)
O2 = RGBColor(0x3D, 0x8B, 0xFD)
CO2 = RGBColor(0xFF, 0x6B, 0x5B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT_T = RGBColor(0xE2, 0xF4, 0xF1)
SOFT_B = RGBColor(0xE7, 0xEF, 0xFC)
SOFT_C = RGBColor(0xFF, 0xEC, 0xE9)
LINE = RGBColor(0xDD, 0xE3, 0xE7)
FONT = "Segoe UI"
FONT_B = "Segoe UI Semibold"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = 13.333, 7.5
BLANK = prs.slide_layouts[6]


# ---------- pomocné tvary ----------
def _noline(shp):
    shp.line.fill.background()


def box(sl, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None, name=None):
    s = sl.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line[0]
        s.line.width = Pt(line[1])
    else:
        _noline(s)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.12
    if name:
        s.name = name
    s.text_frame.text = ""
    return s


def text(sl, x, y, w, h, t, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=None):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    lines = t if isinstance(t, list) else [t]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.color.rgb = color
        r.font.bold = False
        r.font.name = font or (FONT_B if bold else FONT)
    return tb


def label(shp, t, size=16, color=WHITE, bold=True):
    tf = shp.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = t
    r.font.size = Pt(size)
    r.font.color.rgb = color
    r.font.name = FONT_B if bold else FONT
    return shp


def bubble(sl, x, y, d, color, t=None, size=14, filled=True):
    s = box(sl, x, y, d, d, color if filled else WHITE, MSO_SHAPE.OVAL,
            line=None if filled else (color, 2.25))
    if t:
        label(s, t, size, WHITE if filled else color)
    return s


def arrow(sl, x1, y1, x2, y2, color, width=3, dashed=False):
    c = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1),
                                Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    if dashed:
        d = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}prstDash")
        d.set("val", "dash")
    t = etree.SubElement(ln, "{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd")
    t.set("type", "triangle")
    t.set("w", "med")
    t.set("len", "med")
    return c


def photo(sl, name, x, y, w=None, h=None):
    kw = {}
    if w:
        kw["width"] = Inches(w)
    if h:
        kw["height"] = Inches(h)
    p = sl.shapes.add_picture(os.path.join(IMG, name), Inches(x), Inches(y), **kw)
    # zaoblené rohy
    sp = p._element.spPr
    geom = sp.find("{http://schemas.openxmlformats.org/drawingml/2006/main}prstGeom")
    geom.set("prst", "roundRect")
    av = geom.find("{http://schemas.openxmlformats.org/drawingml/2006/main}avLst")
    if av is None:
        av = etree.SubElement(geom, "{http://schemas.openxmlformats.org/drawingml/2006/main}avLst")
    gd = etree.SubElement(av, "{http://schemas.openxmlformats.org/drawingml/2006/main}gd")
    gd.set("name", "adj")
    gd.set("fmla", "val 8000")
    return p


def new_slide(blobs, num=None):
    """Nový slajd s pozadím a dvomi „morph“ škvrnami, ktoré sa medzi slajdmi plynulo presúvajú."""
    sl = prs.slides.add_slide(BLANK)
    bg = sl.background.fill
    bg.solid()
    bg.fore_color.rgb = BG
    (ax, ay, ad), (bx, by, bd) = blobs
    box(sl, ax, ay, ad, ad, SOFT_T, MSO_SHAPE.OVAL, name="!!blobA")
    box(sl, bx, by, bd, bd, SOFT_B, MSO_SHAPE.OVAL, name="!!blobB")
    if num:
        text(sl, SW - 1.2, SH - 0.6, 0.8, 0.4, f"{num:02d}", 11, MUTED, align=PP_ALIGN.RIGHT)
    return sl


def title(sl, t, kicker=None):
    if kicker:
        text(sl, 0.8, 0.55, 8, 0.4, kicker.upper(), 12, TEAL, bold=True)
    bar = box(sl, 0.8, 1.55, 0.6, 0.07, TEAL, name="!!bar")
    tt = text(sl, 0.75, 0.8, 11, 0.8, t, 36, INK, bold=True)
    return tt, bar


def bullets(sl, x, y, w, items, size=20, gap=0.75, dot=TEAL):
    out = []
    for i, it in enumerate(items):
        d = box(sl, x, y + i * gap + 0.14, 0.14, 0.14, dot, MSO_SHAPE.OVAL)
        t = text(sl, x + 0.3, y + i * gap, w - 0.3, gap, it, size, INK)
        grp = sl.shapes  # nepoužívame skupiny, animujeme oba tvary spolu
        out.append((d, t))
    return out


# ---------- ANIMÁCIE (vlastné XML) ----------
P = "http://schemas.openxmlformats.org/presentationml/2006/main"


class Anim:
    """Zostaví <p:timing>. Kroky: 'auto' (hneď po príchode slajdu) alebo 'click'."""

    def __init__(self, slide):
        self.slide = slide
        self.steps = []  # (trigger, [effect xml strings])
        self.id = 3

    def _nid(self):
        self.id += 1
        return self.id

    def step(self, trigger="click"):
        self.steps.append((trigger, []))
        return self

    def _add(self, xml):
        self.steps[-1][1].append(xml)
        return self

    # --- behaviory ---
    @staticmethod
    def _tgt(spid):
        return f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'

    def _set_vis(self, spid, val="visible"):
        return (f'<p:set><p:cBhvr><p:cTn id="{self._nid()}" dur="1" fill="hold"><p:stCondLst>'
                f'<p:cond delay="0"/></p:stCondLst></p:cTn>{self._tgt(spid)}<p:attrNameLst>'
                f'<p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:to><p:strVal val="{val}"/></p:to></p:set>')

    def _filter(self, spid, flt, dur, transition="in"):
        return (f'<p:animEffect transition="{transition}" filter="{flt}"><p:cBhvr><p:cTn id="{self._nid()}" '
                f'dur="{dur}"/>{self._tgt(spid)}</p:cBhvr></p:animEffect>')

    def _prop(self, spid, attr, frm, to, dur, accel=0, decel=0):
        ad = ""
        if accel:
            ad += f' accel="{accel}"'
        if decel:
            ad += f' decel="{decel}"'
        return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{self._nid()}" '
                f'dur="{dur}" fill="hold"{ad}/>{self._tgt(spid)}<p:attrNameLst><p:attrName>{attr}</p:attrName>'
                f'</p:attrNameLst></p:cBhvr><p:tavLst><p:tav tm="0"><p:val><p:strVal val="{frm}"/></p:val></p:tav>'
                f'<p:tav tm="100000"><p:val><p:strVal val="{to}"/></p:val></p:tav></p:tavLst></p:anim>')

    def _wrap(self, spid, cls, preset, sub, delay, inner, node="withEffect", repeat=None):
        rep = f' repeatCount="{repeat}"' if repeat else ""
        return (f'<p:par><p:cTn id="{self._nid()}" presetID="{preset}" presetClass="{cls}" presetSubtype="{sub}" '
                f'fill="hold" nodeType="{node}"{rep}><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>'
                f'<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>')

    # --- efekty (spid = shape) ---
    def fade(self, shp, delay=0, dur=600):
        s = shp.shape_id
        return self._add(self._wrap(s, "entr", 10, 0, delay, self._set_vis(s) + self._filter(s, "fade", dur)))

    def rise(self, shp, delay=0, dur=700, dist=0.08):
        """Jemné vyplávanie zdola + fade."""
        s = shp.shape_id
        inner = (self._set_vis(s) + self._filter(s, "fade", dur) +
                 self._prop(s, "ppt_y", f"#ppt_y+{dist}", "#ppt_y", dur, decel=100000))
        return self._add(self._wrap(s, "entr", 42, 0, delay, inner))

    def slide_in(self, shp, delay=0, dur=700, frm="left"):
        s = shp.shape_id
        fx = "#ppt_x-0.06" if frm == "left" else "#ppt_x+0.06"
        inner = (self._set_vis(s) + self._filter(s, "fade", dur) +
                 self._prop(s, "ppt_x", fx, "#ppt_x", dur, decel=100000))
        return self._add(self._wrap(s, "entr", 42, 0, delay, inner))

    def pop(self, shp, delay=0, dur=500):
        """Zoom z nuly s malým preskokom (elastický dojem)."""
        s = shp.shape_id
        inner = (self._set_vis(s) + self._filter(s, "fade", dur // 2) +
                 self._prop(s, "ppt_w", "0", "#ppt_w*1.12", int(dur * 0.7), decel=100000) +
                 self._prop(s, "ppt_h", "0", "#ppt_h*1.12", int(dur * 0.7), decel=100000))
        a = self._wrap(s, "entr", 53, 16, delay, inner)
        # dosadnutie na 100 %
        settle = (f'<p:animScale><p:cBhvr><p:cTn id="{self._nid()}" dur="{int(dur * 0.3)}" fill="hold"/>'
                  f'{self._tgt(s)}</p:cBhvr><p:by x="89286" y="89286"/></p:animScale>')
        b = self._wrap(s, "emph", 6, 0, delay + int(dur * 0.7), settle)
        self._add(a)
        return self._add(b)

    def wipe(self, shp, delay=0, dur=700, direction="left"):
        s = shp.shape_id
        return self._add(self._wrap(s, "entr", 22, 8, delay,
                                    self._set_vis(s) + self._filter(s, f"wipe({direction})", dur)))

    def pulse(self, shp, delay=0, dur=600, repeat=None, scale=112):
        s = shp.shape_id
        inner = (f'<p:animScale><p:cBhvr><p:cTn id="{self._nid()}" dur="{dur // 2}" autoRev="1" fill="hold"/>'
                 f'{self._tgt(s)}</p:cBhvr><p:by x="{scale * 1000}" y="{scale * 1000}"/></p:animScale>')
        return self._add(self._wrap(s, "emph", 6, 0, delay, inner, repeat=repeat))

    def spin(self, shp, delay=0, dur=1200, deg=360):
        s = shp.shape_id
        inner = (f'<p:animRot by="{deg * 60000}"><p:cBhvr><p:cTn id="{self._nid()}" dur="{dur}" fill="hold" '
                 f'decel="50000"/>{self._tgt(s)}<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst>'
                 f'</p:cBhvr></p:animRot>')
        return self._add(self._wrap(s, "emph", 8, 0, delay, inner))

    def path(self, shp, dx, dy, delay=0, dur=1500, repeat=None, appear=True, vanish=False, pts=None):
        """Pohyb po dráhe. dx/dy v palcoch (relatívne), alebo pts=[(dx,dy),...] pre lomenú čiaru."""
        s = shp.shape_id
        pts = pts or [(dx, dy)]
        d = "M 0 0 " + " ".join(f"L {px / SW:.4f} {py / SH:.4f}" for px, py in pts) + " E"
        motion = (f'<p:animMotion origin="layout" path="{d}" pathEditMode="relative" ptsTypes="">'
                  f'<p:cBhvr><p:cTn id="{self._nid()}" dur="{dur}" fill="hold" accel="20000" decel="30000"/>'
                  f'{self._tgt(s)}<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName>'
                  f'</p:attrNameLst></p:cBhvr></p:animMotion>')
        inner = (self._set_vis(s) if appear else "") + motion
        if vanish:
            inner += (f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{self._nid()}" '
                      f'dur="{int(dur * 0.35)}"><p:stCondLst><p:cond delay="{int(dur * 0.65)}"/></p:stCondLst>'
                      f'</p:cTn>{self._tgt(s)}</p:cBhvr></p:animEffect>')
        return self._add(self._wrap(s, "path", 0, 0, delay, inner, repeat=repeat))

    # --- zostavenie ---
    def build(self):
        groups = []
        for i, (trig, effs) in enumerate(self.steps):
            if not effs:
                continue
            # prvý efekt v kroku je "clickEffect"/"afterEffect"
            first_node = "clickEffect" if trig == "click" else "afterEffect"
            effs = [effs[0].replace('nodeType="withEffect"', f'nodeType="{first_node}"', 1)] + effs[1:]
            if trig == "auto":
                if groups:
                    cond = '<p:cond delay="0"/>'
                    # "po predchádzajúcom" – pripojíme do predošlej skupiny cez oneskorenie nie je potrebné
                else:
                    cond = '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
            else:
                cond = '<p:cond delay="indefinite"/>'
            groups.append(
                f'<p:par><p:cTn id="{self._nid()}" fill="hold"><p:stCondLst>{cond}</p:stCondLst><p:childTnLst>'
                f'<p:par><p:cTn id="{self._nid()}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'<p:childTnLst>{"".join(effs)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>')
        xml = (f'<p:timing xmlns:p="{P}"><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" '
               f'nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" '
               f'dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(groups)}</p:childTnLst></p:cTn>'
               f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond>'
               f'</p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl>'
               f'</p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>')
        # renumber ids sequentially to be safe
        el = etree.fromstring(xml)
        n = 0
        for ctn in el.iter(f"{{{P}}}cTn"):
            n += 1
            ctn.set("id", str(n))
        self.slide._element.append(el)


def morph(slide, dur=1400):
    """Prechod Morph (PowerPoint 2019/365); staršie verzie dostanú Fade."""
    xml = (f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
           f'<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
           f'<p:transition xmlns:p="{P}" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" '
           f'spd="slow" p14:dur="{dur}"><p159:morph option="byObject"/></p:transition></mc:Choice>'
           f'<mc:Fallback><p:transition xmlns:p="{P}" spd="slow"><p:fade/></p:transition></mc:Fallback>'
           f'</mc:AlternateContent>')
    el = etree.fromstring(xml)
    sld = slide._element
    # musí ísť za clrMapOvr a pred timing
    clr = sld.find(f"{{{P}}}clrMapOvr")
    clr.addnext(el)


# =====================================================================
# 1. TITULNÝ SLAJD
# =====================================================================
s = new_slide(((8.6, -1.6, 6.5), (-1.8, 4.6, 4.5)))
morph(s)
k = text(s, 0.9, 2.2, 8, 0.4, "BIOLÓGIA  ·  STR. 26 – 27", 14, TEAL, bold=True)
t1 = text(s, 0.85, 2.6, 9, 1.0, "Dýchanie", 66, INK, bold=True)
t2 = text(s, 0.85, 3.6, 9, 1.0, "živočíchov", 66, TEAL, bold=True)
sub = text(s, 0.9, 4.85, 7, 0.5, "Ako sa kyslík dostane až do bunky?", 20, MUTED)
# bublinky – stúpajú stále dookola
bubs = []
for (x, d, c, lab) in [(10.2, 0.9, O2, "O₂"), (11.4, 0.6, CO2, "CO₂"), (9.4, 0.45, O2, None),
                       (12.1, 0.75, O2, "O₂"), (10.9, 0.35, CO2, None)]:
    b = bubble(s, x, 7.7, d, c, lab, 13 if d > 0.6 else 10, filled=(lab is not None))
    bubs.append(b)
a = Anim(s)
a.step("auto").rise(k, 0).rise(t1, 150, 800).rise(t2, 350, 800).fade(sub, 800, 800)
for i, b in enumerate(bubs):
    a.path(b, 0, -8.6, delay=300 + i * 900, dur=5200 + i * 500, repeat="indefinite")
a.build()

# =====================================================================
# 2. PREČO DÝCHAME
# =====================================================================
s = new_slide(((9.8, 3.6, 5.2), (-1.2, -1.4, 3.2)), 2)
morph(s)
tt, bar = title(s, "Prečo dýchame?", "Dýchacie plyny")
bl = bullets(s, 0.85, 2.2, 6.2, [
    "Prijímame kyslík (O₂), vylučujeme oxid uhličitý (CO₂)",
    "Kyslík v bunke rozkladá živiny → uvoľní sa energia",
    "Bez kyslíka nie je život",
], 20, 0.95)
cell = box(s, 8.2, 2.1, 3.9, 3.9, WHITE, MSO_SHAPE.OVAL, line=(TEAL, 3))
nuc = box(s, 9.65, 3.55, 1.0, 1.0, SOFT_T, MSO_SHAPE.OVAL)
cl = text(s, 8.2, 6.1, 3.9, 0.4, "bunka", 14, MUTED, align=PP_ALIGN.CENTER)
o2 = bubble(s, 7.0, 1.5, 0.8, O2, "O₂", 16)
en = box(s, 9.2, 3.85, 1.9, 0.5, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE)
label(en, "energia", 15)
co2 = bubble(s, 9.75, 3.6, 0.8, CO2, "CO₂", 14)
a = Anim(s)
a.step("auto").pop(cell, 0, 700).pop(nuc, 300, 500).fade(cl, 500)
a.step("click").rise(bl[0][0], 0).rise(bl[0][1], 0)
a.path(o2, 0, 0, 200, 1400, pts=[(1.2, 0.6), (2.75, 2.1)], vanish=True)
a.step("click").rise(bl[1][0], 0).rise(bl[1][1], 0).pop(en, 300, 600).pulse(en, 1000, 700, repeat="2")
a.step("click").rise(bl[2][0], 0).rise(bl[2][1], 0)
a.path(co2, 0, 0, 200, 1600, pts=[(1.4, 0.4), (2.6, -2.2)])
a.build()

# =====================================================================
# 3. DIFÚZIA
# =====================================================================
s = new_slide(((-2.0, 4.2, 4.6), (10.4, -1.6, 4.0)), 3)
morph(s)
title(s, "Výmena plynov = difúzia", "Cez membránu bunky")
p1 = text(s, 0.85, 2.2, 5.6, 1.4,
          "Častice prenikajú z miesta s vyššou koncentráciou na miesto s nižšou.", 22, INK)
p2 = text(s, 0.85, 3.9, 5.6, 1.2,
          "Takto prechádza O₂ dnu do bunky a CO₂ von – cez cytoplazmatickú membránu.", 18, MUTED)
# membrána
top = box(s, 7.2, 1.9, 5.3, 1.6, SOFT_B, MSO_SHAPE.ROUNDED_RECTANGLE)
mem = box(s, 7.2, 3.6, 5.3, 0.55, None, MSO_SHAPE.ROUNDED_RECTANGLE, line=(CO2, 2.5))
mlab = text(s, 7.2, 3.62, 5.3, 0.5, "membrána", 13, CO2, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
bot = box(s, 7.2, 4.3, 5.3, 1.9, RGBColor(0xFD, 0xF1, 0xEF), MSO_SHAPE.ROUNDED_RECTANGLE)
tl = text(s, 7.35, 1.95, 3, 0.4, "vonku – veľa O₂", 13, O2, bold=True)
blab = text(s, 7.35, 5.75, 3, 0.4, "v bunke – málo O₂", 13, CO2, bold=True)
dots_static = []
import random
random.seed(4)
for i in range(9):
    dots_static.append(bubble(s, 7.5 + (i % 5) * 0.95 + random.random() * 0.3,
                              2.45 + (i // 5) * 0.5 + random.random() * 0.15, 0.22, O2))
movers = [bubble(s, 7.9 + i * 1.1, 2.6, 0.26, O2) for i in range(4)]
a = Anim(s)
a.step("auto").wipe(top, 0, 600, "down").wipe(mem, 300, 500, "left").fade(mlab, 500).wipe(bot, 500, 600, "up")
a.fade(tl, 700).fade(blab, 800)
for i, d in enumerate(dots_static):
    a.pop(d, 800 + i * 60, 350)
a.step("click").rise(p1, 0)
for i, m in enumerate(movers):
    a.path(m, 0, 2.6 + (i % 2) * 0.4, delay=300 + i * 350, dur=1600)
a.step("click").rise(p2, 0)
a.build()

# =====================================================================
# 4. BEZSTAVOVCE
# =====================================================================
s = new_slide(((10.2, 4.8, 4.6), (-1.6, -1.2, 3.4)), 4)
morph(s)
title(s, "Bezstavovce", "Tri spôsoby")
cards = [
    ("dazdovka.jpg", "Povrch tela", "jednobunkovce, dážďovka", TEAL),
    ("larva.jpg", "Žiabre", "vodné bezstavovce, larva podenky", O2),
    ("vzdusnice.jpg", "Vzdušnice", "hmyz – rúrky vedú O₂ priamo k bunkám", CO2),
]
a = Anim(s)
a.step("auto")
for i, (img, h, d, col) in enumerate(cards):
    x = 0.85 + i * 4.05
    c = box(s, x, 2.05, 3.75, 4.85, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=(LINE, 1))
    ph = photo(s, img, x + 0.25, 2.3, w=3.25, h=2.65) if img != "vzdusnice.jpg" else None
    if ph is None:
        ph = photo(s, "hmyz.jpg", x + 0.35, 2.3, h=2.65)
        ph2 = photo(s, "vzdusnice.jpg", x + 2.05, 2.3, h=2.65)
    ac = box(s, x + 0.25, 5.2, 0.5, 0.07, col)
    ht = text(s, x + 0.2, 5.3, 3.3, 0.6, h, 24, INK, bold=True)
    dt = text(s, x + 0.2, 5.9, 3.3, 0.9, d, 15, MUTED)
    base = i * 450
    a.rise(c, base, 700, 0.12).pop(ph, base + 250, 600)
    if img == "vzdusnice.jpg":
        a.pop(ph2, base + 450, 600)
    a.wipe(ac, base + 500, 400).rise(ht, base + 550).rise(dt, base + 700)
a.build()

# =====================================================================
# 5. RYBY – ŽIABRE
# =====================================================================
s = new_slide(((-1.4, 4.4, 4.0), (9.4, -2.0, 5.0)), 5)
morph(s)
title(s, "Ryby dýchajú žiabrami", "Vodné stavovce")
fish = photo(s, "ryba.jpg", 0.85, 2.15, w=4.6)
cap = text(s, 0.85, 5.75, 4.6, 0.4, "prekrvené žiabre ryby", 13, MUTED)
# tok vody → žiabre → krv
w1 = box(s, 6.2, 2.3, 1.9, 0.75, SOFT_B, MSO_SHAPE.ROUNDED_RECTANGLE); label(w1, "voda", 16, O2)
w2 = box(s, 8.65, 2.3, 1.9, 0.75, SOFT_T, MSO_SHAPE.ROUNDED_RECTANGLE); label(w2, "žiabre", 16, TEAL)
w3 = box(s, 11.1, 2.3, 1.6, 0.75, SOFT_C, MSO_SHAPE.ROUNDED_RECTANGLE); label(w3, "krv", 16, CO2)
ar1 = arrow(s, 8.12, 2.68, 8.62, 2.68, MUTED, 2)
ar2 = arrow(s, 10.57, 2.68, 11.07, 2.68, MUTED, 2)
o2m = bubble(s, 6.45, 3.25, 0.42, O2, "O₂", 9)
co2m = bubble(s, 11.65, 3.25, 0.42, CO2, "CO₂", 7)
bl = bullets(s, 6.2, 4.15, 6.5, [
    "Kyslík ide z vody cez žiabre do krvi",
    "Červené krvinky ho roznesú do tkanív",
    "CO₂ ide opačne – z krvi do vody",
], 19, 0.72)
fb = [bubble(s, 1.4 + i * 1.2, 5.6, 0.25 + (i % 2) * 0.12, O2, filled=False) for i in range(4)]
a = Anim(s)
a.step("auto").slide_in(fish, 0, 800).fade(cap, 400)
for i, b in enumerate(fb):
    a.path(b, 0.2 * (i % 2), -3.2, delay=600 + i * 700, dur=3200, repeat="indefinite", vanish=True)
a.pop(w1, 300).wipe(ar1, 600, 400).pop(w2, 800).wipe(ar2, 1100, 400).pop(w3, 1300)
a.step("click").rise(bl[0][0]).rise(bl[0][1]).path(o2m, 5.2, 0, 200, 1800)
a.step("click").rise(bl[1][0]).rise(bl[1][1]).pulse(w3, 200, 500, repeat="3")
a.step("click").rise(bl[2][0]).rise(bl[2][1]).path(co2m, -5.2, 0, 200, 1800)
a.build()

# =====================================================================
# 6. SUCHOZEMSKÉ STAVOVCE – CESTA VZDUCHU
# =====================================================================
s = new_slide(((9.6, 4.2, 5.0), (-1.8, -1.6, 3.6)), 6)
morph(s)
title(s, "Cesta vzduchu do pľúc", "Suchozemské stavovce")
horse = photo(s, "kon.jpg", 7.35, 1.95, w=5.2)
steps = ["nosová dutina", "nosohltan", "hrtan", "priedušnica", "priedušky", "pľúca"]
chips = []
for i, st in enumerate(steps):
    y = 2.05 + i * 0.72
    last = i == len(steps) - 1
    c = box(s, 1.6, y, 3.6, 0.55, TEAL if last else WHITE, MSO_SHAPE.ROUNDED_RECTANGLE,
            line=None if last else (LINE, 1.25))
    label(c, st, 16, WHITE if last else INK, bold=last)
    chips.append(c)
rail = box(s, 1.08, 2.25, 0.05, 3.75, LINE)
air = bubble(s, 0.92, 2.15, 0.36, O2, None)
note = text(s, 7.35, 5.65, 5.4, 0.9,
            ["Dýchanie riadi centrum dýchania v mozgu.",
             "Plazy, vtáky, cicavce – pľúca bohato zriasené."], 14, MUTED)
a = Anim(s)
a.step("auto").pop(horse, 0, 700).wipe(rail, 300, 900, "up")
a.step("click").fade(air, 0, 300)
a.path(air, 0, 3.6, delay=0, dur=3600, appear=False)
for i, c in enumerate(chips):
    a.slide_in(c, 120 + i * 620, 500)
a.pulse(chips[-1], 3800, 600, repeat="2")
a.step("click").rise(note)
a.build()

# =====================================================================
# 7. ŠPECIALISTI – KOŽA A VZDUŠNÉ VAKY
# =====================================================================
s = new_slide(((-2.2, 3.8, 5.2), (10.6, -1.0, 3.6)), 7)
morph(s)
title(s, "Šikovné triky", "Obojživelníky a vtáky")
a = Anim(s)
a.step("auto")
specs = [
    ("Obojživelníky", "kožné dýchanie", ["dýchajú aj kožou", "v zime vydržia dlhšie pod vodou"], TEAL, None),
    ("Vtáky", "vzdušné vaky", ["zásobáreň vzduchu pri lete", "nadľahčujú telo, chladia ho"], O2, "vtak.jpg"),
]
for i, (h, tag, its, col, img) in enumerate(specs):
    x = 0.85 + i * 6.15
    c = box(s, x, 2.05, 5.8, 4.8, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=(LINE, 1))
    ring = box(s, x + 0.4, 2.45, 1.3, 1.3, None, MSO_SHAPE.OVAL, line=(col, 3))
    if img:
        icon = photo(s, img, x + 2.6, 2.4, h=1.55)
    else:
        icon = None
    core = bubble(s, x + 0.72, 2.77, 0.66, col, "O₂", 14)
    ht = text(s, x + 0.4, 4.0, 5, 0.6, h, 26, INK, bold=True)
    tg = box(s, x + 0.42, 4.65, 2.4, 0.42, col, MSO_SHAPE.ROUNDED_RECTANGLE)
    label(tg, tag, 13)
    l1 = text(s, x + 0.4, 5.3, 5.1, 0.5, "– " + its[0], 17, INK)
    l2 = text(s, x + 0.4, 5.85, 5.1, 0.5, "– " + its[1], 17, INK)
    base = i * 600
    if i == 1:
        a.step("click")
        base = 0
    a.rise(c, base, 700, 0.1).pop(ring, base + 250).pop(core, base + 450)
    if icon:
        a.slide_in(icon, base + 500, 900, "right")
    a.rise(ht, base + 500).pop(tg, base + 700).rise(l1, base + 900).rise(l2, base + 1050)
    a.pulse(core, base + 1500, 900, repeat="indefinite", scale=115)
a.build()

# =====================================================================
# 8. VONKAJŠIE vs VNÚTORNÉ DÝCHANIE
# =====================================================================
s = new_slide(((4.2, 5.2, 4.8), (-1.6, -2.0, 4.0)), 8)
morph(s)
title(s, "Vonkajšie a vnútorné dýchanie", "Dve miesta výmeny")
L = box(s, 0.85, 2.1, 3.6, 0.75, O2, MSO_SHAPE.ROUNDED_RECTANGLE); label(L, "vzduch", 18)
M = box(s, 4.85, 2.1, 3.6, 0.75, CO2, MSO_SHAPE.ROUNDED_RECTANGLE); label(M, "krv", 18)
R = box(s, 8.85, 2.1, 3.6, 0.75, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE); label(R, "bunky", 18)
a1 = arrow(s, 4.5, 2.48, 4.8, 2.48, INK, 2.5)
a2 = arrow(s, 8.5, 2.48, 8.8, 2.48, INK, 2.5)
ext = box(s, 0.85, 3.2, 5.6, 2.2, SOFT_B, MSO_SHAPE.ROUNDED_RECTANGLE)
eh = text(s, 1.1, 3.35, 5.1, 0.5, "Vonkajšie", 22, O2, bold=True)
et = text(s, 1.1, 3.95, 5.1, 1.4, "v pľúcnych mechúrikoch:\nvzduch ⇄ krv", 17, INK)
inn = box(s, 6.85, 3.2, 5.6, 2.2, SOFT_T, MSO_SHAPE.ROUNDED_RECTANGLE)
ih = text(s, 7.1, 3.35, 5.1, 0.5, "Vnútorné", 22, TEAL, bold=True)
it = text(s, 7.1, 3.95, 3.4, 1.4, "v tkanivách:\nkrv ⇄ bunky → energia", 17, INK)
mech = photo(s, "mechurik.jpg", 10.6, 3.35, h=1.9)
traveller = bubble(s, 1.0, 5.75, 0.45, O2, "O₂", 10)
foot = text(s, 1.65, 5.75, 10, 0.5, "O₂ putuje: vzduch → krv → bunka      CO₂ ide naspäť do pľúc", 15, MUTED,
            anchor=MSO_ANCHOR.MIDDLE)
a = Anim(s)
a.step("auto").pop(L, 0).wipe(a1, 300, 300).pop(M, 500).wipe(a2, 800, 300).pop(R, 1000)
a.step("click").rise(ext).rise(eh, 200).rise(et, 350).pulse(L, 500, 500).pulse(M, 800, 500)
a.step("click").rise(inn).rise(ih, 200).rise(it, 350).pop(mech, 450, 700).pulse(R, 900, 500)
a.step("click").fade(foot, 0)
a.path(traveller, 0, 0, 200, 3000, pts=[(4.0, -3.25), (8.0, -3.25), (11.0, -3.25)], vanish=True)
a.build()

# =====================================================================
# 9. ZAUJÍMAVOSTI – ZLOŽENIE VZDUCHU
# =====================================================================
s = new_slide(((10.0, -1.8, 5.2), (-1.4, 4.8, 3.8)), 9)
morph(s)
title(s, "Zaujímavosti", "Vedel si, že…")
sub = text(s, 0.85, 2.0, 6, 0.5, "Zloženie vzduchu", 18, MUTED, bold=True)
a = Anim(s)
a.step("auto").fade(sub)
rows = [("dusík", 78, MUTED, "78 %"), ("kyslík", 21, O2, "21 %"), ("CO₂", 0.6, CO2, "0,03 %")]
for i, (n, v, col, txt) in enumerate(rows):
    y = 2.6 + i * 0.95
    nl = text(s, 0.85, y, 1.5, 0.55, n, 18, INK, anchor=MSO_ANCHOR.MIDDLE)
    track = box(s, 2.3, y + 0.12, 4.6, 0.32, LINE, MSO_SHAPE.ROUNDED_RECTANGLE)
    track.adjustments[0] = 0.5
    bar = box(s, 2.3, y + 0.12, max(0.12, 4.6 * v / 78), 0.32, col, MSO_SHAPE.ROUNDED_RECTANGLE)
    bar.adjustments[0] = 0.5
    val = text(s, 7.0, y, 1.3, 0.55, txt, 18, col, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    d = 300 + i * 450
    a.fade(nl, d).fade(track, d).wipe(bar, d + 100, 1100, "left").pop(val, d + 900, 400)
facts = [
    ("Delfíny a veľryby", "dýchajú pľúcami – musia sa vynárať"),
    ("Pôdny vzduch", "je dôležitý pre dážďovky"),
    ("Žaby v zime", "prežijú pod vodou vďaka koži"),
]
for i, (h, d) in enumerate(facts):
    y = 2.05 + i * 1.5
    c = box(s, 8.7, y, 3.9, 1.3, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=(LINE, 1))
    hh = text(s, 8.95, y + 0.15, 3.5, 0.5, h, 18, INK, bold=True)
    dd = text(s, 8.95, y + 0.6, 3.5, 0.6, d, 14, MUTED)
    a.step("click").slide_in(c, 0, 600, "right").rise(hh, 150).rise(dd, 300)
a.build()

# =====================================================================
# 10. ZHRNUTIE
# =====================================================================
s = new_slide(((7.4, -2.6, 7.6), (-2.2, 4.0, 5.0)), 10)
morph(s)
k = text(s, 0.9, 1.0, 8, 0.4, "ZHRNUTIE", 14, TEAL, bold=True)
h = text(s, 0.85, 1.4, 11, 0.9, "Každý dýcha po svojom", 44, INK, bold=True)
chips = [("povrch tela", TEAL), ("žiabre", O2), ("vzdušnice", CO2),
         ("pľúca", TEAL), ("koža", O2), ("vzdušné vaky", CO2)]
a = Anim(s)
a.step("auto").rise(k).rise(h, 150, 800)
cs = []
for i, (n, col) in enumerate(chips):
    x = 0.9 + (i % 3) * 3.85
    y = 3.0 + (i // 3) * 1.25
    c = box(s, x, y, 3.5, 0.95, col, MSO_SHAPE.ROUNDED_RECTANGLE)
    c.adjustments[0] = 0.5
    label(c, n, 20)
    a.pop(c, 600 + i * 180, 500)
    cs.append(c)
thx = text(s, 0.9, 6.0, 11, 0.6, "Ďakujem za pozornosť!", 24, MUTED)
a.step("click").rise(thx)
for i, c in enumerate(cs):
    a.pulse(c, 300 + i * 150, 500, scale=108)
a.build()

out = os.path.join(HERE, "Dychanie_zivocichov.pptx")
prs.save(out)
print("Uložené:", out)
