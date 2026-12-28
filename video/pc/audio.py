import numpy as np,json,subprocess,wave,sys
SR=48000;T=json.load(open('timing.json'));N=int(T['end']*SR);rng=np.random.default_rng(3)
def env(n,a,d):t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-t/d)
def filt(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(f/hi)**4)*(1-1/(1+(f/max(lo,1))**4));return np.fft.irfft(X,len(x))
nz=lambda d:rng.normal(size=int(d*SR));tm=lambda d:np.arange(int(d*SR))/SR
def click(f=2600,d=.05,g=1):x=filt(nz(.12),900,7000)*env(int(.12*SR),.0005,.008)*.9;t=tm(.12);return g*(x+.35*np.sin(2*np.pi*f*t)*np.exp(-t/.012)+.3*np.sin(2*np.pi*310*t)*np.exp(-t/.02))
def sfx(n):
    if n=='click':return .55*click()
    if n=='snap':
        x=np.zeros(int(.25*SR));a=click(1900);b=click(2900,g=1.2);x[:len(a)]+=a;k=int(.055*SR);x[k:k+len(b)]+=b;return .6*x
    if n=='tick':t=tm(.06);return .16*np.sin(2*np.pi*1900*t)*np.exp(-t/.012)
    if n=='pop':t=tm(.12);return .22*np.sin(2*np.pi*(420*t+1500*t*t))*np.exp(-t/.035)
    if n in('thud','thunk'):t=tm(.4);return .75*np.sin(2*np.pi*(58*t+3*(1-np.exp(-t/.03))))*np.exp(-t/.09)+.4*filt(nz(.4),120,1400)*np.exp(-t/.025)
    if n=='whoosh':d=.55;t=tm(d);x=filt(nz(d),350,2600)*np.sin(np.pi*t/d)**2;return .3*x
    if n in('screw','screwS'):
        d=.65 if n=='screw' else .24;t=tm(d);x=filt(nz(d),1200,5000)*(.5+.5*np.sign(np.sin(2*np.pi*(24)*t)))*np.sin(np.pi*t/d)**.5;return (.2 if n=='screw' else .13)*(x+.25*np.sin(2*np.pi*190*t))
    if n=='squish':d=.6;t=tm(d);return .28*filt(nz(d),250,1500)*np.sin(np.pi*t/d)*(.6+.4*np.sin(2*np.pi*17*t))
    if n=='power':
        d=1.8;t=tm(d);ph=2*np.pi*(70*t+50*t*t);return .22*np.sin(np.pi*np.minimum(1,t/d))*(np.sin(ph)+.4*np.sin(2*ph))+.35*sum(np.sin(2*np.pi*f*t)*np.exp(-t/.5) for f in(523.25,659.25,783.99))*np.minimum(1,t/.01)*.4
fx=np.zeros(N+SR*3)
for t,n in json.load(open('cues.json')):
    x=sfx(n);i=int(max(0,t)*SR);fx[i:i+len(x)]+=x
fx=fx[:N]
# music 100 bpm, lofi-house, Am9 F Cmaj7 G
bpm=100;b=60/bpm;mu=np.zeros((N+SR*4,2));kick=np.zeros(N+SR*4)
def add(x,t,g,p=0):
    i=int(t*SR)
    if i>=N:return
    mu[i:i+len(x),0]+=x*g*(1-max(0,p));mu[i:i+len(x),1]+=x*g*(1+min(0,p))
hz=lambda m:440*2**((m-69)/12)
ch=[[57,60,64,67,71],[53,57,60,64,67],[48,55,59,64,67],[55,59,62,66,69]];bs=[33,29,36,31]
nb=int(T['end']/b)+1
for k in range(nb):
    t=k*b;bar=k//4;c=bar%4;last=t>T['L'][9]
    tt=tm(.3);add(np.sin(2*np.pi*(46*tt+4.2*(1-np.exp(-tt/.028))))*np.exp(-tt/.1),t,.5 if k>=4 else 0);
    if k%2 and k>=4:x=filt(nz(.2),900,7000)*np.exp(-tm(.2)/.045);add(x,t,.17)
    for h in(0,.5):x=filt(nz(.07),6500,15000)*np.exp(-tm(.07)/(.012 if h==0 else .025));add(x,t+h*b,.09 if h else .05,.25)
    if k%4==0:
        d=4*b;q=tm(d+.4);e=np.minimum(1,q/.25)*np.minimum(1,np.maximum(0,(d+.4-q)/.4))
        for j,m in enumerate(ch[c]):
            for dt in(-.12,.12):add(sum(np.sin(2*np.pi*hz(m+dt)*h*q+j)/h**2.2 for h in(1,2,3))*e,t,.035,dt*4)
    for h in((0,.75) if k%2==0 else (.5,)):
        q=tm(.32);add((np.sin(2*np.pi*hz(bs[c])*q)+.3*np.sin(4*np.pi*hz(bs[c])*q))*np.minimum(1,q/.006)*np.exp(-q/.17),t+h*b,.23)
    for h in range(2):
        m=ch[c][[0,2,4,3,1,4,2,3][(k*2+h)%8]]+12;q=tm(.5);x=(np.sin(2*np.pi*hz(m)*q)+.25*np.sin(6*np.pi*hz(m)*q)*np.exp(-q/.05))*np.minimum(1,q/.003)*np.exp(-q/.16)
        for r in range(3):add(x,t+h*b/2+r*.45*b*1.0,.06*.4**r,[-.4,.4,0][r])
mu=mu[:N];f=np.ones(N);n=int(.9*SR);f[-n:]=np.linspace(1,0,n)**1.5
def sv(p,x):
    x=np.clip(x,-1,1);x=x if x.ndim==2 else np.stack([x,x],1);w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes());w.close()
sv('music.wav',mu*f[:,None]*.8);sv('fx.wav',fx*f)
print('peaks',abs(mu).max(),abs(fx).max())
