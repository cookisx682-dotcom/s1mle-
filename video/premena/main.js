import * as T from 'three';
const q=new URLSearchParams(location.search),K=+(q.get('k')||1),EP=+(q.get('ep')||1),W=1080,H=1920;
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
// ---------- sky, moon, lights
const stars=(c,w,h,n,a)=>{for(let i=0;i<n;i++){const x=hash(i*3.1)*w,y=hash(i*7.7)*h*.47,s=hash(i*1.3)*2.2+.6;c.fillStyle=`rgba(255,255,255,${a*(.3+.7*hash(i*5.1))})`;c.fillRect(x,y,s,s)}};
const mkSky=(st,n)=>{const t=tex(2048,1024,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);st.forEach(s=>g.addColorStop(s[0],s[1]));c.fillStyle=g;c.fillRect(0,0,w,h);stars(c,w,h,n,1)});return t};
const SKY={dusk:mkSky([[0,'#140f36'],[.3,'#3d2563'],[.43,'#b14d6c'],[.495,'#ffa765'],[.51,'#2a1626'],[1,'#0c0610']],250),
 night:mkSky([[0,'#02030a'],[.3,'#08102b'],[.45,'#18306a'],[.5,'#33569a'],[.51,'#0a0c18'],[1,'#04050a']],1400),
 forest:mkSky([[0,'#02040a'],[.3,'#08111e'],[.45,'#1a2c44'],[.5,'#2c4462'],[.51,'#0a1018'],[1,'#020304']],300),
 red:mkSky([[0,'#000'],[.3,'#160105'],[.44,'#5e0710'],[.5,'#d0261c'],[.51,'#170306'],[1,'#000']],500)};
const sky=new T.Mesh(new T.SphereGeometry(500,48,24),new T.MeshBasicMaterial({side:T.BackSide,fog:false,depthWrite:false,toneMapped:false}));sc.add(sky);
const moonT=tex(512,512,(c,w)=>{c.fillStyle='#fff8e8';c.beginPath();c.arc(w/2,w/2,w/2-2,0,7);c.fill();for(let i=0;i<22;i++){const a=hash(i)*7,r=hash(i+3)*w*.36,s=hash(i+9)*w*.07+8;c.fillStyle=`rgba(190,180,170,${.25+.3*hash(i+2)})`;c.beginPath();c.arc(w/2+Math.cos(a)*r,w/2+Math.sin(a)*r,s,0,7);c.fill()}});
const moon=new T.Mesh(new T.CircleGeometry(1,64),basic(0xffffff,{map:moonT,fog:false,transparent:true}));moon.scale.setScalar(34);moon.position.set(-95,175,-330);sc.add(moon);
const moonG=glow(0xbcd0ff,170);moonG.position.copy(moon.position);sc.add(moonG);
const hemi=new T.HemisphereLight(0x8a9ad0,0x1c1626,1.3);sc.add(hemi);
const moonL=new T.DirectionalLight(0xb0c0ff,1.8);moonL.castShadow=true;moonL.shadow.mapSize.set(2048,2048);moonL.shadow.bias=-.0006;moonL.shadow.normalBias=.04;sc.add(moonL,moonL.target);
{const s=moonL.shadow.camera;s.left=s.bottom=-45;s.right=s.top=45;s.near=1;s.far=260;}
const torchL=[new T.PointLight(0xff9a40,0,40,1.1),new T.PointLight(0xff9a40,0,40,1.1)];torchL[0].position.set(-5.6,5,-5.5);torchL[1].position.set(5.6,5,-5.5);sc.add(...torchL);
const fireL=new T.PointLight(0xff6a1a,0,70,1);sc.add(fireL);
const faceL=new T.PointLight(0xc8d4ff,0,30,1.4);sc.add(faceL);const redL=new T.DirectionalLight(0xff2a20,0);redL.position.set(0,30,-60);sc.add(redL);
sc.fog=new T.Fog(0x16213f,70,300);
let MODE='';
function mode(m){MODE=m;sky.material.map=SKY[m];sky.material.needsUpdate=true;
 const C={dusk:[0x4a3058,0xffb07a,0x2a1830,1.2,0xffc49a,1.6,0xfff0d8],night:[0x16213f,0x8a9ad0,0x1c1626,1.25,0xb0c0ff,1.7,0xfff6e2],red:[0x2a0508,0x8a3a44,0x1a0608,1.0,0xff6050,1.1,0xff4030],forest:[0x14223a,0x5a6a90,0x0a0a14,1.05,0x90a0d0,.9,0xd8e0ff]}[m];sc.fog.near=m=='forest'?18:70;sc.fog.far=m=='forest'?120:300;
 sc.fog.color.setHex(C[0]);hemi.color.setHex(C[1]);hemi.groundColor.setHex(C[2]);hemi.intensity=C[3];moonL.color.setHex(C[4]);moonL.intensity=C[5];moon.material.color.setHex(C[6]);moonG.material.color.setHex(m=='red'?0xff2010:m=='dusk'?0xffc080:0xbcd0ff)}
// ---------- town
const ground=new T.Mesh(new T.PlaneGeometry(900,900),toon(0x24283a));ground.rotation.x=-Math.PI/2;ground.receiveShadow=true;sc.add(ground);
const plaza=new T.Mesh(new T.CircleGeometry(26,64),toon(0xffffff,{map:tex(1024,1024,(c,w)=>{c.fillStyle='#6b6a78';c.fillRect(0,0,w,w);const s=w/40;for(let y=0;y<40;y++)for(let x=0;x<40;x++){const o=(y%2)*s/2;c.fillStyle=`hsl(240,6%,${34+hash(x*41+y)*14}%)`;c.fillRect(x*s+o+2,y*s+2,s-4,s-4)}})}));plaza.rotation.x=-Math.PI/2;plaza.position.y=.02;plaza.receiveShadow=true;sc.add(plaza);
const town=new T.Group();sc.add(town);
const winM=basic(0xffc46a),winD=toon(0x1a1d2c),doorM=toon(0x4a2e22);
function house(x,z,ry,w,d,h,col,roof,i){const g=new T.Group();g.position.set(x,0,z);g.rotation.y=ry;g.add(bx(w,h,d,toon(col),0,h/2,0,.12));
 const r=cone(Math.max(w,d)*.74,h*.55,toon(roof));r.scale.set(w/Math.max(w,d),1,d/Math.max(w,d));r.position.y=h+h*.275;g.add(r);
 g.add(bx(1.2,3,.6,toon(0x3a3a44),w*.28,h+h*.3,-d*.15,.08));
 const fl=Math.floor(h/4);for(let f=0;f<fl;f++)for(let j=0;j<Math.floor(w/3.2);j++){const lit=hash(i*13+f*7+j)>.45;const wx=-w/2+1.9+j*3.2;if(f==0&&j==1){g.add(bx(1.8,3,.3,doorM,wx,1.5,d/2+.1,.06));continue}g.add(bx(1.5,1.7,.25,lit?winM:winD,wx,2.6+f*4,d/2+.08,.07))}
 town.add(g);return g}
{const cols=[0x6a4e7a,0x4e5a7a,0x7a5a4e,0x5a6a5a,0x7a6a58,0x585070],roofs=[0x3a2030,0x2a2440,0x4a2a26,0x2a3a30];let i=0;
 for(let a=0;a<360;a+=21){const rad=a*Math.PI/180;if(a>150&&a<215)continue;const R0=36+hash(a)*8;const w=7+hash(a+1)*4,h=8+hash(a+2)*8;house(Math.sin(rad)*R0,Math.cos(rad)*R0,rad+Math.PI,w,6,h,cols[i%6],roofs[i%4],i);i++}
 for(let j=0;j<10;j++){const a=(j/10)*Math.PI*2;house(Math.sin(a)*62,Math.cos(a)*62,a+Math.PI,9,7,10+hash(j)*9,cols[(j+2)%6],roofs[j%4],j+40)}}
// clock tower
const tower=new T.Group();tower.position.set(0,0,-30);sc.add(tower);
tower.add(bx(7,30,7,toon(0x4c4658),0,15,0,.14),bx(8,2,8,toon(0x3a3446),0,30,0,.12),bx(6,4,6,toon(0x4c4658),0,33,0,.12));
{const r=cone(5.6,9,toon(0x2a1e30));r.position.y=39.5;tower.add(r)}
const clockT=tex(512,512,(c,w)=>{c.fillStyle='#f2ead2';c.beginPath();c.arc(w/2,w/2,w/2-4,0,7);c.fill();c.lineWidth=16;c.strokeStyle='#2a2230';c.stroke();c.fillStyle='#2a2230';c.font='700 58px serif';c.textAlign='center';c.textBaseline='middle';['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'].forEach((n,i)=>{const a=i/12*Math.PI*2;c.fillText(n,w/2+Math.sin(a)*190,w/2-Math.cos(a)*190)})});
const clock=new T.Mesh(new T.CircleGeometry(2.9,48),toon(0xffffff,{map:clockT,emissive:0x302818}));clock.position.set(0,24,3.56);tower.add(clock);
const hands=new T.Group();hands.position.set(0,24,3.62);tower.add(hands);
const hH=new T.Group(),hM=new T.Group();hands.add(hH,hM);hH.add(bx(.26,1.6,.08,basic(0x1a1420),0,.7,0,0));hM.add(bx(.18,2.4,.08,basic(0x1a1420),0,1.1,0,0));
// stage
const stage=new T.Group();stage.position.set(0,0,-8);sc.add(stage);
stage.add(bx(13,1.4,7,toon(0x6a4630),0,.7,0,.08),bx(4,.7,1.4,toon(0x5a3a28),0,.35,4.2,.06));
for(let i=-1;i<=1;i+=2){const p=new T.Group();p.position.set(i*5.6,1.4,2.6);p.add(bx(.4,3.2,.4,toon(0x3a2a22),0,1.6,0,.05),bx(1,.5,1,toon(0x2a2a30),0,3.3,0,.05));stage.add(p)}
stage.add(bx(13,.4,.3,toon(0x8a2a2a),0,8,-3.3,.05));
{const b=new T.Mesh(new T.PlaneGeometry(12,5.5),toon(0xffffff,{map:tex(512,256,(c,w,h)=>{c.fillStyle='#7a1e24';c.fillRect(0,0,w,h);c.fillStyle='#f2c46a';c.font='800 56px ID';c.textAlign='center';c.textBaseline='middle';c.fillText('THE CHANGE',w/2,h*.42);c.font='700 30px ID';c.fillText('★ 18 ★',w/2,h*.72)}),side:T.DoubleSide}));b.position.set(0,5.2,-3.3);stage.add(b)}
// lamps
const lampP=[];for(let i=0;i<8;i++){const a=i/8*Math.PI*2+.2,x=Math.sin(a)*22,z=Math.cos(a)*22;const g=new T.Group();g.position.set(x,0,z);g.add(bx(.35,6,.35,toon(0x22222a),0,3,0,.05),bx(.9,1.1,.9,basic(0xffd48a),0,6.3,0,.06));const gl=glow(0xffb060,6);gl.position.y=6.3;g.add(gl);sc.add(g);lampP.push(g)}
// dead trees
for(let i=0;i<9;i++){const a=i/9*Math.PI*2+.5,r=50+hash(i)*20;const g=new T.Group();g.position.set(Math.sin(a)*r,0,Math.cos(a)*r);const m=toon(0x1a1418);g.add(bx(1.2,10,1.2,m,0,5,0,.08));[[1.6,7,.7],[-1.8,8.5,-.6],[1.2,10.5,.5],[-1,11,-.4]].forEach(([x,y,rz])=>{const b=bx(.5,4,.5,m,x*.6,y,0,.06);b.rotation.z=-rz*1.4;g.add(b)});sc.add(g)}
// ---------- faces
const FC={};
function faceTex(o){const key=[o.eye,o.expr,o.old?1:0,o.marks?1:0].join();if(FC[key])return FC[key];
 return FC[key]=tex(256,256,(c,w,h)=>{const E=o.expr,Kc='#120f18';c.lineCap=c.lineJoin='round';const Y=146,X=[80,176];
  const B={angry:-.65,tellA:.3,tellB:.3,cry:.6,shock:-.15,sad:.45,scared:.55,talkA:.55,talkB:.55,evil:-.55,determined:-.35,smirk:-.2,laugh:.1}[E]??0;
  c.strokeStyle=o.old?'#dcdcdc':Kc;c.lineWidth=o.old?15:9;
  X.forEach((x,i)=>{const s=i?-1:1,by=Y-(E=='shock'||E=='scared'?56:46);c.beginPath();c.moveTo(x+s*24,by-B*26);c.lineTo(x-s*26,by+B*8-6);c.stroke()});
  const eye=(x,i)=>{c.save();c.translate(x,Y);const s=i?-1:1;
   if(E=='laugh'){c.strokeStyle=Kc;c.lineWidth=10;c.beginPath();c.moveTo(-22,8);c.lineTo(0,-12);c.lineTo(22,8);c.stroke();c.restore();return}
   if(E=='cry'){c.strokeStyle=Kc;c.lineWidth=10;c.beginPath();c.arc(0,12,22,Math.PI*1.15,Math.PI*1.85);c.stroke();c.restore();return}
   if(E=='closed'){c.strokeStyle=Kc;c.lineWidth=9;c.beginPath();c.arc(0,-6,22,Math.PI*.15,Math.PI*.85);c.stroke();c.restore();return}
   const op={angry:.72,shock:1.12,scared:1.1,talkA:1.1,talkB:1.1,sad:.85,evil:.62,determined:.78,smirk:.8}[E]??1,ir={shock:9,scared:8,talkA:8,talkB:8}[E]??19,col=E=='evil'?'#ff2a2a':o.eye;
   c.beginPath();c.ellipse(0,0,25,30*op,0,0,7);c.fillStyle='#fff';c.fill();c.save();c.clip();
   c.fillStyle=col;c.beginPath();c.ellipse(0,5,ir*.86,ir*1.05,0,0,7);c.fill();c.fillStyle='rgba(0,0,0,.35)';c.beginPath();c.ellipse(0,5-ir*.5,ir*.86,ir*.55,0,0,7);c.fill();
   c.fillStyle=Kc;c.beginPath();if(E=='evil')c.ellipse(0,5,3,15,0,0,7);else c.ellipse(0,6,ir*.42,ir*.55,0,0,7);c.fill();
   if(E!='shock'&&E!='scared'){c.fillStyle='#fff';c.beginPath();c.arc(-7,-7,6,0,7);c.fill();c.beginPath();c.arc(7,12,3,0,7);c.fill()}
   if(E=='evil'||E=='determined'||E=='angry'){c.fillStyle=Kc;c.beginPath();c.moveTo(-40,-40);c.lineTo(40,-40);c.lineTo(40*s,E=='evil'?-2:-16);c.lineTo(-30*s,-26);c.fill()}
   c.restore();c.strokeStyle=Kc;c.lineWidth=5;c.beginPath();c.ellipse(0,0,25,30*op,0,0,7);c.stroke();
   if(E!='shock'&&E!='scared'){c.lineWidth=11;c.beginPath();if(E=='evil'){c.moveTo(-30*s,-26);c.lineTo(28*s,-4)}else c.ellipse(0,0,26,31*op,0,Math.PI*1.1,Math.PI*1.9);c.stroke();c.lineWidth=6;c.beginPath();c.moveTo(-24*s,-14*op);c.lineTo(-34*s,-22*op);c.stroke()}
   c.restore()};
  X.forEach(eye);
  if(E=='cry'){c.fillStyle='rgba(120,200,255,.9)';c.strokeStyle='rgba(40,90,160,.8)';c.lineWidth=3;X.forEach(x=>{c.beginPath();c.moveTo(x-11,Y+6);c.lineTo(x+11,Y+6);c.quadraticCurveTo(x+18,200,x+14,256);c.lineTo(x-14,256);c.quadraticCurveTo(x-18,200,x-11,Y+6);c.fill();c.stroke()})}
  if(o.old){c.strokeStyle='rgba(90,60,50,.55)';c.lineWidth=3;for(let i=0;i<3;i++){c.beginPath();c.moveTo(78,54+i*11);c.quadraticCurveTo(128,48+i*11,178,54+i*11);c.stroke()}X.forEach((x,i)=>{const s=i?1:-1;c.beginPath();c.moveTo(x+s*30,Y+4);c.lineTo(x+s*40,Y-4);c.moveTo(x+s*30,Y+12);c.lineTo(x+s*40,Y+14);c.stroke();c.beginPath();c.arc(x,Y+30,16,Math.PI*.2,Math.PI*.8);c.stroke()})}
  if(E=='angry'){c.strokeStyle='#e02020';c.lineWidth=6;[[0,1],[1,0],[0,-1],[-1,0]].forEach(([dx,dy])=>{c.beginPath();c.arc(208+dx*14,44+dy*14,9,Math.atan2(dy,dx)+Math.PI*.6,Math.atan2(dy,dx)+Math.PI*1.4);c.stroke()})}
  if(o.marks||E=='evil'){c.strokeStyle='#e01e2a';c.lineWidth=6;X.forEach((x,i)=>{for(let k=0;k<2;k++){c.beginPath();c.moveTo(x-8+k*12,Y+38);c.lineTo(x-14+k*12,Y+56);c.stroke()}})}
  if(E=='laugh'||E=='smile'&&!o.old){c.fillStyle='rgba(255,110,120,.35)';X.forEach(x=>{c.beginPath();c.ellipse(x,Y+40,20,9,0,0,7);c.fill()})}
  if(E=='scared'||E=='talkA'||E=='talkB'){c.strokeStyle='rgba(80,110,220,.4)';c.lineWidth=5;for(let i=0;i<5;i++){c.beginPath();c.moveTo(80+i*24,14);c.lineTo(80+i*24,40+hash(i)*18);c.stroke()}
   c.fillStyle='#9fd8ff';c.strokeStyle=Kc;c.lineWidth=4;c.beginPath();c.moveTo(222,70);c.quadraticCurveTo(240,104,222,112);c.quadraticCurveTo(204,104,222,70);c.fill();c.stroke()}
  const my=214;c.strokeStyle=Kc;c.fillStyle='#5a1420';c.lineWidth=7;c.beginPath();
  if(E=='smile'){c.arc(128,my-16,20,Math.PI*.2,Math.PI*.8);c.stroke()}
  else if(E=='laugh'){c.moveTo(98,my-12);c.lineTo(158,my-12);c.quadraticCurveTo(156,my+30,128,my+30);c.quadraticCurveTo(100,my+30,98,my-12);c.fill();c.stroke();c.fillStyle='#ff8090';c.beginPath();c.ellipse(128,my+18,14,8,0,0,7);c.fill()}
  else if(E=='shock'){c.ellipse(128,my,9,12,0,0,7);c.fill();c.stroke()}
  else if(E=='cry'){c.moveTo(104,my+10);c.quadraticCurveTo(128,my-20,152,my+10);c.quadraticCurveTo(128,my-2,104,my+10);c.fill();c.stroke()}
  else if(E=='sad'){c.arc(128,my+16,18,Math.PI*1.2,Math.PI*1.8);c.stroke()}
  else if(E=='scared'){c.moveTo(102,my);for(let i=1;i<=6;i++)c.lineTo(102+i*9,my+(i%2?-7:7));c.stroke()}
  else if(E=='angry'){c.moveTo(98,my-16);c.lineTo(158,my-16);c.lineTo(150,my+24);c.lineTo(106,my+24);c.closePath();c.fill();c.stroke();c.fillStyle='#fff';c.fillRect(102,my-13,52,8)}
  else if(E=='talkA'||E=='tellA'){c.ellipse(128,my,16,15,0,0,7);c.fill();c.stroke()}
  else if(E=='talkB'||E=='tellB'){c.ellipse(128,my,13,6,0,0,7);c.fill();c.stroke()}
  else if(E=='evil'){c.moveTo(88,my-14);c.quadraticCurveTo(128,my+34,170,my-18);c.quadraticCurveTo(128,my+6,88,my-14);c.fillStyle='#fff';c.fill();c.stroke();c.lineWidth=3;for(let i=0;i<6;i++){c.beginPath();c.moveTo(98+i*12,my-6+Math.abs(i-2.5)*-2);c.lineTo(102+i*12,my+6);c.stroke()}}
  else if(E=='smirk'){c.moveTo(110,my);c.quadraticCurveTo(135,my+6,152,my-10);c.stroke()}
  else{c.moveTo(116,my);c.lineTo(140,my);c.stroke()}})}
// ---------- hair
function hair(Hd,st,m,o){const P=(x,y,z,rx,rz,s=1,sy=1)=>{const g=cone(.34*s,.9*s*sy,m);g.position.set(x,y,z);g.rotation.set(rx,0,rz);Hd.add(g)};const B=(w,h,d,x,y,z,mm=m)=>Hd.add(bx(w,h,d,mm,x,y,z,.04));
 if(st=='hero'||st=='bro'){B(1.8,.44,1.8,0,1.72,0);B(1.8,1.45,.34,0,1.02,-.83);B(.3,1.05,1.72,-.87,1.2,0);B(.3,1.05,1.72,.87,1.2,0);
  if(st=='hero'){[-.6,-.25,.1,.45].forEach((x,i)=>P(x,1.34-(i%2)*.06,.88,Math.PI,x*.35,1,1.15+.25*(i%2)));P(-.8,.8,.78,Math.PI,.06,1,1.7);P(.8,.8,.78,Math.PI,-.06,1,1.7);
   [[-.5,2.05,.15,-.5,.6],[0,2.15,-.15,-.6,0],[.5,2.05,.15,-.5,-.6],[-.35,1.9,-.6,-1.15,.35],[.35,1.9,-.6,-1.15,-.35],[0,1.55,-1.0,-1.9,0],[-.9,1.75,-.3,-.6,1.1],[.9,1.75,-.3,-.6,-1.1]].forEach(a=>P(a[0],a[1],a[2],a[3],a[4],1.25,1.35));
   Hd.add(bx(.1,.9,.1,m,-.35,2.3,.2,.02));Hd.add(bx(.1,.9,.1,m,.35,2.3,.2,.02))}
  else{[-.5,0,.5].forEach(x=>P(x,1.38,.88,Math.PI,x*.3,.9,.9));[[-.55,2,-.2,-1.1,.4],[0,2.1,-.3,-1.2,0],[.55,2,-.2,-1.1,-.4],[0,1.7,-.9,-1.7,0],[-.85,1.6,-.4,-1.3,.9],[.85,1.6,-.4,-1.3,-.9]].forEach(a=>P(a[0],a[1],a[2],a[3],a[4],1.2,1.3))}}
 else if(st=='old'){B(.32,.75,1.3,-.88,1.0,-.15);B(.32,.75,1.3,.88,1.0,-.15);B(1.8,.8,.32,0,.98,-.84);const wm=toon(0xeeeeee);Hd.add(bx(1.3,.6,.45,wm,0,-.14,.72,.04));Hd.add(bx(.8,.1,.12,wm,0,.42,.86,.03))}
 else if(st=='short'){B(1.78,.36,1.78,0,1.7,0);B(1.78,.95,.3,0,1.2,-.84);B(1.78,.32,.24,0,1.48,.84);B(.24,.6,1.7,-.88,1.35,0);B(.24,.6,1.7,.88,1.35,0)}
 else if(st=='long'){B(1.78,.36,1.78,0,1.7,0);B(1.8,2.1,.32,0,.72,-.86);B(.28,1.7,1.1,-.88,.9,-.3);B(.28,1.7,1.1,.88,.9,-.3);B(1.78,.34,.24,0,1.46,.84)}
 else if(st=='bun'){B(1.78,.36,1.78,0,1.7,0);B(1.78,.95,.3,0,1.2,-.84);B(1.78,.32,.24,0,1.48,.84);B(.8,.8,.8,0,2.1,-.5)}
 else if(st=='hat'){B(1.85,.5,1.85,0,1.78,0,toon(o.hatC));B(1.9,.12,.8,0,1.55,1.1,toon(o.hatC));B(1.78,.7,.3,0,1.2,-.84)}
 else if(st=='hood'){B(1.95,.5,1.95,0,1.78,0);B(1.95,1.95,.4,0,.95,-.92);B(.38,1.8,1.9,-.97,.95,0);B(.38,1.8,1.9,.97,.95,0);B(1.95,.4,.5,0,1.5,.9)}
 else if(st=='mohawk'){[-.6,-.2,.2,.6].forEach(z=>P(0,1.85,z,0,0,1,1))}}
// ---------- people
function person(o){const P=new T.Group(),r={};const skin=toon(o.skin??0xf1cfae),top=toon(o.top),pants=toon(o.pants??0x262a36),hm=toon(o.hair??0x222),shoe=toon(0x15151a);
 const hip=new T.Group();hip.position.y=2;P.add(hip);r.hip=hip;
 const leg=x=>{const g=new T.Group();g.position.set(x,0,0);g.add(bx(.96,1.7,1,pants,0,-.85,0),bx(.98,.32,1.08,shoe,0,-1.84,.04));return g};
 r.lL=leg(-.5);r.lR=leg(.5);hip.add(r.lL,r.lR);
 r.torso=new T.Group();hip.add(r.torso);r.torso.add(bx(2,2,1,top,0,1,0));
 if(o.trim)r.torso.add(bx(.3,2.01,1.03,toon(o.trim),-.55,1,0,0),bx(.3,2.01,1.03,toon(o.trim),.55,1,0,0));
 if(o.scarf){const s=toon(o.scarf);r.torso.add(bx(2.15,.42,1.2,s,0,1.95,0,.05),bx(.45,1.3,.2,s,.5,1.2,-.65,.04))}
 if(o.coat)r.torso.add(bx(2.1,1.1,1.1,toon(o.coat),0,.45,0,.04));
 const arm=x=>{const g=new T.Group();g.position.set(x,1.8,0);g.add(bx(.96,1.62,1,top,0,-.7,0),bx(.9,.46,.92,skin,0,-1.74,0));return g};
 r.aL=arm(-1.49);r.aR=arm(1.49);r.torso.add(r.aL,r.aR);
 r.head=new T.Group();r.head.position.y=2.02;r.torso.add(r.head);r.head.add(bx(1.6,1.6,1.6,skin,0,.82,0));
 r.fm=new T.MeshToonMaterial({gradientMap:gm,transparent:true,alphaTest:.03});r.face=new T.Mesh(new T.PlaneGeometry(1.56,1.56),r.fm);r.face.position.set(0,.82,.805);r.head.add(r.face);
 r.F={};(o.exprs||['calm']).forEach(e=>r.F[e]=faceTex({...o,expr:e}));
 hair(r.head,o.hs,hm,o);
 if(o.glowEyes){r.ge=new T.Group();[-.37,.37].forEach(x=>{const g=glow(0xff1010,1.3);g.position.set(x,.68,.9);r.ge.add(g)});r.head.add(r.ge)}
 if(o.cane){r.cane=bx(.18,3.4,.18,toon(0x4a3020),0,-2.2,.4,.03);r.aR.add(r.cane)}
 P.r=r;P.face=e=>{r.fm.map=r.F[e]||r.F.calm||Object.values(r.F)[0]};
 P.rest=()=>{['lL','lR','aL','aR','torso','head','hip'].forEach(k=>r[k].rotation.set(0,0,0));hip.position.y=2;P.visible=false;P.scale.setScalar(1);P.face(o.exprs?o.exprs[0]:'calm');if(r.ge)r.ge.visible=false};
 P.rest();return P}
const ACT=[];const add=o=>{ACT.push(o);sc.add(o);return o};
const pose=(p,o)=>{for(const k in o){const v=o[k];if(k=='y')p.r.hip.position.y=2+v;else p.r[k].rotation.set(v[0]||0,v[1]||0,v[2]||0)}};
const walk=(p,t,s=1)=>{const a=Math.sin(t*7*s)*.6;pose(p,{lL:[a],lR:[-a],aL:[-a*.8],aR:[a*.8],y:Math.abs(Math.cos(t*7*s))*.12})};
const laugh=(p,t,i)=>{const b=Math.sin(t*15+i*1.7);pose(p,{torso:[-.18+b*.12,0,Math.sin(t*5+i)*.08],head:[-.25+b*.12,0,0],aR:[-1.5,0,-.2+b*.1],aL:[.3,0,.5],y:Math.abs(b)*.18});p.face('laugh')};
const hero=add(person({top:0x1d2238,trim:0xe8e8f0,scarf:0xc81e2a,pants:0x1a1c26,hair:0x16161e,hs:'hero',eye:'#4a3a8a',exprs:['calm','smile','closed','shock','sad','evil','determined','cry'],glowEyes:1}));
const bro=add(person({top:0xb8322a,trim:0x1a1a1a,pants:0x1a1a22,hair:0xe0482a,hs:'bro',eye:'#d8781a',exprs:['determined','smile','sad']}));
const crate=add(bx(2.2,1,2.2,toon(0x6a4a30),0,.5,0,.05));const old=add(person({top:0x5a4a3a,coat:0x4a3c30,pants:0x3a3430,hair:0xeeeeee,hs:'old',old:1,eye:'#6a6a70',skin:0xe8c4a0,exprs:['calm','scared','talkA','talkB','tellA','tellB'],cane:1}));
const crowd=[];{const tops=[0x3a6ea5,0x9a3a6a,0x3a8a5a,0xd0a040,0x6a5aa0,0xc06030,0x2a8a9a,0x8a8a8a,0xd05a7a,0x4a4a6a],hairs=[0x2a1a12,0x6a3a1a,0xd8b060,0x111,0x8a2a1a,0x3a2a5a,0xe0e0e0],sk=[0xf1cfae,0xd9a77e,0x9a6a4a,0xf6dcc4],eyes=['#3a6ad0','#5a3a20','#2a8a5a','#7a4ab0'],sts=['short','long','bun','hat','mohawk','short','long'];let i=0;
 for(let row=0;row<5;row++)for(let k=0;k<8;k++){const x=-9.5+k*2.7+(row%2)*1.35+(hash(i*9)-.5)*.6,z=1+row*2.3+(hash(i*4)-.5)*.5;if(Math.abs(x-4.5)<1.7){i++;continue}if(Math.abs(x+1.5)<1.2&&row==0){i++;continue}
  const p=add(person({top:tops[i%10],pants:[0x262a36,0x3a3020,0x20304a][i%3],hair:hairs[(i*3)%7],skin:sk[(i*5)%4],hs:sts[(i*7)%7],hatC:[0x2a2a3a,0x8a2a2a,0x2a5a3a][i%3],eye:eyes[i%4],exprs:['calm','laugh','shock','smile','angry']}));p.userData={x,z,i};crowd.push(p);i++}}
// ---------- animals
const eyeM=basic(0x0a0a0e),glintM=basic(0xffffff);
function quad(o){const A=new T.Group(),m=toon(o.col),m2=toon(o.col2??o.col);const[bw,bh,bl]=o.body,lh=o.leg;A.add(bx(bw,bh,bl,m,0,lh+bh/2,0,.06));
 const legs=[];[[-1,1],[1,1],[-1,-1],[1,-1]].forEach(([sx,sz])=>{const g=new T.Group();g.position.set(sx*(bw/2-.42),lh,sz*(bl/2-.5));g.add(bx(.8,lh,.8,m,0,-lh/2,0));A.add(g);legs.push(g)});
 const hd=new T.Group();hd.position.set(0,lh+bh*.85,bl/2);A.add(hd);const hs=o.hs;hd.add(bx(hs,hs*.9,hs,m,0,0,hs*.25,.06));
 hd.add(bx(hs*.55,hs*.42,o.sn,m2,0,-hs*.2,hs*.75+o.sn/2,.05),bx(.32,.22,.12,eyeM,0,-hs*.05,hs*.75+o.sn,.02));
 const em=o.eyeM||eyeM;[-1,1].forEach(s=>{hd.add(bx(o.eyeS??.26,(o.eyeS??.26)*.7,.06,em,s*hs*.26,hs*.14,hs*.76,0));if(!o.eyeM)hd.add(bx(.08,.08,.04,glintM,s*hs*.26-.05,hs*.12+.06,hs*.8,0));
  if(o.ear=='pt'){const e=cone(.26,.7,m);e.position.set(s*hs*.32,hs*.6,hs*.1);hd.add(e)}else hd.add(bx(.45,.4,.25,m,s*hs*.36,hs*.5,hs*.05,.04))});
 const tail=new T.Group();tail.position.set(0,lh+bh*.8,-bl/2);A.add(tail);tail.add(bx(o.tw??.45,o.tw??.45,o.tl??1.8,m2,0,0,-(o.tl??1.8)/2,.04));tail.rotation.x=o.tr??-.5;
 A.r={legs,hd,tail};return A}
const wolf=add(quad({col:0x9aa6c0,col2:0xe2e6f0,body:[1.8,1.8,3.8],leg:1.9,hs:1.6,sn:.9,ear:'pt',tl:2,tr:-.6}));
const bear=add(quad({col:0x6a4426,col2:0x8a6040,body:[3,2.6,4.2],leg:1.7,hs:2,sn:.7,ear:'rd',tl:.5,tw:.6,tr:-.2}));
const eagle=add((()=>{const A=new T.Group(),br=toon(0x5a3a22),wh=toon(0xf2f0ea),ye=toon(0xf2b020);A.add(bx(1.6,2,1.4,br,0,2.2,0),bx(1.3,1.2,1.3,wh,0,3.7,.15));const bk=cone(.25,.8,ye);bk.rotation.x=Math.PI/2;bk.position.set(0,3.6,1.15);A.add(bk);
 [-1,1].forEach(s=>{A.add(bx(.22,.22,.05,eyeM,s*.36,3.85,.82,0))});const wL=new T.Group(),wR=new T.Group();wL.position.set(-.8,2.8,0);wR.position.set(.8,2.8,0);wL.add(bx(3,.25,1.3,br,-1.5,0,0),bx(1.1,.2,1.1,br,-3.4,-.05,-.1));wR.add(bx(3,.25,1.3,br,1.5,0,0),bx(1.1,.2,1.1,br,3.4,-.05,-.1));A.add(wL,wR);A.add(bx(1.2,.2,1.2,br,0,1.4,-.9),bx(.25,1,.25,ye,-.35,.7,0),bx(.25,1,.25,ye,.35,.7,0));A.r={wL,wR};return A})());
// fire
class Fire{constructor(n,dark=false){this.n=n;this.m=new T.InstancedMesh(BG,new T.MeshBasicMaterial(dark?{color:0x050205,transparent:true,opacity:.85,depthWrite:false,fog:false}:{transparent:true,opacity:.95,blending:T.AdditiveBlending,depthWrite:false,toneMapped:false,fog:false}),n);this.dark=dark;this.m.frustumCulled=false;this.m.instanceColor=new T.InstancedBufferAttribute(new Float32Array(n*3).fill(1),3);this.d=new T.Object3D();this.c=new T.Color()}
 run(t,o){const{d,c}=this,k=o.k??1;for(let i=0;i<this.n;i++){const h1=hash(i+.1),h2=hash(i+7.3),h3=hash(i+13.7),L=o.life*(.6+.7*h1),u=((t/L+h2)%1+1)%1,b=o.base(i,h1,h2,h3);
  const s=o.size*(.5+.7*h3)*Math.pow(1-u,.8)*Math.min(1,u*8)*(hash(i+3.3)<k?1:0);
  d.position.set(b[0]+Math.sin(t*3+i)*o.spread*u,b[1]+u*o.rise,b[2]+Math.cos(t*2.6+i*1.7)*o.spread*u+(o.drift??0)*u);d.rotation.set(t*2+i,t*1.3+i*2,i);d.scale.setScalar(Math.max(s,1e-4));d.updateMatrix();this.m.setMatrixAt(i,d.matrix);
  if(!this.dark){const g=o.blue?1:0;c.setRGB(g?mix(.6,.1,u):1,g?mix(.9,.3,u):mix(.95,.22,Math.min(1,u*1.4)),g?1:mix(.6,0,Math.min(1,u*2.5)));c.multiplyScalar(mix(1.3,.55,u)*(o.bri??1))}else c.setRGB(1,1,1);this.m.setColorAt(i,c)}
  this.m.instanceMatrix.needsUpdate=true;this.m.instanceColor.needsUpdate=true}}
const lionEye=basic(0xfff060);
const lion=add((()=>{const A=quad({col:0xe0902e,col2:0xf2b85a,body:[3.2,2.6,5.6],leg:2.2,hs:2.4,sn:1.1,ear:'rd',tl:3,tw:.5,tr:-.9,eyeM:lionEye,eyeS:.5});
 const jaw=new T.Group();jaw.position.set(0,-.95,1.6);jaw.add(bx(1.2,.35,1.2,toon(0xf2b85a),0,-.15,.6,.04));A.r.hd.add(jaw);A.r.jaw=jaw;
 A.r.hd.position.y+=.7;A.r.hd.scale.setScalar(1.15);A.mane=new Fire(170);A.r.hd.add(A.mane.m);A.tf=new Fire(40);A.r.tail.add(A.tf.m);[-1,1].forEach(s=>{const g=glow(0xffd040,1.6);g.position.set(s*.62,.29,1.85);A.r.hd.add(g)});return A})());
const pillar=new Fire(420);sc.add(pillar.m);const torchF=new Fire(80);sc.add(torchF.m);const burst=new Fire(120);sc.add(burst.m);
// monster
const mon=add((()=>{const A=new T.Group(),m=basic(0x0d0509,{fog:false}),rm=basic(0xff1a14);A.add(bx(16,20,8,m,0,10,0,.25),bx(26,6,10,m,0,21,0,.25),bx(10,9,9,m,0,28.5,0,.25));
 [-1,1].forEach(s=>{const h1=cone(1.6,7,m);h1.position.set(s*4.5,35,0);h1.rotation.z=-s*.5;A.add(h1);const h2=cone(1,5,m);h2.position.set(s*7.2,39,0);h2.rotation.z=-s*1.1;A.add(h2);const a=bx(5,22,5,m,s*15,9,1,.2);a.rotation.z=s*.12;A.add(a);for(let k=0;k<3;k++){const c=cone(.6,3,m);c.position.set(s*(15.5+k*.9-1),-3,2+k*.6);c.rotation.x=Math.PI;A.add(c)}});
 A.eyes=[];const E=(x,y,z,w,h)=>{const e=new T.Group();e.position.set(x,y,z);e.add(new T.Mesh(BG,rm));e.children[0].scale.set(w,h,.3);const g=glow(0xff2010,w*3);e.add(g);A.add(e);A.eyes.push(e)};
 E(-2.2,29.5,4.6,2.4,.8);E(2.2,29.5,4.6,2.4,.8);E(0,31.6,4.6,1.2,.6);E(-6,22.5,5.1,1,.5);E(6.5,23,5.1,1.2,.5);E(-3,16,4.1,1.4,.5);E(3.5,13,4.1,1,.45);E(-9.5,21,5.1,.8,.4);E(9.8,21.6,5.1,.9,.4);E(0,19,4.1,1.6,.6);
 const mouth=new T.Mesh(BG,rm);mouth.scale.set(6,.35,.3);mouth.position.set(0,26,4.6);A.add(mouth);A.mouth=mouth;A.wisp=new Fire(160,true);A.add(A.wisp.m);return A})());
// room (hero's bedroom), far from the plaza
const RZ=140,room=new T.Group();room.position.set(0,0,RZ);sc.add(room);
{const wall=toon(0xffffff,{map:tex(512,512,(c,w)=>{c.fillStyle='#3c4476';c.fillRect(0,0,w,w);c.fillStyle='rgba(255,255,255,.06)';for(let i=0;i<w;i+=32)c.fillRect(i,0,12,w)})}),fl=toon(0xffffff,{map:tex(512,512,(c,w)=>{for(let i=0;i<8;i++){c.fillStyle=`hsl(25,30%,${22+hash(i)*8}%)`;c.fillRect(0,i*64,w,62)}})});
 room.add(bx(20,.3,18,fl,0,-.1,0,0),bx(20,12,.4,wall,0,6,-9,0),bx(.4,12,18,wall,-10,6,0,0),bx(.4,12,18,wall,10,6,0,0),bx(20,12,.4,wall,0,6,9,0),bx(20,.4,18,toon(0x262a44),0,12,0,0));
 room.add(bx(4,1.2,7,toon(0x5a3a28),-7.6,.6,-2.2),bx(3.8,.6,6.8,toon(0xeeeef4),-7.6,1.5,-2.2),bx(3.95,.35,4.2,toon(0xc81e2a),-7.6,1.85,-.8),bx(2.6,.5,1.3,toon(0xffffff),-7.6,2.05,-5));
 const wn=new T.Mesh(new T.PlaneGeometry(3.6,3.2),basic(0xffffff,{map:tex(256,256,(c,w)=>{const g=c.createLinearGradient(0,0,0,w);g.addColorStop(0,'#0a1438');g.addColorStop(1,'#2a4a8a');c.fillStyle=g;c.fillRect(0,0,w,w);stars(c,w,w*2,60,1);c.fillStyle='#fff6e0';c.beginPath();c.arc(170,80,30,0,7);c.fill()})}));wn.position.set(-9.78,6.4,-1.6);wn.rotation.y=Math.PI/2;room.add(wn);
 const fr=toon(0x2a2030);room.add(bx(.3,3.6,.3,fr,-9.7,6.4,-1.6),bx(.3,.3,3.9,fr,-9.7,6.4,-1.6),bx(.3,.3,4,fr,-9.7,8.1,-1.6),bx(.3,.3,4,fr,-9.7,4.7,-1.6));
 const wg=glow(0x7a9aff,7);wg.position.set(-9.4,6.4,-1.6);room.add(wg);
 room.add(bx(4.2,.3,2.2,toon(0x6a4a30),6.8,3.2,-7.4));[[-1.9,-.9],[1.9,-.9],[-1.9,.9],[1.9,.9]].forEach(([x,z])=>room.add(bx(.3,3.1,.3,toon(0x4a3020),6.8+x,1.55,-7.4+z)));room.add(bx(.6,.8,.6,toon(0xe8e8f0),6,3.75,-7.2));room.add(bx(1.6,.25,1.1,toon(0x3a6ea5),7.7,3.45,-7.4));
 const po=new T.Mesh(new T.PlaneGeometry(2.6,3.4),toon(0xffffff,{map:tex(256,340,(c,w,h)=>{c.fillStyle='#2a0e10';c.fillRect(0,0,w,h);for(let i=0;i<14;i++){const a=i/14*Math.PI*2;c.fillStyle=i%2?'#ff7a1a':'#ffc040';c.beginPath();c.moveTo(w/2,h*.45);c.lineTo(w/2+Math.cos(a)*120,h*.45+Math.sin(a)*120);c.lineTo(w/2+Math.cos(a+.3)*95,h*.45+Math.sin(a+.3)*95);c.fill()}c.fillStyle='#e0902e';c.fillRect(w/2-55,h*.45-55,110,110);c.fillStyle='#fff060';c.fillRect(w/2-35,h*.45-20,22,14);c.fillRect(w/2+13,h*.45-20,22,14)})}));po.position.set(-1,6.4,-8.78);room.add(po);
 room.add(bx(6,.06,4,toon(0x6a3050),.5,.08,1,0))}
const door=new T.Group();door.position.set(9.75,0,6.5);room.add(door);door.add(bx(.25,6.2,3,doorM,0,3.1,-1.5,.05),bx(.3,.3,.3,toon(0xd8b040),-.25,3,-2.6,.03));
const bolt=bx(.18,.22,.7,toon(0xb0b0c0),-.2,3.7,-2.5,.03);door.add(bolt);room.add(bx(.35,6.5,.3,toon(0x2a2030),9.7,3.25,6.6),bx(.35,6.5,.3,toon(0x2a2030),9.7,3.25,3.4),bx(.35,.3,3.5,toon(0x2a2030),9.7,6.4,5));
const roomL=new T.PointLight(0x7a90ff,0,32,1.1);roomL.position.set(-8,6.4,RZ-1.6);sc.add(roomL);
// trash can + football
const can=add((()=>{const g=new T.Group(),m=toon(0x6a7488),d=toon(0x485066);const cy=(rt,rb,h,mat,y)=>{const me=new T.Mesh(new T.CylinderGeometry(rt,rb,h,12),mat);me.position.y=y;me.castShadow=true;g.add(me);const o=new T.Mesh(me.geometry,OL);o.position.y=y;o.scale.set(1+.1/rt,1+.08/h,1+.1/rt);g.add(o)};
 cy(.85,.72,2.1,m,1.05);cy(.88,.86,.14,d,.55);cy(.87,.85,.14,d,1.5);cy(.96,.96,.22,d,2.2);cy(.2,.2,.2,d,2.4);return g})());
const ballT=tex(512,256,(c,w,h)=>{c.fillStyle='#f6f6f6';c.fillRect(0,0,w,h);c.fillStyle='#16161c';const P=(x,y,r)=>{c.beginPath();for(let k=0;k<5;k++){const a=k/5*Math.PI*2-Math.PI/2;c.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r*.9)}c.fill()};[[0,.5],[.25,.5],[.5,.5],[.75,.5],[1,.5],[.125,.18],[.375,.18],[.625,.18],[.875,.18],[.125,.82],[.375,.82],[.625,.82],[.875,.82]].forEach(([u,v])=>P(u*w,v*h,30));c.fillRect(0,0,w,14);c.fillRect(0,h-14,w,14)});
const ball=add((()=>{const g=new T.Group(),sg=new T.SphereGeometry(.75,28,18),me=new T.Mesh(sg,toon(0xffffff,{map:ballT}));me.castShadow=true;g.add(me);const o=new T.Mesh(sg,OL);o.scale.setScalar(1.07);g.add(o);g.b=me;return g})());
const handG=add(glow(0x60e0ff,1)),handG2=add(glow(0x60e0ff,1));const magic=new Fire(160);sc.add(magic.m);const tears=new Fire(40);sc.add(tears.m);
const V3=new T.Vector3();const wp=(o,x,y,z)=>{o.updateWorldMatrix(true,false);return o.localToWorld(V3.set(x,y,z)).toArray()};
// ---------- helpers
const camAt=(p,l,f=40,sh=0,t=0)=>{cam.position.set(p[0]+Math.sin(t*61)*sh,p[1]+Math.sin(t*47+1)*sh,p[2]+Math.cos(t*53)*sh*.5);cam.fov=f;cam.updateProjectionMatrix();cam.lookAt(l[0]+Math.sin(t*39)*sh*.6,l[1]+Math.cos(t*43)*sh*.6,l[2])};
const mv=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k));
const place=(o,x,y,z,ry=0,s=1)=>{o.visible=true;o.position.set(x,y,z);o.rotation.set(0,ry,0);o.scale.setScalar(s)};
const showCrowd=(f)=>crowd.forEach(p=>{place(p,p.userData.x,0,p.userData.z,Math.PI+(hash(p.userData.i)-.5)*.5);f&&f(p,p.userData.i)});
let FX,PRE=null;const CAPS=[];export const CUES=[];const cue=(t,n)=>CUES.push([+t.toFixed(3),n]);const cap=(a,b,s,st='cap',col)=>CAPS.push([a,b,s,st,col]);
const sh=[];const shot=(a,b,f)=>sh.push([a,b,f]);
const torches=(t,k=1)=>{torchL.forEach((l,i)=>l.intensity=k*(3.2+Math.sin(t*13+i*2)*.5+Math.sin(t*29+i)*.3));torchF.run(t,{base:(i,a,b,c)=>[(i%2?5.6:-5.6)+(a-.5)*.5,5.2,-5.4+(b-.5)*.5],rise:1.8,life:.7,size:.38*k,spread:.25})};
const shadowAt=(x,z)=>{moonL.target.position.set(x,0,z);moonL.position.set(x-60,110,z-90)};
const lionFire=(t,k=1,bri=1)=>{lion.mane.run(t,{base:(i,a,b,c)=>{const th=a*Math.PI*2,r=1.55+b*.9;return[Math.cos(th)*r,Math.sin(th)*r*.95+.35,.2-c*.9]},rise:1.8,life:.55,size:.5*k,spread:.3,drift:-.8,bri:bri*.7});lion.tf.run(t,{base:()=>[0,0,-3],rise:1,life:.5,size:.35*k,spread:.2,bri})};
const lionAt=(t,x,y,z,ry,o={})=>{place(lion,x,y,z,ry,o.s??1);lionFire(t,o.k??1,o.bri??1);lion.r.jaw.rotation.x=o.jaw??0;lion.r.hd.rotation.set(o.hx??0,o.hy??0,0);lion.r.tail.rotation.x=-.9+Math.sin(t*3)*.15};
// ================= SHOTS =================
// S1 town establishing (dusk)
cap(.25,1.55,'In my town,');cap(1.55,3.5,'everyone changes on their *18th birthday.*');
const walkers=[[-6,4,.6],[5,7,-2.4],[9,-2,2],[-10,-3,1.2]];
shot(0,3.5,(t,lt,k)=>{mode('dusk');shadowAt(0,0);showCrowd(p=>{p.visible=false});
 walkers.forEach(([x,z,ry],i)=>{const p=crowd[i*5];place(p,x+Math.sin(ry)*lt*1.4,0,z+Math.cos(ry)*lt*1.4,ry);walk(p,t+i)});
 place(wolf,-14+lt*1.5,0,6,Math.PI/2);wolf.r.legs.forEach((l,i)=>l.rotation.x=Math.sin(t*9+(i%3?0:Math.PI))*.5);place(bear,12,0,2,-2.2);
 torches(t,.6);camAt(mv([17,12.5,24],[12,10.5,18],io(k)),[0,7,-12],46)});
// S2 montage
const mp=[person({top:0x9a3a6a,hair:0x3a2a5a,hs:'long',eye:'#7a4ab0',exprs:['calm','shock']}),person({top:0x3a5a3a,hair:0x2a1a12,hs:'short',eye:'#5a3a20',skin:0xd9a77e,exprs:['calm','shock']}),person({top:0xd0a040,hair:0xd8b060,hs:'bun',eye:'#3a6ad0',exprs:['calm','shock']})];mp.forEach(add);
const mt=[[3.5,'Some become *wolves.*',wolf,0xc8d8ff],[5,'Some become *bears.*',bear,0xffb070],[6.5,'Some... *fly.*',eagle,0xfff0c0]];
mt.forEach(([a,s,an,col],j)=>{cap(a+.05,a+1.5,s);cue(a+.42,'flash');
 shot(a,a+1.5,(t,lt)=>{mode('dusk');shadowAt(0,0);torches(t,.6);const p=mp[j],tr=.45;
  if(lt<tr){place(p,0,0,0,0);p.face(lt>.25?'shock':'calm');pose(p,{aL:[0,0,-.2],aR:[0,0,.2],head:[-.1]});}
  else{const s=ob(pr(lt,tr,tr+.35));place(an,0,0,an==bear?-.5:0,j==0?.5:j==1?-.4:0,Math.max(.01,s));if(an==eagle){const f=Math.sin(lt*14)*.6;eagle.r.wL.rotation.z=f;eagle.r.wR.rotation.z=-f;eagle.position.y=lt*1.2}if(an==wolf){wolf.r.hd.rotation.x=-.5*pr(lt,tr+.2,tr+.5)}if(an==bear){bear.r.hd.rotation.x=-.25}}
  burst.run(lt,{base:(i,a,b,c)=>[(a-.5)*3,1+b*4,(c-.5)*3],rise:4,life:.5,size:.5*Math.max(0,1-Math.abs(lt-tr)*2.5),spread:2.5,blue:j==0});
  FX.flash=Math.max(0,1-Math.abs(lt-tr)/.12);FX.flashC='#fff';FX.lines=lt>tr&&lt<tr+.5?1-pr(lt,tr,tr+.5):0;FX.linesC='rgba(255,255,255,.85)';
  const zc=j==2?[0,4.8,0]:[0,2.8,0];camAt([Math.sin(j*1.3)*3,4.4+(j==2?1:0),15.5-lt*1],zc,44,FX.lines*.12,t)})});
// S3 brother on stage (night)
cap(8.15,11,'Last year, it was my *brother\'s* turn.');
const showOld=()=>{crate.visible=true;crate.position.set(4.5,0,9.8)};
const crowdIdle=(t)=>showCrowd((p,i)=>{p.face('calm');pose(p,{head:[-.08+Math.sin(t*1.3+i)*.04,Math.sin(t*.7+i)*.15,0],aL:[0,0,-.05],aR:[0,0,.05]})});
shot(8,11,(t,lt,k)=>{mode('night');shadowAt(0,-2);torches(t);crowdIdle(t);place(hero,-1.5,0,1.5,Math.PI);showOld();place(old,4.5,1,9.8,Math.PI);
 place(bro,0,1.4,-8,0);bro.face('determined');pose(bro,{aL:[0,0,-.15],aR:[0,0,.15]});place(wolf,-12,0,4,2.2);place(bear,12,0,6,-2.4);
 camAt(mv([2.5,14,21],[1,12.6,15],io(k)),[0,5.4,-8],36)});
// S4 fire lion
cap(11.95,13.4,'FIRE LION','big','#ff8a1a');cap(13.45,15,'The strongest in *100 years.*');
cue(11.55,'boom');cue(11.6,'fire');cue(12.75,'roar');
shot(11,15,(t,lt,k)=>{mode('night');shadowAt(0,-6);torches(t);crowdIdle(t);place(hero,-1.5,0,1.5,Math.PI);
 const e=.6;if(lt<1.35){place(bro,0,1.4,-8,0);bro.face('determined');const r=pr(lt,0,.5);pose(bro,{aL:[-2.6*eo(r),0,-.4*eo(r)],aR:[-2.6*eo(r),0,.4*eo(r)],head:[-.3*r,0,0]});}
 const pk=pr(lt,e,e+.15)*(1-pr(lt,1.3,1.9));pillar.run(t,{base:(i,a,b,c)=>{const th=a*7,r=Math.sqrt(b)*2.6;return[Math.cos(th)*r,1.4,-8+Math.sin(th)*r]},rise:16,life:.8,size:.75,spread:1.4,k:pk,bri:.75});
 fireL.position.set(0,6,-6);fireL.intensity=lt<e?pr(lt,0,e)*3:mix(14,5,pr(lt,e,2))+Math.sin(t*20)*1.2;
 if(lt>1.3){const s=ob(pr(lt,1.3,1.8));const roar=pr(lt,1.75,1.95)*(1-pr(lt,3,3.4));lionAt(t,0,1.4,-9.5,0,{s:Math.max(.01,s),jaw:.7*roar,hx:-.35*roar,k:1+.4*roar});}
 FX.flash=lt>e?Math.max(0,1-(lt-e)/.25):0;FX.flashC='#ffd9a0';const ln=Math.max(pr(lt,e,e+.05)*(1-pr(lt,e+.5,e+.9)),pr(lt,1.75,1.8)*(1-pr(lt,2.6,3)));FX.lines=ln;FX.linesC='rgba(255,240,210,.9)';FX.tint=['rgba(255,90,0,',.18*pr(lt,e,e+.3)];
 const shk=(lt>e&&lt<e+.7?.35:0)+(lt>1.75&&lt<2.7?.3:0);camAt(mv([3.5,9.8,8.5],[2.2,9.2,6],eo(k)),[0,6,-8],44,shk,t)});
// S5 hero admiring
cap(15.1,18,'I wanted to be *just like him.*');
shot(15,18,(t,lt,k)=>{FX.face=1.6;mode('night');shadowAt(0,0);torches(t);crowdIdle(t);place(hero,-1.5,0,1.5,Math.PI);hero.face(lt>.5?'smile':'calm');pose(hero,{head:[-.32,0,0]});
fireL.position.set(-1,7,-4);fireL.intensity=3.5+Math.sin(t*17)*.7;FX.tint=['rgba(255,120,30,',.08];
 camAt(mv([-.6,4.5,-7.4],[-.9,4.7,-5.8],io(k)),[-1.5,5,1.5],38)});
// S6 clock
cap(18.2,20.1,'One year later...');cap(20.2,22.5,'it was *my* turn.');cue(21.0,'bell');
for(let s=0;s<=6;s++)cue(18.3+s*.45,'tick');
shot(18,22.5,(t,lt,k)=>{mode('night');shadowAt(0,-20);torches(t);const m=lt<2.7?59-Math.ceil(2.7-lt)*0+Math.floor(lt/.45)*0:60;const secs=Math.min(60,57+Math.floor(lt/.9));const mins=lt<3?59:60;hM.rotation.z=-(mins/60)*Math.PI*2;hH.rotation.z=-((11+mins/60)/12)*Math.PI*2;
 FX.lines=lt>3&&lt<3.6?1-pr(lt,3,3.6):0;FX.linesC='rgba(255,255,255,.6)';camAt(mv([4,16,-13],[2.5,19.5,-17],io(k)),[0,24,-26.4],34,lt>3&&lt<3.5?.15:0,t)});
// S7 countdown
cap(22.8,23.9,'3','big','#fff');cap(23.95,25.05,'2','big','#fff');cap(25.1,26.4,'1','big','#ff3030');
cue(22.8,'bellS');cue(23.95,'bellS');cue(25.1,'bellS');
const onStage=(t)=>{crowdIdle(t);place(hero,0,1.4,-8,0);lionAt(t,-9,0,-4.5,.7,{k:.8});};
shot(22.5,26.5,(t,lt,k)=>{FX.face=1.4;mode('night');shadowAt(0,-4);torches(t);onStage(t);hero.face('closed');const c=pr(lt,.2,1);pose(hero,{aL:[0,0,-.35*c],aR:[0,0,.35*c],head:[.05]});
 crowd.forEach(p=>p.r.head.rotation.set(-.05,0,0));camAt(mv([.8,9.5,9],[0,7.6,1],io(k)),[0,5.8,-8],38,lt>2.6?.03:0,t)});
// S8 nothing
cap(26.9,28.2,'...');cap(28.5,31,'*Nothing* happened.');cue(26.5,'silence');
shot(26.5,28.3,(t,lt,k)=>{FX.face=1.8;mode('night');shadowAt(0,-4);torches(t);onStage(t);hero.face(lt>1.1?'shock':'closed');pose(hero,{aL:[0,0,-.35],aR:[0,0,.35]});crowd.forEach(p=>p.r.head.rotation.set(-.05,0,0));camAt([0,7.5,.6-lt*.3],[0,5.9,-8],36)});
shot(28.3,31,(t,lt,k)=>{FX.face=1.8;mode('night');shadowAt(0,-6);torches(t);onStage(t);const a=eo(pr(lt,0,.6));hero.face(lt>1.7?'sad':'shock');pose(hero,{aL:[-1.25*a,0,.25*a],aR:[-1.25*a,0,-.25*a],head:[.38*a,0,0]});
 camAt(mv([2,8.8,1.2],[1.6,8.4,.2],k),[0,5.3,-7.6],40)});
// S9 laughing
cap(31.15,33.6,'Everyone *laughed.*');cap(33.85,36,'Even my *brother.*');cue(31.0,'laugh');
shot(31,33.8,(t,lt,k)=>{mode('night');shadowAt(0,2);torches(t);showCrowd((p,i)=>laugh(p,t,i));place(hero,0,1.4,-8,0);hero.face('sad');pose(hero,{head:[.25]});showOld();place(old,4.5,1,9.8,Math.PI);old.face('scared');lionAt(t,-9,0,-4.5,.7,{k:.8});
 FX.haha=1;camAt(mv([2.4,7.4,-10.6],[2.1,7.1,-10],k),[0.5,3.6,6],44)});
shot(33.8,36,(t,lt,k)=>{mode('night');shadowAt(-8,-4);torches(t);place(hero,0,1.4,-8,0);const b=Math.sin(t*14);lionAt(t,-9,0,-4.5,.7,{jaw:.45+b*.25,hx:-.3+b*.12});lion.position.y=Math.abs(b)*.15;
 FX.haha=2;camAt(mv([1.4,6.4,8.6],[.6,6.2,7.2],k),[-7.2,5.4,-2.4],42)});
// S10 old man
cap(36.25,38.5,'Except one *old man.*');cap(38.6,41.5,'He was *terrified.*');[36.6,37.4,38.2,38.9,39.5,40.05,40.6,41.1].forEach(x=>cue(x,'heart'));
shot(36,41.5,(t,lt,k)=>{FX.face=1.2;mode('night');shadowAt(3,6);torches(t);showCrowd((p,i)=>laugh(p,t,i));place(hero,0,1.4,-8,0);lionAt(t,-9,0,-4.5,.7,{k:.8});
 showOld();place(old,4.5,1,9.8,Math.PI+.1);old.face('scared');const tr=Math.sin(t*38)*.025;pose(old,{head:[-.1+tr,tr,tr],aL:[-.2,0,-.1],aR:[-.4,0,.05],torso:[.12,0,0]});
 FX.vig=.75*pr(lt,.5,3);FX.desat=pr(lt,.8,3.2)*.55;FX.haha=lt<2?1:0;const kk=io(pr(lt,0,4.8));camAt(mv([3,8.6,-5],[4.4,6.6,2.6],kk),mv([2.5,4.5,6],[4.5,5.9,9.8],kk),mix(40,34,kk))});
// S11 old man speaks
cap(41.75,43.6,'"Everyone changes at 18..."','quote');cap(43.7,45,'"...unless..."','quote');
shot(41.5,45,(t,lt,k)=>{FX.face=1.6;mode('night');shadowAt(4,8);torches(t,.7);showCrowd((p,i)=>laugh(p,t,i));showOld();place(old,4.5,1,9.8,Math.PI+.1);const talk=[[.25,1.9],[2.2,3.2]].some(([a,b])=>lt>a&&lt<b);old.face(talk?(Math.floor(t*9)%2?'talkA':'talkB'):'scared');const tr=Math.sin(t*41)*.022;pose(old,{head:[-.05+tr,tr,tr],torso:[.12,0,0],aR:[-.4,0,.05]});
 FX.vig=.8;FX.desat=.55;camAt(mv([4.3,6.1,4.2],[4.4,6.0,5.0],k),[4.5,5.85,9.8],34)});
// S12 home: locks the door, cries
const roomOn=(k=1,p=[-8,6.4,-1.6])=>{room.visible=true;roomL.position.set(p[0],p[1],RZ+p[2]);roomL.intensity=7*k;shadowAt(0,RZ)};
cap(45.2,47.4,'That night, I locked myself in my room.');cap(47.45,48.8,'...and *cried.*','cap','#7ac8ff');cue(45.33,'slam');cue(45.95,'lock');
shot(45,46.6,(t,lt,k)=>{FX.face=2.4;mode('night');roomOn(1.3,[3,8,1]);const c=eo(pr(lt,0,.33));door.rotation.y=1.25*(1-c);bolt.position.z=mix(-2.5,-3.05,pr(lt,.9,1));
 place(hero,7.4,0,RZ+5.4,Math.PI/2);const lean=pr(lt,1.05,1.5);hero.face(lt<1?'sad':'cry');
 pose(hero,{aR:lt<1.05?[-1.45*eo(pr(lt,.3,.6)),0,-.15]:[-.2*(1-lean),0,0],aL:[-1.2*eo(pr(lt,.25,.45))*(1-lean),0,.1],torso:[.12*lean,0,0],head:[.4*lean,0,0]});
 FX.vig=.5;FX.desat=.25;camAt(mv([7.2,5.2,RZ-3.4],[7.6,5,RZ-2.4],k),[8.4,4.1,RZ+4.8],40,lt>.3&&lt<.45?.08:0,t)});
shot(46.6,48.8,(t,lt,k)=>{FX.face=.9;mode('night');roomOn(1.2);place(hero,-6.2,0,RZ-1.6,Math.PI/2);hero.face('cry');const sob=Math.abs(Math.sin(t*9));
 pose(hero,{lL:[-1.5,0,.05],lR:[-1.5,0,-.05],torso:[.3+sob*.04,0,Math.sin(t*18)*.02],head:[.3,0,0],aL:[-1.1,0,.18],aR:[-1.1,0,-.18],y:sob*.03});
 const e1=wp(hero.r.head,-.37,.6,.9),e2=wp(hero.r.head,.37,.6,.9);tears.run(t,{base:(i,a)=>i%2?e1:e2,rise:-3,life:.55,size:.1,spread:.05,blue:true,bri:.8});
 FX.vig=.7;FX.desat=.3;camAt(mv([.4,3.5,RZ-.4],[-.6,3.6,RZ-.9],io(k)),[-5.8,4.1,RZ-1.6],40)});
// S13 training montage
cap(48.9,51.2,'But every day, I *trained.*');cap(51.3,53.4,'Just to use my *hands.*');cue(48.8,'train');
const strain=(t,amp=1)=>{const s=Math.sin(t*46)*.035*amp;pose(hero,{aL:[-1.52+s,0,.1],aR:[-1.52-s,0,-.1],torso:[.06,0,s*.5],head:[-.05+s*.4,0,0],lL:[.15,0,-.12],lR:[-.15,0,.12]})};
shot(48.8,50.3,(t,lt,k)=>{FX.face=1.4;mode('night');roomOn(1.1);place(hero,5.6,0,RZ-1.6,Math.PI);hero.face('determined');strain(t);
 FX.vig=.4;camAt(mv([2.6,4.6,RZ-8.3],[2.9,4.6,RZ-7.8],k),[5.5,4.2,RZ-1.6],40,.02,t)});
shot(50.3,51.8,(t,lt,k)=>{FX.face=1.2;mode('dusk');shadowAt(8,4);torches(t,.6);place(can,8,0,2.5);place(hero,8,0,6.5,Math.PI);hero.face(lt<1?'determined':'sad');strain(t,1.4);if(lt>1)pose(hero,{aL:[-.4,0,0],aR:[-.4,0,0],head:[.35,0,0],torso:[.15,0,0]});
 camAt(mv([20.6,2.8,4.9],[19.8,2.9,4.7],k),[8,3.4,4.7],50)});
shot(51.8,53.4,(t,lt,k)=>{FX.face=1.5;mode('night');roomOn(1.1);place(hero,5.6,0,RZ-1.6,Math.PI);const sp=pr(lt,.55,.7)*(1-pr(lt,.95,1.2));hero.face(sp>0?'shock':lt>1.2?'sad':'determined');strain(t,1.6);
 const h1=wp(hero.r.aL,0,-1.9,0),h2=wp(hero.r.aR,0,-1.9,0);if(sp>0){magic.run(t,{base:(i,a)=>i%2?h1:h2,rise:.6,life:.3,size:.16*sp,spread:.5,blue:true,k:.5});handG.visible=handG2.visible=true;handG.position.fromArray(h1);handG2.position.fromArray(h2);handG.scale.setScalar(1.4*sp*(.7+.3*Math.sin(t*60)));handG2.scale.copy(handG.scale)}
 FX.vig=.45;camAt(mv([3.3,5.0,RZ-7.9],[3.5,4.95,RZ-7.4],k),[5.5,4.2,RZ-1.8],40,.015,t)});
// S14 one day: the trash can becomes a football
cap(53.5,54.6,'Then one day...');cue(53.6,'think');cue(53.9,'charge');cue(54.6,'magic');[55.17,55.95,56.5].forEach(x=>cue(x,'bounce'));
const CX=3,CZ=1,ballAt=(lt)=>{const u=lt-1.22;if(u<0)return;const s=ob(pr(u,0,.22));place(ball,CX,.75+Math.abs(Math.sin(u*6))*1.3*Math.exp(-u*1.2),CZ,0,Math.max(.01,s));ball.b.rotation.set(u*4,u*2,0)};
shot(53.4,55.3,(t,lt,k)=>{FX.face=1.1;mode('night');shadowAt(8,4);torches(t,.7);place(hero,8,0,6.5,-2.404);const up=eo(pr(lt,.5,.75));hero.face('determined');pose(hero,{aR:[-1.05*up,0,0],head:[.12,0,0]});
 const h=wp(hero.r.aR,0,-1.9,0),ch=pr(lt,.65,1.2);if(lt<1.22){place(can,CX,0,CZ,0,1+Math.sin(t*50)*.03*ch)}else{ballAt(lt);burst.run(lt,{base:(i,a,b,c)=>[CX+(a-.5)*1.5,.6+b*2,CZ+(c-.5)*1.5],rise:2.5,life:.5,size:.35*Math.max(0,1-(lt-1.22)*2.5),spread:2,blue:true})}
 if(ch>0&&lt<1.22){handG.visible=true;handG.position.fromArray(h);handG.scale.setScalar(.6+ch*2.4+Math.sin(t*40)*.2);magic.run(t,{base:(i,a,b,c)=>[mix(h[0],CX,a),mix(h[1],1.2,a)+(b-.5)*.2,mix(h[2],CZ,a)],rise:0,life:.25,size:.22,spread:.12,blue:true,k:pr(lt,.85,.95)})}
 FX.flash=lt>1.2?Math.max(0,1-(lt-1.2)/.25):0;FX.flashC='#c8f4ff';FX.lines=lt>1.2&&lt<1.7?1-pr(lt,1.2,1.7):0;FX.linesC='rgba(200,245,255,.85)';FX.tint=['rgba(60,200,255,',.1*ch];
 camAt(mv([9.6,7.2,16.5],[9.8,6.9,15.6],io(k)),[5.6,3.6,3],40,lt>1.2&&lt<1.5?.12:0,t);
 const b=pr(lt,.08,.3)*(1-pr(lt,1.12,1.22));if(b>0){cam.updateMatrixWorld();const p=V3.set(6.9,7.1,6.0).project(cam),px=(p.x+1)/2*W,py=(1-p.y)/2*H,q=V3.set(8.2,6,6.5).project(cam);FX.bub=[px,py,ob(b),(q.x+1)/2*W,(1-q.y)/2*H]}});
shot(55.3,60,(t,lt,k)=>{FX.face=1.7;mode('night');shadowAt(8,4);torches(t,.7);place(hero,8,0,6.5,Math.PI);ballAt(lt+1.88);hero.face(lt<.55?'shock':'smile');const dn=eo(pr(lt,2.2,3.2));pose(hero,{aL:[-1.25*(1-dn)-.15*dn,0,.28*(1-dn)],aR:[-1.25*(1-dn)-.15*dn,0,-.28*(1-dn)],head:[.3-.15*dn,-.5*dn,0]});
 const h1=wp(hero.r.aL,0,-1.9,0),h2=wp(hero.r.aR,0,-1.9,0),g=.9+.25*Math.sin(t*9);handG.visible=handG2.visible=true;handG.position.fromArray(h1);handG2.position.fromArray(h2);handG.scale.setScalar(g);handG2.scale.setScalar(g);
 magic.run(t,{base:(i,a)=>i%2?h1:h2,rise:1,life:.6,size:.12,spread:.6,blue:true,k:.6});FX.tint=['rgba(60,200,255,',.06];
 const k1=io(pr(lt,0,1.7)),k2=io(pr(lt,1.9,4.6));camAt(mv(mv([6.4,5.5,-.6],[6.8,5.3,.4],k1),[1.6,8.2,-9],k2),mv([8,4.3,6.5],[5.4,2.6,4],k2),40);FX.fade=pr(lt,3.9,4.7)});
// ================= PART 2 =================
if(EP==2){sh.length=0;CAPS.length=0;CUES.length=0;
const FZ=-200,stone=toon(0x4a4652),wood=toon(0x3a2618),dk=toon(0x0b1410),dk2=toon(0x10201a);
const gate=new T.Group();gate.position.set(0,0,FZ);sc.add(gate);
gate.add(bx(30,9,1.6,stone,-18,4.5,0,.1),bx(30,9,1.6,stone,18,4.5,0,.1),bx(6.4,1.4,1.8,stone,0,8.7,0,.08));
[-5,5].forEach(x=>{gate.add(bx(4,13,4,stone,x,6.5,0,.12));const r=cone(3.2,4,toon(0x2a1e26));r.position.set(x,15,0);gate.add(r);[1.4,-1.4].forEach(z=>{const g=glow(0xffa050,5);g.position.set(x,10,z*1.6);gate.add(g)})});
const dL=new T.Group(),dR=new T.Group();dL.position.set(-3,0,0);dR.position.set(3,0,0);dL.add(bx(3,7.9,.5,wood,1.5,3.95,0,.06));dR.add(bx(3,7.9,.5,wood,-1.5,3.95,0,.06));
[dL,dR].forEach((d,j)=>{for(let k=0;k<3;k++)d.add(bx(3.02,.3,.62,toon(0x22160e),j?-1.5:1.5,1.4+k*2.6,0,.03))});gate.add(dL,dR);
const forest=new T.Group();sc.add(forest);
for(let i=0;i<120;i++){const x=(hash(i*1.7)-.5)*100,z=FZ-7-hash(i*2.9)*80;if(Math.abs(x)<7.5&&z>FZ-52)continue;const g=new T.Group(),s=.8+hash(i*5.1)*.9;g.position.set(x,0,z);g.add(bx(1,6*s,1,dk,0,3*s,0,.06));
 [[4.5,3.2,5],[7.5,2.4,4.4],[10,1.6,3.6]].forEach(([y,r,h])=>{const c=cone(r*s,h*s,dk2);c.position.y=y*s;g.add(c)});g.rotation.y=hash(i)*3;forest.add(g)}
const eyes=new T.Group();sc.add(eyes);const EYE=[];
for(let i=0;i<20;i++){const x=(hash(i*3.3)-.5)*36,z=FZ-16-hash(i*4.4)*30,y=1.6+hash(i*6.1)*5.5;const g=new T.Group();g.position.set(x,y,z);
 [-.35,.35].forEach(dx=>{const e=new T.Mesh(BG,basic(0xff2a18));e.scale.set(.34,.15,.05);e.position.x=dx;g.add(e);const gl=glow(0xff1010,1.2);gl.position.x=dx;g.add(gl)});g.rotation.y=-x*.02;eyes.add(g);EYE.push(g)}
const openEyes=(n,t)=>{eyes.visible=true;EYE.forEach((e,i)=>{const o=cl(0,1,n-i),bl=Math.sin(t*1.7+i*2.3)>.97?.1:1;e.scale.set(1,Math.max(.01,o*bl),1)})};
const camp=new Fire(90),mobF=new Fire(220);sc.add(camp.m,mobF.m);window.EXF=[camp,mobF];
const cyanL=new T.PointLight(0x50d8ff,0,40,1.2);sc.add(cyanL);
hero.r.ge.children.forEach(g=>g.material.color.setHex(0x60e0ff));
const hood=add(person({top:0x2c2a3a,pants:0x1c1c26,hair:0x2c2a3a,hs:'hood',eye:'#40d0ff',exprs:['calm','determined']}));
const campG=add((()=>{const g=new T.Group(),l=toon(0x3a2416),a=bx(.5,.5,2.4,l,0,.25,0,.04),b=bx(.5,.5,2.4,l,0,.25,0,.04);a.rotation.y=.6;b.rotation.y=-.6;g.add(a,b);return g})());
const CF=[12,11.8];
const fireAt=(t,x,z,k=1)=>{place(campG,x,0,z);camp.run(t,{base:(i,a,b)=>[x+(a-.5)*.9,.4,z+(b-.5)*.9],rise:2.2,life:.6,size:.42*k,spread:.25});fireL.position.set(x,2.5,z);fireL.intensity=(5+Math.sin(t*17)*.8+Math.sin(t*31)*.5)*k};
const oldSit=()=>{crate.visible=true;crate.position.set(12.6,0,14.4);place(old,12.6,0,14.4,-2.29);pose(old,{y:-.95,lL:[-1.35,0,.1],lR:[-1.35,0,-.1],aL:[-.5,0,.1],aR:[-.6,0,-.05],torso:[.15,0,0]})};
const tors=[];const crowdAt=(t,f,o={})=>{tors.length=0;crowd.forEach((p,i)=>{const[x,z,ry]=f(p,i,crowd.length);place(p,x,0,z,ry);p.face(o.face||'angry');const b=Math.sin(t*(7+hash(i)*4)+i*2);
 if(i===o.sp)return;if(i%3==0){pose(p,{aR:[-2.7,0,-.1],aL:[-.3,0,.2],head:[-.15,0,0]});tors.push(wp(p.r.aR,0,-2.2,0))}else if(o.shout)pose(p,{aR:[-2.2-b*.4,0,-.2],aL:[-.4,0,.2],head:[-.2+b*.05,0,0],y:Math.max(0,b)*.12});else pose(p,{aL:[0,0,-.05],aR:[0,0,.05]})});
 if(tors.length)mobF.run(t,{base:(i,a,b)=>{const q=tors[i%tors.length];return[q[0]+(a-.5)*.3,q[1],q[2]+(b-.5)*.3]},rise:1.6,life:.55,size:.36,spread:.22})};
const ring=(cx,cz,r,gap)=>(p,i,n)=>{const a=gap+(i/(n-1))*(Math.PI*2-2*gap),rr=r+(i%3)*1.4;return[cx+Math.sin(a)*rr,cz+Math.cos(a)*rr,a+Math.PI]};
const MI=Math.round((crowd.length-1)/6)*3,STS=['short','long','bun','hat','mohawk','short','long'];
let WI=crowd.findIndex((p,i)=>['long','bun'].includes(STS[(p.userData.i*7)%7])&&i%3==0&&i!=MI);if(WI<0)WI=crowd.findIndex((p,i)=>['long','bun'].includes(STS[(p.userData.i*7)%7])&&i!=MI);if(WI<0)WI=MI+4;
const faceCam=(p,d,side,y=5)=>{const ry=p.rotation.y,x=p.position.x,z=p.position.z,f=[Math.sin(ry),Math.cos(ry)];return[[x+f[0]*d+f[1]*side,y,z+f[1]*d-f[0]*side],[x,4.85,z]]};
const eve=(t)=>{mode('dusk');shadowAt(0,4);torches(t,.6);fireL.position.set(0,7,4);fireL.intensity=5};
const woods=(t)=>{mode('forest');shadowAt(0,FZ-12);forest.visible=gate.visible=true;fireL.position.set(0,9,FZ-1);fireL.intensity=6};
const hands2=(t,g,k=.6)=>{const h1=wp(hero.r.aL,0,-1.9,0),h2=wp(hero.r.aR,0,-1.9,0);handG.visible=handG2.visible=true;handG.position.fromArray(h1);handG2.position.fromArray(h2);handG.scale.setScalar(g);handG2.scale.setScalar(g);magic.run(t,{base:(i,a)=>i%2?h1:h2,rise:1.1,life:.6,size:.13,spread:.6,blue:true,k})};
PRE=()=>{forest.visible=gate.visible=eyes.visible=false;cyanL.intensity=0;dL.rotation.y=dR.rotation.y=0;crate.rotation.set(0,0,0)};
// --- previously (sepia)
cap(.15,1.7,'Previously...','quote');cap(1.8,3.6,"I *didn't* change.");cap(3.7,5.5,"But I *wasn't nothing.*",'cap','#7ae8ff');cue(5.45,'flash');
shot(0,1.7,(t,lt,k)=>{FX.sepia=.8;mode('night');shadowAt(0,0);torches(t);showCrowd((p,i)=>laugh(p,t,i));place(hero,0,1.4,-8,0);hero.face('sad');pose(hero,{head:[.25]});lionAt(t,-9,0,-4.5,.7,{k:.8});FX.vig=.5;camAt(mv([4,13,24],[3,12,20],k),[0,4,-4],44)});
shot(1.7,3.6,(t,lt,k)=>{FX.sepia=.8;FX.face=1.6;mode('night');shadowAt(0,-6);torches(t);showCrowd((p,i)=>laugh(p,t,i));place(hero,0,1.4,-8,0);hero.face('sad');pose(hero,{aL:[-1.25,0,.25],aR:[-1.25,0,-.25],head:[.38,0,0]});FX.haha=1;camAt(mv([2,8.8,1.2],[1.6,8.4,.2],k),[0,5.3,-7.6],40)});
shot(3.6,5.6,(t,lt,k)=>{FX.sepia=.5;FX.face=1.7;mode('night');shadowAt(8,4);torches(t,.7);place(hero,8,0,6.5,Math.PI);place(ball,3,.75,1,0);hero.face('smile');pose(hero,{aL:[-1.25,0,.28],aR:[-1.25,0,-.28],head:[.3,0,0]});hands2(t,1);camAt(mv([6.4,5.5,-.6],[6.8,5.3,.4],k),[8,4.3,6.5],40);FX.flash=pr(lt,1.75,2);FX.flashC='#fff'});
// --- that night: the old man by the fire
cap(5.8,8.7,'That night, I went to see the *old man.*');cap(9,11,'"I knew this day would come."','quote');
shot(5.6,8.8,(t,lt,k)=>{FX.flash=1-pr(lt,0,.35);FX.flashC='#fff';FX.face=1;mode('night');shadowAt(10,10);torches(t,.5);fireAt(t,...CF);oldSit();old.face('calm');const w=pr(lt,0,3),hp=mv([5,0,5.5],[9.4,0,11.6],w);place(hero,hp[0],0,hp[2],.852);if(w<1)walk(hero,t);hero.face('sad');FX.vig=.4;camAt(mv([-6,8.5,22],[-3,7.5,20],io(k)),[8,3,10],44)});
shot(8.8,11,(t,lt,k)=>{FX.face=.9;mode('night');shadowAt(12,14);fireAt(t,...CF);oldSit();place(hero,9.4,0,11.6,.852);hero.face('sad');const talk=lt>.2&&lt<2;old.face(talk?(Math.floor(t*9)%2?'tellA':'tellB'):'calm');pose(old,{head:[-.12,0,0]});FX.vig=.6;FX.tint=['rgba(255,120,40,',.08];camAt(mv([9.3,5.4,6.8],[9.6,5.2,7.5],k),[12.6,3.9,14.4],32)});
// --- the legend (sepia)
cap(11.1,13.7,'"A hundred years ago, there was *one like you.*"','quote');cap(13.9,16.3,'"He could change *anything.*"','quote');cap(16.5,18.5,'"People were *afraid* of him."','quote');cap(18.7,20.9,'"So they drove him into the *forest.*"','quote');
cue(14.9,'magic');cue(11,'flash');
shot(11,13.8,(t,lt,k)=>{FX.sepia=.85;FX.flash=1-pr(lt,0,.3);FX.flashC='#fff';mode('dusk');shadowAt(0,4);torches(t,.5);showCrowd((p,i)=>{p.face('calm');pose(p,{head:[0,Math.sin(i)*.3,0]})});const hp=mv([-8,0,-2],[-2,0,-2],k);place(hood,hp[0],0,hp[2],Math.PI/2);walk(hood,t,.7);camAt(mv([7,4.8,-3],[6,4.8,-2.6],k),[hp[0],4,hp[2]],36)});
shot(13.8,16.4,(t,lt,k)=>{FX.sepia=.7;FX.face=1.2;mode('dusk');shadowAt(0,0);torches(t,.5);place(hood,0,0,4,Math.PI);hood.face('determined');const up=eo(pr(lt,.2,.5)),T0=1.1;pose(hood,{aR:[-1.5*up,0,0]});
 if(lt<T0){crate.visible=true;crate.position.set(0,0,-1)}else{const s=ob(pr(lt,T0,T0+.3));place(eagle,0,(lt-T0)*2.4,-1,0,Math.max(.01,s));const f=Math.sin(lt*14)*.6;eagle.r.wL.rotation.z=f;eagle.r.wR.rotation.z=-f;burst.run(lt,{base:(i,a,b,c)=>[(a-.5)*1.5,.6+b*2,-1+(c-.5)*1.5],rise:2.5,life:.5,size:.35*Math.max(0,1-(lt-T0)*2.5),spread:2,blue:true})}
 const h=wp(hood.r.aR,0,-1.9,0);if(lt>.4&&lt<T0)magic.run(t,{base:(i,a,b)=>[mix(h[0],0,a),mix(h[1],.8,a)+(b-.5)*.2,mix(h[2],-1,a)],rise:0,life:.25,size:.2,spread:.12,blue:true,k:pr(lt,.5,.6)});
 FX.flash=lt>T0?Math.max(0,1-(lt-T0)/.25):0;FX.flashC='#fff';camAt(mv([14,5.5,-1],[13,5.8,-.5],k),[0,3.2,1.5],40,lt>T0&&lt<T0+.3?.1:0,t)});
shot(16.4,18.6,(t,lt,k)=>{FX.sepia=.8;mode('dusk');shadowAt(0,4);torches(t,.6);showCrowd((p,i)=>{p.face('shock');const b=eo(pr(lt,0,.5+hash(i)*.4));pose(p,{torso:[-.25*b,0,0],aL:[-1.2*b,0,.3],aR:[-1.2*b,0,-.3],head:[-.1,0,0]});p.position.z+=b*.8});place(hood,0,1.4,-8,0);pose(hood,{aR:[-.6,0,0],aL:[-.6,0,0]});const hg=wp(hood.r.aR,0,-1.9,0);handG.visible=true;handG.position.fromArray(hg);handG.scale.setScalar(1.3);FX.vig=.5;camAt(mv([5,10.5,-15],[4.6,10,-14],k),[0,3,5],42)});
shot(18.6,21,(t,lt,k)=>{FX.sepia=.8;mode('dusk');shadowAt(0,FZ);forest.visible=gate.visible=true;dL.rotation.y=1.3;dR.rotation.y=-1.3;crowdAt(t,(p,i)=>[(i%12-5.5)*2.2+(hash(i)-.5),FZ+12+Math.floor(i/12)*2.4,Math.PI]);fireL.position.set(0,6,FZ+14);fireL.intensity=6;const hp=mv([0,0,FZ+6],[0,0,FZ-10],k);place(hood,hp[0],0,hp[2],Math.PI);walk(hood,t,.6);camAt(mv([3,5,FZ-22],[2.4,4.8,FZ-19],k),[0,4.5,FZ+3],40)});
// --- back to the fire
cap(21.1,23.5,'"They fear what they *don\'t understand.*"','quote');cue(21,'flash');
shot(21,23.6,(t,lt,k)=>{FX.flash=1-pr(lt,0,.3);FX.flashC='#fff';FX.face=.9;mode('night');shadowAt(12,14);fireAt(t,...CF);oldSit();place(hero,9.4,0,11.6,.852);hero.face('sad');const talk=lt>.1&&lt<2.4;old.face(talk?(Math.floor(t*8)%2?'tellA':'tellB'):'calm');pose(old,{head:[-.12,.1,0]});FX.vig=.75;FX.tint=['rgba(255,120,40,',.08];camAt(mv([9.4,5.3,7.2],[10,5,8.4],io(k)),[12.6,3.95,14.4],30)});
// --- the next evening: the town turns on him
cap(23.7,25.3,'The next evening...');cap(25.5,27.1,'"He *didn\'t* change!"','quote','#ff5a4a');cap(27.3,28.9,'"He\'s *not one of us.*"','quote','#ff5a4a');cap(29.1,30.9,'"He doesn\'t *belong here!*"','quote','#ff5a4a');
cap(31.1,32.8,'Even my *brother...*');cap(32.9,34.5,'...looked away.');cue(29.05,'boom');
const R0=ring(0,4,7,.55);
shot(23.6,25.4,(t,lt,k)=>{eve(t);crowdAt(t,R0);place(hero,0,0,4,0);hero.face('sad');pose(hero,{head:[.2,0,0]});camAt(mv([0,20,26],[0,16,21],io(k)),[0,2,2],40)});
shot(25.4,27.2,(t,lt,k)=>{FX.face=1.6;eve(t);crowdAt(t,R0,{shout:1,sp:MI});place(hero,0,0,4,0);const p=crowd[MI],b=Math.sin(t*16);p.face('angry');pose(p,{aR:[-1.55,0,-.1],aL:[-.2,0,.2],head:[-.05+b*.04,0,0],torso:[.1,0,0]});const[cp,cl2]=faceCam(p,6.6-k*.6,1.3);camAt(cp,cl2,36,.04,t)});
shot(27.2,29,(t,lt,k)=>{FX.face=1.6;eve(t);crowdAt(t,R0,{shout:1,sp:WI});place(hero,0,0,4,0);const p=crowd[WI];p.face('angry');pose(p,{aL:[-1.3,0,-.75],aR:[-1.3,0,.75],head:[-.12,0,.08]});const[cp,cl2]=faceCam(p,6.4-k*.5,1.2);camAt(cp,cl2,36)});
shot(29,31,(t,lt,k)=>{FX.face=1.8;eve(t);fireL.intensity=6;crowdAt(t,R0,{shout:1});place(hero,0,0,4,0);hero.face('cry');pose(hero,{head:[.25,0,0],aL:[0,0,-.1],aR:[0,0,.1]});FX.vig=.6;FX.lines=1-pr(lt,0,.6);FX.linesC='rgba(255,255,255,.7)';camAt(mv([.6,2.2,9.2],[.4,2.6,8.4],k),[0,5.4,3],46,.06,t)});
shot(31,34.6,(t,lt,k)=>{FX.face=1.5;eve(t);crowdAt(t,R0);const tu=eo(pr(lt,2,2.8));place(bro,-3.2,0,-.8,.588+tu*2.2);bro.face('sad');pose(bro,{head:[.15+.1*tu,0,0],aL:[0,0,-.05],aR:[0,0,.05]});FX.vig=.55;FX.desat=.2;const f=[Math.sin(.588),Math.cos(.588)];camAt([-3.2+f[0]*6.6+f[1]*1.2,5.2,-.8+f[1]*6.6-f[0]*1.2],[-3.2,4.7,-.8],36)});
// --- driven out, the dark forest
cap(34.7,37.3,'They drove me *out of town.*');cap(37.5,39.9,'Into the *dark forest.*');cap(40.1,42.5,'Where the *monsters* live.','cap','#ff3a2a');
cue(38.25,'slam');cue(42.8,'rumble');cue(44,'roar');cue(45.15,'thud');cue(47.9,'think');[40.3,40.9,41.5].forEach(x=>cue(x,'heart'));
shot(34.6,37.4,(t,lt,k)=>{FX.face=1.3;mode('night');shadowAt(0,FZ);forest.visible=gate.visible=true;dL.rotation.y=1.3;dR.rotation.y=-1.3;const s=k*5;crowdAt(t,(p,i)=>[(i%9-4)*2.1+(hash(i)-.5),FZ+14+Math.floor(i/9)*2.2-s,Math.PI],{shout:1});place(hero,0,0,FZ+9-s,0);walk(hero,-t,.5);hero.face('sad');fireL.position.set(0,7,FZ+14-s);fireL.intensity=7;camAt(mv([22,8,FZ+3],[20,7.5,FZ+4],k),[0,3.5,FZ+7-s*.6],40)});
const HZ=FZ-6;
shot(37.4,40,(t,lt,k)=>{FX.face=1.8;woods(t);const c=eo(pr(lt,.15,.85));dL.rotation.y=1.3*(1-c);dR.rotation.y=-1.3*(1-c);const tu=io(pr(lt,1.1,1.7));place(hero,0,0,HZ+2.5-tu*2.5,tu*Math.PI);if(tu<.01)walk(hero,-t,.5);hero.face(tu>.5?'shock':'sad');FX.vig=.6;camAt(mv([1.2,5,HZ-12],[.9,5.1,HZ-10.5],k),[0,4.2,HZ+.5],40,lt>.85&&lt<1.05?.1:0,t)});
shot(40,42.6,(t,lt,k)=>{FX.face=1;woods(t);place(hero,0,0,HZ,Math.PI);hero.face('shock');openEyes(lt*8,t);FX.vig=.7;camAt(mv([-1.5,11,FZ+.6],[-1.3,10.7,FZ+.3],k),[1,1,FZ-30],50)});
const monAt=(t,z)=>{place(mon,1.5,0,z,0,.32);mon.wisp.run(t,{base:(i,a,b,c)=>[(a-.5)*18,b*30,(c-.5)*6],rise:6,life:2,size:1.4,spread:2})};
shot(42.6,45,(t,lt,k)=>{FX.face=.9;woods(t);place(hero,0,0,HZ-lt*.3,Math.PI);hero.face('shock');pose(hero,{aL:[-.6,0,.3],aR:[-.6,0,-.3],torso:[-.1,0,0]});openEyes(20,t);monAt(t,FZ-46+k*8);FX.vig=.7;camAt(mv([-1.5,11,FZ+.6],[-1.3,10.6,FZ+.2],k),[1.2,1,FZ-32],50,.03+.08*pr(lt,1.3,1.5)*(1-pr(lt,2,2.4)),t)});
shot(45,47,(t,lt,k)=>{FX.face=1.4;woods(t);const f=eo(pr(lt,0,.4));place(hero,0,0,HZ+f*.6,Math.PI);hero.face('shock');pose(hero,{y:-1*f,lL:[-1.4*f,0,.15*f],lR:[-1.3*f,0,-.15*f],torso:[-.35*f,0,0],aL:[.5*f,0,.5*f],aR:[.5*f,0,-.5*f],head:[-.2*f,0,0]});redL.intensity=1.4;redL.position.set(0,20,FZ-80);openEyes(20,t);FX.vig=.8;FX.tint=['rgba(255,20,20,',.08];camAt(mv([.6,3.6,HZ-8.6],[.5,3.4,HZ-7.8],k),[0,2.8,HZ+.4],40,.03,t)});
shot(47,49.5,(t,lt,k)=>{FX.face=1.4;woods(t);place(hero,0,0,HZ+.6,Math.PI);hero.face(lt<1.2?'shock':'determined');const up=eo(pr(lt,.1,.6));pose(hero,{y:-1,lL:[-1.4,0,.15],lR:[-1.3,0,-.15],torso:[-.2,0,0],aL:[.5,0,.5],aR:[-1.7*up,0,-.1],head:[.25*up,0,0]});
 const h=wp(hero.r.aR,0,-1.9,0),g=pr(lt,.8,1.8);handG.visible=true;handG.position.fromArray(h);handG.scale.setScalar(.2+g*1.6*(.85+.15*Math.sin(t*30)));magic.run(t,{base:()=>h,rise:.8,life:.5,size:.12*g,spread:.5,blue:true,k:g});cyanL.position.fromArray(h);cyanL.intensity=4*g;FX.vig=.75;camAt(mv([2,3.8,HZ-7.4],[1.7,3.7,HZ-6.8],k),[h[0]*.5,3,HZ-.4],40)});
// --- the stand
cap(49.8,52.5,"Let's see what I can *change.*",'cap','#7ae8ff');cue(53.2,'roar');cue(55.4,'riser');cue(58.2,'impact');
shot(49.5,52.6,(t,lt,k)=>{FX.face=1.8;woods(t);const s=eo(pr(lt,0,.7)),u=1-s;place(hero,0,0,HZ+.6-s*.6,Math.PI);hero.face('determined');pose(hero,{y:-u,lL:[-1.4*u,0,.15*u],lR:[-1.3*u,0,-.15*u],torso:[-.2*u,0,0],aL:[-.35*s,0,.3],aR:[-.35*s,0,-.3]});
 hands2(t,1.1+.2*Math.sin(t*9),.8);cyanL.position.set(0,2.5,HZ-2.5);cyanL.intensity=5;hero.r.ge.visible=lt>1.6;hero.r.ge.children.forEach(g=>g.scale.setScalar(.7*pr(lt,1.6,2)));FX.vig=.7;camAt(mv([.5,5,HZ-10.5],[.3,4.9,HZ-8.6],io(k)),[0,4.5,HZ],38)});
shot(52.6,60,(t,lt,k)=>{woods(t);place(hero,0,0,HZ,Math.PI);hero.face('determined');const up=eo(pr(lt,.3,.9));pose(hero,{aR:[-1.55*up,0,0],aL:[-.3,0,.3],lL:[.15,0,-.1],lR:[-.15,0,.1]});openEyes(20,t);monAt(t,FZ-38);
 hero.r.ge.visible=true;hero.r.ge.children.forEach(g=>g.scale.setScalar(.7));const ch=pr(lt,.8,5.4),h=wp(hero.r.aR,0,-1.9,0);handG.visible=true;handG.position.fromArray(h);handG.scale.setScalar(.8+ch*4+Math.sin(t*40)*.3*ch);
 magic.run(t,{base:(i,a,b,c)=>{const r=.6+(1-((t*1.4+a)%1))*4,th=a*20+t*3;return[h[0]+Math.cos(th)*r,h[1]+Math.sin(th*1.3)*r*.6,h[2]+Math.sin(th)*r]},rise:0,life:.3,size:.18,spread:.1,blue:true,k:ch});
 cyanL.position.fromArray(h);cyanL.intensity=3+ch*14;FX.tint=['rgba(60,200,255,',.12*ch];
 if(lt<2.6)camAt(mv([-1.5,11,FZ+.6],[-1.2,10.4,FZ],pr(lt,0,2.6)),[1.2,1,FZ-30],50,.02,t);else{const q=io(pr(lt,2.6,5.6));camAt(mv([1.8,3.8,HZ-9],[.8,4.4,HZ-6.6],q),[0,4.6,HZ],40,.02+.08*ch,t)}
 FX.flash=lt<5.6?pr(lt,5.2,5.6):1-pr(lt,5.6,5.95);FX.flashC='#d8f6ff';FX.fade=pr(lt,5.6,5.95)});
}
// ================= overlay =================
const out=document.createElement('canvas');out.width=W;out.height=H;document.body.append(out);out.style.height='100vh';const X=out.getContext('2d');
const hahaP=[[160,560],[880,470],[140,900],[930,880],[200,1120],[880,1150]];
function lines(t,k,col){if(k<=0)return;const f=Math.floor(t*15);X.save();X.globalAlpha=Math.min(1,k);X.fillStyle=col;const cx=W/2,cy=H*.45;for(let i=0;i<110;i++){const a=hash(i*3.3+f*.17)*Math.PI*2,r0=380+hash(i+f)*260,w=.006+hash(i*7+f)*.012;X.beginPath();X.moveTo(cx+Math.cos(a)*r0,cy+Math.sin(a)*r0);X.lineTo(cx+Math.cos(a-w)*2000,cy+Math.sin(a-w)*2000);X.lineTo(cx+Math.cos(a+w)*2000,cy+Math.sin(a+w)*2000);X.fill()}X.restore()}
function words(t,c){const st=c[3],txt=c[2],a=c[0];X.save();X.textAlign='left';X.textBaseline='middle';
 if(st=='big'){const k=pr(t,a,a+.18),s=ob(k)*(1+.04*Math.sin(t*40)*(1-pr(t,a,a+.6)));const fs=txt.length>3?190:340;X.font=`800 ${fs}px ID`;X.translate(W/2+(Math.random?0:0),H*.43);X.scale(s,s);X.textAlign='center';X.lineWidth=fs*.11;X.strokeStyle='#000';X.lineJoin='round';X.strokeText(txt,0,0);X.fillStyle=c[4]||'#fff';X.fillText(txt,0,0);X.restore();return}
 const fs=st=='quote'?70:76;X.font=`800 ${fs}px ID`;const ws=txt.split(' ').map(w=>({hi:/\*/.test(w),s:w.replace(/\*/g,'')}));const sp=X.measureText(' ').width;let lns=[[]],lw=0;ws.forEach(w=>{w.w=X.measureText(w.s).width;if(lw+w.w>840&&lns[lns.length-1].length){lns.push([]);lw=0}lns[lns.length-1].push(w);lw+=w.w+sp});
 const y0=1330-(lns.length-1)*fs*.6;let n=0;lns.forEach((l,li)=>{const tw=l.reduce((s,w)=>s+w.w,0)+sp*(l.length-1);let x=W/2-tw/2;l.forEach(w=>{const k=pr(t,a+n*.06,a+n*.06+.14),s=.6+.4*ob(k);if(k>0){X.save();X.translate(x+w.w/2,y0+li*fs*1.18);X.scale(s,s);X.globalAlpha=Math.min(1,k*2);X.lineWidth=15;X.lineJoin='round';X.strokeStyle='#000';X.strokeText(w.s,-w.w/2,0);X.fillStyle=w.hi?(c[4]||'#ffb020'):(st=='quote'?'#f4efe2':'#fff');X.fillText(w.s,-w.w/2,0);X.restore()}x+=w.w+sp;n++})});X.restore()}
function overlay(t){
 if(FX.tint){X.fillStyle=FX.tint[0]+FX.tint[1]+')';X.fillRect(0,0,W,H)}
 if(FX.desat){X.save();X.globalCompositeOperation='saturation';X.fillStyle=`rgba(128,128,128,${FX.desat})`;X.fillRect(0,0,W,H);X.restore();X.fillStyle=`rgba(20,30,60,${FX.desat*.25})`;X.fillRect(0,0,W,H)}
 if(FX.sepia){X.save();X.globalCompositeOperation='color';X.fillStyle=`rgba(170,125,70,${FX.sepia})`;X.fillRect(0,0,W,H);X.restore();const f=Math.floor(t*24);X.fillStyle='rgba(255,236,200,.09)';for(let i=0;i<260;i++)X.fillRect(hash(i+f*.37)*W,hash(i*3+f)*H,3,3);X.fillStyle='rgba(30,20,10,.25)';for(let i=0;i<3;i++)if(hash(i+f)>.5)X.fillRect(hash(i*7+f)*W,0,2,H)}
 const vg=X.createRadialGradient(W/2,H*.48,300,W/2,H*.48,1200);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,`rgba(0,0,0,${.45+FX.vig*.5})`);X.fillStyle=vg;X.fillRect(0,0,W,H);
 lines(t,FX.lines,FX.linesC);
 if(FX.haha){X.save();X.textAlign='center';X.textBaseline='middle';hahaP.forEach(([x,y],i)=>{const ph=(t*1.3+i*.37)%1,s=(FX.haha==2?1.2:.8)+.25*Math.sin(t*12+i);X.globalAlpha=Math.min(1,ph*4)*(1-ph)*1.4;X.translate(x,y-ph*120);X.rotate((hash(i)-.5)*.5);X.scale(s,s);X.font='800 86px ID';X.lineWidth=12;X.strokeStyle='#000';X.strokeText('HA',0,0);X.fillStyle='#ffe040';X.fillText('HA',0,0);X.setTransform(1,0,0,1,0,0)});X.restore()}
 if(FX.flash>0){X.fillStyle=FX.flashC;X.globalAlpha=Math.min(1,FX.flash);X.fillRect(0,0,W,H);X.globalAlpha=1}
 if(FX.impact){X.save();X.globalCompositeOperation='difference';X.fillStyle='#fff';X.fillRect(0,0,W,H);X.restore();X.save();X.globalCompositeOperation='multiply';X.fillStyle='#ff2020';X.fillRect(0,0,W,H);X.restore()}
 if(FX.bub)bubble(...FX.bub);
 if(FX.fade){X.fillStyle=`rgba(0,0,0,${FX.fade})`;X.fillRect(0,0,W,H)}
 for(const c of CAPS)if(t>=c[0]&&t<c[1])words(t,c);
}
function bubble(x,y,s,hx,hy){X.fillStyle='#fff';X.strokeStyle='#000';X.lineWidth=8;[[.55,24],[.75,15]].forEach(([f,r])=>{X.beginPath();X.arc(x+(hx-x)*f,y+(hy-y)*f,r*s,0,7);X.fill();X.stroke()});X.save();X.translate(x,y);X.scale(s,s);X.beginPath();X.ellipse(0,0,150,112,0,0,7);X.fill();X.stroke();
 X.beginPath();X.arc(0,0,74,0,7);X.fillStyle='#fafafa';X.fill();X.lineWidth=7;X.stroke();X.save();X.clip();X.fillStyle='#16161c';const pg=(cx,cy,r,rot)=>{X.beginPath();for(let k=0;k<5;k++){const a=rot+k/5*Math.PI*2;X.lineTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r)}X.fill()};pg(0,0,27,-Math.PI/2);for(let k=0;k<5;k++){const a=-Math.PI/2+k/5*Math.PI*2+Math.PI/5;pg(Math.cos(a)*72,Math.sin(a)*72,25,a)}X.lineWidth=4;X.strokeStyle='#16161c';for(let k=0;k<5;k++){const a=-Math.PI/2+k/5*Math.PI*2;X.beginPath();X.moveTo(Math.cos(a)*25,Math.sin(a)*25);X.lineTo(Math.cos(a)*58,Math.sin(a)*58);X.stroke()}X.restore();X.restore()}
function endCard(t,lt){X.fillStyle='#000';X.fillRect(0,0,W,H);const k=pr(lt,.35,.6);if(k<=0)return;const g=Math.floor(t*12),gl=lt<.9||hash(g)>.85;X.save();X.textAlign='center';X.textBaseline='middle';X.font='800 210px ID';const s=ob(k);X.translate(W/2,H*.44);X.scale(s,s);
 if(gl){X.fillStyle='rgba(0,220,255,.7)';X.fillText('PART 2?',-10+hash(g)*8,0);X.fillStyle='rgba(255,0,40,.8)';X.fillText('PART 2?',12-hash(g+1)*8,4)}X.fillStyle='#e8141e';X.fillText('PART 2?',0,0);X.restore();
 X.globalAlpha=pr(lt,1,1.4);X.fillStyle='#bbb';X.font='700 52px ID';X.textAlign='center';X.fillText('follow so you don\'t miss it',W/2,H*.53);X.globalAlpha=1;
 const e=pr(lt,.6,1.2);if(e>0){X.save();X.globalAlpha=e*.9;[-.37,.37].forEach(x=>{const gr=X.createRadialGradient(W/2+x*260,H*.3,0,W/2+x*260,H*.3,60);gr.addColorStop(0,'rgba(90,220,255,1)');gr.addColorStop(1,'rgba(0,150,255,0)');X.fillStyle=gr;X.fillRect(0,0,W,H)});X.restore()}}
// ================= render =================
window.CUES=CUES;window.END=60;window.CAPS=CAPS;
const fires=[pillar,torchF,burst,magic,tears,...(window.EXF||[])];
window.renderAt=t=>{room.visible=false;door.rotation.y=0;bolt.position.z=-2.5;roomL.intensity=0;FX={fade:0,bub:null,lines:0,flash:0,vig:0,desat:0,haha:0,tint:null,impact:false,black:0};ACT.forEach(a=>{a.visible=false;a.rest&&a.rest()});
 [wolf,bear,lion].forEach(a=>{a.r.legs.forEach(l=>l.rotation.set(0,0,0));a.r.hd.rotation.set(0,0,0)});eagle.r.wL.rotation.z=eagle.r.wR.rotation.z=0;
 fires.forEach(f=>f.run(0,{base:()=>[0,-99,0],rise:0,life:1,size:0,spread:0,k:0}));fireL.intensity=0;redL.intensity=0;faceL.intensity=0;torchL.forEach(l=>l.intensity=0);hM.rotation.z=hH.rotation.z=0;
 PRE&&PRE();const s=sh.find(s=>t>=s[0]&&t<s[1])||sh[sh.length-1];s[2](t,t-s[0],pr(t,s[0],s[1]));
 if(FX.black){endCard(t,FX.end);return}
 if(FX.face){faceL.position.copy(cam.position);faceL.position.y+=1.5;faceL.intensity=FX.face}moon.lookAt(cam.position);R.render(sc,cam);X.drawImage(R.domElement,0,0,W,H);overlay(t)};
window.shots=sh.map(s=>[s[0],s[1]]);window.jpg=()=>out.toDataURL('image/jpeg',.93);window.ready=1;
