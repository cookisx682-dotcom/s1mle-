"""Score and sound effects for My First Mech, synthesised. 120 BPM, D minor -> D major, 40 s, cuts on beats.
Times in the main part are written on the 30 s cut; W() moves them to the 40 s film (intro +5.5, his-eyes shot +2.5, frozen step +2)."""
import numpy as np, sys
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 48000; N = SR*40; rng = np.random.default_rng(4); B = .5
ST = dict(s01=0, s02=3, s03=5.5, s04=8, s05=11.5, s06=14, s07=16, s08=19.5, s09=21.5, s10=24.5, s11=26.5, s12=27.5)
at = lambda s, f: ST[s]+(f-1)/24+1/24*.6          # sound lands just after its picture
RAW = [False]
def flt(x, f, k='low', o=2): return sosfilt(butter(o, np.array(f)/(SR/2), k, output='sos'), x)
def T(d): return np.arange(int(d*SR))/SR
def env(d, a=.005, r=.1): t = T(d); return np.minimum(1, t/a)*np.minimum(1, np.maximum(0, (d-t)/r))
hz = lambda m: 440*2**((m-69)/12)
W = lambda t: t+5.5+(2.5 if t >= 5.49 else 0)+(2 if t >= 25.5 else 0)
class Bus:
    def __init__(s): s.b = np.zeros((N+SR*6, 2))
    def add(s, x, t, g=1., pan=0., raw=False):
        i = int((t if raw or RAW[0] else W(t))*SR); j = min(len(s.b), i+len(x))
        if i < 0 or j <= i: return
        x = x[:j-i]; x = x if x.ndim == 2 else np.stack([x*np.cos((pan+1)*np.pi/4), x*np.sin((pan+1)*np.pi/4)], 1)*1.2; s.b[i:j] += x*g
mus, wet, drm, fx, fxw = (Bus() for _ in range(5))
# ------------------------------------------------ instruments
def saws(f, d, n=7, det=.012, cut=1800, a=.3, r=.6):
    t = T(d); o = np.zeros((len(t), 2))
    for i in range(n):
        q = f*(1+det*(i/(n-1)-.5)*2); w = 2*((t*q+rng.random()) % 1)-1; p = (i/(n-1)-.5)*1.4; o += np.stack([w*(1-p), w*(1+p)], 1)
    o = np.stack([flt(o[:, c], cut) for c in (0, 1)], 1)/n; return o*env(d, a, r)[:, None]
def pluck(f, d=.45, br=1.): t = T(d); return (np.sin(2*np.pi*f*t+2.2*br*np.exp(-t*14)*np.sin(2*np.pi*f*2*t))+.35*np.sin(2*np.pi*f*3.0*t)*np.exp(-t*16))*np.exp(-t*7.5)*env(d, .002, .05)
def keys(f, d=2.2): t = T(d); return sum(a*np.sin(2*np.pi*f*h*(1+.0004*h*h)*t)*np.exp(-t*(1.6+h*.9)) for h, a in ((1, 1), (2, .5), (3, .22), (4, .12), (5, .06)))*env(d, .004, .2)
def bass(f, d): t = T(d); return np.tanh(1.8*(np.sin(2*np.pi*f*t)+.45*flt(2*((t*f) % 1)-1, 420)))*env(d, .006, .05)
def kick(g=1.): t = T(.45); return np.sin(2*np.pi*(46*t+34*(1-np.exp(-t*28))/28*3.2))*np.exp(-t*8)*g+flt(rng.normal(0, 1, len(t)), 3500, 'high')*np.exp(-t*220)*.25
def snare(): t = T(.32); n = rng.normal(0, 1, len(t)); return flt(n, (900, 9000), 'band')*np.exp(-t*17)*.55+np.sin(2*np.pi*185*t)*np.exp(-t*24)*.5
def hat(o=0): t = T(.22 if o else .06); return flt(rng.normal(0, 1, len(t)), 7500, 'high')*np.exp(-t*(16 if o else 70))*.3
def boom(d=3., f=38): t = T(d); return np.tanh(1.6*np.sin(2*np.pi*(f*t+22*(1-np.exp(-t*9))/9*1.6))*np.exp(-t*1.5))+flt(rng.normal(0, 1, len(t)), 240)*np.exp(-t*4)*1.4
def whoosh(d, lo=300, hi=5000, pk=.7):
    t = T(d); n = rng.normal(0, 1, len(t)); u = t/d; e = np.where(u < pk, (u/pk)**2.2, ((1-u)/(1-pk))**1.4); bands = np.geomspace(lo, hi, 7); o = 0
    for i in range(6): c = i/5; o = o+flt(n, (bands[i], bands[i+1]), 'band')*np.exp(-((np.minimum(u/pk, 1)-c)**2)/.06)
    return o*e
def servo(d, f0=180, f1=420): t = T(d); u = t/d; f = f0+(f1-f0)*np.sin(np.pi*u); p = 2*np.pi*np.cumsum(f)/SR; return flt((np.sign(np.sin(p))*.35+np.sin(p*2.01)*.4+np.sin(p*7.03)*.12)*(.8+.2*np.sin(2*np.pi*34*t)), 2600)*env(d, .04, .08)
def clank(f=900, d=.5): t = T(d); return sum(a*np.sin(2*np.pi*f*r*t+i)*np.exp(-t*(9+i*5)) for i, (r, a) in enumerate(((1, 1), (1.51, .7), (2.27, .55), (3.4, .4), (4.9, .25))))*env(d, .001, .05)+flt(rng.normal(0, 1, len(t)), 2500, 'high')*np.exp(-t*90)*.6
def zap(d): t = T(d); g = (flt(rng.random(len(t)), 60) > .5+.02*rng.normal()).astype(float); return flt(rng.normal(0, 1, len(t)), (1800, 9000), 'band')*(rng.random(len(t)) > .6)*np.repeat(rng.random(len(t)//600+1) > .42, 600)[:len(t)]*env(d, .002, .1)
# ------------------------------------------------ score: Dm Bb F C / finale D major lift
CH = {"Dm": (50, 57, 62, 65), "Bb": (46, 53, 58, 65), "F": (53, 57, 60, 65), "C": (48, 55, 60, 64), "Gm": (43, 55, 58, 62), "A": (45, 57, 61, 64), "D": (50, 57, 62, 66), "G": (43, 55, 59, 67)}
def pad(c, t, d, g=.3, cut=1500, a=.3, r=.7):
    for m in CH[c]: x = saws(hz(m), d+r*.6, cut=cut, a=a, r=r); mus.add(x, t, g*.42); wet.add(x, t, g*.3)
for t, m in ((0.05, 62), (.5, 65), (1., 69), (1.5, 74), (2., 72), (2.5, 69)): x = keys(hz(m)); mus.add(x, t, .16, -.2); wet.add(x, t, .16)
pad("Dm", 0, 2.6, .16, 700, 1.2); pad("Bb", 3, 2.5, .24, 1100, .4)
seq = [("Dm", 5.5, 2.5), ("Dm", 8, 2), ("Bb", 10, 1.5), ("F", 11.5, 2.5), ("C", 14, 2)]
for c, t, d in seq: pad(c, t, d, .27, 1700, .08)
for c, t, d in (("Gm", 16, 1.12), ("A", 17.95, .8)): pad(c, t, d, .20, 900, .1)
pad("D", 18.8, .7, .26, 2200, .03); pad("Dm", 19.5, 2.0, .24, 1500, .05, .3)
def arp(t0, t1, ch, g, step=.125, oct_=12, br=1.):
    t = t0; i = 0
    while t < t1-.01:
        c = CH[ch(t)]; m = c[(0, 2, 1, 3, 2, 3, 1, 2)[i % 8]]+oct_+(12 if i % 8 in (3, 5) else 0); x = pluck(hz(m), br=br); p = .5*(-1)**i; mus.add(x, t, g*(1 if i % 4 == 0 else .72), p); wet.add(x, t, g*.45, -p); t += step; i += 1
which = lambda t: next((c for c, a, d in reversed(seq) if t >= a-.01), "Bb")
arp(3, 5.5, lambda t: "Bb", .075, .25, br=.6); arp(5.5, 16, which, .095); arp(16, 17.1, lambda t: "Gm", .06, br=.5); arp(18, 18.8, lambda t: "A", .07); arp(18.8, 21.4, lambda t: "D" if t < 19.45 else "Dm", .09)
def groove(t0, t1, lvl=1., four=True):
    b = 0; t = t0
    while t < t1-.01:
        drm.add(kick(), t, .62*lvl)
        if b % 2: drm.add(snare(), t, .34*lvl); wet.add(snare(), t, .07)
        for q in range(4): drm.add(hat(q == 2), t+q*.125, (.22, .10, .20, .12)[q]*lvl, .3)
        b += 1; t += B
def bline(t0, t1, g=.30):
    t = t0; i = 0
    while t < t1-.01: r = CH[which(t)][0]-12; r = r if r > 32 else r+12; mus.add(bass(hz(r), .22), t, g*(1 if i % 2 == 0 else .7)); t += .25; i += 1
for i in range(20): drm.add(snare(), 12.25+i*.0625, .02+.010*i, raw=True)
groove(5.5, 16); bline(5.5, 16); groove(19.5, 21.25, .85)
for t in (18.8, 19.05, 19.3): drm.add(kick(), t, .5)
t = 19.5
while t < 21.3: mus.add(bass(hz(38), .22), t, .28); t += .25
# darkness -> activation
x = saws(hz(26), 3.4, cut=260, a=.8, r=.5); mus.add(x, 21.5, .75); wet.add(x, 21.5, .2)
for i, t in enumerate((24.5, 25.0, 25.5)): drm.add(kick(.8), t, .5+.08*i)
pad("Bb", 23.0, 1.5, .24, 900, .02); pad("C", 24.5, 1.3, .26, 1200, .3, .1); arp(23.0, 25.5, lambda t: "Bb" if t < 24.5 else "C", .06, .125, br=.8)
pad("G", 26.3, 1.3, .26, 1500, .5, .3)
# finale
for c, t, d, g in (("D", 27.5, 2.5, .42),): pad(c, t, d, g, 3000, .02, 1.6)
x = bass(hz(38), 2.4)*np.exp(-T(2.4)*.8); mus.add(x, 27.5, .42); drm.add(boom(2.6, 40), 27.5, .42); arp(27.5, 29.5, lambda t: "D", .085); 
for t, m in ((27.5, 74), (28., 78), (28.5, 81), (29., 86)): x = keys(hz(m), 2.4); mus.add(x, t, .16); wet.add(x, t, .2)
for t in (27.5, 28, 28.5, 29): drm.add(kick(), t, .4)
# ------------------------------------------------ effects
for i in range(17):                                              # pencil on paper
    d = rng.uniform(.07, .16); n = flt(rng.normal(0, 1, int(d*SR)), (2200, 7800), 'band')*env(d, .02, .04)*(.6+.4*np.sin(2*np.pi*rng.uniform(18, 34)*T(d)[:int(d*SR)])); fx.add(n, .08+i*.168+rng.uniform(-.02, .02), .16, rng.uniform(-.1, .3))
u = T(1.6); x = np.sin(2*np.pi*np.cumsum(260+520*(u/1.6)**1.5)/SR)*.4+np.sin(2*np.pi*np.cumsum(390+780*(u/1.6)**1.5)/SR)*.2; x *= env(1.6, .3, .3)*(.7+.3*np.sin(2*np.pi*11*u)); fx.add(x, 3.0, .07); fxw.add(x, 3.0, .10)
for i, t in enumerate((5.62, 5.86, 6.08, 6.33, 6.56, 6.78, 7.02, 7.24, 7.42)): x = clank(rng.uniform(420, 1100)); fx.add(x, t, .15, rng.uniform(-.7, .7)); fxw.add(x, t, .10); fx.add(servo(.22, 160, 300+40*i), t-.15, .06, rng.uniform(-.6, .6))
for f0 in (12, 20, 30, 36, 44): fx.add(zap(.28), at("s03", f0), .10, rng.uniform(-.5, .5))
fx.add(whoosh(.7, 400, 6000), 8.12, .28); x = clank(1300, .3); fx.add(x, 8.9, .10)
u = T(2.4); f = 90+210*np.clip(u/.7, 0, 1); p = 2*np.pi*np.cumsum(f)/SR; x = (np.sin(p)+.4*np.sin(3*p)+.2*np.sin(8*p))*env(2.4, .3, .5)*(.8+.2*np.sin(2*np.pi*22*u)); fx.add(x, 8.3, .07)
for i in range(22): t = T(.03); fx.add(flt(rng.normal(0, 1, len(t)), (2500, 7000), 'band')*np.exp(-t*160), 8.9+i*.066, .12, .2)
fx.add(whoosh(.5, 300, 4000, .85), at("s04", 53), .22); x = clank(700, .35); fx.add(x, at("s04", 66), .20); fx.add(servo(.85, 150, 330), at("s04", 62), .12)
x = clank(2100, .12); fx.add(x, at("s05", 13), .30, .4); u = T(1.); x = np.sin(2*np.pi*np.cumsum(120+700*(u)**2)/SR)*env(1., .05, .3); fx.add(x, at("s05", 14), .10); fxw.add(x, at("s05", 14), .10)
def beep(f, d=.09): t = T(d); return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*env(d, .003, .04)
fx.add(servo(.9, 210, 300), at("s06", 2), .08)
for i, (f0, h) in enumerate(((14, 1175), (20, 1397), (26, 1760))): [(fx.add(beep(h), at("s06", f0)+q*.085, .11, (-.1, .4, .3)[i]), fxw.add(beep(h), at("s06", f0)+q*.085, .06)) for q in (0, 1)]
for t0, t1 in ((16.03, 16.95), (17.68, 18.2)):                    # keyboard
    t = t0
    while t < t1: x = flt(rng.normal(0, 1, int(.03*SR)), (1200, 6000), 'band')*np.exp(-T(.03)*170); fx.add(x, t, .26*rng.uniform(.6, 1), -.2); t += rng.uniform(.06, .115)
for q in (0, .14): u = T(.13); fx.add((np.sign(np.sin(2*np.pi*(185-40*(q > 0))*u))*.5)*env(.13, .004, .03), at("s07", 28)+q, .16)
x = whoosh(.5, 120, 900, .2); fx.add(x, at("s07", 29), .5); fx.add(boom(.7, 50), at("s07", 36), .22)
for i, m in enumerate((74, 78, 81)): fx.add(beep(hz(m), .16), at("s07", 67)+i*.075, .10); fxw.add(beep(hz(m), .16), at("s07", 67)+i*.075, .08)
fx.add(zap(.62), 19.5, .30, .1); fx.add(servo(.55, 120, 520), 19.5, .13)
for i in range(2):
    for j in range(7): x = clank(2600, .04); fx.add(x, at("s08", 17+i*12)+j*.045, .09, .2)
x = clank(1500, .3); fx.add(x, at("s08", 40), .13); fx.add(beep(1175, .12), at("s08", 41), .08)
x = clank(520, .25); fx.add(x, at("s09", 11), .36); fxw.add(x, at("s09", 11), .25)
u = T(1.15); x = (np.sin(2*np.pi*np.cumsum(42+240*(u/1.15)**2.2)/SR)+.3*np.sin(2*np.pi*np.cumsum(84+900*(u/1.15)**2.6)/SR))*env(1.15, .2, .02)*(u/1.15)**.7; fx.add(x, at("s09", 34)-1.15, .20); fx.add(whoosh(1.0, 200, 8000, .96), at("s09", 34)-.97, .26)
x = boom(2.2, 44); fx.add(x, at("s09", 34), .55); fxw.add(x, at("s09", 34), .2); x = keys(hz(86), 1.6)+keys(hz(93), 1.6)*.6; fxw.add(x, at("s09", 34), .16)
u = T(3.2); x = (np.sin(2*np.pi*55*u)+.5*np.sin(2*np.pi*110.5*u)+.25*np.sin(2*np.pi*221*u))*env(3.2, .5, .6)*(.85+.15*np.sin(2*np.pi*6*u)); fx.add(x, 23.0, .06)
fx.add(servo(.62, 90, 260), at("s10", 6), .22, .2); fx.add(servo(.5, 240, 110), at("s10", 19), .20, .2); fx.add(flt(rng.normal(0, 1, int(.5*SR)), 2600, 'high')*env(.5, .01, .45)*np.exp(-T(.5)*7), at("s10", 5), .14)
S = at("s10", 32); x = boom(3.2, 34); fx.add(x, S, .95); fxw.add(x, S, .3); x = clank(210, .9); fx.add(x, S, .34); fxw.add(x, S, .25)
u = T(1.3); fx.add(sum(np.sin(2*np.pi*q*u) for q in (1480, 2110, 2790))*np.exp(-u*4)*(rng.random(len(u)) > .4)*np.abs(np.sin(2*np.pi*15*u)), S+.05, .018, -.4)
for t, d, g in ((3, .5, .12), (5.5, .5, .15), (11.5, .45, .13), (14, .5, .13), (24.5, .5, .10), (27.5, 1.2, .24)): fx.add(whoosh(d, 250, 6500, .85), t-d*.85, g)
# ------------------------------------------------ added scenes, real film times
RAW[0] = True; fr = lambda t0, f: t0+(f-1)/24+.025
def square(f, d=.11): t = T(d); return flt(np.sign(np.sin(2*np.pi*f*t))*.5, 3800)*env(d, .002, .03)
# 0.0 calculator: a toy tune on calculator beeps that slowly becomes the score
x = clank(1900, .10); fx.add(x, fr(0, 8), .30); fx.add(square(hz(74), .09), fr(0, 9), .16); fx.add(square(hz(81), .16), fr(0, 9)+.09, .16); fxw.add(square(hz(81), .16), fr(0, 9)+.09, .10)
fx.add(servo(.62, 200, 520), fr(0, 17), .09); fx.add(whoosh(.6, 400, 6000), fr(0, 16), .16)
for i in range(5): x = clank(1500+240*i, .16); fx.add(x, fr(0, 20+i*2.6), .09, -.4+.2*i); fxw.add(x, fr(0, 20+i*2.6), .06)
tune = (62, 69, 74, 69, 65, 69, 74, 77, 62, 69, 74, 69, 65, 72, 77, 81)
for i in range(18): t = 1.+i*.25; x = square(hz(tune[i % 16]+(0 if t < 3.5 else 0)), .13); g = .075 if t < 3.5 else .05; mus.add(x, t, g, .3*(-1)**i); wet.add(x, t, .05)
pad("Dm", 1.0, 2.5, .10, 700, .8); pad("F", 3.5, 2.0, .20, 1200, .15)
for i in range(8): drm.add(hat(i % 2), 2.0+i*.25-(0 if i < 6 else 0), .14, .3)
for i in range(4): drm.add(kick(.8), 3.5+i*.5, .42); mus.add(bass(hz(41), .22), 3.5+i*.5, .24); mus.add(bass(hz(41), .2), 3.75+i*.5, .16)
u = T(1.25); f = 140+150*np.sin(np.pi*np.minimum(1, u/1.1)); p = 2*np.pi*np.cumsum(f)/SR; x = (np.sin(p)+.45*np.sin(3*p)+.2*np.sin(9*p))*env(1.25, .06, .15); fx.add(x, 2.02, .085)
for i, m in enumerate((86, 90, 93)): fx.add(square(hz(m), .07), fr(2, 29)+i*.08, .10, -.3); fxw.add(square(hz(m), .07), fr(2, 29)+i*.08, .06)
for i in range(6):                                               # cardboard feet
    t = 3.5+.13+i*.354; n = T(.12); x = flt(rng.normal(0, 1, len(n)), 900)*np.exp(-n*45)*1.6+np.sin(2*np.pi*95*n)*np.exp(-n*38); fx.add(x, t, .26, .15*(-1)**i); fx.add(servo(.24, 230, 380), t-.2, .05, .15)
fx.add(whoosh(.5, 250, 6500, .85), 5.5-.43, .13)
# 11.0 through his eyes: the model comes out, everything stops, only a held chord and one heartbeat
pad("Gm", 11.0, 1.1, .20, 1200, .2, .3); fx.add(whoosh(.95, 250, 7000, .93), fr(11, 6), .30); S0 = fr(11, 24); x = boom(1.6, 46); fx.add(x, S0, .42); fxw.add(x, S0, .2)
x = keys(hz(86), 1.8)+keys(hz(81), 1.8)*.7; fxw.add(x, S0, .20); pad("C", S0, 1.35, .13, 700, .05, .3)
for t in (S0+.42, S0+.56): drm.add(kick(.7), t, .30)
fx.add(servo(.42, 180, 480), fr(11, 31), .12); fx.add(whoosh(.4, 300, 5000, .5), fr(11, 31), .14)
for i in range(6): x = clank(900+170*i, .14); fx.add(x, fr(11, 32+i*1.4), .07, rng.uniform(-.7, .7)); fxw.add(x, fr(11, 32+i*1.4), .05)
# 33.5 time stops: pitch falls away, dust hangs, then time is released
FZ = 33.5; u = T(.7); x = np.sin(2*np.pi*np.cumsum(320*np.exp(-u*4.2)+30)/SR)*env(.7, .003, .3); fx.add(x, FZ, .42); fxw.add(x, FZ, .22)
x = saws(hz(34), 2.0, cut=240, a=.1, r=.3); mus.add(x, FZ, .5)
for i, m in enumerate((86, 81, 89, 82, 93, 86, 98)): x = keys(hz(m), 1.4); fxw.add(x, FZ+.15+i*.25, .12, .6*(-1)**i); mus.add(x, FZ+.15+i*.25, .05, .6*(-1)**i)
fx.add(whoosh(1.1, 120, 1600, .5), FZ+.3, .22); fx.add(whoosh(.55, 250, 8000, .96), FZ+2-.53, .30)
RAW[0] = False
# ------------------------------------------------ mix
def verb(x, d, cut):
    t = T(d); ir = np.stack([flt(rng.normal(0, 1, len(t)), cut)*np.exp(-t*6.0/d) for _ in (0, 1)], 1); ir /= np.sqrt((ir**2).sum(0)); return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
music = mus.b+verb(wet.b, 2.4, 5200)*.9; k = np.ones(len(music))
for i in range(int(5.5/B), int(21.5/B)):                          # side-chain pump under the kick
    if 5.5 <= i*B < 16 or 19.5 <= i*B < 21.25: a = int(W(i*B)*SR); n = int(.28*SR); k[a:a+n] *= 1-.45*np.exp(-np.arange(n)/SR*11)
duck = np.ones(len(music))
for t, d, g in ((at("s09", 34), .6, .35), (S, .9, .6)): a = int(W(t)*SR); n = int(d*SR); duck[a:a+n] *= 1-g*np.exp(-np.arange(n)/SR*4)
mixd = (music*k[:, None]*duck[:, None]*1.0+drm.b*.80)+fx.b*1.05+verb(fxw.b, 2.8, 4200)*.9
mixd = np.stack([flt(mixd[:, c], 28, 'high') for c in (0, 1)], 1)[:N]; mixd = np.tanh(mixd*1.15/np.percentile(np.abs(mixd), 99.7)*.8); tail = np.ones(N); n = int(.45*SR); tail[-n:] = np.linspace(1, 0, n)**1.5; mixd *= tail[:, None]; mixd *= .89/np.abs(mixd).max()
wavfile.write(sys.argv[1], SR, (mixd*32767).astype(np.int16))
