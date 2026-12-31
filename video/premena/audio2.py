import numpy as np,json,wave
SR=48000;END=60.0;N=int(END*SR);rng=np.random.default_rng(7)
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
# ---------- music
def arp(chords,t0,t1,bpm,base_oct=0,v=.35,pat=(0,1,2,1)):
    b=60/bpm;k=0;t=t0
    while t<t1:
        ch=chords[int((t-t0)/(4*b))%len(chords)];m=ch[pat[k%len(pat)]]+12*base_oct;put(mus,piano(m,2,v),t,1,(k%3-1)*.3);
        if k%8==0:put(mus,piano(ch[0]-12,3,v*.9),t)
        t+=b/2;k+=1
Dm=[62,65,69];Bb=[58,62,65];F=[60,65,69];C=[60,64,67];Gm=[55,62,67];A=[57,61,64]
# 0-5.6 previously: soft sad piano (memory)
arp([Dm,Bb,F,C],0,5.5,76,0,.22)
put(mus,pad([50,57,62,65],5.8,1,1.6,150,1100),0,.18)
# 5.6-11 night at the fire
put(mus,drone(38,5.6),5.6,.2);put(mus,pad([50,57,62],5.6,1.5,1.5,120,800),5.6,.14)
for t,m in[(6.2,69),(7.4,67),(8.6,65),(9.8,64)]:put(mus,piano(m,3,.22),t)
# 11-21 the legend: mysterious choir, then fear
put(mus,choir([50,57,62,65],5.2,1,1.5),11,.32);put(mus,bell(294,4,.6),11.1,.1);put(mus,bell(440,3,.6),13.9,.08)
put(mus,pad([53,60,65,69],2.6,.2,1.2,300,3000),14.9,.2)
put(mus,drone(38,4.8),16.4,.26);put(mus,strings_trem(74,4.6),16.4,.06);put(mus,strings_trem(75,4.4),16.6,.05)
for i,t in enumerate(np.arange(16.4,21,.75)):put(mus,taiko(.5+.3*i/6,60),t,.35)
# 21-23.6 back at the fire
for t,m in[(21.2,62),(22.2,61),(23.0,57)]:put(mus,piano(m,2.6,.24),t)
# 23.6-34.6 the town turns: march, stabs
put(mus,drone(38,11),23.6,.24);put(mus,drone(37,11),24,.08)
for i,t in enumerate(np.arange(23.6,31,.5)):put(mus,taiko(1 if i%2==0 else .55,58),t,.35+.25*i/15,(i%2-.5)*.3)
for t in(25.4,27.2):put(mus,brass([38,45,50,53],.9),t,.4)
put(mus,brass([37,44,49,52],1.6),29,.55);put(mus,choir([49,56,61,64],2,.05,1.2),29,.3)
put(mus,pad([50,57,62,65],3.8,.8,1.5,150,900),31,.2)
for t,m in[(31.3,74),(32.1,72),(32.9,69),(33.7,67)]:put(mus,piano(m,2.6,.26),t,1,0)
# 34.6-37.4 driven out: heavy march
for i,t in enumerate(np.arange(34.6,37.4,.4)):put(mus,taiko(1 if i%2==0 else .6,54),t,.55,(i%2-.5)*.3)
put(mus,brass([36,43,48,51],2.8),34.6,.4)
# 37.4-49.5 forest horror
put(mus,drone(36,12.2),37.4,.3);put(mus,drone(37,12),37.6,.12);put(mus,strings_trem(86,12),37.8,.04);put(mus,strings_trem(87,11),38.4,.03)
for i,t in enumerate(np.arange(42.6,49.5,.55-0)):put(mus,heart(),t-(i*.012),.5)
# 49.5-58.2 the stand: rising
put(mus,pad([50,57,62,65,69],3.2,.6,.6,200,2600),49.5,.24)
for t,m in[(49.9,62),(50.6,65),(51.3,69),(52,74)]:put(mus,piano(m,2,.28),t)
put(mus,choir([50,57,62,65,69],5.6,2.5,.3),52.6,.45)
put(mus,brass([38,45,50,53],2.8),52.6,.35);put(mus,brass([41,48,53,57],2.8),55.4,.45)
for i,t in enumerate(np.arange(52.6,58.2,.35)):put(mus,taiko(.4+.6*i/16,62),t,.3+.4*i/16,(i%2-.5)*.4)
put(mus,strings_trem(74,5.6),52.6,.06);put(mus,strings_trem(81,3),55.2,.06)
cues=json.load(open('cues2.json'))
for t,n in cues:
    if n=='flash':put(fx,shimmer(),t-.05,.55);put(fx,boom(.25,1),t,.4)
    elif n=='boom':put(fx,boom(1,3.5),t,.9)
    elif n=='fire':put(fx,fireS(3.4),t,.8)
    elif n=='roar':put(fx,roar(2.2),t,.75)
    elif n=='bell':put(fx,bell(98,7),t,.35);put(fx,bell(196,4),t,.12)
    elif n=='bellS':put(fx,bell(147,2.6),t,.3);put(fx,boom(.3,1.2),t,.35)
    elif n=='tick':x=filt(nz(.05),1500,8000)*np.exp(-tm(.05)/.006);put(fx,x,t,.6)
    elif n=='heart':put(fx,heart(),t,.9)
    elif n=='riser':put(fx,riser(2.8),t,.55)
    elif n=='impact':put(fx,boom(1.4,4),t,1);put(fx,filt(nz(1.5),2000,12000)*np.exp(-tm(1.5)/.3),t,.35)
    elif n=='rumble':put(fx,filt(nz(4.2),25,140)*env(int(4.2*SR),.6,1.2),t,1.4)
    elif n=='slam':put(fx,boom(.8,1.2),t,.7);put(fx,filt(nz(.25),100,1500)*np.exp(-tm(.25)/.05),t,.6)
    elif n=='lock':
        for dt in(0,.09):x=filt(nz(.03),2500,9000)*np.exp(-tm(.03)/.004)+.4*np.sin(2*np.pi*2900*tm(.03))*np.exp(-tm(.03)/.008);put(fx,x,t+dt,.7)
    elif n=='think':put(fx,shimmer(),t,.3)
    elif n=='charge':put(fx,riser(.7),t,.5)
    elif n=='magic':put(fx,shimmer(),t-.05,.7);put(fx,boom(.8,2.5),t,.75);put(fx,bell(262,3),t,.25);put(fx,bell(392,2.5),t+.04,.15)
    elif n=='bounce':put(fx,taiko(.6,95),t,.35)
    elif n=='thud':put(fx,boom(.7,1),t,.6);put(fx,filt(nz(.2),80,900)*np.exp(-tm(.2)/.05),t,.5)
    elif n=='end':put(fx,boom(1.2,3),t,.9);put(fx,bell(73,4,1),t+.35,.4)

for t in[1.7,3.6,8.8,13.8,16.4,18.6,23.6,25.4,27.2,29,31,34.6,37.4,40,42.6,45,47,49.5,52.6]:put(fx,whoosh(.45,400,4000),t-.25,.18)
# laughter under the flashback
L=crowd_laugh(5.4);lt=np.arange(len(L))/SR;g=np.minimum(1,lt/.3)*np.maximum(0,1-np.maximum(0,lt-4.2)/1.2)
Lm=np.stack([filt(L[:,0],200,2500),filt(L[:,1],200,2500)],1);fx[:len(L)]+=Lm*g[:,None]*1.6
# campfire crackle
def crackle(d):
    x=filt(nz(d),300,1800)*.15
    for k in range(int(d*14)):
        i=int(rng.random()*(d-.05)*SR);b=filt(nz(.03),1500,9000)*np.exp(-tm(.03)/.004)*rng.random();x[i:i+len(b)]+=b*.8
    return x
for a,b in[(5.6,11),(21,23.6)]:put(fx,crackle(b-a)*env(int((b-a)*SR),.3,.4),a,.5)
# angry mob 23.6-37.4
d=13.8;M=np.zeros((int(d*SR),2))
for v in range(12):
    x=laugh_voice(d,[95,110,125,140,160,180][v%6]*(.9+.2*rng.random()),2.2+rng.random(),v*17+3);p=rng.random()*1.4-.7
    M[:,0]+=x*(1-max(0,p));M[:,1]+=x*(1+min(0,p))
M=np.stack([filt(M[:,0],120,1800),filt(M[:,1],120,1800)],1)/12*2;mt=np.arange(len(M))/SR
g=np.minimum(1,mt/1.2)*np.where(mt>11,np.maximum(0,1-(mt-11)/2.8),1)*np.where((mt>7.4)&(mt<11),.45,1)
i=int(23.6*SR);fx[i:i+len(M)]+=M*g[:,None]*2.2
# forest wind + growls
d=20.8;put(fx,filt(nz(d),70,450)*env(int(d*SR),2,1),37.4,.3)
def growl(d):
    t=tm(d);return filt(nz(d),40,320)*(.55+.45*np.sin(2*np.pi*11*t))*env(len(t),.3,.6)
for t,g in[(41.2,.5),(43.4,.8),(46,.6),(50.8,.45),(54.5,.7)]:put(fx,growl(1.6),t,g)
# ducking: silence before impact, black ending
mus=mus[:N];fx=fx[:N];T=np.arange(N)/SR
duck=np.ones(N);duck[T>58.2]=0;duck[(T>37.4)&(T<38.2)]=.6
def smooth(x,n=2400):k=np.ones(n)/n;return np.convolve(x,k,'same')
duck=smooth(duck);mus*=duck[:,None]
# reverb
def reverb(x,dec=2.2,wet=.25):
    n=int(dec*1.5*SR);t=np.arange(n)/SR;out=np.zeros_like(x)
    for c in range(2):
        ir=np.random.default_rng(c+11).normal(size=n)*np.exp(-t/(dec/6.9));ir=filt(ir,200,7000);ir/=np.sqrt((ir**2).sum())
        L=len(x[:,c])+n;F=1<<int(np.ceil(np.log2(L)));y=np.fft.irfft(np.fft.rfft(x[:,c],F)*np.fft.rfft(ir,F),F)[:len(x)];out[:,c]=x[:,c]+wet*y
    return out
mus=reverb(mus,2.6,.35);fx=reverb(fx,1.8,.18)
fade=np.ones(N);n=int(.6*SR);fade[-n:]=np.linspace(1,0,n)**2
mixd=(mus*.9+fx)*fade[:,None];pk=abs(mixd).max();mixd=np.tanh(mixd/pk*1.3)/np.tanh(1.3)*.92
w=wave.open('mix2.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mixd*32767).astype('<i2').tobytes());w.close()
print('ok peak',pk)
