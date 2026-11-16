"""Prezentácia „Dýchanie živočíchov“ (učebnica str. 26–27).

Koncept „kamera“: celá prezentácia je jedno veľké plátno. Každý slajd je
pohľad kamery na jednu scénu. Prechod Morph posúva kameru po tenkej čiare
(cesta kyslíka). Na klik čiara vybehne z obrazu, ďalší klik = kamera ju nasleduje.

Spustenie:  python3 vytvor_grafiku.py && python3 vytvor_prezentaciu.py
"""
import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from lxml import etree
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from animacie import Anim, morph  # noqa: E402

G = os.path.join(HERE, "grafika")
FOTO = os.path.join(HERE, "od_teba")
WEB = os.path.join(HERE, "web")
TEMP = os.path.join(G, "_orez")
os.makedirs(TEMP, exist_ok=True)
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

W, H = 13.333, 7.5

# ---------- minimalistická paleta ----------
BG = RGBColor(0xFB, 0xFB, 0xF9)
INK = RGBColor(0x11, 0x14, 0x16)
GREY = RGBColor(0x5F, 0x66, 0x6B)
LIGHT = RGBColor(0x9A, 0xA1, 0xA5)
TEAL = RGBColor(0x0F, 0xA3, 0x8A)   # kyslík / čiara
CORAL = RGBColor(0xF2, 0x60, 0x3F)  # oxid uhličitý
FONT, FONT_B = "Segoe UI", "Segoe UI Semibold"
LW = 0.035  # hrúbka čiary (palce)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]


def crop(path, w, h, fx=0.5, fy=0.5):
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    r = w / h
    if iw / ih > r:
        nw = int(ih * r)
        x0 = int((iw - nw) * fx)
        im = im.crop((x0, 0, x0 + nw, ih))
    else:
        nh = int(iw / r)
        y0 = int((ih - nh) * fy)
        im = im.crop((0, y0, iw, y0 + nh))
    out = os.path.join(TEMP, f"{os.path.splitext(os.path.basename(path))[0]}_{w:.2f}x{h:.2f}.jpg")
    if not os.path.exists(out):
        im.save(out, quality=92)
    return out


# =====================================================================
# SCÉNY – všetko v lokálnych súradniciach scény (palce)
# =====================================================================
class Scene:
    def __init__(self, col, row, entry, path=(), exit=None, head=False):
        self.col, self.row = col, row
        self.entry = entry        # kam priletí čiara z predošlej scény
        self.ox, self.oy = col * W, row * H
        self.path = path          # čiara v scéne (zoznam bodov)
        self.exit = exit          # odkiaľ čiara vybehne do ďalšej scény
        self.head = head          # šípka na konci prepojenia
        self.items = []           # (id, kind, params, reveal)
        self.anims = []           # funkcie (a, shapes, conn) -> None

    def add(self, kind, reveal=False, **kw):
        iid = f"{len(SCENES)}_{len(self.items)}"
        self.items.append((iid, kind, kw, reveal))
        return iid

    # pohodlné skratky
    def text(self, x, y, w, h, t, size=20, color=GREY, bold=False, align="l", reveal=False, anchor="t"):
        return self.add("text", reveal, x=x, y=y, w=w, h=h, t=t, size=size, color=color, bold=bold,
                        align=align, anchor=anchor)

    def kicker(self, x, y, t):
        return self.text(x, y, 8, 0.35, t.upper(), 12, TEAL, True)

    def title(self, x, y, t, size=54, w=11, h=None, color=INK):
        lines = t.count("\n") + 1
        return self.text(x, y, w, h or (size / 72 * 1.25 * lines + 0.1), t, size, color, True)

    def pic(self, path, x, y, w, h=None, fx=0.5, fy=0.5, raw=False, reveal=False):
        return self.add("pic", reveal, path=path, x=x, y=y, w=w, h=h, fx=fx, fy=fy, raw=raw)

    def dot(self, x, y, d=0.2, color=TEAL, reveal=False):
        return self.add("oval", reveal, x=x - d / 2, y=y - d / 2, w=d, h=d, fill=color)

    def line(self, x1, y1, x2, y2, color=TEAL, head=False, reveal=False, width=LW):
        return self.add("line", reveal, x1=x1, y1=y1, x2=x2, y2=y2, color=color, head=head, width=width)


SCENES = []


def scene(*a, **k):
    s = Scene(*a, **k)
    SCENES.append(s)
    return s


TX = 1.4      # ľavý okraj textu
LX = 0.9      # x zvislej čiary vľavo
RXL = 12.4    # x zvislej čiary vpravo
BY = 6.7      # y vodorovnej čiary dole

# 0 · TITUL ------------------------------------------------------------
s = scene(0, 0, (LX, 2.5), exit=(LX, 2.5))
s.dot(LX, 2.5, 0.24)
s.kicker(TX, 2.25, "Biológia · str. 26 – 27")
s.title(TX, 2.6, "Dýchanie\nživočíchov", 72)
o2t = s.pic(os.path.join(G, "o2.png"), 8.4, 2.2, 4.0, raw=True)
s.anims.append(lambda a, S: a.step("auto").path(S[o2t], 0, 0, 0, 3200, repeat="indefinite", appear=False,
                                                pts=[(0, -0.2), (0, 0)]))

# 1 · DÝCHACIE PLYNY ------------------------------------------------------
s = scene(0, 1, (LX, 1.55), exit=(LX, 1.55))
s.dot(LX, 1.55)
s.kicker(TX, 1.3, "Dýchacie plyny")
s.title(TX, 1.65, "Kyslík\na oxid uhličitý", 50)
s.text(TX, 4.0, 5.6, 1.6, "Pri dýchaní živočíchy získavajú kyslík a vylučujú oxid uhličitý. "
                           "Tieto plyny sa nazývajú dýchacie plyny.", 19)
s.pic(os.path.join(G, "o2.png"), 8.3, 0.9, 3.2, raw=True)
s.text(8.3, 3.05, 4, 0.4, "kyslík  O₂  –  prijímajú", 16, TEAL, True)
s.pic(os.path.join(G, "co2.png"), 8.1, 3.75, 3.9, raw=True)
s.text(8.3, 5.75, 4, 0.4, "oxid uhličitý  CO₂  –  vylučujú", 16, CORAL, True)

# 2 · ENERGIA -------------------------------------------------------------
s = scene(0, 2, (LX, 1.55), exit=(LX, 1.55))
s.dot(LX, 1.55)
s.kicker(TX, 1.3, "Prečo potrebujeme kyslík?")
s.title(TX, 1.6, "Energia", 88, color=TEAL)
s.text(TX, 3.35, 5.8, 1.4, "Kyslík je v bunkách potrebný pri rozklade organických látok (živín), "
                           "pričom sa uvoľňuje energia.", 19)
s.text(TX, 4.85, 5.8, 0.8, "Nedostatok kyslíka v prostredí ohrozuje život.", 19, INK, True)
cell = s.add("oval", x=8.2, y=1.3, w=4.4, h=4.4, fill=None, line=(TEAL, 1.5))
s.text(8.2, 5.85, 4.4, 0.4, "bunka", 14, LIGHT, align="c")
o2s = s.pic(os.path.join(G, "o2.png"), 6.9, 0.6, 1.5, raw=True)
en = s.text(8.2, 3.2, 4.4, 0.6, "energia", 30, TEAL, True, align="c", reveal=True)


def a2(a, S):
    a.step("click").path(S[o2s], 0, 0, 0, 1400, appear=False, pts=[(1.2, 1.2), (2.85, 2.7)], vanish=True)
    a.fade(S[en], 1100, 700)
    return 1900


s.anims.append(a2)

# 3 · DIFÚZIA -------------------------------------------------------------
s = scene(0, 3, (LX, 1.55), exit=(LX, 1.55))
s.dot(LX, 1.55)
s.kicker(TX, 1.3, "Výmena dýchacích plynov")
s.title(TX, 1.6, "Difúzia", 66)
s.text(TX, 2.85, 5.6, 1.6, "Prenikanie častíc látok z miesta s vyššou koncentráciou "
                           "na miesto s nižšou koncentráciou.", 19)
s.text(TX, 4.4, 5.6, 0.9, "Takto prechádzajú plyny cez cytoplazmatickú membránu bunky.", 16, LIGHT)
s.text(7.6, 0.75, 5, 0.35, "tekutina zvonka bunky", 13, LIGHT)
s.line(7.6, 3.35, 12.6, 3.35, CORAL, width=0.03)
s.line(7.6, 3.75, 12.6, 3.75, CORAL, width=0.03)
s.text(7.6, 3.85, 5, 0.35, "cytoplazmatická membrána", 13, CORAL)
s.text(7.6, 6.15, 5, 0.35, "tekutina vnútri bunky", 13, LIGHT)
import random  # noqa: E402
random.seed(3)
for i in range(11):
    s.dot(7.9 + (i % 6) * 0.82 + random.random() * 0.2, 1.4 + (i // 6) * 0.75 + random.random() * 0.25, 0.18)
for (x, y) in [(8.6, 5.2), (11.3, 5.6)]:
    s.dot(x, y, 0.18)
movers = [s.dot(8.0 + i * 1.3, 2.75, 0.2) for i in range(4)]


def a3(a, S):
    a.step("click")
    for i, m in enumerate(movers):
        a.path(S[m], 0, 2.1 + (i % 2) * 0.6, 0, 1800, appear=False)
    return 1900


s.anims.append(a3)

# 4 · BEZSTAVOVCE ---------------------------------------------------------
s = scene(0, 4, (LX, 1.55), [(LX, 1.55), (LX, BY)], exit=(LX, BY))
s.dot(LX, 1.55)
s.kicker(TX, 1.3, "Bezstavovce")
s.title(TX, 1.6, "Ako dýchajú\nbezstavovce?", 54)
s.text(TX, 4.2, 11, 0.6, "povrchom tela    ·    žiabrami    ·    vzdušnicami", 26, TEAL, True)

# 5–7 · TRI SPÔSOBY (kamera ide doprava) ---------------------------------
three = [
    ("Povrch tela", "Bezstavovce · 1",
     "Pri jednobunkových a drobných živočíchoch (nezmar, dážďovka, drobné článkonožce) "
     "zabezpečuje dýchanie povrch tela.",
     "Dážďovka dýcha povrchom tela.", os.path.join(FOTO, "dazdovka.png"), "right", 0.4),
    ("Žiabre", "Bezstavovce · 2",
     "Vodné bezstavovce prijímajú kyslík z vody žiabrami. Majú jednoduchšiu stavbu ako pri rybách.",
     "Larva podenky má vonkajšie žiabre.", os.path.join(WEB, "larva.jpg"), "left", 0.5),
    ("Vzdušnice", "Bezstavovce · 3",
     "Hmyz dýcha vzdušnicami – rozvetvenými rúrkami, ktoré prechádzajú celým telom.",
     "Kyslík privádzajú priamo k bunkám.", os.path.join(WEB, "vzdusnice.jpg"), "right", 0.4),
]
for i, (t, k, body, small, img, side, fx) in enumerate(three):
    last = i == 2
    s = scene(1 + i, 4, (LX, BY), [(LX, BY), (RXL, BY)] if last else (), exit=(RXL, BY) if last else (LX, BY))
    s.dot(LX, BY)
    px, tx = (6.9, TX) if side == "right" else (0.9, 7.6)
    s.pic(img, px, 0.7, 5.6, 5.4, fx=fx)
    s.kicker(tx, 1.3, k)
    s.title(tx, 1.6, t, 54, w=5.6)
    s.text(tx, 2.75, 4.9, 2.0, body, 18)
    s.text(tx, 4.75, 4.9, 0.9, small, 16, INK, True)

# 8 · RYBY ----------------------------------------------------------------
s = scene(3, 5, (RXL, 0.95), exit=(5.95, 6.15), head=True)
s.dot(RXL, 0.95)
s.kicker(TX, 0.7, "Vodné stavovce")
s.title(TX, 1.0, "Ryby dýchajú žiabrami", 48)
s.pic(os.path.join(FOTO, "ryba.jpg"), 0.9, 1.95, 6.3, 3.6)
s.text(7.9, 2.6, 4.3, 1.6, "Ryby a larvy obojživelníkov prijímajú kyslík z vody. "
                           "Kyslík preniká žiabrami z vody do krvi.", 18)
s.text(TX, 5.85, 1.3, 0.6, "voda", 24, TEAL, True)
s.line(2.55, 6.15, 4.25, 6.15, TEAL, head=True)
s.text(4.45, 5.85, 1.5, 0.6, "žiabre", 24, INK, True)

# 9 · KRV -----------------------------------------------------------------
s = scene(4, 5, (1.15, 6.15), [(2.2, 6.15), (RXL, 6.15)], exit=(RXL, 6.15))
s.text(1.3, 5.85, 0.9, 0.6, "krv", 24, CORAL, True)
s.kicker(TX, 0.7, "V krvi")
s.title(TX, 1.0, "Červené krvinky", 48)
s.text(TX, 2.15, 5.8, 1.3, "V krvi prenášajú kyslík červené krvinky do všetkých telesných tkanív.", 19)
s.text(TX, 3.55, 5.8, 1.3, "Oxid uhličitý preniká z krvi do vody cez žiabre.", 19, INK, True)
co2k = s.pic(os.path.join(G, "co2.png"), 8.2, 2.0, 3.8, raw=True)
s.text(8.2, 4.05, 3.8, 0.4, "oxid uhličitý → do vody", 14, CORAL, align="c")


def a9(a, S):
    a.step("click").path(S[co2k], 0, 0, 0, 1600, appear=False, pts=[(1.5, -1.2), (3.2, -3.4)], vanish=True)
    return 1300


s.anims.append(a9)

# 10 · SUCHOZEMSKÉ STAVOVCE -----------------------------------------------
s = scene(4, 6, (RXL, 0.95), exit=(RXL, 0.95))
s.dot(RXL, 0.95)
s.kicker(TX, 0.7, "Suchozemské stavovce")
s.title(TX, 1.0, "Kyslík zo vzduchu", 48)
s.pic(os.path.join(FOTO, "kon.jpg"), 0.9, 1.95, 6.3, 4.6, fx=0.3)
s.text(7.9, 2.4, 4.1, 1.3, "Suchozemské stavovce prijímajú kyslík zo vzduchu.", 19)
s.text(7.9, 3.75, 4.1, 1.3, "Cez dýchacie cesty sa dostáva do pľúc.", 19, INK, True)
s.text(7.9, 5.1, 4.1, 1.0, "Dýchanie riadi centrum dýchania v mozgu.", 15, LIGHT)

# 11–12 · DÝCHACIE CESTY (kamera ide doprava) -----------------------------
CY = 5.3
s = scene(4, 7, (RXL, 0.6), [(RXL, 0.6), (LX, 0.6), (LX, CY)], exit=(LX, CY))
s.kicker(TX, 1.0, "Pri nádychu")
s.title(TX, 1.3, "Dýchacie cesty", 54)
s.text(TX, 2.45, 7.5, 1.2, "Vzduch sa dostáva do nosovej dutiny a postupuje cez nosohltan, "
                           "hrtan, priedušnicu a priedušky do pľúc.", 18)
for x, n in [(2.0, "nosová dutina"), (6.0, "nosohltan"), (10.0, "hrtan")]:
    s.dot(x, CY, 0.22)
    s.text(x - 1.2, CY - 0.75, 2.4, 0.5, n, 20, INK, True, align="c")
air1 = s.dot(LX, CY, 0.3, TEAL)


def a11(a, S):
    a.step("click").path(S[air1], 0, 0, 0, 1450, appear=False, pts=[(13.0, 0)])
    return 0


s.anims.append(a11)

s = scene(5, 7, (2.0, CY), [(2.0, CY), (RXL, CY)], exit=(RXL, CY))
for x, n in [(2.0, "priedušnica"), (6.0, "priedušky")]:
    s.dot(x, CY, 0.22)
    s.text(x - 1.2, CY - 0.75, 2.4, 0.5, n, 20, INK, True, align="c")
s.dot(10.0, CY, 0.34)
s.text(8.8, CY - 0.8, 2.4, 0.55, "pľúca", 24, TEAL, True, align="c")
s.pic(os.path.join(FOTO, "pluca.jpg"), 8.25, 0.6, 3.5, 3.6)
s.kicker(TX, 1.0, "Cieľ")
s.title(TX, 1.3, "Pľúca", 54)
s.text(TX, 2.45, 5.8, 1.3, "Plazy, vtáky a cicavce majú pľúca bohato zriasené.", 18)
air2 = s.dot(0.3, CY, 0.3, TEAL)


def a12(a, S):
    a.step("click").path(S[air2], 9.7, 0, 0, 2000, appear=False)
    return 2100


s.anims.append(a12)

# 13 · OBOJŽIVELNÍKY -------------------------------------------------------
s = scene(5, 8, (RXL, 0.95), [(RXL, 0.95), (RXL, BY)], exit=(RXL, BY))
s.dot(RXL, 0.95)
s.pic(os.path.join(FOTO, "zaba.jpg"), 0.9, 0.7, 5.6, 5.5, fx=0.55)
s.kicker(7.2, 1.3, "Obojživelníky")
s.title(7.2, 1.6, "Kožné\ndýchanie", 50, w=5)
s.text(7.2, 3.7, 4.9, 1.4, "Kyslík prijímajú aj kožou – zväčšuje sa tak príjem kyslíka.", 18)
s.text(7.2, 4.9, 4.9, 1.4, "V zime vydržia dlhší čas pod vodou – kyslík prijímajú z vody povrchom tela.",
       15, INK, True)

# 14 · VTÁKY ---------------------------------------------------------------
s = scene(6, 8, (LX, BY), exit=(LX, BY))
s.dot(LX, BY)
s.pic(os.path.join(FOTO, "vtak.jpg"), 6.9, 0.7, 5.6, 5.5, fx=0.45)
s.kicker(TX, 1.3, "Vtáky")
s.title(TX, 1.6, "Vzdušné\nvaky", 50, w=5.2)
s.text(TX, 3.7, 5.0, 1.0, "Sú zásobárne vzduchu pri lietaní.", 18)
s.text(TX, 4.55, 5.0, 1.4, "Nadľahčujú telo vtáka pri lete a zúčastňujú sa na termoregulácii.", 15, INK, True)


# 15–16 · VONKAJŠIE / VNÚTORNÉ --------------------------------------------
def exchange(row, kick, ttl, body, left, right, lcol, rcol):
    s = scene(6, row, (LX, 1.55), exit=(LX, 1.55))
    s.dot(LX, 1.55)
    s.kicker(TX, 1.3, kick)
    s.title(TX, 1.6, ttl, 50, w=6.2)
    s.text(TX, 3.7, 5.6, 1.8, body, 18)
    s.text(6.9, 3.45, 2.4, 0.8, left, 36, lcol, True, align="c")
    s.text(10.5, 3.45, 2.4, 0.8, right, 36, rcol, True, align="c")
    ar1 = s.line(9.25, 3.65, 10.55, 3.65, TEAL, head=True, reveal=True)
    ar2 = s.line(10.55, 4.25, 9.25, 4.25, CORAL, head=True, reveal=True)
    s.text(8.4, 2.95, 3.0, 0.45, "kyslík", 15, TEAL, align="c", reveal=True)
    l2 = s.items[-1][0]
    s.text(8.4, 4.5, 3.0, 0.45, "oxid uhličitý", 15, CORAL, align="c", reveal=True)
    l3 = s.items[-1][0]

    def an(a, S):
        a.step("click").wipe(S[ar1][0], 0, 700, "left").wipe(S[ar2][0], 0, 700, "right")
        a.fade(S[ar1][1], 650, 200).fade(S[ar2][1], 650, 200)
        a.fade(S[l2], 0, 700).fade(S[l3], 0, 700)
        return 900

    s.anims.append(an)
    return s


exchange(9, "Podľa miesta výmeny", "Vonkajšie\ndýchanie",
         "Výmena dýchacích plynov v pľúcnych mechúrikoch medzi vzduchom a krvou.",
         "vzduch", "krv", INK, CORAL)
exchange(10, "Podľa miesta výmeny", "Vnútorné\ndýchanie",
         "Výmena dýchacích plynov medzi krvou a bunkami. Bunky využívajú kyslík na rozklad "
         "organických látok – uvoľňuje sa energia.",
         "krv", "bunky", CORAL, TEAL)

# 17 · ZLOŽENIE VZDUCHU ----------------------------------------------------
s = scene(6, 11, (LX, 1.55), [(LX, 1.55), (LX, BY)], exit=(LX, BY))
s.dot(LX, 1.55)
s.kicker(TX, 1.3, "Zaujímavosti")
s.title(TX, 1.6, "Čo je vo vzduchu?", 50)
for i, (num, lab, col) in enumerate([("21 %", "kyslík", TEAL), ("78 %", "dusík", INK),
                                     ("0,03 %", "oxid uhličitý", CORAL)]):
    x = TX + i * 3.9
    s.text(x, 3.0, 3.8, 1.2, num, 66, col, True)
    s.text(x + 0.05, 4.3, 3.6, 0.5, lab, 18, GREY)

# 18 · DELFÍNY -------------------------------------------------------------
s = scene(7, 11, (LX, BY), [(LX, BY), (RXL, BY)], exit=(RXL, BY))
s.dot(LX, BY)
s.pic(os.path.join(FOTO, "delfin.jpg"), 6.9, 0.7, 5.6, 5.4, fx=0.45)
s.kicker(TX, 1.3, "Zaujímavosti")
s.title(TX, 1.6, "Delfíny\na veľryby", 50, w=5.2)
s.text(TX, 3.7, 5.0, 1.2, "Morské cicavce dýchajú pľúcami.", 19)
s.text(TX, 4.55, 5.0, 1.4, "V pôde je pôdny vzduch – dôležitý pre dýchanie pôdnych organizmov, napr. dážďovky.",
       15, INK, True)

# 19 · KONIEC --------------------------------------------------------------
s = scene(7, 12, (RXL, 3.6))
end = s.dot(RXL, 3.6, 0.42)
s.title(TX, 2.3, "Ďakujem\nza pozornosť", 66)
s.anims.append(lambda a, S: a.step("auto").pulse(S[end], 0, 1600, repeat="indefinite", scale=130))


# =====================================================================
# KRESLENIE
# =====================================================================
def rgb_hex(c):
    return str(c)


def draw(sl, kind, kw, dx, dy, name):
    """dx, dy = posun sveta voči kamere (palce)."""
    shp = None
    if kind == "text":
        tb = sl.shapes.add_textbox(Inches(kw["x"] + dx), Inches(kw["y"] + dy), Inches(kw["w"]), Inches(kw["h"]))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.TOP
        for i, ln in enumerate(kw["t"].split("\n")):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[kw["align"]]
            p.line_spacing = 0.95 if kw["size"] >= 40 else 1.15
            r = p.add_run()
            r.text = ln
            r.font.size, r.font.color.rgb = Pt(kw["size"]), kw["color"]
            r.font.name = FONT_B if kw["bold"] else FONT
        shp = tb
    elif kind == "pic":
        if kw["raw"]:
            shp = sl.shapes.add_picture(kw["path"], Inches(kw["x"] + dx), Inches(kw["y"] + dy), width=Inches(kw["w"]))
        else:
            p = crop(kw["path"], kw["w"], kw["h"], kw["fx"], kw["fy"])
            shp = sl.shapes.add_picture(p, Inches(kw["x"] + dx), Inches(kw["y"] + dy),
                                        Inches(kw["w"]), Inches(kw["h"]))
    elif kind == "oval":
        shp = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(kw["x"] + dx), Inches(kw["y"] + dy),
                                  Inches(kw["w"]), Inches(kw["h"]))
        if kw.get("fill") is None:
            shp.fill.background()
        else:
            shp.fill.solid()
            shp.fill.fore_color.rgb = kw["fill"]
        if kw.get("line"):
            shp.line.color.rgb, shp.line.width = kw["line"][0], Pt(kw["line"][1])
        else:
            shp.line.fill.background()
        shp.shadow.inherit = False
    elif kind == "line":
        x1, y1, x2, y2, t = kw["x1"], kw["y1"], kw["x2"], kw["y2"], kw["width"]
        head = kw["head"]
        hs = 0.16
        # skrátenie pre hrot šípky
        if head:
            if x1 == x2:
                y2 = y2 - hs if y2 > y1 else y2 + hs
            else:
                x2 = x2 - hs if x2 > x1 else x2 + hs
        if x1 == x2:   # zvislá
            x, y, w, h = x1 - t / 2, min(y1, y2) - t / 2, t, abs(y2 - y1) + t
        else:          # vodorovná
            x, y, w, h = min(x1, x2) - t / 2, y1 - t / 2, abs(x2 - x1) + t, t
        bar = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x + dx), Inches(y + dy), Inches(w), Inches(h))
        bar.fill.solid()
        bar.fill.fore_color.rgb = kw["color"]
        bar.line.fill.background()
        bar.shadow.inherit = False
        shp = bar
        if head:
            ex, ey = kw["x2"], kw["y2"]
            tri = sl.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(ex - hs + dx), Inches(ey - hs + dy),
                                      Inches(hs * 2), Inches(hs * 2))
            tri.fill.solid()
            tri.fill.fore_color.rgb = kw["color"]
            tri.line.fill.background()
            tri.shadow.inherit = False
            if x1 == kw["x2"]:
                tri.rotation = 180 if kw["y2"] > y1 else 0
            else:
                tri.rotation = 90 if kw["x2"] > x1 else 270
            tri.name = name + "h"
            shp = (bar, tri)
    if isinstance(shp, tuple):
        shp[0].name, shp[1].name = name, name + "h"
    else:
        shp.name = name
    return shp


def path_items(sc, si):
    """Čiara v scéne → zoznam segmentov (na rohoch predĺžené o polovicu hrúbky)."""
    out = []
    for j in range(len(sc.path) - 1):
        (x1, y1), (x2, y2) = sc.path[j], sc.path[j + 1]
        out.append((f"p{si}_{j}", "line", dict(x1=x1, y1=y1, x2=x2, y2=y2, color=TEAL, head=False, width=LW)))
    return out


def conn_item(si):
    """Prepojenie zo scény si do si+1 (vo svetových súradniciach scény si)."""
    a, b = SCENES[si], SCENES[si + 1]
    ex, ey = a.exit
    nx, ny = b.entry
    nx += b.ox - a.ox
    ny += b.oy - a.oy
    assert ex == nx or ey == ny, f"prepojenie {si} nie je rovné: {(ex, ey)} -> {(nx, ny)}"
    return (f"c{si}", "line", dict(x1=ex, y1=ey, x2=nx, y2=ny, color=TEAL, head=a.head, width=LW))


def wipe_dir(kw):
    if kw["x1"] == kw["x2"]:
        return "up" if kw["y2"] > kw["y1"] else "down"
    return "left" if kw["x2"] > kw["x1"] else "right"


for k, cam in enumerate(SCENES):
    sl = prs.slides.add_slide(BLANK)
    sl.background.fill.solid()
    sl.background.fill.fore_color.rgb = BG
    morph(sl, 1600)
    shapes = {}
    for si in (k - 1, k, k + 1):
        if not 0 <= si < len(SCENES):
            continue
        sc = SCENES[si]
        dx, dy = sc.ox - cam.ox, sc.oy - cam.oy
        for pid, kind, kw in path_items(sc, si):
            draw(sl, kind, kw, dx, dy, "!!" + pid)
        for iid, kind, kw, reveal in sc.items:
            if reveal and si > k:
                continue
            shapes[iid] = draw(sl, kind, kw, dx, dy, "!!i" + iid)
    # prepojenia: staršie statické, vlastné vybehne na klik
    for si in (k - 2, k - 1):
        if si >= 0 and SCENES[si].exit:
            pid, kind, kw = conn_item(si)
            draw(sl, kind, kw, SCENES[si].ox - cam.ox, SCENES[si].oy - cam.oy, "!!" + pid)
    a = Anim(sl)
    delay = 0
    for fn in cam.anims:
        r = fn(a, shapes)
        delay = r if isinstance(r, int) else 0
    if cam.exit and k + 1 < len(SCENES):
        pid, kind, kw = conn_item(k)
        c = draw(sl, kind, kw, 0, 0, "!!" + pid)
        bar, tri = c if isinstance(c, tuple) else (c, None)
        if not a.steps or a.steps[-1][0] != "click":
            a.step("click")
        ln = abs(kw["x2"] - kw["x1"]) + abs(kw["y2"] - kw["y1"])
        dur = int(max(600, ln * 110))
        a.wipe(bar, delay, dur, wipe_dir(kw))
        if tri is not None:
            a.fade(tri, delay + dur - 50, 200)
    if a.steps:
        a.build()

out = os.path.join(HERE, "Dychanie_zivocichov.pptx")
prs.save(out)
print("Uložené:", out, "–", len(SCENES), "slajdov")
