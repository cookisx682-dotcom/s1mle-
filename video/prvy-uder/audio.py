import numpy as np,json,wave
SR=48000;END=60.0;N=int(END*SR);rng=np.random.default_rng(11)
tm=lambda d:np.arange(int(d*SR))/SR
nz=lambda d:rng.normal(size=int(d*SR))
hz=lambda m:440*2**((m-69)/12)
def filt(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(f/hi)**4)*(1-1/(1+(f/max(lo,1))**4));return np.fft.irfft(X,len(x))
def formant(x,fs,bw=120):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);g=sum(a*np.exp(-((f-F)/bw)**2) for F,a in fs);return np.fft.irfft(X*g,len(x))
def env(n,a,r,hold=None):
    t=np.arange(n)/SR;d=n/SR;e=np.minimum(1,t/max(a,1e-4));return e*np.minimum(1,np.maximum(0,(d-t)/max(r,1e-4)))
saw=lambda f,t:2*((f*t)%1)-1
mus=np.zeros((N+SR*6,2));fx=np.zeros((N+SR*6,2))
def put(bus,x,t,g=1,p=0):
    i=int(t*SR)
    if i>=N or len(x)==0:return
    x=x[:len(bus)-i];bus[i:i+len(x),0]+=x*g*(1-max(0,p));bus[i:i+len(x),1]+=x*g*(1+min(0,p))
# ---------- instruments
def piano(m,d=2.5,v=1):
    f=hz(m);t=tm(d);x=sum(np.sin(2*np.pi*f*h*(1+.0004*h*h)*t)*np.exp(-t*(1.2+h*.9))/h**1.3 for h in range(1,8))
    return v*x*np.minimum(1,t/.004)*env(len(t),.001,.3)
def pad(ms,d,a=1.2,r=1.5,lo=200,hi=1800,det=.12):
    t=tm(d);x=sum(saw(hz(m+dd),t+j*.01) for j,m in enumerate(ms) for dd in(-det,0,det))/len(ms)
    return filt(x,lo,hi)*env(len(t),a,r)
def choir(ms,d,a=1.5,r=2):
    t=tm(d);x=np.zeros(len(t))
    for j,m in enumerate(ms):
        for dd in(-.1,.07,.15):
            vib=1+.004*np.sin(2*np.pi*(5+j*.3)*t+j);x+=saw(hz(m+dd)*vib,t+j*.013)
    x=formant(x,[(700,1),(1150,.7),(2700,.35),(350,.4)],140)
    return x/len(ms)*env(len(t),a,r)*1.6
def brass(ms,d,v=1):
    t=tm(d);x=sum(saw(hz(m),t)+saw(hz(m)*1.003,t) for m in ms)/len(ms)
    y=filt(x,60,900)*.6+filt(x,60,3000)*np.exp(-t/.18)*.6
    return v*y*env(len(t),.02,.4)
def taiko(v=1,f=62):
    t=tm(.9);return v*(np.sin(2*np.pi*(f*t+18*(1-np.exp(-t/.04))))*np.exp(-t/.28)+.6*filt(nz(.9),80,900)*np.exp(-t/.05))
def strings_trem(m,d):
    t=tm(d);x=sum(saw(hz(m+dd),t) for dd in(-.08,.08));x=filt(x,400,4000)*(.6+.4*np.sin(2*np.pi*13*t))
    return x*env(len(t),1.5,1)
def drone(m,d):
    t=tm(d);x=saw(hz(m),t)+saw(hz(m)*1.004,t)+.6*saw(hz(m+1)*.999,t);return filt(x,30,380)*env(len(t),2,2)
def boom(v=1,d=3):
    t=tm(d);return v*(np.sin(2*np.pi*(36*t+40*(1-np.exp(-t/.08))))*np.exp(-t/.9)+.7*filt(nz(d),30,500)*np.exp(-t/.25)+.3*filt(nz(d),500,6000)*np.exp(-t/.06))
def bell(f=147,d=6,v=1):
    t=tm(d);return v*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/(dc)) for r,a,dc in[(.5,.5,4),(1,1,3),(1.19,.5,2.2),(1.5,.4,1.8),(2,.45,1.4),(2.52,.3,1),(3.01,.2,.7),(4.1,.15,.4)])*np.minimum(1,t/.002)
def heart():
    t=tm(.6);a=np.sin(2*np.pi*55*t)*np.exp(-t/.07);b=np.zeros(len(t));k=int(.2*SR);b[k:]=.7*a[:len(t)-k];return 1.1*(a+b)
def whoosh(d=.6,lo=300,hi=3000):
    t=tm(d);return filt(nz(d),lo,hi)*np.sin(np.pi*t/d)**2
def shimmer():
    out=np.zeros(int(1.4*SR))
    for i,m in enumerate([86,90,93,98,102]):
        t=tm(1.2);x=np.sin(2*np.pi*hz(m)*t)*np.exp(-t/.35)*np.minimum(1,t/.003);k=int(i*.035*SR);out[k:k+len(x)]+=x*.25
    return out+.5*np.pad(whoosh(.5,1500,9000),(0,len(out)-int(.5*SR)))
def fireS(d=3.2):
    t=tm(d);roar=filt(nz(d),80,900)*env(len(t),.05,1.5)*(.8+.2*np.sin(2*np.pi*3*t));cr=np.zeros(len(t))
    for i in range(160):
        k=int(rng.random()*len(t)*.9);c=filt(nz(.012),2000,9000)*np.exp(-tm(.012)/.002);cr[k:k+len(c)]+=c*rng.random()*np.exp(-k/SR/1.4)
    return roar*.9+cr*.8
def roar(d=2.2):
    t=tm(d);f0=95-28*t/d+6*np.sin(2*np.pi*5*t);ph=2*np.pi*np.cumsum(f0)/SR;x=sum(np.sign(np.sin(h*ph))/h for h in(1,2,3))*.5
    am=1+.5*filt(rng.normal(size=len(t)),15,60);x=x*am+.8*filt(nz(d),200,2500)
    x=formant(x,[(450,1),(800,.8),(2400,.3),(150,.6)],200)
    e=np.minimum(1,t/.12)*np.exp(-np.maximum(0,t-1.1)/.4);return 1.6*x*e
def laugh_voice(d,f0,rate,seed):
    r=np.random.default_rng(seed);t=tm(d);out=np.zeros(len(t));pos=r.random()*.3
    vow=[(700,1),(1200,.7),(2600,.3)] if seed%2 else [(500,1),(1700,.6),(2500,.3)]
    while pos<d-.3:
        burst=int(3+r.random()*6);ff=f0*(1.15+r.random()*.2)
        for b in range(burst):
            sd=.11+r.random()*.04;st=tm(sd);fi=ff*(1-b*.03);g=saw(fi*(1+.02*np.sin(2*np.pi*7*st)),st)+.6*r.normal(size=len(st))
            e=np.sin(np.pi*np.minimum(1,st/sd))**.7;k=int(pos*SR)
            if k>=len(out)-10:break
            seg=(g*e)[:len(out)-k];out[k:k+len(seg)]+=seg;pos+=1/rate*(.85+.3*r.random())
        pos+=.25+r.random()*.6
    return formant(out,vow,160)
def crowd_laugh(d):
    L=np.zeros((int(d*SR),2))
    for v in range(16):
        x=laugh_voice(d,[120,140,170,210,240,280][v%6]*(.9+.2*rng.random()),5.5+rng.random()*1.5,v*31+5);p=rng.random()*1.4-.7
        L[:,0]+=x*(1-max(0,p));L[:,1]+=x*(1+min(0,p))
    return L/16*2.2
def riser(d=2.8):
    t=tm(d);f=200*2**(3*t/d);x=np.sin(2*np.pi*np.cumsum(f)/SR)*.3+filt(nz(d),800,8000)*(t/d)**2;return x*(t/d)**1.5
def arp(chords,t0,t1,bpm,base_oct=0,v=.35,pat=(0,1,2,1)):
    b=60/bpm;k=0;t=t0
    while t<t1:
        ch=chords[int((t-t0)/(4*b))%len(chords)];m=ch[pat[k%len(pat)]]+12*base_oct;put(mus,piano(m,2,v),t,1,(k%3-1)*.3)
        if k%8==0:put(mus,piano(ch[0]-12,3,v*.9),t)
        t+=b/2;k+=1
def crowd(d,ex=1.0,seed=3):
    r=np.random.default_rng(seed);t=tm(d);L=np.zeros((len(t),2))
    for v in range(10):
        x=laugh_voice(d,[130,160,190,230,260][v%5]*(.9+.2*r.random()),3+r.random()*2,v*17+seed);p=r.random()*1.4-.7
        L[:,0]+=x*(1-max(0,p));L[:,1]+=x*(1+min(0,p))
    n=np.stack([filt(nz(d),250,3500),filt(nz(d),250,3500)],1)*(.7+.3*np.sin(2*np.pi*.4*t))[:,None]
    return (L/10*.6+n*.5)*ex
def punch(v=1):
    t=tm(.35);return v*(np.sin(2*np.pi*(70*t+30*(1-np.exp(-t/.02))))*np.exp(-t/.07)+.8*filt(nz(.35),150,2500)*np.exp(-t/.025))
def slap(v=1):
    t=tm(.2);return v*(filt(nz(.2),800,7000)*np.exp(-t/.012)*1.2+.5*np.sin(2*np.pi*180*t)*np.exp(-t/.03))
def dingding():
    o=np.zeros(int(2.6*SR))
    for k in range(3):x=bell(880,1.6,1)*.6+bell(1320,1.6,.4)*.3;i=int(k*.32*SR);o[i:i+len(x)]+=x[:len(o)-i]
    return o
def hum(d):
    t=tm(d);x=.5*np.sin(2*np.pi*120*t)+.25*np.sin(2*np.pi*240*t)+.1*filt(nz(d),2000,8000)*(np.sin(2*np.pi*14*t)>.6)
    return x*env(len(t),.05,.3)
Am=[57,60,64];F=[53,57,60];C=[60,64,67];G=[55,59,62];Dm=[62,65,69];E=[56,59,64]
# 0-8 sad piano
arp([Am,F,C,G],0,8.2,78,0,.26)
put(mus,pad([45,52,57,60],8.6,2,2,150,1100),0,.2)
# 8-15 mysterious gym: low pad + sparse piano
put(mus,pad([45,52,55,60],7.2,1,1.4,120,900),8,.22)
for t,m in[(8.6,69),(9.6,67),(10.6,64),(11.8,65),(12.8,64),(13.6,72),(14.1,76)]:put(mus,piano(m,2.6,.24),t)
put(mus,choir([57,64,69],1.4,.05,1.2),14.3,.35)
# 15-27 training montage: driving beat
for b in range(48):
    t=15+b*.25
    if b%4==0:put(mus,taiko(.9,58),t,.5)
    if b%4==2:put(mus,taiko(.5,90),t,.3)
    put(fx,filt(nz(.05),5000,12000)*np.exp(-tm(.05)/.01),t,.08 if b%2 else .14)
for i,ch in enumerate([Am,F,C,G,Am,F]):put(mus,brass([n-12 for n in ch],1.9,.8),15+i*2,.32)
arp([Am,F,C,G,Am,F],15,27,120,0,.18,(0,1,2,1))
put(mus,strings_trem(76,6),21,.06);put(mus,riser(2),25,.3)
put(mus,choir([57,64,69,72],2,.1,1),25,.4)
# 27-34 arena tension
put(mus,drone(33,7.4),27,.3);put(mus,strings_trem(81,7),27,.05)
for t in np.arange(27,34,.8):put(mus,taiko(.5,52),t,.3)
put(mus,brass([33,40,45],1.6),32.25,.6)
# 34-37 fight
for i,dt in enumerate([0,.25,.5,.75,1,1.25,1.5]):put(mus,taiko(.7,60),34.3+dt,.35)
# 37-45 down: drone; 42 swell
put(mus,drone(33,5),37,.2)
put(mus,pad([57,64,69,72],3.2,.2,1.2,300,3000),39.7,.18)
put(mus,choir([45,52,57,64,69],3.4,.8,1),42,.5);put(mus,brass([45,52,57],2.2),43.2,.5)
for i,dt in enumerate(np.arange(0,1.8,.225)):put(mus,taiko(.4+.5*i/8,62),43.2+dt,.4)
# 45-48.5 slow-mo
put(mus,drone(36,3.6),45,.28);put(mus,strings_trem(84,3.4),45,.05)
# 48.5-51 uppercut climax
put(mus,riser(1.05),48.5,.5)
put(mus,choir([45,52,57,61,64,69],3,.02,1.6),49.55,.6);put(mus,brass([33,45,52,57,61],2.4),49.55,.7)
for dt in[0,.5,1,1.25,1.5]:put(mus,taiko(1,56),49.55+dt,.55)
# 54-60 triumph
A=[57,61,64];D=[62,66,69];E2=[64,68,71]
for i,ch in enumerate([A,D,E2,A]):put(mus,brass([n-12 for n in ch],1.5,.9),54+i*1.5,.45)
put(mus,choir([57,61,64,69],5.8,.3,2),54,.4);arp([A,D,E2,A],54,59.5,120,0,.2)
for b in range(22):put(mus,taiko(.8 if b%2==0 else .45,60),54+b*.25,.35)
# ---------- sfx
cues=json.load(open('cues.json'))
for t,n in cues:
    if n=='push':put(fx,whoosh(.3,300,3000),t-.15,.5);put(fx,punch(.7),t,.6)
    elif n=='thud':put(fx,boom(.6,1.2),t,.7)
    elif n=='laugh':L=crowd_laugh(3.6);i=int(t*SR);fx[i:i+len(L)]+=L*1.6
    elif n=='neon':put(fx,hum(1.7),t,.18)
    elif n=='creak':put(fx,filt(nz(.6),300,1500)*np.sin(2*np.pi*3*tm(.6))**2,t,.3)
    elif n=='shing':put(fx,shimmer(),t,.6)
    elif n=='train':put(fx,boom(.6,1.5),t,.5)
    elif n=='step':put(fx,filt(nz(.06),200,2500)*np.exp(-tm(.06)/.015),t,.35)
    elif n=='bag':put(fx,punch(1),t,.7)
    elif n=='mitt':put(fx,slap(1),t,.7)
    elif n=='crowd':C1=crowd(7.4,1);i=int(t*SR);fx[i:i+len(C1)]+=C1*env(len(C1),.8,1)[:,None]*.9
    elif n=='reveal':put(fx,boom(1,2.5),t,.8);put(fx,whoosh(.4,200,2000),t-.3,.4)
    elif n=='bell':put(fx,dingding(),t,.5)
    elif n=='hit':put(fx,punch(1.4),t,1);put(fx,boom(1.2,2),t,.8);put(fx,filt(nz(.6),2000,12000)*np.exp(-tm(.6)/.08),t,.4)
    elif n=='fall':put(fx,boom(1.3,2.5),t,.9);put(fx,filt(nz(.4),80,900)*np.exp(-tm(.4)/.08),t,.6)
    elif n=='flash':put(fx,shimmer(),t,.5)
    elif n=='heart':
        for k in range(4):put(fx,heart(),t+k*.62,.9)
    elif n=='rise':put(fx,riser(1.5),t,.35)
    elif n=='crowdgasp':C2=crowd(1.6,1,9);i=int(t*SR);fx[i:i+len(C2)]+=C2*env(len(C2),.15,1)[:,None]*.9
    elif n=='slowmo':put(fx,whoosh(1.8,80,900),t,.6);put(fx,heart(),t+.2,.7);put(fx,heart(),t+1.1,.7)
    elif n=='charge':put(fx,riser(.95),t,.5)
    elif n=='impact':put(fx,boom(1.6,4),t,1.1);put(fx,punch(1.6),t,1);put(fx,filt(nz(1.5),2000,12000)*np.exp(-tm(1.5)/.25),t,.5);put(fx,bell(196,4),t,.2)
    elif n=='roar':C3=crowd(6,1.6,21);i=int(t*SR);fx[i:i+len(C3)]+=C3*env(len(C3),.25,1.5)[:,None]
# crowd bed during the fight (muffled while down, silent after the knockout)
CB=crowd(20,.55,5);T0=34;i=int(T0*SR);tt=np.arange(len(CB))/SR+T0
g=np.where(tt<37,1,np.where(tt<42,.25,np.where(tt<45,.8,np.where(tt<48.5,.3,np.where(tt<51,.6,0)))))
g=np.convolve(g,np.ones(4800)/4800,'same');fx[i:i+len(CB)]+=CB*g[:,None]
# whooshes on cuts
for t in[2.2,4.6,6.4,8,9.9,11.5,13.1,14.3,15,17,19,21,23,25,27,28.8,30.5,32.2,34,35.3,37,39.7,42,45,46.4,48.5,51,54]:put(fx,whoosh(.4,400,4000),t-.2,.15)
mus=mus[:N];fx=fx[:N];T=np.arange(N)/SR
duck=np.ones(N);duck[(T>53.1)&(T<54)]=.05;duck[(T>37)&(T<39.6)]=.5
def smooth(x,n=2400):k=np.ones(n)/n;return np.convolve(x,k,'same')
duck=smooth(duck);mus*=duck[:,None];fd=np.ones(N);fd[(T>53.2)&(T<54)]=.1;fx*=smooth(fd)[:,None]
def reverb(x,dec=2.2,wet=.25):
    n=int(dec*1.5*SR);t=np.arange(n)/SR;out=np.zeros_like(x)
    for c in range(2):
        ir=np.random.default_rng(c+11).normal(size=n)*np.exp(-t/(dec/6.9));ir=filt(ir,200,7000);ir/=np.sqrt((ir**2).sum())
        L=len(x[:,c])+n;F=1<<int(np.ceil(np.log2(L)));y=np.fft.irfft(np.fft.rfft(x[:,c],F)*np.fft.rfft(ir,F),F)[:len(x)];out[:,c]=x[:,c]+wet*y
    return out
mus=reverb(mus,2.4,.3);fx=reverb(fx,1.6,.16)
fade=np.ones(N);n=int(1.4*SR);fade[-n:]=np.linspace(1,0,n)**2
mixd=(mus*.85+fx)*fade[:,None];pk=abs(mixd).max();mixd=np.tanh(mixd/pk*1.4)/np.tanh(1.4)*.92
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mixd*32767).astype('<i2').tobytes());w.close()
print('ok peak',pk)
