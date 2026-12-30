# places the voice lines (vo/*.mp3) on the caption times, ducks the music under them -> mix_vo.wav
import numpy as np,wave,subprocess,os
SR=48000;TMP='/tmp/claude-0/s/293651628296/scratchpad/v.wav'
SLOT={'n01':(.2,1.9),'n02':(2.3,2.2),'n03':(4.7,1.7),'n04':(6.5,1.45),'c01':(8.3,1.65),'n05':(10.05,1.4),'c02':(11.7,1.4),'c03':(13.2,1.8),
 'n06':(15.35,1.6),'n07':(17.1,1.85),'n08':(19.1,1.85),'n09':(21.1,1.85),'n10':(23.1,1.85),'n11':(25.05,1.9),
 'n12':(27.3,2.6),'n13':(30.7,1.45),'n14':(32.3,1.0),
 'r01':(37.3,.7),'r02':(38.1,.7),'r03':(38.9,.7),'c04':(39.8,2.1),
 'r04':(42.05,.8),'n15':(43.0,1.9),'b01':(45.2,1.2),'n16':(49.6,1.4),'n17':(54.6,2.3)}
TRIM='silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
rd=lambda p:(lambda w:np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,w.getnchannels())/32767)(wave.open(p))
mix=rd('mix.wav');N=len(mix);vo=np.zeros(N);miss=[]
for n,(t,mx) in SLOT.items():
    p=f'vo/{n}.mp3'
    if not os.path.exists(p):miss.append(n);continue
    subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-af',TRIM,'-ar','48000','-ac','1',TMP],check=True)
    d=len(rd(TMP))/SR;sp=min(1.3,max(1,d/mx))
    subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-af',f'{TRIM},atempo={sp:.3f},highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80','-ar','48000','-ac','1',TMP],check=True)
    x=rd(TMP)[:,0];x=x/abs(x).max()*.9;i=int(t*SR);x=x[:N-i];vo[i:i+len(x)]+=x
    print(n,f'{d:.2f}s x{sp:.2f} -> {t:.2f}-{t+d/sp:.2f}')
env=np.convolve(np.abs(vo)>.02,np.ones(int(.25*SR))/(.25*SR),'same');duck=1-.6*np.clip(env*3,0,1)
ir=np.random.default_rng(3).normal(size=int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR/.18);ir/=np.sqrt((ir**2).sum())
F=1<<int(np.ceil(np.log2(N+len(ir))));rv=np.fft.irfft(np.fft.rfft(vo,F)*np.fft.rfft(ir,F),F)[:N]
v2=vo+.12*rv;out=mix*duck[:,None]+np.stack([v2,v2],1)*.95;out=np.tanh(out*1.1)/np.tanh(1.1)*.95
w=wave.open('mix_vo.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes());w.close()
print('missing:',miss)
