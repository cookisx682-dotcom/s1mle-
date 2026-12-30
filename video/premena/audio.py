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
Dm=[62,65,69];Bb=[58,62,65];F=[60,65,69];C=[60,64,67]
# 0-8 melancholic
arp([Dm,Bb,F,C],0,8,84,0,.28)
put(mus,pad([50,57,62,65],8.6,2,2,150,1200),0,.22)
# 8-11.5 build
put(mus,pad([46,53,58,62],3.8,2.5,.4,150,1600),8,.3)
for i in range(16):put(mus,taiko(.4+.6*i/16,70),8+i*(3.5/16)**1*1,.35+.4*i/16,(i%2-.5)*.4)
# 11.55-15 epic
put(mus,choir([50,57,62,65,69],4.2,.3,1.4),11.55,.5)
put(mus,brass([38,45,50,53],1.4),11.6,.55);put(mus,brass([34,41,46,50],1.2),12.9,.5);put(mus,brass([36,43,48,52],1.4),14,.5)
for i,dt in enumerate([0,.5,.75,1,1.5,1.75,2,2.25,2.5,2.75,3,3.25]):put(mus,taiko(1 if dt%1==0 else .6,58),11.6+dt,.6,(i%2-.5)*.3)
# 15-18 hopeful
put(mus,pad([46,53,58,62,65],3.4,.5,1.4,200,2200),15,.28);arp([Bb,F],15,18,84,1,.2,(0,2,1,2))
# 18-26.5 tension
put(mus,drone(38,8.8),18,.25);put(mus,strings_trem(74,4.2),22.3,.08);put(mus,strings_trem(75,4),22.4,.06)
for i,t in enumerate(np.arange(22.6,26.5,.6/(1+0))):put(mus,heart(),t,.25)
# 31-36: sad piano notes over laughter
for t,m in[(33.9,62),(34.6,61),(35.3,57)]:put(mus,piano(m,2.5,.3),t,1,0)
# 36-45 dark
put(mus,drone(38,9.4),36,.26);put(mus,drone(39,9),36.3,.1);put(mus,strings_trem(86,9),36.2,.05);put(mus,strings_trem(87,8.2),37,.035)
for t in np.arange(36.4,44.5,1.4):put(mus,piano(38,3,.4),t)
for t,m in[(41.8,74),(43.7,73)]:put(mus,piano(m,3,.22),t)
# 45-48.8 alone in the room: sad piano
put(mus,pad([38,45,50,53],4.2,1.2,1.2,120,900),45,.2)
for t,m,v in[(45.4,69,.3),(46.2,67,.26),(47.0,65,.28),(47.75,64,.24),(48.3,62,.3),(48.3,50,.25)]:put(mus,piano(m,3,v),t,1,0)
# 48.8-53.4 training: steady build
arp([Dm,Bb,F,C],48.8,53.35,100,0,.24,(0,1,2,1))
put(mus,pad([50,57,62,65],4.7,1.5,.3,200,2400),48.8,.22)
for i,t in enumerate(np.arange(48.8,53.3,.6)):put(mus,taiko(.35+.5*i/8,64),t,.3+.35*i/8,(i%2-.5)*.3)
put(mus,strings_trem(74,4.5),48.9,.05)
# 53.4-54.6 hush, then 54.6-57 the power: bright and warm
put(mus,pad([65,72,77],1.4,.4,.6,800,5000),53.4,.12)
Fm=[65,69,72];Bbm=[65,70,74];Cm=[67,72,76]
put(mus,choir([53,60,65,69,72],2.6,.05,1.2),54.6,.5)
put(mus,brass([41,48,53,57],1.1),54.6,.5);put(mus,brass([46,50,53,58],.8),55.7,.45);put(mus,brass([48,52,55,60],1.2),56.4,.5)
arp([Fm,Bbm,Cm],54.65,57,124,0,.22,(0,1,2,1))
for i,dt in enumerate([0,.5,1,1.25,1.5,1.75,2,2.2]):put(mus,taiko(1 if dt in(0,1,2) else .55,60),54.6+dt,.55,(i%2-.5)*.3)
# 57-60 warm resolve and fade
put(mus,pad([53,60,65,69,72],3.4,.6,2.2,200,2600),56.9,.3);put(mus,choir([65,69,72],3.2,.8,2),57,.25)
for t,m in[(57.1,77),(57.6,76),(58.1,72),(58.8,69),(58.8,53)]:put(mus,piano(m,2.5,.26),t)
# ---------- sfx from cues
cues=json.load(open('cues.json'))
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
    elif n=='end':put(fx,boom(1.2,3),t,.9);put(fx,bell(73,4,1),t+.35,.4)
# whooshes on hard cuts
for t in[3.5,5,6.5,8,15,18,22.5,28.3,31,33.8,36,41.5,45,46.6,48.8,50.3,51.8,53.4,55.3]:put(fx,whoosh(.45,400,4000),t-.25,.18)
# laughter 31 -> fades (muffled) to 46
L=crowd_laugh(14);lt=np.arange(len(L))/SR;g=np.where(lt<5,1,np.maximum(0,1-(lt-5)/9)*.45)
Lm=np.stack([filt(L[:,0],60,1400),filt(L[:,1],60,1400)],1);mixL=np.where((lt<5)[:,None],L,Lm)*g[:,None]
i=int(31*SR);fx[i:i+len(L)]+=mixL*3.2
# crickets + wind 26.5-31
d=4.6;t=tm(d);w=filt(nz(d),100,700)*(.6+.4*np.sin(2*np.pi*.3*t))*env(len(t),.6,.8);put(fx,w,26.5,.25)
for k in range(9):
    tt=26.8+k*.5;c=np.sin(2*np.pi*4300*tm(.25))*(np.sin(2*np.pi*30*tm(.25))>0)*np.sin(np.pi*tm(.25)/.25);put(fx,c,tt,.06,.5)
# wind under dark section
d=9.2;put(fx,filt(nz(d),80,500)*env(int(d*SR),2,1.5),36,.18)
# ducking music at silence and pre-impact
mus=mus[:N];fx=fx[:N];T=np.arange(N)/SR
duck=np.ones(N);duck[(T>26.4)&(T<31)]=0;duck[(T>53.45)&(T<54.58)]=.3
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
fade=np.ones(N);n=int(1.2*SR);fade[-n:]=np.linspace(1,0,n)**2
mixd=(mus*.9+fx)*fade[:,None];pk=abs(mixd).max();mixd=np.tanh(mixd/pk*1.3)/np.tanh(1.3)*.92
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mixd*32767).astype('<i2').tobytes());w.close()
print('ok peak',pk)
