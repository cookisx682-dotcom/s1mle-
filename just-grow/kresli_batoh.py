# Nakreslí batoh a veci atramentovým štýlom. Spustenie: python kresli_batoh.py <priečinok>   (pip install pillow)
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import math, random, sys
OUT=sys.argv[1].rstrip("/")+"/"
Z=2; W,H=1440*Z,960*Z; R=random.Random(4); INK=(20,17,18)
im=Image.new('RGB',(W,H),(14,12,14)); AL=Image.new('L',(W,H),0)
def c(h): return tuple(int(h[i:i+2],16) for i in(1,3,5))
class T:
    def __init__(s,x,y,a=0,k=1): s.x,s.y,s.a,s.k=x,y,math.radians(a),k
    def __call__(s,p): x,y=p[0]*s.k,p[1]*s.k; return ((s.x+x*math.cos(s.a)-y*math.sin(s.a))*Z,(s.y+x*math.sin(s.a)+y*math.cos(s.a))*Z)
def smooth(P,closed=True,n=9):
    o=[]; N=len(P); rng=range(N if closed else N-1)
    for i in rng:
        g=lambda j:P[j%N] if closed else P[max(0,min(N-1,j))]
        a,b,d,e=g(i-1),g(i),g(i+1),g(i+2)
        for t in range(n):
            t/=n; o.append(tuple(.5*((2*b[q])+(-a[q]+d[q])*t+(2*a[q]-5*b[q]+4*d[q]-e[q])*t*t+(-a[q]+3*b[q]-3*d[q]+e[q])*t**3) for q in(0,1)))
    if not closed:o.append(P[-1])
    return o
def ink(P,w=5,closed=True,col=INK,d=None):
    d=d or ImageDraw.Draw(im); e=ImageDraw.Draw(AL); P=P+[P[0]] if closed else P; ph=R.random()*9; L=0
    for (x,y),(u,v) in zip(P,P[1:]):
        s=math.hypot(u-x,v-y); n=max(1,int(s/3))
        for i in range(n):
            t=i/n; L+=s/n; r=w*Z/2*(.72+.28*math.sin(L/70+ph)+.12*math.sin(L/17+ph)); 
            if not closed: r*=.55+.45*math.sin(math.pi*min(1,max(0,L/max(1,total(P)))))
            X=x+(u-x)*t+math.sin(L/29+ph)*Z*.7; Y=y+(v-y)*t+math.cos(L/23+ph)*Z*.7; d.ellipse([X-r,Y-r,X+r,Y+r],fill=col); e.ellipse([X-r,Y-r,X+r,Y+r],fill=255)
def total(P): return sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(P,P[1:]))
def shape(t,pts,fill,w=5,curve=True,shade=.62,hatch=True,light=True):
    P=smooth(pts) if curve else pts; Q=[t(p) for p in P]
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(Q,fill=255); xs=[q[0] for q in Q]; ys=[q[1] for q in Q]; bx=(int(min(xs))-20,int(min(ys))-20,int(max(xs))+20,int(max(ys))+20); s=max(bx[2]-bx[0],bx[3]-bx[1])
    global im
    base=Image.new('RGB',im.size); base.paste(c(fill),(0,0,W,H)); f=c(fill); d=ImageDraw.Draw(base)
    off=min(s*.11,34*Z); m2=ImageChops.offset(m,int(-off*.8),int(-off)); sh=ImageChops.subtract(m,m2)
    base.paste(tuple(int(v*shade) for v in f),(0,0),sh); d=ImageDraw.Draw(base)
    if light:
        m3=ImageChops.subtract(m,ImageChops.offset(m,int(off*.45),int(off*.5))); base.paste(tuple(min(255,int(v*1.17+14)) for v in f),(0,0),m3); d=ImageDraw.Draw(base)
        for _ in range(int(s/50)): x,y=R.uniform(bx[0],bx[2]),R.uniform(bx[1],bx[3]); l=R.uniform(12,34)*Z; d.line([x,y,x+l*.8,y-l*.45],fill=tuple(min(255,int(v*1.1+6)) for v in f),width=int(R.uniform(2,5)*Z))
    if hatch:
        hm=ImageChops.subtract(m,ImageChops.offset(m,int(-off*.45),int(-off*.5))); hl=Image.new('L',(W,H),0); hd=ImageDraw.Draw(hl); x=bx[0]-s
        while x<bx[2]+s: hd.line([x,bx[3],x+s*.7+R.uniform(-6,6),bx[1]],fill=255,width=int(1.5*Z)); x+=R.uniform(6,10)*Z
        base.paste(INK,(0,0),ImageChops.multiply(hm,hl))
    im.paste(base,(0,0),m); AL.paste(255,(0,0),m); ink(Q,w)
def line(t,pts,w=4,col=INK,curve=True): ink([t(p) for p in (smooth(pts,False) if curve else pts)],w,False,col)
def ell(x,y,a,b,n=14): return [(x+a*math.cos(i*math.tau/n),y+b*math.sin(i*math.tau/n)) for i in range(n)]
def rr(x,y,w,h,r=8): return [(x+r,y),(x+w-r,y),(x+w,y+r),(x+w,y+h-r),(x+w-r,y+h),(x+r,y+h),(x,y+h-r),(x,y+r)]
O=T(0,0)
# batoh
shape(O,[(120,20),(720,-60),(1320,20),(1425,260),(1370,430),(1440,620),(1420,860),(1180,985),(720,1010),(260,985),(20,860),(0,620),(70,430),(15,260)],'#7d3b35',9)
shape(O,[(190,50),(720,-10),(1250,50),(1325,230),(1270,400),(720,420),(170,400),(115,230)],'#4a463c',8,hatch=False,light=False)
shape(O,[(120,470),(420,440),(690,452),(700,700),(690,925),(330,925),(110,860),(60,650)],'#332f2c',8,hatch=False,light=False)
shape(O,[(750,452),(1020,440),(1320,470),(1380,650),(1330,860),(1110,925),(750,925),(740,700)],'#332f2c',8,hatch=False,light=False)
for a,b in(((130,415),(1310,415)),((135,428),(1305,428))): line(O,[a,(720,b[1]+14),b],5,c('#8d8378') if a[1]<420 else INK)
for x in range(180,1290,24): line(O,[(x,417+9*math.sin((x-130)/1180*math.pi)),(x+9,430+9*math.sin((x-130)/1180*math.pi))],3)
shape(O,rr(640,400,160,44,14),'#a8834a',6)
for q in([(215,80),(720,24),(1225,80)],): 
    P=smooth(q,False,40)
    for i in range(0,len(P)-1,2): line(O,[P[i],P[i+1]],3,c('#8d8378'),False)
# vlajocka nasita na veku
f=T(300,215,-7); shape(f,rr(-105,-66,210,132,6),'#d9cdbb',6,False); shape(f,rr(-105,-66,52,132,4),'#9c3b38',4,False,hatch=False); shape(f,rr(53,-66,52,132,4),'#9c3b38',4,False,hatch=False)
shape(f,[(0,-46),(9,-26),(24,-32),(20,-10),(42,-12),(34,4),(42,12),(16,26),(6,24),(4,46),(-4,46),(-6,24),(-16,26),(-42,12),(-34,4),(-42,-12),(-20,-10),(-24,-32),(-9,-26)],'#9c3b38',4,False,hatch=False)
for s in(-1,1):
    for x in range(-96,100,20): line(f,[(x,s*74),(x+7,s*58)],3,c('#c9b48c'),False)
# foto losa WANTED
f=T(720,205,4); shape(f,rr(-88,-120,176,232,3),'#d8c7a0',6,False); shape(f,rr(-70,-72,140,120,2),'#8f8a72',4,False,hatch=False)
shape(f,[(-22,-20),(0,-30),(22,-20),(26,8),(20,40),(0,48),(-20,40),(-26,8)],'#6b4a38',4)
for s in(-1,1): shape(f,[(s*14,-24),(s*34,-34),(s*62,-34),(s*66,-62),(s*50,-50),(s*42,-66),(s*30,-48)],'#c9ab78',4,False,hatch=False); line(f,[(s*18,-8),(s*7,-3)],5,curve=False); shape(f,ell(s*11,4,4,5,8),'#efe6d2',3,hatch=False); 
shape(f,ell(0,32,17,12,10),'#a57f62',4,hatch=False)
G={'U':[[(0,0),(0,9),(5,10),(6,0)]],'H':[[(0,0),(0,10)],[(6,0),(6,10)],[(0,5),(6,5)]],'L':[[(0,0),(0,10),(6,10)]],'A':[[(0,10),(3,0),(6,10)],[(1,6),(5,6)]],'D':[[(0,0),(0,10),(5,8),(6,4),(0,0)]],'N':[[(0,10),(0,0),(6,10),(6,0)]],'Y':[[(0,0),(3,5),(6,0)],[(3,5),(3,10)]],'S':[[(6,1),(1,0),(1,5),(6,6),(5,10),(0,9)]],'E':[[(6,0),(0,0),(0,10),(6,10)],[(0,5),(5,5)]],'M':[[(0,10),(0,0),(3,5),(6,0),(6,10)]],'R':[[(0,10),(0,0),(6,2),(5,5),(0,5),(6,10)]],'K':[[(0,0),(0,10)],[(6,0),(0,5),(6,10)]],'V':[[(0,0),(3,10),(6,0)]],'O':[[(1,0),(6,1),(5,10),(0,9),(1,0)]],'P':[[(0,10),(0,0),(6,2),(5,6),(0,6)]]}
def word(t,x,y,s,k,w=4,col=INK):
    for ch in s:
        for q in G.get(ch,[]): line(t,[(x+a*k,y+b*k) for a,b in q],w,col,False)
        x+=9*k
word(f,-68,-105,'HLADANY',2.2,4); word(f,-32,57,'KRADE',1.5,3); word(f,-32,79,'MRKVU',1.5,3)
# obvaz-peniaze zvitok na veku
# --- lava kapsa: pasca, mrkva, kladivo
f=T(860,810,0,1)
shape(f,ell(0,0,62,60,14),'#c08a52',6); shape(f,[(-58,-6),(-44,-44),(0,-58),(44,-44),(58,-4),(44,14),(28,4),(10,22),(-12,8),(-34,24)],'#c9737c',5,hatch=False); shape(f,ell(0,-10,18,15,10),'#332f2c',5,hatch=False,light=False)
for x,y,a in((-36,-22,1),(-14,-42,-1),(20,-38,1),(38,-14,-1),(30,-30,1),(-26,2,-1)): line(f,[(x-5,y-4*a),(x+5,y+4*a)],5,c('#efe3c4'),False)
# --- prava kapsa: ryba, termoska, baterka, semena, vrecko
f=T(1210,640,14)
shape(f,rr(-50,-140,100,250,16),'#4d6b5b',7); shape(f,rr(-54,-70,108,34,4),'#a9a29a',5,hatch=False); shape(f,rr(-54,62,108,26,4),'#a9a29a',5,hatch=False); shape(f,rr(-40,-184,80,50,12),'#a33f3a',6); line(f,[(-28,-24),(-28,46)],7,c('#7f9c88'))
line(f,[(52,-46),(92,-34),(94,30),(52,40)],9,c('#a9a29a')); 
f=T(1010,640,-32)
shape(f,rr(-30,-60,60,190,10),'#4b4745',6); shape(f,[(-30,-60),(-52,-108),(-52,-134),(52,-134),(52,-108),(30,-60)],'#77787a',6,False); shape(f,ell(0,-136,52,15,14),'#e8d18a',5,hatch=False); shape(f,rr(-10,-24,20,34,6),'#a33f3a',4,hatch=False)
for y in range(40,122,16): line(f,[(-26,y),(26,y)],4,curve=False)
for x,y,r in((640,850,15),(110,560,12),(795,480,13),(1130,850,13)): shape(T(x,y,R.random()*60),[(r*math.cos(k*math.pi/3),r*math.sin(k*math.pi/3)) for k in range(6)],'#a9a29a',4,False,hatch=False); shape(T(x,y),ell(0,0,r*.4,r*.4,8),'#2b2726',3,hatch=False,light=False)
v=Image.new('L',(W//16,H//16)); q=v.load()
for y in range(v.height):
    for x in range(v.width): d=math.hypot((x/v.width-.5)*1.15,(y/v.height-.5)*1.05); q[x,y]=int(255*max(.35,min(1,1.28-d*1.15)))
im=ImageChops.multiply(im,Image.merge('RGB',[v.resize((W,H),Image.BICUBIC)]*3)).resize((1440,960),Image.LANCZOS)
im.save(OUT+'batoh.png')

# --- veci, ktore sa v batohu ukazu, len ked ich mas
def vec(name,draw):
    global im,AL
    im=Image.new('RGB',(W,H),INK); AL=Image.new('L',(W,H),0); draw(); b=AL.getbbox(); o=im.copy(); o.putalpha(AL); o=o.crop(b).resize(((b[2]-b[0])//Z,(b[3]-b[1])//Z),Image.LANCZOS); o.save(OUT+name+'.png'); print(name,o.size)
def kresli_peniaze():
    f=T(1120,225,9); shape(f,rr(-112,-52,224,104,18),'#7f8f68',6); 
    for k in range(4): shape(f,ell(104-k*2,0,34-k*9,50-k*12,12),'#93a27a',4,hatch=False)
    shape(f,rr(-34,-58,40,116,8),'#9a5b45',5); word(f,-94,-22,'S',4.4,6); line(f,[(-81,-34),(-81,36)],5,curve=False)
vec('peniaze',kresli_peniaze)
def kresli_mrkva():
    f=T(505,600,38)
    for a,b in((-26,-150),(0,-172),(26,-148)): shape(f,[(-7,-72),(a-12,-112),(a,b),(a+13,-112),(8,-72)],'#5f7a45',5)
    shape(f,[(-34,-66),(0,-80),(36,-64),(34,-10),(17,64),(2,128),(-14,64),(-33,-8)],'#c96a2e',6)
    for y,l in((-40,30),(-14,24),(18,20),(48,14),(76,8)): line(f,[(-30+y*.12,y),(-30+y*.12+l,y+5)],4)
vec('mrkva',kresli_mrkva)
def kresli_semena():
    f=T(845,770,-16); shape(f,rr(-62,-88,124,176,4),'#cdbb90',6,False); shape(f,rr(-62,-88,124,34,2),'#8f4a34',5,False,hatch=False); word(f,-46,-82,'SEMENA',1.9,3,c('#efe3c4')); shape(f,[(-15,-22),(0,-30),(16,-22),(12,16),(1,54),(-11,16)],'#c96a2e',5); 
    for a in(-14,0,14): line(f,[(0,-26),(a,-46)],6,c('#5f7a45'))
vec('semena',kresli_semena)
