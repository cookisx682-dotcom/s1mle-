import * as T from 'three';
const q=new URLSearchParams(location.search),K=+(q.get('k')||1),W=1080,H=1920;
await Promise.all([700,800].map(w=>document.fonts.load(w+' 40px ID')));
const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W*K,H*K,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.outputColorSpace=T.SRGBColorSpace;
const sc=new T.Scene(),cam=new T.PerspectiveCamera(40,W/H,.1,900);
const cl=(a,b,x)=>Math.min(b,Math.max(a,x)),pr=(t,a,b)=>cl(0,1,(t-a)/(b-a)),eo=x=>1-Math.pow(1-x,3),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,mix=(a,b,k)=>a+(b-a)*k,ob=x=>{const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const hash=n=>{const s=Math.sin(n*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const tex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
// ---------- materials
const gm=new T.DataTexture(new Uint8Array([90,90,90,255,165,165,165,255,255,255,255,255]),3,1);gm.minFilter=gm.magFilter=T.NearestFilter;gm.needsUpdate=true;
const toon=(c,o={})=>new T.MeshToonMaterial({color:c,gradientMap:gm,...o});
const OL=new T.MeshBasicMaterial({color:0x07060a,side:T.BackSide});
const BG=new T.BoxGeometry(1,1,1),CG=new T.ConeGeometry(.5,1,4);
const bx=(w,h,d,mat,x=0,y=0,z=0,ol=.045)=>{const g=new T.Group(),m=new T.Mesh(BG,mat);m.scale.set(w,h,d);m.castShadow=m.receiveShadow=true;g.add(m);if(ol){const o=new T.Mesh(BG,OL);o.scale.set(w+ol*2,h+ol*2,d+ol*2);g.add(o)}g.position.set(x,y,z);g.m=m;return g};
const cone=(r,h,mat,ol=true)=>{const g=new T.Group(),m=new T.Mesh(CG,mat);m.scale.set(r*2,h,r*2);m.rotation.y=Math.PI/4;m.castShadow=true;g.add(m);if(ol){const o=new T.Mesh(CG,OL);o.scale.set(r*2+.1,h+.12,r*2+.1);o.rotation.y=Math.PI/4;g.add(o)}return g};
const basic=(c,o={})=>new T.MeshBasicMaterial({color:c,toneMapped:false,...o});
const glowT=tex(128,128,(c,w)=>{const g=c.createRadialGradient(w/2,w/2,0,w/2,w/2,w/2);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.45)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,w,w)});
const glow=(c,s)=>{const m=new T.Sprite(new T.SpriteMaterial({map:glowT,color:c,blending:T.AdditiveBlending,depthWrite:false,transparent:true,toneMapped:false,fog:false}));m.scale.setScalar(s);return m};
// ---------- sky + lights
const stars=(c,w,h,n,a)=>{for(let i=0;i<n;i++){const x=hash(i*3.1)*w,y=hash(i*7.7)*h*.47,s=hash(i*1.3)*2.2+.6;c.fillStyle=`rgba(255,255,255,${a*(.3+.7*hash(i*5.1))})`;c.fillRect(x,y,s,s)}};
const mkSky=(st,n)=>tex(2048,1024,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);st.forEach(s=>g.addColorStop(s[0],s[1]));c.fillStyle=g;c.fillRect(0,0,w,h);stars(c,w,h,n,1)});
const SKY={night:mkSky([[0,'#02030a'],[.3,'#08102b'],[.45,'#18306a'],[.5,'#33569a'],[.51,'#0a0c18'],[1,'#04050a']],1400),
 dawn:mkSky([[0,'#1a1a4a'],[.3,'#4a3a7a'],[.42,'#e07a6a'],[.495,'#ffc27a'],[.51,'#2a1a2a'],[1,'#0c0610']],120),
 black:mkSky([[0,'#000'],[1,'#000']],0)};
const sky=new T.Mesh(new T.SphereGeometry(500,48,24),new T.MeshBasicMaterial({side:T.BackSide,fog:false,depthWrite:false,toneMapped:false}));sc.add(sky);
const moonT=tex(512,512,(c,w)=>{c.fillStyle='#fff8e8';c.beginPath();c.arc(w/2,w/2,w/2-2,0,7);c.fill();for(let i=0;i<22;i++){const a=hash(i)*7,r=hash(i+3)*w*.36,s=hash(i+9)*w*.07+8;c.fillStyle=`rgba(190,180,170,${.25+.3*hash(i+2)})`;c.beginPath();c.arc(w/2+Math.cos(a)*r,w/2+Math.sin(a)*r,s,0,7);c.fill()}});
const moon=new T.Mesh(new T.CircleGeometry(1,64),basic(0xffffff,{map:moonT,fog:false,transparent:true}));moon.scale.setScalar(30);moon.position.set(-95,165,-330);sc.add(moon);
const moonG=glow(0xbcd0ff,150);moonG.position.copy(moon.position);sc.add(moonG);
const hemi=new T.HemisphereLight(0x8a9ad0,0x1c1626,1.3);sc.add(hemi);
const sun=new T.DirectionalLight(0xb0c0ff,1.8);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0006;sun.shadow.normalBias=.04;sc.add(sun,sun.target);
{const s=sun.shadow.camera;s.left=s.bottom=-40;s.right=s.top=40;s.near=1;s.far=260;}
const faceL=new T.PointLight(0xfff0e0,0,30,1.4);sc.add(faceL);
const fxL=new T.PointLight(0x60c8ff,0,30,1.2);sc.add(fxL);
sc.fog=new T.Fog(0x16213f,70,300);
const shadowAt=(x,z,dx=-60,dz=-90)=>{sun.target.position.set(x,0,z);sun.position.set(x+dx,110,z+dz)};
function mode(m){sky.material.map=SKY[{night:'night',dawn:'dawn',gym:'black',arena:'black'}[m]];sky.material.needsUpdate=true;moon.visible=moonG.visible=m=='night';
 const C={night:[0x16213f,70,300,0x8a9ad0,0x1c1626,1.25,0xb0c0ff,1.7],dawn:[0x6a4a6a,80,320,0xffc0a0,0x3a2838,1.4,0xffc49a,2.0],gym:[0x1a1210,40,120,0xffd8a8,0x2a1c18,.9,0xffd8b0,.7],arena:[0x050308,30,140,0x6a6a9a,0x0a0810,.45,0xc8d0ff,.0]}[m];
 sc.fog.color.setHex(C[0]);sc.fog.near=C[1];sc.fog.far=C[2];hemi.color.setHex(C[3]);hemi.groundColor.setHex(C[4]);hemi.intensity=C[5];sun.color.setHex(C[6]);sun.intensity=C[7];
 town.visible=m=='night'||m=='dawn';gym.visible=m=='gym';arena.visible=m=='arena';gymL.forEach(l=>l.intensity=m=='gym'?5:0);spot.intensity=m=='arena'?SPOT:0;rim.forEach(l=>l.intensity=m=='arena'?RIM:0)}
// ================= STREET (town around origin)
const town=new T.Group();sc.add(town);
{const ground=new T.Mesh(new T.PlaneGeometry(900,900),toon(0x24283a));ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;town.add(ground);
 const road=new T.Mesh(new T.CircleGeometry(28,64),toon(0xffffff,{map:tex(1024,1024,(c,w)=>{c.fillStyle='#4e4e5a';c.fillRect(0,0,w,w);const s=w/40;for(let y=0;y<40;y++)for(let x=0;x<40;x++){const o=(y%2)*s/2;c.fillStyle=`hsl(240,6%,${28+hash(x*41+y)*12}%)`;c.fillRect(x*s+o+2,y*s+2,s-4,s-4)}})}));road.rotation.x=-Math.PI/2;road.position.y=.02;road.receiveShadow=true;town.add(road)}
const winM=basic(0xffc46a),winD=toon(0x1a1d2c),doorM=toon(0x4a2e22);
function house(x,z,ry,w,d,h,col,roof,i){const g=new T.Group();g.position.set(x,0,z);g.rotation.y=ry;g.add(bx(w,h,d,toon(col),0,h/2,0,.12));
 const r=cone(Math.max(w,d)*.74,h*.55,toon(roof));r.scale.set(w/Math.max(w,d),1,d/Math.max(w,d));r.position.y=h+h*.275;g.add(r);
 const fl=Math.floor(h/4);for(let f=0;f<fl;f++)for(let j=0;j<Math.floor(w/3.2);j++){const lit=hash(i*13+f*7+j)>.5;const wx=-w/2+1.9+j*3.2;if(f==0&&j==1){g.add(bx(1.8,3,.3,doorM,wx,1.5,d/2+.1,.06));continue}g.add(bx(1.5,1.7,.25,lit?winM:winD,wx,2.6+f*4,d/2+.08,.07))}
 town.add(g);return g}
{const cols=[0x4e4a6a,0x4e5a7a,0x6a5a5e,0x4a5a5a,0x5a5068,0x585070],roofs=[0x2a2030,0x2a2440,0x3a2a36,0x2a3a40];let i=0;
 for(let a=0;a<360;a+=20){const rad=a*Math.PI/180;if(a>155&&a<205)continue;const R0=38+hash(a)*6;const w=7+hash(a+1)*4,h=9+hash(a+2)*9;house(Math.sin(rad)*R0,Math.cos(rad)*R0,rad+Math.PI,w,6,h,cols[i%6],roofs[i%4],i);i++}
 for(let j=0;j<10;j++){const a=(j/10)*Math.PI*2;house(Math.sin(a)*64,Math.cos(a)*64,a+Math.PI,9,7,11+hash(j)*9,cols[(j+2)%6],roofs[j%4],j+40)}}
const lamps=[];for(let i=0;i<8;i++){const a=i/8*Math.PI*2+.2,x=Math.sin(a)*22,z=Math.cos(a)*22;const g=new T.Group();g.position.set(x,0,z);g.add(bx(.35,6,.35,toon(0x22222a),0,3,0,.05),bx(.9,1.1,.9,basic(0xffd48a),0,6.3,0,.06));const gl=glow(0xffb060,6);gl.position.y=6.3;g.add(gl);town.add(g);lamps.push(g)}
const lampL=new T.PointLight(0xffb060,0,26,1.1);sc.add(lampL);
// the old gym building (back of the plaza)
const gb=new T.Group();gb.position.set(0,0,-38);town.add(gb);
{const brick=toon(0xffffff,{map:tex(512,512,(c,w)=>{c.fillStyle='#3a2420';c.fillRect(0,0,w,w);for(let y=0;y<16;y++)for(let x=0;x<8;x++){c.fillStyle=`hsl(10,${30+hash(x+y*9)*15}%,${22+hash(x*3+y)*10}%)`;c.fillRect(x*64+(y%2)*32+2,y*32+2,60,28)}})});
 gb.add(bx(16,10,8,brick,0,5,0,.12),bx(16.6,.8,8.6,toon(0x2a1a18),0,10.2,0,.1),bx(2.6,4.2,.3,doorM,0,2.1,4.1,.06),bx(3.2,.4,.6,toon(0x2a1a18),0,4.4,4.2,.05));
 [-5,5].forEach(x=>gb.add(bx(3,2.2,.25,winD,x,3.2,4.08,.07)))}
const neonT=tex(512,200,(c,w,h)=>{c.fillStyle='rgba(0,0,0,0)';c.fillRect(0,0,w,h);c.font='800 150px ID';c.textAlign='center';c.textBaseline='middle';c.shadowColor='#ff2030';c.shadowBlur=30;c.lineWidth=10;c.strokeStyle='#ff3040';c.strokeText('BOX',w/2,h/2+8);c.fillStyle='#ffd0d4';c.fillText('BOX',w/2,h/2+8)});
const neon=new T.Mesh(new T.PlaneGeometry(6.4,2.5),basic(0xffffff,{map:neonT,transparent:true,depthWrite:false}));neon.position.set(0,7.3,4.2);gb.add(neon);
const neonG=glow(0xff2030,12);neonG.position.set(0,7.3,4.6);gb.add(neonG);const neonL=new T.PointLight(0xff3040,0,30,1.1);neonL.position.set(0,7,7);gb.add(neonL);
// ================= GYM (interior, far away)
const GZ=200,gym=new T.Group();gym.position.set(0,0,GZ);sc.add(gym);
const ROPE=[toon(0xf0f0f0),toon(0xd02030),toon(0x2050d0)];
function ring(s,h,canvasC,posts){const g=new T.Group();g.add(bx(s+.6,h,s+.6,toon(0x16161e),0,h/2,0,.08));
 g.add(new T.Mesh(new T.BoxGeometry(s,.06,s),toon(0xffffff,{map:tex(512,512,(c,w)=>{c.fillStyle=canvasC;c.fillRect(0,0,w,w);c.strokeStyle='rgba(255,255,255,.25)';c.lineWidth=10;c.beginPath();c.arc(w/2,w/2,w*.22,0,7);c.stroke();c.strokeStyle='rgba(0,0,0,.18)';c.lineWidth=4;c.strokeRect(14,14,w-28,w-28)})})));g.children[1].position.y=h+.03;g.children[1].receiveShadow=true;
 const hs=s/2;[[-1,1],[1,1],[1,-1],[-1,-1]].forEach(([a,b],i)=>g.add(bx(.4,3.4,.4,toon(posts[i]),a*hs,h+1.7,b*hs,.05),bx(.6,.7,.6,toon(posts[i]),a*hs,h+1.2,b*hs,.04)));
 for(let k=0;k<3;k++){const y=h+1.1+k*.95,m=ROPE[k==1?1:0];g.add(bx(s,.12,.12,m,0,y,hs,.02),bx(s,.12,.12,m,0,y,-hs,.02),bx(.12,.12,s,m,hs,y,0,.02),bx(.12,.12,s,m,-hs,y,0,.02))}
 return g}
{const wall=toon(0xffffff,{map:tex(512,512,(c,w)=>{c.fillStyle='#4a2c24';c.fillRect(0,0,w,w);for(let y=0;y<16;y++)for(let x=0;x<8;x++){c.fillStyle=`hsl(12,${28+hash(x+y*9)*15}%,${24+hash(x*3+y)*9}%)`;c.fillRect(x*64+(y%2)*32+2,y*32+2,60,28)}})}),fl=toon(0xffffff,{map:tex(512,512,(c,w)=>{for(let i=0;i<10;i++){c.fillStyle=`hsl(28,35%,${26+hash(i)*9}%)`;c.fillRect(0,i*52,w,50)}})});
 gym.add(bx(34,.3,28,fl,0,-.1,0,0),bx(34,12,.4,wall,0,6,-14,0),bx(.4,12,28,wall,-17,6,0,0),bx(.4,12,28,wall,17,6,0,0),bx(34,12,.4,wall,0,6,14,0),bx(34,.4,28,toon(0x1c1614),0,12,0,0));
 for(let x=-15;x<=15;x+=5)gym.add(bx(.5,.6,28,toon(0x2a201c),x,11.5,0,.04));
 const rg=ring(11,1.2,'#4a6a9a',[0xd02030,0xf0f0f0,0x2050d0,0xf0f0f0]);rg.position.set(1,0,-4);gym.add(rg);
 gym.add(bx(1.2,1.1,6,toon(0x5a3a28),10.5,.55,6,.05),bx(1.4,.25,6.2,toon(0x3a2418),10.5,1.2,6,.05));
 const po=(x,y,txt)=>{const m=new T.Mesh(new T.PlaneGeometry(3,4.2),toon(0xffffff,{map:tex(300,420,(c,w,h)=>{c.fillStyle='#e8d8b0';c.fillRect(0,0,w,h);c.fillStyle='#b01a20';c.fillRect(0,0,w,110);c.fillStyle='#1a1418';for(let i=0;i<2;i++){c.save();c.translate(w*(.33+i*.34),h*.62);c.scale(i?-1:1,1);c.fillRect(-20,-90,40,120);c.fillRect(-20,-90,70,30);c.beginPath();c.arc(-5,-120,26,0,7);c.fill();c.restore()}c.fillStyle='#b01a20';c.fillRect(0,h-50,w,50)})}));m.position.set(x,y,-13.78);gym.add(m)};po(-7,6.5);po(9,6.5);
 const wn=new T.Mesh(new T.PlaneGeometry(5,3),basic(0x6a86c8));wn.position.set(-16.78,7.5,4);wn.rotation.y=Math.PI/2;gym.add(wn);gym.add(bx(.3,3.3,.3,toon(0x1a1414),-16.7,7.5,4,0));
 [[-8,0],[0,5],[8,0],[0,-6]].forEach(([x,z])=>{gym.add(bx(.08,2,.08,toon(0x111),x,10.5,z,0));const s=cone(1.1,.9,toon(0x2a3a2a));s.position.set(x,9.3,z);s.rotation.x=Math.PI;gym.add(s);const b=new T.Mesh(new T.SphereGeometry(.35,12,8),basic(0xffe0a0));b.position.set(x,8.85,z);gym.add(b);const g=glow(0xffc070,4);g.position.set(x,8.6,z);gym.add(g)})}
const gymL=[[-8,0],[0,5],[8,0],[0,-6]].map(([x,z])=>{const l=new T.PointLight(0xffc890,0,28,1.1);l.position.set(x,8.4,GZ+z);sc.add(l);return l});
const bags=[-6,-1,4].map((z,i)=>{const g=new T.Group();g.position.set(-12,10.6,z);gym.add(g);g.add(bx(.08,3.6,.08,toon(0x222),0,-1.8,0,0));const m=new T.Mesh(new T.CylinderGeometry(.85,.85,3.6,12),toon([0xa01a1a,0x1a1a22,0x7a4a20][i]));m.position.y=-5.4;m.castShadow=true;g.add(m);const o=new T.Mesh(m.geometry,OL);o.position.y=-5.4;o.scale.set(1.08,1.03,1.08);g.add(o);g.add(bx(1.8,.3,1.8,toon(0x111),0,-3.5,0,.03));return g});
// ================= ARENA (far away)
const AZ=-250,arena=new T.Group();arena.position.set(0,0,AZ);sc.add(arena);const RH=1.6;
{arena.add(new T.Mesh(new T.PlaneGeometry(200,200),toon(0x0c0a10)));arena.children[0].rotation.x=-Math.PI/2;arena.children[0].receiveShadow=true;
 const rg=ring(14,RH,'#2a4a8a',[0x2050d0,0xf0f0f0,0xd02030,0xf0f0f0]);arena.add(rg);
 for(let s=0;s<4;s++){const g=new T.Group();g.rotation.y=s*Math.PI/2;arena.add(g);for(let r=0;r<3;r++)g.add(bx(40,1+r*1.4,3.2,toon(0x16141e),0,(1+r*1.4)/2,13+r*3.2,.06))}
 // truss + spot heads
 [[-9,-9],[9,-9],[9,9],[-9,9]].forEach(([x,z])=>{arena.add(bx(.6,.6,20,toon(0x222),x,26,0,.03),bx(20,.6,.6,toon(0x222),0,26,z,.03))})}
const SPOT=160,RIM=10;
const spot=new T.SpotLight(0xfff4e0,0,80,.42,.5,1.3);spot.position.set(0,30,AZ+2);spot.target.position.set(0,RH,AZ);spot.castShadow=true;spot.shadow.mapSize.set(2048,2048);spot.shadow.bias=-.0005;sc.add(spot,spot.target);
const rim=[[-14,10,0x4060ff],[14,10,0xff3040]].map(([x,z,c])=>{const l=new T.PointLight(c,0,50,1);l.position.set(x,14,AZ+z);sc.add(l);return l});
const beamM=new T.MeshBasicMaterial({color:0xfff2d8,transparent:true,opacity:.07,blending:T.AdditiveBlending,depthWrite:false,side:T.DoubleSide,fog:false,toneMapped:false});
const beams=[];[[-9,-9],[9,-9],[9,9],[-9,9],[0,0]].forEach(([x,z],i)=>{const h=24,m=new T.Mesh(new T.CylinderGeometry(.5,i==4?8:4.5,h,24,1,true),beamM);m.position.set(x*.7,RH+h/2,z*.7);const sp=new T.Group();sp.position.set(x,26,z);arena.add(sp);m.position.set(0,-h/2,0);sp.add(m);sp.lookAt(new T.Vector3(0,RH,AZ));sp.rotateX(Math.PI/2);if(i==4){sp.position.set(0,30,0);sp.rotation.set(0,0,0)}beams.push(sp);sp.add(glow(0xfff0d0,4))});
const flashes=[];for(let i=0;i<34;i++){const g=glow(0xffffff,2.2);const s=i%4,r=hash(i*3)*3|0,u=(hash(i*7)-.5)*36;const d=13+r*3.2+.5,y=1+r*1.4+3.4;const p=[[u,y,d],[d,y,-u],[-u,y,-d],[-d,y,u]][s];g.position.set(...p);arena.add(g);flashes.push(g)}
// ---------- faces
const FC={};
function faceTex(o){const key=[o.eye,o.expr,o.old?1:0,o.marks?1:0,o.bruise?1:0].join();if(FC[key])return FC[key];
 return FC[key]=tex(256,256,(c,w,h)=>{const E=o.expr,Kc='#120f18';c.lineCap=c.lineJoin='round';const Y=146,X=[80,176];
  const D=E=='determined'||E=='grit'||E=='shout'||E=='fierce';
  const B={cry:.6,shock:-.15,sad:.45,scared:.55,talkA:.2,talkB:.2,evil:-.55,determined:-.35,grit:-.45,shout:-.6,fierce:-.4,smirk:-.2,laugh:.1,pain:.55}[E]??0;
  c.strokeStyle=o.old?'#dcdcdc':Kc;c.lineWidth=o.old?15:9;
  X.forEach((x,i)=>{const s=i?-1:1,by=Y-(E=='shock'||E=='scared'?56:46);c.beginPath();c.moveTo(x+s*24,by-B*26);c.lineTo(x-s*26,by+B*8-6);c.stroke()});
  const eye=(x,i)=>{c.save();c.translate(x,Y);const s=i?-1:1;
   if(E=='laugh'){c.strokeStyle=Kc;c.lineWidth=10;c.beginPath();c.moveTo(-22,8);c.lineTo(0,-12);c.lineTo(22,8);c.stroke();c.restore();return}
   if(E=='pain'){c.strokeStyle=Kc;c.lineWidth=10;c.beginPath();c.moveTo(-20*s,-14);c.lineTo(16*s,0);c.lineTo(-20*s,14);c.stroke();c.restore();return}
   if(E=='cry'){c.strokeStyle=Kc;c.lineWidth=10;c.beginPath();c.arc(0,12,22,Math.PI*1.15,Math.PI*1.85);c.stroke();c.restore();return}
   if(E=='closed'){c.strokeStyle=Kc;c.lineWidth=9;c.beginPath();c.arc(0,-6,22,Math.PI*.15,Math.PI*.85);c.stroke();c.restore();return}
   const op={shock:1.12,scared:1.1,sad:.85,evil:.62,determined:.78,grit:.7,shout:.8,fierce:.74,smirk:.8}[E]??1,ir={shock:9,scared:8}[E]??19,col=E=='evil'?'#ff2a2a':E=='fierce'?'#40c8ff':o.eye;
   c.beginPath();c.ellipse(0,0,25,30*op,0,0,7);c.fillStyle='#fff';c.fill();c.save();c.clip();
   c.fillStyle=col;c.beginPath();c.ellipse(0,5,ir*.86,ir*1.05,0,0,7);c.fill();c.fillStyle='rgba(0,0,0,.35)';c.beginPath();c.ellipse(0,5-ir*.5,ir*.86,ir*.55,0,0,7);c.fill();
   c.fillStyle=Kc;c.beginPath();if(E=='evil')c.ellipse(0,5,3,15,0,0,7);else c.ellipse(0,6,ir*.42,ir*.55,0,0,7);c.fill();
   if(E!='shock'&&E!='scared'){c.fillStyle='#fff';c.beginPath();c.arc(-7,-7,6,0,7);c.fill();c.beginPath();c.arc(7,12,3,0,7);c.fill()}
   if(E=='evil'||D){c.fillStyle=Kc;c.beginPath();c.moveTo(-40,-40);c.lineTo(40,-40);c.lineTo(40*s,E=='evil'?-2:-16);c.lineTo(-30*s,-26);c.fill()}
   c.restore();c.strokeStyle=Kc;c.lineWidth=5;c.beginPath();c.ellipse(0,0,25,30*op,0,0,7);c.stroke();
   if(E!='shock'&&E!='scared'){c.lineWidth=11;c.beginPath();if(E=='evil'){c.moveTo(-30*s,-26);c.lineTo(28*s,-4)}else c.ellipse(0,0,26,31*op,0,Math.PI*1.1,Math.PI*1.9);c.stroke();c.lineWidth=6;c.beginPath();c.moveTo(-24*s,-14*op);c.lineTo(-34*s,-22*op);c.stroke()}
   c.restore()};
  X.forEach(eye);
  if(E=='cry'){c.fillStyle='rgba(120,200,255,.9)';c.strokeStyle='rgba(40,90,160,.8)';c.lineWidth=3;X.forEach(x=>{c.beginPath();c.moveTo(x-11,Y+6);c.lineTo(x+11,Y+6);c.quadraticCurveTo(x+18,200,x+14,256);c.lineTo(x-14,256);c.quadraticCurveTo(x-18,200,x-11,Y+6);c.fill();c.stroke()})}
  if(o.old){c.strokeStyle='rgba(90,60,50,.55)';c.lineWidth=3;for(let i=0;i<3;i++){c.beginPath();c.moveTo(78,54+i*11);c.quadraticCurveTo(128,48+i*11,178,54+i*11);c.stroke()}X.forEach((x,i)=>{const s=i?1:-1;c.beginPath();c.moveTo(x+s*30,Y+4);c.lineTo(x+s*40,Y-4);c.moveTo(x+s*30,Y+12);c.lineTo(x+s*40,Y+14);c.stroke()});c.strokeStyle='rgba(150,60,60,.8)';c.lineWidth=5;c.beginPath();c.moveTo(196,96);c.lineTo(214,150);c.stroke()}
  if(o.marks){c.strokeStyle='#7a1a1a';c.lineWidth=6;c.beginPath();c.moveTo(48,100);c.lineTo(70,124);c.moveTo(60,96);c.lineTo(52,128);c.stroke()}
  if(o.bruise||E=='pain'){c.fillStyle='rgba(120,60,160,.35)';c.beginPath();c.ellipse(184,178,26,16,0,0,7);c.fill();c.fillStyle='#fff';c.strokeStyle=Kc;c.lineWidth=3;c.fillRect(58,182,34,12);c.strokeRect(58,182,34,12)}
  if(E=='laugh'||E=='smile'&&!o.old){c.fillStyle='rgba(255,110,120,.35)';X.forEach(x=>{c.beginPath();c.ellipse(x,Y+40,20,9,0,0,7);c.fill()})}
  if(E=='scared'||E=='grit'&&o.sweat){c.strokeStyle='rgba(80,110,220,.4)';c.lineWidth=5;for(let i=0;i<5;i++){c.beginPath();c.moveTo(80+i*24,14);c.lineTo(80+i*24,40+hash(i)*18);c.stroke()}}
  if(E=='scared'||E=='grit'||E=='pain'){c.fillStyle='#9fd8ff';c.strokeStyle=Kc;c.lineWidth=4;c.beginPath();c.moveTo(222,70);c.quadraticCurveTo(240,104,222,112);c.quadraticCurveTo(204,104,222,70);c.fill();c.stroke()}
  const my=214;c.strokeStyle=Kc;c.fillStyle='#5a1420';c.lineWidth=7;c.beginPath();
  if(E=='smile'){c.arc(128,my-16,20,Math.PI*.2,Math.PI*.8);c.stroke()}
  else if(E=='laugh'){c.moveTo(98,my-12);c.lineTo(158,my-12);c.quadraticCurveTo(156,my+30,128,my+30);c.quadraticCurveTo(100,my+30,98,my-12);c.fill();c.stroke();c.fillStyle='#ff8090';c.beginPath();c.ellipse(128,my+18,14,8,0,0,7);c.fill()}
  else if(E=='shock'){c.ellipse(128,my,9,12,0,0,7);c.fill();c.stroke()}
  else if(E=='cry'){c.moveTo(104,my+10);c.quadraticCurveTo(128,my-20,152,my+10);c.quadraticCurveTo(128,my-2,104,my+10);c.fill();c.stroke()}
  else if(E=='sad'){c.arc(128,my+16,18,Math.PI*1.2,Math.PI*1.8);c.stroke()}
  else if(E=='scared'){c.moveTo(102,my);for(let i=1;i<=6;i++)c.lineTo(102+i*9,my+(i%2?-7:7));c.stroke()}
  else if(E=='talkA'){c.ellipse(128,my,16,15,0,0,7);c.fill();c.stroke()}
  else if(E=='talkB'){c.ellipse(128,my,13,6,0,0,7);c.fill();c.stroke()}
  else if(E=='grit'||E=='fierce'){c.fillStyle='#fff';c.rect(100,my-14,56,22);c.fill();c.stroke();c.lineWidth=3;c.beginPath();c.moveTo(100,my-3);c.lineTo(156,my-3);for(let i=1;i<5;i++){c.moveTo(100+i*11.2,my-14);c.lineTo(100+i*11.2,my+8)}c.stroke()}
  else if(E=='shout'){c.moveTo(92,my-18);c.lineTo(164,my-18);c.lineTo(150,my+26);c.lineTo(106,my+26);c.closePath();c.fill();c.stroke();c.fillStyle='#fff';c.fillRect(96,my-16,64,8)}
  else if(E=='pain'){c.moveTo(104,my);c.quadraticCurveTo(128,my-14,152,my);c.quadraticCurveTo(128,my+22,104,my);c.fill();c.stroke()}
  else if(E=='evil'){c.moveTo(88,my-14);c.quadraticCurveTo(128,my+34,170,my-18);c.quadraticCurveTo(128,my+6,88,my-14);c.fillStyle='#fff';c.fill();c.stroke();c.lineWidth=3;for(let i=0;i<6;i++){c.beginPath();c.moveTo(98+i*12,my-6+Math.abs(i-2.5)*-2);c.lineTo(102+i*12,my+6);c.stroke()}}
  else if(E=='smirk'){c.moveTo(110,my);c.quadraticCurveTo(135,my+6,152,my-10);c.stroke()}
  else{c.moveTo(116,my);c.lineTo(140,my);c.stroke()}})}
// ---------- hair
function hair(Hd,st,m,o){const P=(x,y,z,rx,rz,s=1,sy=1)=>{const g=cone(.34*s,.9*s*sy,m);g.position.set(x,y,z);g.rotation.set(rx,0,rz);Hd.add(g)};const B=(w,h,d,x,y,z,mm=m)=>Hd.add(bx(w,h,d,mm,x,y,z,.04));
 if(st=='hero'){B(1.8,.44,1.8,0,1.72,0);B(1.8,1.45,.34,0,1.02,-.83);B(.3,1.05,1.72,-.87,1.2,0);B(.3,1.05,1.72,.87,1.2,0);
  [-.6,-.25,.1,.45].forEach((x,i)=>P(x,1.34-(i%2)*.06,.88,Math.PI,x*.35,1,1.15+.25*(i%2)));P(-.8,.8,.78,Math.PI,.06,1,1.7);P(.8,.8,.78,Math.PI,-.06,1,1.7);
  [[-.5,2.05,.15,-.5,.6],[0,2.15,-.15,-.6,0],[.5,2.05,.15,-.5,-.6],[-.35,1.9,-.6,-1.15,.35],[.35,1.9,-.6,-1.15,-.35],[0,1.55,-1.0,-1.9,0],[-.9,1.75,-.3,-.6,1.1],[.9,1.75,-.3,-.6,-1.1]].forEach(a=>P(a[0],a[1],a[2],a[3],a[4],1.15,1.2))}
 else if(st=='old'){B(.32,.75,1.3,-.88,1.0,-.15);B(.32,.75,1.3,.88,1.0,-.15);B(1.8,.8,.32,0,.98,-.84);const wm=toon(0xeeeeee);Hd.add(bx(1.3,.34,.4,wm,0,.36,.86,.03));B(1.86,.5,1.86,0,1.78,0,toon(o.hatC||0x2a2a2a));B(1.9,.12,.9,0,1.56,1.1,toon(o.hatC||0x2a2a2a))}
 else if(st=='short'){B(1.78,.36,1.78,0,1.7,0);B(1.78,.95,.3,0,1.2,-.84);B(1.78,.32,.24,0,1.48,.84);B(.24,.6,1.7,-.88,1.35,0);B(.24,.6,1.7,.88,1.35,0)}
 else if(st=='long'){B(1.78,.36,1.78,0,1.7,0);B(1.8,2.1,.32,0,.72,-.86);B(.28,1.7,1.1,-.88,.9,-.3);B(.28,1.7,1.1,.88,.9,-.3);B(1.78,.34,.24,0,1.46,.84)}
 else if(st=='bun'){B(1.78,.36,1.78,0,1.7,0);B(1.78,.95,.3,0,1.2,-.84);B(1.78,.32,.24,0,1.48,.84);B(.8,.8,.8,0,2.1,-.5)}
 else if(st=='hat'){B(1.85,.5,1.85,0,1.78,0,toon(o.hatC));B(1.9,.12,.8,0,1.55,1.1,toon(o.hatC));B(1.78,.7,.3,0,1.2,-.84)}
 else if(st=='buzz'){B(1.7,.16,1.7,0,1.66,0)}
 else if(st=='mohawk'){B(1.7,.12,1.7,0,1.64,0);[-.7,-.25,.2,.65].forEach((z,i)=>P(0,1.95+(i==1||i==2?.15:0),z,-.15,0,1.1,1.25+(i==1?.2:0)))}}
// ---------- people
function person(o){const P=new T.Group(),r={};P.rotation.order='ZYX';const skin=toon(o.skin??0xf1cfae),top=toon(o.top),pants=toon(o.pants??0x262a36),hm=toon(o.hair??0x222),shoe=toon(o.shoe??0x15151a);
 const hip=new T.Group();hip.position.y=2;P.add(hip);r.hip=hip;
 const leg=x=>{const g=new T.Group();g.position.set(x,0,0);if(o.shorts)g.add(bx(1.02,.85,1.06,pants,0,-.42,0),bx(.9,.86,.94,skin,0,-1.25,0),bx(.98,.36,1.1,shoe,0,-1.82,.04));else g.add(bx(.96,1.7,1,pants,0,-.85,0),bx(.98,.32,1.08,shoe,0,-1.84,.04));return g};
 r.lL=leg(-.5);r.lR=leg(.5);hip.add(r.lL,r.lR);
 r.torso=new T.Group();hip.add(r.torso);r.torso.add(bx(2,2,1,top,0,1,0));
 if(o.belt)r.torso.add(bx(2.06,.34,1.06,toon(o.belt),0,.1,0,.03));
 if(o.abs)r.torso.add(bx(.9,.06,.02,toon(0xc8a080),0,1.05,.51,0),bx(.06,1.1,.02,toon(0xc8a080),0,.9,.51,0),bx(1.5,.06,.02,toon(0xc8a080),0,1.55,.51,0));
 if(o.trim)r.torso.add(bx(.3,2.01,1.03,toon(o.trim),-.55,1,0,0),bx(.3,2.01,1.03,toon(o.trim),.55,1,0,0));
 if(o.scarf){const s=toon(o.scarf);r.torso.add(bx(2.15,.42,1.2,s,0,1.95,0,.05),bx(.45,1.3,.2,s,.5,1.2,.62,.04),bx(.45,1.0,.2,s,-.5,1.35,.62,.04))}
 if(o.coat)r.torso.add(bx(2.1,1.1,1.1,toon(o.coat),0,.45,0,.04));
 const arm=x=>{const g=new T.Group();g.position.set(x,1.8,0);g.add(bx(.96,1.62,1,top,0,-.7,0),bx(.9,.46,.92,skin,0,-1.74,0));return g};
 r.aL=arm(-1.49);r.aR=arm(1.49);r.torso.add(r.aL,r.aR);
 r.gl=[r.aL,r.aR].map(a=>{const g=bx(1.22,1.12,1.3,toon(o.gloves??0xd02030),0,-1.9,.08,.06);a.add(g);return g});
 r.head=new T.Group();r.head.position.y=2.02;r.torso.add(r.head);r.head.add(bx(1.6,1.6,1.6,skin,0,.82,0));
 r.fm=new T.MeshToonMaterial({gradientMap:gm,transparent:true,alphaTest:.03});r.face=new T.Mesh(new T.PlaneGeometry(1.56,1.56),r.fm);r.face.position.set(0,.82,.805);r.head.add(r.face);
 r.F={};(o.exprs||['calm']).forEach(e=>r.F[e]=faceTex({...o,expr:e}));
 hair(r.head,o.hs,hm,o);
 if(o.glowEyes){r.ge=new T.Group();[-.37,.37].forEach(x=>{const g=glow(o.glowEyes,1.4);g.position.set(x,.68,.9);r.ge.add(g)});r.head.add(r.ge)}
 P.r=r;P.face=e=>{r.fm.map=r.F[e]||r.F.calm||Object.values(r.F)[0]};P.S=o.s||1;
 P.rest=()=>{['lL','lR','aL','aR','torso','head','hip'].forEach(k=>r[k].rotation.set(0,0,0));hip.position.y=2;hip.position.x=hip.position.z=0;P.visible=false;P.scale.setScalar(P.S);P.face(o.exprs?o.exprs[0]:'calm');if(r.ge)r.ge.visible=false;r.gl.forEach(g=>g.visible=!!o.gloves)};
 P.rest();return P}
const ACT=[];const add=o=>{ACT.push(o);sc.add(o);return o};
const pose=(p,o)=>{for(const k in o){const v=o[k];if(k=='y')p.r.hip.position.y=2+v;else if(k=='fx')p.r.hip.position.z=v;else p.r[k].rotation.set(v[0]||0,v[1]||0,v[2]||0)}};
const walk=(p,t,s=1,amp=.6)=>{const a=Math.sin(t*7*s)*amp;pose(p,{lL:[a],lR:[-a],aL:[-a*.8],aR:[a*.8],y:Math.abs(Math.cos(t*7*s))*.12})};
const run=(p,t)=>{const a=Math.sin(t*13)*.95;pose(p,{lL:[a],lR:[-a],aL:[-a*.9-.5,0,-.1],aR:[a*.9-.5,0,.1],torso:[.18,0,0],y:Math.abs(Math.cos(t*13))*.3})};
const laugh=(p,t,i)=>{const b=Math.sin(t*15+i*1.7);pose(p,{torso:[-.18+b*.12,0,Math.sin(t*5+i)*.08],head:[-.25+b*.12,0,0],aR:[-1.5,0,-.2+b*.1],aL:[.3,0,.5],y:Math.abs(b)*.18});p.face('laugh')};
const GUARD={aL:[-2.35,0,.42],aR:[-2.35,0,-.42],head:[.12,0,0],torso:[.12,0,0],lL:[-.25,0,0],lR:[.2,0,0],y:-.15};
const guard=(p,t,bob=1,o={})=>{const b=Math.sin(t*6)*.06*bob;pose(p,{...GUARD,aL:[-2.35+b,0,.42],aR:[-2.35-b,0,-.42],y:-.15+Math.abs(b),...o})};
// cast
const heroS=add(person({top:0x1d2238,trim:0xe8e8f0,pants:0x1a1c26,hair:0x16161e,hs:'hero',eye:'#4a3a8a',exprs:['sad','calm','shock','determined','cry','scared','smile']}));
const heroB=add(person({top:0xf1cfae,shorts:1,pants:0x1a3aa0,belt:0xf0f0f0,shoe:0xf0f0f0,abs:1,gloves:0x2050d0,hair:0x16161e,hs:'hero',eye:'#4a3a8a',glowEyes:0x40c8ff,sweat:1,exprs:['determined','scared','grit','pain','shock','smile','fierce','closed','shout']}));
const bullyS=add(person({top:0x1a1a1a,trim:0x8a1a1a,pants:0x2a2a34,hair:0xb02018,hs:'mohawk',eye:'#7a1a10',marks:1,s:1.15,exprs:['smirk','laugh','evil']}));
const bullyB=add(person({top:0xd9a77e,skin:0xd9a77e,shorts:1,pants:0x1a1a1a,belt:0xd02030,shoe:0x1a1a1a,abs:1,gloves:0x111114,hair:0xb02018,hs:'mohawk',eye:'#7a1a10',marks:1,glowEyes:0xff2010,s:1.18,exprs:['smirk','evil','laugh','shout','shock','pain']}));
const goons=[add(person({top:0x3a3a4a,pants:0x22222a,hair:0x2a1a12,hs:'buzz',eye:'#5a3a20',exprs:['laugh','smirk']})),add(person({top:0x5a2a2a,pants:0x22222a,hair:0x111,hs:'hat',hatC:0x1a1a1a,eye:'#3a3a3a',skin:0xd9a77e,exprs:['laugh','smirk']}))];
const coach=add(person({top:0x3a3e4a,pants:0x2a2c34,scarf:0xf2f2f2,hair:0xe8e8e8,hs:'old',old:1,hatC:0x7a1a1a,eye:'#5a5a60',skin:0xe8c4a0,gloves:0xe8c020,exprs:['calm','smirk','talkA','talkB','smile']}));
const ref=add(person({top:0xf2f2f2,trim:0x111111,pants:0x111114,hair:0x3a3a3a,hs:'short',eye:'#3a3a3a',exprs:['calm','talkA','shock']}));
const crowd=[];{const tops=[0x3a6ea5,0x9a3a6a,0x3a8a5a,0xd0a040,0x6a5aa0,0xc06030,0x2a8a9a,0x8a8a8a,0xd05a7a,0x4a4a6a],hairs=[0x2a1a12,0x6a3a1a,0xd8b060,0x111,0x8a2a1a,0x3a2a5a,0xe0e0e0],sk=[0xf1cfae,0xd9a77e,0x9a6a4a,0xf6dcc4],eyes=['#3a6ad0','#5a3a20','#2a8a5a','#7a4ab0'],sts=['short','long','bun','hat','buzz','short','long'];
 for(let i=0;i<48;i++){const s=i%4,k=Math.floor(i/4),row=k%2,u=(Math.floor(k/2)-2.5)*5.6+(hash(i)-.5)*1.6+row*2.4;const d=13+row*3.2,y=1+row*1.4;const pos=[[u,y,d],[d,y,-u],[-u,y,-d],[-d,y,u]][s];
  const p=add(person({top:tops[i%10],pants:[0x262a36,0x3a3020,0x20304a][i%3],hair:hairs[(i*3)%7],skin:sk[(i*5)%4],hs:sts[(i*7)%7],hatC:[0x2a2a3a,0x8a2a2a,0x2a5a3a][i%3],eye:eyes[i%4],exprs:['calm','laugh','shock','smile']}));p.userData={pos,ry:[Math.PI,-Math.PI/2,0,Math.PI/2][s],i};crowd.push(p)}}
// fx particles
class Fire{constructor(n){this.n=n;this.m=new T.InstancedMesh(BG,new T.MeshBasicMaterial({transparent:true,opacity:.95,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false,fog:false}),n);this.m.frustumCulled=false;this.m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(n*3).fill(1),3);this.d=new T.Object3D();this.c=new T.Color();sc.add(this.m)}
 run(t,o){const{d,c}=this,k=o.k??1;for(let i=0;i<this.n;i++){const h1=hash(i+.1),h2=hash(i+7.3),h3=hash(i+13.7),L=o.life*(.6+.7*h1),u=((t/L+h2)%1+1)%1,b=o.base(i,h1,h2,h3);
  const s=o.size*(.5+.7*h3)*Math.pow(1-u,.8)*Math.min(1,u*8)*(hash(i+3.3)<k?1:0);
  d.position.set(b[0]+Math.sin(t*3+i)*o.spread*u,b[1]+u*o.rise,b[2]+Math.cos(t*2.6+i*1.7)*o.spread*u);d.rotation.set(t*2+i,t*1.3+i*2,i);d.scale.setScalar(Math.max(s,1e-4));d.updateMatrix();this.m.setMatrixAt(i,d.matrix);
  const g=o.blue?1:0,wh=o.white?1:0;if(wh)c.setRGB(1,1,mix(1,.7,u));else c.setRGB(g?mix(.6,.1,u):1,g?mix(.9,.3,u):mix(.95,.22,Math.min(1,u*1.4)),g?1:mix(.6,0,Math.min(1,u*2.5)));c.multiplyScalar(mix(1.3,.55,u)*(o.bri??1));this.m.setColorAt(i,c)}
  this.m.instanceMatrix.needsUpdate=true;this.m.instanceColor.needsUpdate=true}
 off(){this.run(0,{base:()=>[0,-99,0],rise:0,life:1,size:0,spread:0,k:0})}}
const sweat=new Fire(40),aura=new Fire(160),spark=new Fire(120),dust=new Fire(60);const fires=[sweat,aura,spark,dust];
const V3=new T.Vector3();const wp=(o,x,y,z)=>{o.updateWorldMatrix(true,false);return o.localToWorld(V3.set(x,y,z)).toArray()};
// ---------- helpers
const camAt=(p,l,f=40,sh=0,t=0)=>{cam.position.set(p[0]+Math.sin(t*61)*sh,p[1]+Math.sin(t*47+1)*sh,p[2]+Math.cos(t*53)*sh*.5);cam.fov=f;cam.updateProjectionMatrix();cam.lookAt(l[0]+Math.sin(t*39)*sh*.6,l[1]+Math.cos(t*43)*sh*.6,l[2])};
const mv=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k));
const place=(o,x,y,z,ry=0,s)=>{o.visible=true;o.position.set(x,y,z);o.rotation.set(0,ry,0);if(s!=null)o.scale.setScalar(s*(o.S||1))};
let FX;const CAPS=[];export const CUES=[];const cue=(t,n)=>CUES.push([+t.toFixed(3),n]);const cap=(a,b,s,st='cap',col)=>CAPS.push([a,b,s,st,col]);
const sh=[];const shot=(a,b,f)=>sh.push([a,b,f]);
const G=(x,y,z)=>[x,y,GZ+z],A=(x,y,z)=>[x,y,AZ+z];
const crowdOn=(t,f)=>crowd.forEach(p=>{const[x,y,z]=p.userData.pos;place(p,x,y,AZ+z,p.userData.ry);f(p,p.userData.i)});
const cheer=(p,t,i,k=1)=>{const b=Math.sin(t*(9+hash(i)*4)+i*2);pose(p,{aL:[-2.6-b*.3*k,0,.3],aR:[-2.6+b*.3*k,0,-.3],head:[-.25,0,0],y:Math.abs(b)*.25*k});p.face(hash(i*5)>.5?'laugh':'shock')};
const idle=(p,t,i)=>{pose(p,{head:[-.05+Math.sin(t*1.3+i)*.04,Math.sin(t*.7+i)*.12,0],aL:[0,0,-.05],aR:[0,0,.05]});p.face('calm')};
const flashOn=(t,k=1)=>flashes.forEach((g,i)=>{const on=hash(i*13+Math.floor(t*14))<.08*k;g.visible=on;g.scale.setScalar(on?2+hash(i+Math.floor(t*14))*2.5:0)});
const lampAt=(i,k=1)=>{const p=lamps[i].position;lampL.position.set(p.x,6,p.z);lampL.intensity=6*k};
// ================= SHOTS =================
// S1 street: pushed down (0-2.2)
cap(.2,2.1,'V škole ma volali *nikto*.');cue(.62,'push');cue(1.25,'thud');cue(.9,'laugh');
const BX=4,BZ=13;
const bullyScene=(t)=>{place(bullyS,BX,0,BZ,0);place(goons[0],BX-2.4,0,BZ-.8,.25);place(goons[1],BX+2.4,0,BZ-.6,-.3);lampAt(0,1.2)};
shot(0,2.2,(t,lt,k)=>{FX.face=1.2;mode('night');shadowAt(BX,BZ);bullyScene(t);goons.forEach((g,i)=>{g.face('smirk');pose(g,{aL:[0,0,-.1],aR:[0,0,.1],head:[0,(i?-.2:.2),0]})});
 const pu=eo(pr(lt,.35,.6)),bk=pr(lt,.55,1.2);bullyS.face(lt<.6?'smirk':'laugh');pose(bullyS,{aL:[-1.5*pu,0,0],aR:[-1.5*pu,0,0],torso:[.15*pu,0,0]});
 place(heroS,BX,0,BZ+3.2+bk*1.2,Math.PI);heroS.face(lt<.6?'scared':'shock');heroS.rotation.x=0;heroS.rotation.z=0;
 const f=eo(bk);heroS.position.y=0;pose(heroS,{aL:[-1.4*f,0,.4*f],aR:[-1.4*f,0,-.4*f],head:[-.3*f,0,0],lL:[-.6*f,0,0],lR:[-.9*f,0,0],y:-1.45*f,torso:[-.45*f,0,0]});
 FX.lines=lt>.58&&lt<1?1-pr(lt,.58,1):0;FX.linesC='rgba(255,255,255,.7)';
 camAt(mv([17,4.2,20],[15.5,3.8,19],k),[BX,3.4,BZ+2],40,lt>.6&&lt<.8?.12:lt>1.2&&lt<1.4?.1:0,t)});
// S2 POV from the ground, they laugh (2.2-4.6)
cap(2.3,4.5,'Bili ma *každý deň*.');
shot(2.2,4.6,(t,lt,k)=>{FX.face=1.6;mode('night');shadowAt(BX,BZ);bullyScene(t);laugh(bullyS,t,0);bullyS.face('laugh');goons.forEach((g,i)=>laugh(g,t,i+3));
 FX.haha=1;FX.vig=.4;camAt(mv([BX+.5,1.3,BZ+7.5],[BX+.4,1.2,BZ+8.2],k),[BX,5,BZ],54)});
// S3 walking alone, then the neon BOX sign (4.6-8)
cap(4.7,6.4,'Až kým som jednej noci...');cap(6.5,7.95,'...nenašiel *toto*.');cue(6.4,'neon');
const neonOn=(t)=>{const f=Math.floor(t*14),on=!(hash(f)>.82&&t%3<1.6);neon.material.opacity=on?1:.25;neonG.material.opacity=on?1:.2;neonL.intensity=on?7:1;return on};
shot(4.6,6.4,(t,lt,k)=>{FX.face=1.1;mode('night');shadowAt(0,-10);neonOn(t);const z=mix(-6,-12,k);place(heroS,1,0,z,Math.PI);walk(heroS,t,.8,.4);heroS.face('sad');pose(heroS,{head:[.3,0,0]});
 camAt(mv([-7,4.6,z+12],[-6,4.8,z+11],k),[1,3.4,z],40)});
shot(6.4,8,(t,lt,k)=>{FX.face=.8;mode('night');shadowAt(0,-20);const on=neonOn(t);place(heroS,-2.6,0,-28.5,Math.PI+.1);heroS.face('shock');pose(heroS,{head:[-.35,0,0]});
 FX.tint=['rgba(255,40,60,',on?.08:.02];camAt(mv([3.2,2,-13],[2.2,2.4,-15],io(k)),[0,6.5,-34],44)});
// S4 gym: the coach (8-11.5)
cap(8.3,9.95,'"Čo tu chceš, chlapče?"','quote');cap(10.05,11.45,'"Chcem byť *silný*."','quote');cue(8.05,'creak');
const coachSit=(t,talk)=>{place(coach,10.5,0,GZ+5.2,-1.06);pose(coach,{lL:[-1.5,0,.05],lR:[-1.5,0,-.05],y:-.62,aL:[-.4,0,.1],aR:[-.4,0,-.1],torso:[.08,0,0],head:[0,0,0]});coach.face(talk?(Math.floor(t*9)%2?'talkA':'talkB'):'calm')};
shot(8,9.9,(t,lt,k)=>{FX.face=1.4;mode('gym');shadowAt(0,GZ,-30,40);coachSit(t,lt>.3&&lt<1.8);place(heroS,1,0,GZ+10.5,Math.PI);heroS.face('scared');
 camAt(mv(G(3.8,5.4,12.9),G(4.2,5.2,12.4),k),G(10.5,3.8,5.2),32)});
shot(9.9,11.5,(t,lt,k)=>{FX.face=1.6;mode('gym');shadowAt(0,GZ,-30,40);coachSit(t,false);place(heroS,1,0,GZ+10.5,2.08);const tk=lt>.15&&lt<1.4;heroS.face(tk&&Math.floor(t*9)%2?'shock':'determined');pose(heroS,{aR:[-.2,0,0],aL:[-.2,0,0]});
 camAt(mv(G(7.4,5.4,7),G(6.6,5.3,7.4),k),G(1,4.6,10.5),38)});
// S5 the fist + coach smirk + eyes (11.5-15)
cap(11.7,13.1,'"Slabá päsť..."','quote');cap(13.2,14.95,'"...ale máš *oči bojovníka*."','quote');cue(14.3,'shing');
const CX0=3,CZ0=6;
shot(11.5,13.1,(t,lt,k)=>{FX.face=1.5;mode('gym');shadowAt(0,GZ,-30,40);place(coach,CX0,0,GZ+CZ0,-.9);place(heroS,CX0-2.6,0,GZ+CZ0+1.9,2.2);const up=eo(pr(lt,0,.35));pose(heroS,{aR:[-1.5*up,0,0],head:[.1,0,0]});heroS.face('determined');
 const tk=lt>.2&&lt<1.3;coach.face(tk?(Math.floor(t*9)%2?'talkA':'talkB'):'calm');pose(coach,{head:[.25,0,0],aL:[0,0,-.1],aR:[0,0,.1]});
 camAt(mv(G(7.4,5.2,12.9),G(6.9,5,12.3),k),G(1.7,4.4,6.95),40)});
shot(13.1,14.3,(t,lt,k)=>{FX.face=1.8;mode('gym');shadowAt(0,GZ,-30,40);place(coach,CX0,0,GZ+CZ0,-.9);coach.face(lt<.15?'calm':lt<1.1&&Math.floor(t*8)%3==0?'talkA':'smirk');pose(coach,{head:[.1,0,0]});
 camAt(mv(G(-.8,5.2,10.4),G(-.3,5.1,9.8),k),G(CX0,4.9,CZ0),40)});
shot(14.3,15,(t,lt,k)=>{FX.face=2.2;mode('gym');shadowAt(0,GZ,-30,40);place(heroS,CX0-2.6,0,GZ+CZ0+1.9,2.2);heroS.face('determined');
 const hp=wp(heroS.r.head,0,.72,0);FX.lines=1-pr(lt,0,.5);FX.linesC='rgba(255,255,255,.8)';FX.flash=Math.max(0,1-lt/.1)*.6;FX.flashC='#fff';
 const d=[Math.sin(2.2)*2.6,0,Math.cos(2.2)*2.6];camAt([hp[0]+d[0]*1.5*(1-.1*k),hp[1]+.05,hp[2]+d[2]*1.5*(1-.1*k)],hp,24)});
// S6 training montage (15-27)
cap(15.1,16.95,'Každé ráno: *beh*.');cap(17.1,18.95,'Každý večer: *vrece*.');cap(19.1,20.95,'*Tisíc* úderov denne.');cap(21.1,22.95,'Padal som...');cap(23.1,24.95,'...a *vstával*.');cap(25.05,26.95,'365 DNÍ','big','#ffd040');
cue(15,'train');for(let i=0;i<8;i++)cue(15.1+i*.24,'step');
shot(15,17,(t,lt,k)=>{FX.face=1;mode('dawn');shadowAt(0,0,-80,-40);const a=-.3+lt*.16,R0=20;place(heroS,Math.sin(a)*R0,0,Math.cos(a)*R0,a+Math.PI/2);run(heroS,t);heroS.face('determined');
 const hp=heroS.position;camAt([hp.x+Math.sin(a+.9)*13,3.8,hp.z+Math.cos(a+.9)*13],[hp.x,3.2,hp.z],40)});
const BAG=bags[1];[17.35,17.6,17.95,18.3,18.55,18.85].forEach(x=>cue(x,'bag'));
const punchSeq=(lt,ts)=>{let best=null;ts.forEach((s,i)=>{const u=(lt-s)/.22;if(u>0&&u<1)best={i,u:Math.sin(u*Math.PI)}});return best};
shot(17,19,(t,lt,k)=>{FX.face=1.4;mode('gym');shadowAt(0,GZ,-30,40);place(heroB,-9.4,0,GZ-1,-Math.PI/2);heroB.face('grit');guard(heroB,t);
 const P=punchSeq(lt,[.25,.5,.85,1.2,1.45,1.75]);if(P){const arm=P.i%2?'aR':'aL';pose(heroB,{[arm]:[-1.57*P.u-2.35*(1-P.u),0,0],torso:[.12,(P.i%2?-.35:.35)*P.u,0]})}
 let sw=0;[.35,.6,.95,1.3,1.55,1.85].forEach(s=>{if(lt>s)sw+=Math.exp(-(lt-s)*4)*Math.sin((lt-s)*9)*.1});BAG.rotation.z=-sw;
 sweat.run(t,{base:()=>wp(heroB.r.head,0,1,0),rise:-2,life:.5,size:.1,spread:.9,blue:true,bri:.6});
 camAt(mv(G(-2.6,5.2,7.6),G(-3.4,5,6.8),k),G(-10.4,4,-1),38,P?.03:0,t)});
[19.25,19.55,19.8,20.1,20.35,20.6].forEach(x=>cue(x,'mitt'));
shot(19,21,(t,lt,k)=>{FX.face=1.4;mode('gym');shadowAt(0,GZ,-30,40);place(heroB,-2,0,GZ+2,Math.PI/2);place(coach,1.6,0,GZ+2,-Math.PI/2);coach.r.gl.forEach(g=>g.visible=true);heroB.face('grit');guard(heroB,t);
 const P=punchSeq(lt,[.15,.45,.7,1.0,1.25,1.5]);pose(coach,{aL:[-1.9,0,.5],aR:[-1.9,0,-.5],head:[.1,0,0]});coach.face(Math.floor(t*8)%2?'talkA':'smile');
 if(P){const arm=P.i%2?'aR':'aL';pose(heroB,{[arm]:[-1.57*P.u-2.35*(1-P.u),0,0],torso:[.12,(P.i%2?-.35:.35)*P.u,0]});pose(coach,{[P.i%2?'aL':'aR']:[-1.9+.3*P.u,0,P.i%2?.5:-.5]})}
 FX.lines=P?P.u*.6:0;FX.linesC='rgba(255,255,255,.5)';camAt(mv(G(-.6,5.6,13.4),G(-.3,5.4,12.8),k),G(-.2,4.2,2),56,P?.04:0,t)});
cue(21.15,'thud');
shot(21,23,(t,lt,k)=>{FX.face=1.3;mode('gym');shadowAt(0,GZ,-30,40);place(heroB,-3,0,GZ+2,.6);const d=eo(pr(lt,0,.25)),pant=Math.sin(t*10)*.04;heroB.face('pain');
 pose(heroB,{lL:[-1.5*d,0,0],lR:[.2*d,0,0],y:-1.0*d,torso:[.45*d+pant,0,0],head:[.35*d,0,0],aL:[-.6*d,0,.1],aR:[-.1,0,-.2]});
 sweat.run(t,{base:()=>wp(heroB.r.head,0,.6,.6),rise:-2.5,life:.6,size:.12,spread:.5,blue:true,bri:.6});FX.vig=.5;FX.desat=.2;
 camAt(mv(G(2.6,3.2,10.8),G(2.2,3,10.2),k),G(-3,2.6,2),40)});
shot(23,25,(t,lt,k)=>{FX.face=1.8;mode('gym');shadowAt(0,GZ,-30,40);place(heroB,-3,0,GZ+2,.6);const u=eo(pr(lt,.25,1.1));heroB.face(lt<.4?'pain':'determined');
 pose(heroB,{lL:[-1.5*(1-u),0,0],lR:[.2*(1-u),0,0],y:-1.0*(1-u)-.15*u,torso:[.45*(1-u)+.12*u,0,0],head:[.35*(1-u)+.12*u,0,0],aL:[mix(-.6,-.9,u),0,.3*u],aR:[mix(-.1,-.9,u),0,-.3*u]});
 const hp=wp(heroB.r.head,0,.6,0);const d=[Math.sin(1.0),0,Math.cos(1.0)];camAt([hp[0]+d[0]*7.5,hp[1]+.2,hp[2]+d[2]*7.5],[hp[0],hp[1]-.4,hp[2]],36)});
for(let i=0;i<10;i++)cue(25.1+i*.19,'bag');
shot(25,27,(t,lt,k)=>{FX.face=1.4;mode('gym');shadowAt(0,GZ,-30,40);place(heroB,-9.4,0,GZ-1,-Math.PI/2);heroB.face('fierce');guard(heroB,t);
 const P=punchSeq(lt,[.1,.29,.48,.67,.86,1.05,1.24,1.43,1.62,1.81].map(x=>x-.02));if(P){const arm=P.i%2?'aR':'aL';pose(heroB,{[arm]:[-1.57*P.u-2.35*(1-P.u),0,0],torso:[.12,(P.i%2?-.35:.35)*P.u,0]})}
 BAG.rotation.z=-.12-Math.sin(t*20)*.03;FX.lines=.5;FX.linesC='rgba(255,220,120,.5)';const a=.3+k*1.2;camAt([-9.4+Math.sin(a)*12,4.4+k,GZ-1+Math.cos(a)*12],G(-10.2,4,-1),40,.03,t)});
// S7 arena (27-30.5)
cap(27.3,29.95,'Môj *prvý zápas*.');cue(27,'crowd');
const ringIdle=(t)=>{crowdOn(t,(p,i)=>cheer(p,t,i,.6));flashOn(t)};
shot(27,28.8,(t,lt,k)=>{mode('arena');shadowAt(0,AZ);ringIdle(t);place(heroB,-5,RH,AZ+5,Math.PI*.75);guard(heroB,t,.4);heroB.face('scared');place(bullyB,5,RH,AZ-5,-Math.PI*.25);guard(bullyB,t,.4);bullyB.face('smirk');
 place(coach,-7.8,0,AZ+7.8,Math.PI*.75);place(ref,0,RH,AZ,Math.PI);
 camAt(mv(A(16,13,30),A(13,11,25),io(k)),A(0,3,0),40)});
shot(28.8,30.5,(t,lt,k)=>{FX.face=1.8;mode('arena');shadowAt(0,AZ);ringIdle(t);place(heroB,-5,RH,AZ+5,Math.PI*.75);guard(heroB,t,.4,{aL:[-.3,0,.1],aR:[-.3,0,-.1]});heroB.face('scared');place(coach,-7.8,0,AZ+7.8,Math.PI*.75);coach.face('smile');pose(coach,{aR:[-2.4,0,-.3]});
 camAt(mv(A(-5.8,7,-2.6),A(-5.6,6.9,-1.8),k),A(-5,6.1,5),40)});
// S8 opponent (30.5-34)
cap(30.7,32.15,'A môj súper...');cap(32.3,33.95,'ON','big','#ff3030');cue(32.25,'reveal');
shot(30.5,32.2,(t,lt,k)=>{FX.face=.5;mode('arena');shadowAt(0,AZ);ringIdle(t);place(bullyB,5,RH,AZ-5,-Math.PI*.25+Math.PI);pose(bullyB,{aL:[-.2,0,-.15],aR:[-.2,0,.15],head:[0,.3,0]});
 FX.tint=['rgba(255,20,30,',.12];FX.vig=.6;camAt(mv(A(-.6,6.6,3),A(.6,6.8,1.6),io(k)),A(5,6.4,-5),36)});
shot(32.2,34,(t,lt,k)=>{FX.face=2;mode('arena');shadowAt(0,AZ);ringIdle(t);const tr=eo(pr(lt,0,.2));place(bullyB,5,RH,AZ-5,-Math.PI*.25+Math.PI*(1-tr));bullyB.face('evil');bullyB.r.ge.visible=true;
 const bp=pr(lt,.5,.7)*(1-pr(lt,.85,1));pose(bullyB,{aL:[-1.7,0,.6+bp*.3],aR:[-1.7,0,-.6-bp*.3],head:[.1,0,0],torso:[.1,0,0]});if(lt>.62&&lt<.66)FX.flash=.4,FX.flashC='#ff4030';
 FX.lines=pr(lt,0,.1)*(1-pr(lt,.6,1.4));FX.linesC='rgba(255,60,50,.8)';FX.tint=['rgba(255,20,30,',.18];FX.vig=.5;
 const hp=wp(bullyB.r.head,0,.6,0);camAt([hp[0]-5,hp[1]-.8,hp[2]+5],hp,34,lt<.4?.08:0,t)});
// S9 bell, the hook, hero down (34-37)
cue(34.05,'bell');cue(35.68,'hit');cue(36.62,'fall');
const HX=-1.6,BXr=1.6;
shot(34,35.3,(t,lt,k)=>{mode('arena');shadowAt(0,AZ);ringIdle(t);place(heroB,HX-1+lt*.6,RH,AZ,Math.PI/2);guard(heroB,t);heroB.face('grit');place(bullyB,BXr+1-lt*.6,RH,AZ,-Math.PI/2);guard(bullyB,t);bullyB.face('smirk');place(ref,0,RH,AZ-4.5,0);pose(ref,{aR:[-1.4,0,0]});
 camAt(mv(A(1,7.2,11),A(.6,6.9,10),k),A(0,4.4,0),60)});
shot(35.3,37,(t,lt,k)=>{mode('arena');shadowAt(0,AZ);ringIdle(t);const hit=.38,u=pr(lt,.18,hit),fall=eo(pr(lt,hit,1.3));
 place(bullyB,BXr+.3,RH,AZ,-Math.PI/2);guard(bullyB,t);bullyB.face(lt<hit?'shout':'laugh');pose(bullyB,{aR:[-1.6,0,-.42*(1-u)+.6*u],torso:[.15,-.7*eo(u),0],aL:[-2.3,0,.42]});
 place(heroB,HX+.7-fall*1.6,RH,AZ+fall*.4,Math.PI/2+fall*.9);heroB.rotation.z=fall*1.5;heroB.face(lt<hit?'grit':'pain');pose(heroB,lt<hit?GUARD:{aL:[-1.2,0,.6],aR:[-1.6,0,-.4],head:[-.4,.4,0]});
 if(lt>hit&&lt<hit+.07)FX.impact=true;spark.run(lt,{base:()=>A(HX+.6,RH+5.7,0),rise:0,life:.35,size:.4*Math.max(0,1-(lt-hit)*3),spread:4,white:true,k:lt>hit?1:0});
 FX.lines=lt>hit&&lt<hit+.5?1-pr(lt,hit,hit+.5):0;FX.linesC='rgba(255,255,255,.9)';
 const sl=lt>hit?mix(.35,1,pr(lt,hit,1.2)):1;camAt(mv(A(-1,5.6,10.8),A(-3,4.8,10.2),eo(pr(lt,hit,1.4))),A(HX,4.6-fall*2,0),40,(lt>hit&&lt<hit+.4?.25:0)+(lt>1.3&&lt<1.5?.15:0),t)});
// S10 count on the canvas + flashback (37-42)
cap(37.3,38.05,'1','big','#fff');cap(38.1,38.85,'2','big','#fff');cap(38.9,39.65,'3','big','#fff');
cap(39.8,41.9,'"Bojovník vždy *vstane*."','quote','#7ac8ff');cue(39.7,'flash');
const down=(t)=>{place(heroB,HX-.9,RH,AZ+.4,Math.PI/2+.9);heroB.rotation.z=1.5;heroB.face('pain');pose(heroB,{aL:[-1.2,0,.6],aR:[-1.6,0,-.4],head:[-.4,.4,0]})};
shot(37,39.7,(t,lt,k)=>{FX.face=1.2;mode('arena');shadowAt(0,AZ);crowdOn(t,(p,i)=>laugh(p,t,i));flashOn(t,.5);down(t);
 const c=[.3,1.1,1.9].findIndex(s=>lt>s&&lt<s+.35);place(ref,HX+1.4,RH,AZ-3,-Math.PI*.2);pose(ref,{aR:[-1.6+(c>=0?Math.sin(pr(lt,[.3,1.1,1.9][c],[.3,1.1,1.9][c]+.35)*Math.PI)*1.1:0),0,0],torso:[.4,0,0],head:[.3,0,0]});ref.face('talkA');
 place(bullyB,4.5,RH,AZ-2,-Math.PI/2-.3);laugh(bullyB,t,0);
 FX.desat=.4;FX.vig=.8;FX.blur=1;camAt(mv(A(4.6,RH+8.4,9),A(4,RH+7.8,8.4),lt/2.7),A(-4.2,RH+1.6,-.2),46,.03,t)});
shot(39.7,42,(t,lt,k)=>{FX.face=1.8;mode('gym');shadowAt(0,GZ,-30,40);place(coach,CX0,0,GZ+CZ0,-.9);const tk=lt>.15&&lt<2;coach.face(tk?(Math.floor(t*8)%2?'talkA':'talkB'):'smirk');pose(coach,{head:[.1,0,0]});
 FX.desat=.85;FX.tint=['rgba(90,160,255,',.12];FX.vig=.7;FX.flash=Math.max(0,1-lt/.15);FX.flashC='#fff';
 camAt(mv(G(-.8,5.2,10.4),G(-.3,5.1,9.8),k),G(CX0,4.9,CZ0),34)});
// S11 "7" and he stands up (42-45)
cap(42.05,42.85,'7','big','#ff3030');cap(43.0,44.9,'Vstal som.','cap','#7ac8ff');cue(42.0,'heart');cue(42.9,'rise');cue(43.6,'crowdgasp');
shot(42,45,(t,lt,k)=>{FX.face=1.6;mode('arena');shadowAt(0,AZ);crowdOn(t,(p,i)=>{pose(p,{head:[-.1,0,0]});p.face('shock')});flashOn(t,.3);
 const u=eo(pr(lt,.8,2.1));place(heroB,HX-.9+u*.9,RH,AZ+.4*(1-u),Math.PI/2+.9*(1-u));heroB.rotation.z=1.5*(1-eo(pr(lt,.8,1.5)));
 heroB.face(lt<.9?'pain':lt<2.2?'grit':'fierce');pose(heroB,lt<.8?{aL:[-1.2,0,.6],aR:[-1.6,0,-.4],head:[-.4,.4,0]}:{...GUARD,aL:[mix(-1.2,-2.35,u),0,.42],aR:[mix(-1.6,-2.35,u),0,-.42],lL:[-1.2*(1-u),0,0],y:-.8*(1-pr(lt,1.5,2.1))-.15});
 if(lt>2.2){heroB.r.ge.visible=true;aura.run(t,{base:(i,a,b,c)=>{const[x,y,z]=wp(heroB.r.hip,(a-.5)*2.2,b*4,(c-.5)*1.5);return[x,y,z]},rise:3,life:.6,size:.45*pr(lt,2.2,2.6),spread:.4,blue:true,bri:.8});fxL.position.set(HX,RH+4,AZ+2);fxL.intensity=8*pr(lt,2.2,2.6)}
 FX.lines=lt>2.2?.7*(1-pr(lt,2.2,2.9)):0;FX.linesC='rgba(120,220,255,.8)';
 camAt(mv(A(HX+8,3.6,9.6),A(HX+6.6,5.4,8.8),io(pr(lt,.8,3))),A(HX,mix(2.6,5.4,u),0),40,lt>2.2&&lt<2.5?.1:0,t)});
// S12 "Padni už!" slow-mo hook, the duck (45-48.5)
cap(45.2,46.4,'"Padni *už*!"','quote','#ff5040');cue(46.5,'slowmo');
shot(45,46.4,(t,lt,k)=>{FX.face=2;mode('arena');shadowAt(0,AZ);crowdOn(t,(p,i)=>cheer(p,t,i));flashOn(t);place(bullyB,BXr+.2-lt*.6,RH,AZ,-Math.PI/2);bullyB.face('shout');bullyB.r.ge.visible=true;run(bullyB,t);pose(bullyB,{aL:[-2.3,0,.42],aR:[-.4,0,-.2]});
 FX.lines=.6;FX.linesC='rgba(255,60,50,.7)';FX.tint=['rgba(255,20,30,',.1];const hp=wp(bullyB.r.head,0,.6,0);camAt([hp[0]-4,hp[1]-.8,hp[2]+1.2],hp,36,.06,t)});
shot(46.4,48.5,(t,lt,k)=>{mode('arena');shadowAt(0,AZ);crowdOn(t,(p,i)=>cheer(p,t*.2,i));const u=pr(lt,.1,1.5),dk=eo(pr(lt,.15,.7));
 place(bullyB,.7,RH,AZ,-Math.PI/2);bullyB.face('shout');bullyB.r.ge.visible=true;pose(bullyB,{aR:[-1.6,0,-.6+1.6*u],torso:[.15,-.9*u,0],aL:[-2.3,0,.42]});
 place(heroB,HX+.1,RH,AZ,Math.PI/2);heroB.face('fierce');heroB.r.ge.visible=true;pose(heroB,{...GUARD,y:-.15-1.1*dk,torso:[.12+.5*dk,0,-.25*dk],head:[.2,0,0],lL:[-.9*dk,0,0],lR:[.6*dk,0,0]});
 aura.run(t*.3,{base:(i,a,b,c)=>wp(heroB.r.hip,(a-.5)*2,b*3.5,(c-.5)*1.5),rise:2,life:.6,size:.3,spread:.3,blue:true,bri:.6});
 FX.tint=['rgba(40,120,255,',.14];FX.desat=.3;FX.lines=.35;FX.linesC='rgba(180,230,255,.6)';const a=2.4-k*1.6;camAt([Math.sin(a)*12,4.8,AZ+Math.cos(a)*12],A(-.4,4.4,0),40)});
// S13 the uppercut (48.5-51)
cap(49.6,51,'PRVÝ ÚDER','big','#40d0ff');cue(48.6,'charge');cue(49.55,'impact');
shot(48.5,51,(t,lt,k)=>{mode('arena');shadowAt(0,AZ);crowdOn(t,(p,i)=>{pose(p,{head:[-.15,0,0]});p.face('shock')});const hit=1.05,u=eo(pr(lt,.75,hit));
 place(bullyB,.7,RH,AZ,-Math.PI/2);bullyB.face(lt<hit?'shout':'pain');bullyB.r.ge.visible=lt<hit;const bk=pr(lt,hit,2.5);pose(bullyB,{aR:[-1.6,0,1],torso:[.15-.6*eo(bk),-.9,0],head:[-.9*eo(pr(lt,hit,hit+.25)),0,0],aL:[-2.3+eo(bk),0,.42]});bullyB.rotation.z=-.25*eo(bk);
 place(heroB,HX+.1+u*.9,RH,AZ,Math.PI/2);heroB.face(lt<hit+.3?'shout':'fierce');heroB.r.ge.visible=true;
 pose(heroB,{aL:[-2.35,0,.42],aR:[mix(.5,-2.95,u),0,-.1*u],torso:[mix(.62,-.25,u),0,mix(-.25,.15,u)],head:[mix(.2,-.2,u),0,0],y:mix(-1.25,.1,u),lL:[mix(-.9,-.3,u),0,0],lR:[mix(.6,.4,u),0,0]});
 const g=wp(heroB.r.aR,0,-1.9,0);aura.run(t,{base:()=>g,rise:1.5,life:.35,size:.55*(lt<hit+.3?1:1-pr(lt,hit+.3,hit+.8)),spread:.5,blue:true,bri:1.1});fxL.position.fromArray(g);fxL.intensity=lt<hit+.6?14:4;
 if(lt>hit&&lt<hit+.07)FX.impact=true;FX.flash=lt>hit?Math.max(0,1-(lt-hit)/.25):0;FX.flashC='#c8f0ff';spark.run(lt,{base:()=>A(.4,RH+7.2,0),rise:1,life:.4,size:.5*Math.max(0,1-(lt-hit)*2.5),spread:5,white:true,k:lt>hit?1:0});
 FX.lines=lt<hit?.5*pr(lt,.2,hit):1-pr(lt,hit,hit+1);FX.linesC='rgba(150,230,255,.9)';
 camAt(lt<hit?mv(A(-2,3,11),A(-1.4,2.6,9),eo(pr(lt,0,hit))):mv(A(-2,2.4,9.4),A(-3,2.4,11.5),pr(lt,hit,2.5)),lt<hit?A(-.6,4.2,0):A(.2,5.4,0),lt<hit?44:40,lt>hit&&lt<hit+.6?.3*(1-pr(lt,hit,hit+.6)):0,t)});
// S14 he falls (51-54)
cue(53.15,'fall');cue(53.2,'silence');
shot(51,54,(t,lt,k)=>{mode('arena');shadowAt(0,AZ);crowdOn(t,(p,i)=>{pose(p,{head:[-.15,0,0],aL:[-.6,0,.2],aR:[-.6,0,-.2]});p.face('shock')});
 const f=pr(lt,0,2.15),ff=f*f;place(bullyB,.7+ff*2.6,RH+Math.sin(Math.min(f,1)*Math.PI)*1.4*(1-f*.6),AZ,-Math.PI/2);bullyB.rotation.z=-mix(.4,1.55,eo(f));bullyB.face('pain');pose(bullyB,{aL:[-2.6,0,.6],aR:[-2.6,0,-.6],head:[-.6,0,0],lL:[-.3,0,0],lR:[.2,0,0]});
 place(heroB,HX+1,RH,AZ,Math.PI/2);heroB.face('fierce');pose(heroB,{aL:[-2.35,0,.42],aR:[-2.95,0,-.1],torso:[-.2,0,.1],head:[-.15,0,0]});
 if(lt>2.15)dust.run(lt,{base:(i,a,b,c)=>A(1.6+a*4,RH+.2,(c-.5)*2),rise:1,life:.8,size:.35*(1-pr(lt,2.15,3)),spread:1.5,white:true,bri:.35});
 FX.desat=.25;FX.tint=['rgba(40,120,255,',.08];camAt(mv(A(2.4,9,15),A(3,8,13),k),A(2.2,RH+1.6,0),42,lt>2.15&&lt<2.4?.15:0,t)});
// S15 win (54-60)
cap(54.6,56.9,'Už nie som *nikto*.');cue(54.05,'roar');
shot(54,60,(t,lt,k)=>{FX.face=1.8;mode('arena');shadowAt(0,AZ);crowdOn(t,(p,i)=>cheer(p,t,i,1.2));flashOn(t,2);
 place(bullyB,3.3,RH,AZ,-Math.PI/2);bullyB.rotation.z=-1.55;bullyB.face('pain');pose(bullyB,{aL:[-2.6,0,.6],aR:[-2.6,0,-.6],head:[-.6,0,0]});
 const up=eo(pr(lt,.3,1));place(heroB,HX+1,RH,AZ+.5,mix(Math.PI/2,.42,up));heroB.face(lt<1.2?'fierce':'smile');pose(heroB,{aR:[mix(-2.95,-3.05,up),0,-.2*up],aL:[mix(-2.35,-.2,up),0,.1],torso:[-.1*up,0,0],head:[-.2*up,0,0]});
 place(ref,HX+4.4,RH,AZ-2.6,-.6);pose(ref,{aL:[-2.8,0,.2],aR:[0,0,.1]});
 place(coach,-7.8,0,AZ+7.8,Math.PI*.75);coach.face('smile');pose(coach,{aR:[-2.8,0,-.3],aL:[-2.8,0,.3]});
 const k1=io(pr(lt,0,2.6)),k2=io(pr(lt,2.8,5.6));camAt(mv(mv(A(5,6.2,13.5),A(3.6,6.8,11.5),k1),A(7,18,27),k2),mv(A(HX+1,6,.5),A(0,3,0),k2),40);FX.fade=pr(lt,4.6,5.8)});
// ================= overlay =================
const out=document.createElement('canvas');out.width=W;out.height=H;document.body.append(out);out.style.height='100vh';const X=out.getContext('2d');
const hahaP=[[160,560],[880,470],[140,900],[930,880],[200,1120],[880,1150]];
function lines(t,k,col){if(k<=0)return;const f=Math.floor(t*15);X.save();X.globalAlpha=Math.min(1,k);X.fillStyle=col;const cx=W/2,cy=H*.45;for(let i=0;i<110;i++){const a=hash(i*3.3+f*.17)*Math.PI*2,r0=380+hash(i+f)*260,w=.006+hash(i*7+f)*.012;X.beginPath();X.moveTo(cx+Math.cos(a)*r0,cy+Math.sin(a)*r0);X.lineTo(cx+Math.cos(a-w)*2000,cy+Math.sin(a-w)*2000);X.lineTo(cx+Math.cos(a+w)*2000,cy+Math.sin(a+w)*2000);X.fill()}X.restore()}
function words(t,c){const st=c[3],txt=c[2],a=c[0];X.save();X.textAlign='left';X.textBaseline='middle';
 if(st=='big'){const k=pr(t,a,a+.18),s=ob(k)*(1+.04*Math.sin(t*40)*(1-pr(t,a,a+.6)));X.font='800 300px ID';const fs=Math.min(340,300*940/X.measureText(txt).width);X.font=`800 ${fs}px ID`;X.translate(W/2,H*.43);X.scale(s,s);X.textAlign='center';X.lineWidth=fs*.11;X.strokeStyle='#000';X.lineJoin='round';X.strokeText(txt,0,0);X.fillStyle=c[4]||'#fff';X.fillText(txt,0,0);X.restore();return}
 const fs=st=='quote'?70:76;X.font=`800 ${fs}px ID`;const ws=txt.split(' ').map(w=>({hi:/\*/.test(w),s:w.replace(/\*/g,'')}));const sp=X.measureText(' ').width;let lns=[[]],lw=0;ws.forEach(w=>{w.w=X.measureText(w.s).width;if(lw+w.w>840&&lns[lns.length-1].length){lns.push([]);lw=0}lns[lns.length-1].push(w);lw+=w.w+sp});
 const y0=1330-(lns.length-1)*fs*.6;let n=0;lns.forEach((l,li)=>{const tw=l.reduce((s,w)=>s+w.w,0)+sp*(l.length-1);let x=W/2-tw/2;l.forEach(w=>{const k=pr(t,a+n*.06,a+n*.06+.14),s=.6+.4*ob(k);if(k>0){X.save();X.translate(x+w.w/2,y0+li*fs*1.18);X.scale(s,s);X.globalAlpha=Math.min(1,k*2);X.lineWidth=15;X.lineJoin='round';X.strokeStyle='#000';X.strokeText(w.s,-w.w/2,0);X.fillStyle=w.hi?(st=='quote'&&!c[4]?'#ffb020':c[4]||'#ffb020'):(st=='quote'?'#f4efe2':'#fff');X.fillText(w.s,-w.w/2,0);X.restore()}x+=w.w+sp;n++})});X.restore()}
function overlay(t){
 if(FX.blur){X.save();X.globalAlpha=.35;X.filter='blur(14px)';X.drawImage(out,0,0);X.restore()}
 if(FX.tint){X.fillStyle=FX.tint[0]+FX.tint[1]+')';X.fillRect(0,0,W,H)}
 if(FX.desat){X.save();X.globalCompositeOperation='saturation';X.fillStyle=`rgba(128,128,128,${FX.desat})`;X.fillRect(0,0,W,H);X.restore()}
 const vg=X.createRadialGradient(W/2,H*.48,300,W/2,H*.48,1200);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,`rgba(0,0,0,${.45+FX.vig*.5})`);X.fillStyle=vg;X.fillRect(0,0,W,H);
 lines(t,FX.lines,FX.linesC);
 if(FX.haha){X.save();X.textAlign='center';X.textBaseline='middle';hahaP.forEach(([x,y],i)=>{const ph=(t*1.3+i*.37)%1,s=.8+.25*Math.sin(t*12+i);X.globalAlpha=Math.min(1,ph*4)*(1-ph)*1.4;X.translate(x,y-ph*120);X.rotate((hash(i)-.5)*.5);X.scale(s,s);X.font='800 86px ID';X.lineWidth=12;X.strokeStyle='#000';X.strokeText('HA',0,0);X.fillStyle='#ffe040';X.fillText('HA',0,0);X.setTransform(1,0,0,1,0,0)});X.restore()}
 if(FX.flash>0){X.fillStyle=FX.flashC;X.globalAlpha=Math.min(1,FX.flash);X.fillRect(0,0,W,H);X.globalAlpha=1}
 if(FX.impact){X.save();X.globalCompositeOperation='difference';X.fillStyle='#fff';X.fillRect(0,0,W,H);X.restore();lines(t,1,'rgba(0,0,0,.9)')}
 if(FX.fade){X.fillStyle=`rgba(0,0,0,${FX.fade})`;X.fillRect(0,0,W,H)}
 for(const c of CAPS)if(t>=c[0]&&t<c[1])words(t,c);
}
// ================= render =================
window.CUES=CUES;window.END=60;window.CAPS=CAPS;
window.renderAt=t=>{FX={fade:0,lines:0,flash:0,vig:0,desat:0,haha:0,tint:null,impact:false,blur:0,face:0};ACT.forEach(a=>{a.visible=false;a.rest&&a.rest();a.rotation.set(0,0,0)});
 fires.forEach(f=>f.off());fxL.intensity=0;faceL.intensity=0;lampL.intensity=0;neonL.intensity=0;BAG.rotation.z=0;flashes.forEach(g=>g.visible=false);
 const s=sh.find(s=>t>=s[0]&&t<s[1])||sh[sh.length-1];s[2](t,t-s[0],pr(t,s[0],s[1]));
 if(FX.face){faceL.position.copy(cam.position);faceL.position.y+=1.5;faceL.intensity=FX.face*(arena.visible?.6:1)}moon.lookAt(cam.position);R.render(sc,cam);X.drawImage(R.domElement,0,0,W,H);overlay(t)};
window.shots=sh.map(s=>[s[0],s[1]]);window.jpg=()=>out.toDataURL('image/jpeg',.9);window.ready=1;
