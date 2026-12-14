"""Animácie a prechod Morph pre python-pptx (vlastné XML)."""
from lxml import etree
SW, SH = 13.333, 7.5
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


