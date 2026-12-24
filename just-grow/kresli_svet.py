# Nakreslí pixelové obrázky (svet). Spustenie: python kresli_svet.py <priečinok>   (pip install pillow)
from PIL import Image, ImageDraw
import random, math, sys
OUT=sys.argv[1].rstrip("/")+"/"
W,H=720,480; K=(29,22,40,255); R=random.Random(5)
def c(h,a=255): return tuple(int(h[i:i+2],16) for i in(1,3,5))+(a,)
# jemny sum
def noise(seed,cell):
    r=random.Random(seed); g=[[r.random() for _ in range(W//cell+3)] for _ in range(H//cell+3)]
    def f(x,y):
        X,Y=x/cell,y/cell; a,b=int(X),int(Y); u,v=X-a,Y-b; u=u*u*(3-2*u); v=v*v*(3-2*v)
        return (g[b][a]*(1-u)+g[b][a+1]*u)*(1-v)+(g[b+1][a]*(1-u)+g[b+1][a+1]*u)*v
    return f
big=noise(1,46); mid=noise(2,9); jag=noise(3,3); streak=noise(4,5)
im=Image.new('RGBA',(W,H)); p=im.load()
snow=[c('#8fbccb'),c('#a5cbd6'),c('#bcdae1'),c('#cde5e8')]
for y in range(H):
    for x in range(W):
        v=big(x,y)+(jag(x,y)-.5)*.16
        k=0 if v<.3 else 1 if v<.42 else 2 if v<.66 else 3
        if k==2 and streak(x/3.2,y*1.0)>.72: k=1
        p[x,y]=snow[k]
# teply kruh pri ohni
fx,fy=330,150
for y in range(H):
    for x in range(W):
        d=math.hypot((x-fx)/1.35,(y-fy))+ (jag(x,y)-.5)*13+(mid(x,y)-.5)*12
        if d<40: p[x,y]=c('#e39a6c') if d<29 else c('#c98068')
        elif d<43: p[x,y]=c('#7ea9b8')
def lay(w,h):
    i=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(i); d.fontmode='1'; return i,d
def outl(i):
    o=i.copy(); a=i.load(); b=o.load()
    for y in range(i.height):
        for x in range(i.width):
            if not a[x,y][3] and any(0<=x+s<i.width and 0<=y+t<i.height and a[x+s,y+t][3] for s,t in((1,0),(-1,0),(0,1),(0,-1))): b[x,y]=K
    return o
def tree(h,w,seed):
    r=random.Random(seed); i,d=lay(w+8,h+8); m=w//2+4
    d.rectangle([m-4,h-9,m+3,h+3],fill=c('#7a4c3a')); d.rectangle([m+1,h-9,m+3,h+3],fill=c('#573345'))
    n=5; a=i.load()
    for k in range(n-1,-1,-1):
        t=4+k*(h-22)//(n+0); b=t+(h-14)//3+4; rw=(w/2)*(.42+.58*k/(n-1)); q=i.load()
        for y in range(t,b+1):
            f=(y-t)/(b-t); half=rw*f**.8
            for x in range(m-int(half),m+int(half)+1):
                e=y-b+abs(x-m)/rw*3+((x*7+k*3)%5>2)*3
                if e>1: continue
                g=(x-m)/rw; s=f+(r.random()-.5)*.13
                col='#f4fbfb' if s<.48-g*.16 else '#cfe6ea' if s<.62-g*.16 else ('#4b9a8b' if g<.12 else '#37807c') if s<.86 else '#286468'
                q[x,y]=c(col)
    return outl(i)
def bush(s):
    r=random.Random(s); i,d=lay(20,16)
    for _ in range(9): x=r.randint(3,16); d.line([10,14,x,r.randint(3,9)],fill=c(r.choice(['#7fb3b0','#94c4bd','#699f9f'])),width=2)
    d.line([4,14,15,14],fill=c('#5d8f98')); return i
# farmar s vidlami
def man():
    i,d=lay(30,38)
    d.rectangle([4,8,5,35],fill=c('#d59a63')); d.rectangle([5,8,5,35],fill=c('#a86a4a')); d.line([1,3,1,8],fill=c('#e8eef2')); d.line([4,2,4,8],fill=c('#ffffff'),width=2); d.line([8,3,8,8],fill=c('#c2ccd6')); d.rectangle([1,8,8,9],fill=c('#c2ccd6'))
    d.rectangle([11,31,14,35],fill=c('#5a3a4a')); d.rectangle([19,31,22,35],fill=c('#5a3a4a'))
    d.rounded_rectangle([8,20,25,32],4,fill=c('#d8404c')); 
    for x in(12,17,22): d.line([x,22,x,31],fill=c('#a32c44'))
    for y in(25,29): d.line([9,y,24,y],fill=c('#a32c44'))
    d.rectangle([5,24,9,27],fill=c('#f3b48c')); d.rectangle([23,23,26,29],fill=c('#b8334a'))
    d.rounded_rectangle([8,6,26,22],5,fill=c('#f3b48c')); d.rounded_rectangle([8,15,26,26],5,fill=c('#7b4634')); d.rectangle([11,13,23,16],fill=c('#7b4634')); d.rectangle([13,18,20,18],fill=c('#4c2832'))
    d.pieslice([6,1,28,20],180,360,fill=c('#ef5a5f')); d.rectangle([18,3,27,10],fill=c('#c93850')); d.pieslice([6,1,28,20],270,360,fill=c('#c93850')); d.rectangle([6,9,28,12],fill=c('#fdf3e6')); d.rectangle([20,9,28,12],fill=c('#d8cbd2')); d.ellipse([14,-2,20,3],fill=c('#fdf3e6'))
    d.rectangle([12,13,13,16],fill=K); d.rectangle([20,13,21,16],fill=K); d.point([(12,13),(20,13)],fill=c('#ffffff')); return outl(i)
def moose():
    i,d=lay(56,52); b,s='#8a5240','#673a3a'
    for x in(8,15,28,35): d.rectangle([x,36,x+3,49],fill=c(s if x in(8,28) else b)); d.rectangle([x,47,x+3,49],fill=c('#3a2436'))
    d.rounded_rectangle([5,20,40,40],7,fill=c(b)); d.rounded_rectangle([7,33,38,40],4,fill=c(s)); d.rectangle([12,21,30,23],fill=c('#a86a50')); d.rectangle([3,22,5,28],fill=c(s))
    d.rounded_rectangle([31,14,50,33],6,fill=c(b)); d.rounded_rectangle([36,23,53,34],5,fill=c('#c08a6c')); d.rectangle([49,26,50,27],fill=K); d.line([42,31,49,30],fill=K); d.rectangle([37,18,38,21],fill=K); d.rectangle([44,18,45,21],fill=K); d.line([35,16,39,17],fill=K); d.line([43,17,47,16],fill=K)
    for m,o in((-1,35),(1,46)): d.line([o,14,o+m*4,8],fill=c('#ecd0a0'),width=3); d.polygon([(o+m*2,10),(o+m*9,8),(o+m*9,0),(o+m*6,4),(o+m*4,0),(o+m*2,4)],fill=c('#ecd0a0'))
    return outl(i)
def bed(f):
    i,d=lay(34,32); d.rounded_rectangle([2,12,31,29],2,fill=c('#b9744d')); d.rectangle([2,25,31,29],fill=c('#85503f')); d.line([3,12,30,12],fill=c('#dba072')); d.rectangle([5,14,28,24],fill=c('#5a3644')); 
    for y in(17,21): d.line([5,y,28,y],fill=c('#472a3a'))
    for x in(9,17,25):
        h=(0,4,9)[f]
        if h: d.line([x,20,x,20-h],fill=c('#3d8f5f'))
        if f==1: d.line([x-2,16,x,18],fill=c('#7fd07a')); d.line([x+2,16,x,18],fill=c('#5fb56c'))
        if f==2:
            for y in range(11,18,3): d.line([x,y+2,x-3,y],fill=c('#7fd07a')); d.line([x,y+2,x+3,y],fill=c('#4fa566'))
            d.rectangle([x-1,18,x+1,22],fill=c('#f58a45')); d.point((x-1,18),fill=c('#ffc07a'))
    return outl(i)
def fire():
    i,d=lay(26,30); d.line([3,25,21,21],fill=c('#7a4c3a'),width=4); d.line([4,20,21,26],fill=c('#9a6246'),width=4)
    d.polygon([(6,21),(5,13),(9,15),(12,2),(16,12),(19,9),(20,20),(13,24)],fill=c('#f0553f')); d.polygon([(9,21),(9,16),(13,8),(16,16),(17,20),(13,23)],fill=c('#ff9f45')); d.polygon([(11,21),(13,14),(15,20),(13,22)],fill=c('#fff0a0')); return outl(i)
def cabin():
    i,d=lay(116,100)
    d.rectangle([10,52,105,94],fill=c('#a8644a'))
    for y in range(52,95,7): d.line([10,y,105,y],fill=c('#cf8f63')); d.line([10,y+5,105,y+5],fill=c('#7a4442'),width=2)
    for y in range(55,95,7): d.ellipse([5,y-3,12,y+4],fill=c('#e0ac78'),outline=K); d.ellipse([103,y-3,110,y+4],fill=c('#e0ac78'),outline=K)
    d.rectangle([46,62,66,95],fill=K); d.rectangle([48,64,64,95],fill=c('#3f8a7e')); d.rectangle([48,64,55,95],fill=c('#58a893')); d.rectangle([60,79,61,81],fill=c('#ffd36b'))
    for x in(18,78): d.rectangle([x,62,x+19,79],fill=K); d.rectangle([x+2,64,x+17,77],fill=c('#ffd36b')); d.line([x+9,64,x+9,77],fill=K); d.line([x+2,70,x+17,70],fill=K); d.rectangle([x-1,79,x+20,81],fill=c('#f4fbfb'))
    d.polygon([(2,56),(14,8),(102,8),(114,56)],fill=c('#e6f3f4'))
    q=i.load()
    for y in range(8,60):
        for x in range(116):
            if q[x,y][:3]==c('#e6f3f4')[:3]:
                if y>44+((x*5)%9>5)*3: q[x,y]=c('#b2d3dc')
                elif mid(x+40,y*2)>.63: q[x,y]=c('#cfe6ea')
    for x in range(4,113,3): d.line([x,56,x,56+(x*7%5)],fill=c('#d6ecef'))
    d.rectangle([78,2,92,24],fill=K); d.rectangle([80,4,90,22],fill=c('#8b7484')); d.rectangle([86,4,90,22],fill=c('#6a5468')); d.rectangle([78,0,92,5],fill=c('#f4fbfb'),outline=K); return outl(i)

# --- ulozenie: tien pod nohy a kroky vedla seba. Nohy su vzdy 6 bodov nad spodkom obrazka.
def save(name, frames, sw, foot=3):
    w,h=frames[0].size; w2,h2=w+12,h+6; s=Image.new('RGBA',(w2*len(frames),h2),(0,0,0,0))
    for n,f in enumerate(frames):
        t=Image.new('RGBA',(w2,h2),(0,0,0,0)); d=ImageDraw.Draw(t); d.fontmode='1'; k=max(3,sw//7)
        d.ellipse([w2//2-sw//2+2,h2-6-k,w2//2+sw//2+5,h2-6+min(k,5)],fill=(38,52,92,105)); t.alpha_composite(f,(6,h2-h-6+foot)); s.paste(t,(n*w2,0))
    s.save(OUT+name+'.png'); print(name,s.size)
def man2(k,back):
    s=(0,2,0,-2)[k]; b=k%2; i,d=lay(30,38)
    if not back: d.rectangle([4,8+b,5,34],fill=c('#d59a63')); d.rectangle([5,8+b,5,34],fill=c('#a86a4a')); d.line([1,3+b,1,8+b],fill=c('#e8eef2')); d.line([4,2+b,4,8+b],fill=c('#ffffff'),width=2); d.line([8,3+b,8,8+b],fill=c('#c2ccd6')); d.rectangle([1,8+b,8,9+b],fill=c('#c2ccd6'))
    d.rectangle([11,30,14,35-max(0,s)],fill=c('#5a3a4a')); d.rectangle([19,30,22,35-max(0,-s)],fill=c('#5a3a4a'))
    d.rounded_rectangle([8,20+b,25,32],4,fill=c('#d8404c'))
    for x in(12,17,22): d.line([x,22+b,x,31],fill=c('#a32c44'))
    for y in(25,29): d.line([9,y+b,24,y+b],fill=c('#a32c44'))
    if back: d.rounded_rectangle([10,20+b,23,30+b],3,fill=c('#7d3b35')); d.rectangle([12,25+b,21,26+b],fill=c('#5a2a35')); d.rectangle([15,24+b,18,27+b],fill=c('#d9a24a'))
    d.rectangle([5,24+b,9,27+b],fill=c('#f3b48c')); d.rectangle([23,23+b,26,29+b],fill=c('#b8334a'))
    d.rounded_rectangle([8,6+b,26,21+b],5,fill=c('#7b4634' if back else '#f3b48c'))
    if not back: d.rounded_rectangle([8,15+b,26,26+b],5,fill=c('#7b4634')); d.rectangle([11,13+b,23,16+b],fill=c('#7b4634')); d.rectangle([13,18+b,20,18+b],fill=c('#4c2832'))
    d.pieslice([6,1+b,28,20+b],180,360,fill=c('#ef5a5f')); d.pieslice([6,1+b,28,20+b],270,360,fill=c('#c93850')); d.rectangle([6,9+b,28,12+b],fill=c('#fdf3e6')); d.rectangle([20,9+b,28,12+b],fill=c('#d8cbd2')); d.ellipse([14,b-1,20,4+b],fill=c('#fdf3e6'))
    if not back:
        for x in(12,20): d.rectangle([x,13+b,x+1,16+b],fill=K); d.point((x,13+b),fill=c('#ffffff'))
    return outl(i)
save('farmar',[man2(k,0) for k in range(4)]+[man2(k,1) for k in range(4)],20)
save('strom',[tree(96,68,3)],44,1); save('los',[moose()],42); save('chata',[cabin()],108,4); save('zahon',[bed(f) for f in (0,1,2)],30,2)
def fire2(k):
    r=random.Random(k); i,d=lay(26,32); q=lambda P:[(x+(r.randint(-1,1) if y<16 else 0),y+2+(r.randint(-2,1) if y<14 else 0)) for x,y in P]
    d.line([3,27,21,23],fill=c('#7a4c3a'),width=4); d.line([4,22,21,28],fill=c('#9a6246'),width=4)
    d.polygon(q([(6,21),(5,13),(9,15),(12,2),(16,12),(19,9),(20,20),(13,24)]),fill=c('#f0553f')); d.polygon(q([(9,21),(9,16),(13,8),(16,16),(17,20),(13,23)]),fill=c('#ff9f45')); d.polygon(q([(11,21),(13,14),(15,20),(13,22)]),fill=c('#fff0a0')); return outl(i)
save('ohen',[fire2(k) for k in (1,2,5,7)],20)
def stall():
    i,d=lay(78,66); d.rectangle([8,16,11,60],fill=c('#85503f')); d.rectangle([66,16,69,60],fill=c('#64394a')); d.rectangle([12,18,65,44],fill=c('#3a2a40'))
    d.rounded_rectangle([28,30,50,48],4,fill=c('#4f6478')); d.rounded_rectangle([30,20,48,36],4,fill=c('#f3b48c')); d.rectangle([29,18,49,22],fill=c('#39465e')); d.rectangle([26,22,52,24],fill=c('#2b3348')); d.rectangle([31,26,38,29],fill=K); d.rectangle([40,26,47,29],fill=K); d.line([38,26,40,26],fill=K); d.rectangle([34,32,44,33],fill=c('#7b4634'))
    d.rectangle([5,42,72,60],fill=c('#a8644a')); d.rectangle([5,40,72,44],fill=c('#dba072'))
    for x in range(14,72,10): d.line([x,45,x,60],fill=c('#7a4442'))
    d.rectangle([22,48,54,57],fill=c('#ecd0a0')); 
    F={'V':'101101101101010','Y':'101101010010010','K':'101101110101101','U':'101101101101111','P':'111101111100100'}
    for n,h in enumerate('VYKUP'):
        for j,b in enumerate(F[h]):
            if b=='1': d.point((26+n*5+j%3,50+j//3),fill=K)
    for n in range(9): x=3+n*8; d.polygon([(x+3,4),(x+10,4),(x+8,17),(x,17)],fill=c('#d8404c' if n%2==0 else '#fdf3e6')); d.ellipse([x,14,x+8,21],fill=c('#b8334a' if n%2==0 else '#d8cbd2'))
    d.rounded_rectangle([5,2,74,7],2,fill=c('#f4fbfb')); d.rectangle([10,34,22,41],fill=c('#b9744d')); 
    for x in(12,16,20): d.rectangle([x-1,31,x+1,36],fill=c('#f58a45')); d.point((x,30),fill=c('#7fd07a'))
    return outl(i)
save('vykup',[stall()],70)
# --- zem: jazero, kriky, tiene
def lake(x,y): return math.hypot((x-130)/1.75,(y-385))+(mid(x,y)-.5)*7
for y in range(300,H):
    for x in range(0,260):
        d=lake(x,y)
        if d<54:
            up=lake(x,y-8); col='#1d1628' if d>52.6 else '#4f7694' if up>52.6 else '#8fd0e0' if streak(x/4,y)>.7 else '#6fb8d2'; p[x,y]=c(col)
d=ImageDraw.Draw(im); d.fontmode='1'
d.ellipse([112,372,150,392],fill=K); d.ellipse([114,374,148,392],fill=c('#2f6d92')); d.ellipse([114,379,148,392],fill=c('#255a80')); d.line([122,384,132,384],fill=c('#8fd0e0'))
for a in((70,360,84,368),(84,368,80,377),(176,400,192,390),(180,362,190,356),(90,408,102,414)): d.line(a,fill=c('#d8f3f6'))
rr=random.Random(9)
for s in range(34):
    x,y=rr.randrange(20,700),rr.randrange(60,470)
    if lake(x,y)<66 or math.hypot(x-330,y-150)<48 or (400<x<590 and 150<y<250): continue
    g=bush(s); d.ellipse([x-6,y-2,x+9,y+2],fill=c('#7fa9bd')); im.alpha_composite(g,(x-10,y-14))
im.convert('RGB').save(OUT+'zem.png')
i=Image.new('RGBA',(2,2),(255,255,255,255)); i.save(OUT+'vlocka.png')
R=128; i=Image.new('RGBA',(256,256)); q=i.load()
for y in range(256):
    for x in range(256): v=max(0,1-math.hypot(x-127.5,y-127.5)/R); q[x,y]=(255,255,255,int(255*v*v*(3-2*v)))
i.save(OUT+'svetlo.png')
