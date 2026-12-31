# places ElevenLabs voice lines (vo/*.wav) on the caption times, ducks the music under them -> mix_vo.wav
import numpy as np,wave,subprocess,os
SR=48000
SLOT={'n01':(.2,3.3),'n02':(3.6,1.4),'n03':(5.1,1.4),'n04':(6.6,1.55),'n05':(8.2,2.8),'n06':(12.0,1.6),'n07':(13.5,1.6),'n08':(15.2,2.8),
 'n09':(18.3,1.8),'n10':(20.3,2.2),'n11':(28.5,2.4),'n12':(31.2,2.4),'n13':(33.9,2.1),'n14':(36.3,2.2),'n15':(38.7,2.7),
 'o01':(41.8,1.85),'o02':(43.75,1.5),
 'c3':(22.85,1.05),'c2':(24.0,1.05),'c1':(25.15,1.2),
 'h01':(45.2,2.3),'h02':(47.5,1.3),'h03':(48.9,2.2),'h04':(51.3,2.0),'h05':(53.5,1.1),'h06':(55.4,1.5)}
EP=int(os.environ.get('EP','1'))
SLOT2={'p1':(.2,1.5),'p2':(1.85,1.7),'p3':(3.75,1.7),'a1':(5.85,2.8),'o1':(9.05,1.9),'o2':(11.15,2.6),'o3':(13.95,2.3),'o4':(16.55,1.9),'o5':(18.75,2.1),'o6':(21.15,2.3),
 'a2':(23.75,1.5),'x1':(25.55,1.5),'x2':(27.35,1.5),'x3':(29.15,1.7),'a3':(31.15,1.6),'a4':(32.95,1.5),'a5':(34.75,2.5),'a6':(37.55,2.3),'a7':(40.15,2.3),'a8':(49.85,2.6)}
PRE,MIX,OUT='',"mix.wav",'mix_vo.wav'
if EP==2:SLOT,PRE,MIX,OUT=SLOT2,'e2_','mix2.wav','mix2_vo.wav'
PAD=0.0  # extra seconds at the end so the last line finishes
rd=lambda p:(lambda w:np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,w.getnchannels())/32767)(wave.open(p))
mix=rd(MIX);mix=np.concatenate([mix,np.zeros((int(PAD*SR),2))]);N=len(mix);vo=np.zeros(N);miss=[]
for n,(t,mx) in SLOT.items():
    p=f'vo/{PRE}{n}.wav'
    if not os.path.exists(p):miss.append(n);continue
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]));sp=min(1.25,max(1,d/mx))
    subprocess.run(['ffmpeg','-y','-v','error','-i',p,'-af',f'atempo={sp:.3f},highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=5:release=80','-ar','48000','-ac','1','/tmp/claude-0/s/141023987522/scratchpad/v.wav'],check=True)
    x=rd('/tmp/claude-0/s/141023987522/scratchpad/v.wav')[:,0];x=x/abs(x).max()*.9;i=int(t*SR);x=x[:N-i];vo[i:i+len(x)]+=x
    print(n,f'{d:.2f}s x{sp:.2f} -> {t:.2f}-{t+d/sp:.2f}')
env=np.convolve(np.abs(vo)>.02,np.ones(int(.25*SR))/(.25*SR),'same');duck=1-.62*np.clip(env*3,0,1)
rv=np.zeros(N);ir=np.random.default_rng(3).normal(size=int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR/.18);ir/=np.sqrt((ir**2).sum())
F=1<<int(np.ceil(np.log2(N+len(ir))));rv=np.fft.irfft(np.fft.rfft(vo,F)*np.fft.rfft(ir,F),F)[:N]
v2=vo+.12*rv;out=mix*duck[:,None]+np.stack([v2,v2],1)*.95;out=np.tanh(out*1.1)/np.tanh(1.1)*.95
w=wave.open(OUT,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(out,-1,1)*32767).astype('<i2').tobytes());w.close()
print('missing:',miss)
