# Vypocty pre Tomyho. SI jednotky. Os ramienka y=-50 mm, z=-68 mm od spodku hlavy.
import math
G=9.81
# servo MG996R pri 5 V (TowerPro: 0.19 s/60 st. pri 4.8 V, 0.15 pri 6 V; lacne kusy byvaju slabsie), prevod 4:1, ucinnost 85 %
W0=math.radians(60)/.183*4; T0=.92/4*.85
def hod(ks=1,kt=1,L=.100,stop=52):
    rho=1240*.65                                   # PLA, asi 65 % plne
    tyc=.012*.008*.094*rho; mis=(.03*.03*.011-.026*.026*.007)*1240; guma=.0014
    I=tyc*L**2/3+mis*L**2+guma*L**2 + 2e-8*300**2/16   # posledne: rotor motora (odhad)
    w=th=t=0; dt=1e-5; w0=W0*ks; t0=T0*kt
    while th<math.radians(stop):
        a=(t0*(1-w/w0)-(tyc*L/2+(mis+guma)*L)*G*math.cos(th))/I; w+=a*dt; th+=w*dt; t+=dt
    return w*L,t,I,w,tyc+mis
def let(v,stop=52,L=100,cd=1.0):
    a=math.radians(90-stop); s=math.radians(stop)
    y=(-50+L*math.cos(s)-5*math.sin(s))/1e3; z=(-68+L*math.sin(s)+5*math.cos(s))/1e3
    vy,vz=-v*math.cos(a),v*math.sin(a); k=.5*1.2*cd*2e-4/.0014; dt=1e-4; out=[]
    while y>-.7 and z>-.4:
        q=math.hypot(vy,vz); vy-=k*q*vy*dt; vz-=(G+k*q*vz)*dt; y+=vy*dt; z+=vz*dt; out.append((y*1e3,z*1e3))
    return out
def vyska(o,y): return min(o,key=lambda p:abs(p[0]-y))[1]
if __name__=='__main__':
    v,t,I,w,m=hod(); E=.5*I*w*w
    print(f'hod: v={v:.2f} m/s, cas {t*1e3:.0f} ms, energia {E*1e3:.0f} mJ')
    for d in(.0003,.002,.003): 
        F=2*E/d; print(f'  doraz stlaceny {d*1e3:.1f} mm: sila {F:.0f} N, ohyb ramienka {F*40*4/(12*8**3/12):.0f} MPa (PLA vydrzi asi 50)')
    print('vyska stredu zuvacky nad spodkom hlavy [mm]:  y=-58  y=-73   | 150 200 250 300 350 mm od tvare Tomyho')
    for n,k in(('slabe servo -15%',.85),('menovite',1),('silne +10%',1.1)):
        o=let(hod(k,k)[0]); print(f'  {n:18}',*(f'{vyska(o,y):6.0f}' for y in(-58,-73)),'  |',*(f'{vyska(o,-73-d):5.0f}' for d in(150,200,250,300,350)))
    M=.33; r=.0625; tr=M*G*.35*r; J=M*(.155**2+.146**2)/12*1.5; al=4*math.radians(30)/.5**2
    tq=(tr+J*al)/.052*.016; print(f'krk: trenie {tr*1e3:.0f} mNm, zrychlenie {J*al*1e3:.0f} mNm, na SG90 {tq*1e3:.0f} mNm zo 120 mNm; paka 16 mm na polomere 52 mm = +-{math.degrees(math.asin(16*math.sin(math.radians(60))/52)):.0f} st.')
