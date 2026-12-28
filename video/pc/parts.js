import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
let seed=7; export const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const S=(c,r=.5,m=0,o={})=>new T.MeshStandardMaterial({color:c,roughness:r,metalness:m,...o});
export const M={blk:S(0x1d1f23,.5,.15),blk2:S(0x2b2e34,.55,.2),dk:S(0x101114,.7),gry:S(0x6b7078,.5,.2),wht:S(0xeceded,.42),sil:S(0xc9ccd2,.3,.85),alu:S(0xd9dbe0,.38,.6),gold:S(0xd9a441,.35,.75),org:S(0xff7a00,.45),pcb:S(0x1c8f70,.5),tan:S(0xc09a5e,.6),card:S(0xb58a5a,.85),capS:S(0x59606c,.4,.4),cu:S(0xc9794a,.3,.8),paste:S(0xb9bcc0,.45),led:S(0x331500,.5,0,{emissive:0xff7a00,emissiveIntensity:0})};
export const box=(w,h,d,m,r=0)=>{const o=new T.Mesh(r?new RoundedBoxGeometry(w,h,d,2,r):new T.BoxGeometry(w,h,d),m);o.castShadow=o.receiveShadow=true;return o};
export const cyl=(r,h,m,n=28,r2=r)=>{const o=new T.Mesh(new T.CylinderGeometry(r2,r,h,n),m);o.castShadow=o.receiveShadow=true;return o};
export const G=(...c)=>{const g=new T.Group();c.forEach(x=>g.add(x));return g};
export const at=(o,x,y,z)=>{o.position.set(x,y,z);return o};
const zc=(r,h,m,n)=>{const o=cyl(r,h,m,n);o.rotation.x=Math.PI/2;return o};
export function tex(w,h,fn){const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
const plane=(w,h,t,o={})=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshStandardMaterial({map:t,roughness:.5,transparent:true,polygonOffset:true,polygonOffsetFactor:-2,...o}));m.receiveShadow=true;return m};
export const label=(txt,w,h,size,col='#fff',o={})=>plane(w,h,tex(1024,Math.round(1024*h/w),(c,W,H)=>{c.fillStyle=col;c.font=`${o.wt||700} ${size}px ID`;c.textBaseline='middle';c.textAlign=o.al||'left';txt.split('\n').forEach((s,i,a)=>{c.font=`${i?600:700} ${i?size*.42:size}px ID`;c.fillText(s,o.al=='center'?W/2:10,H*(a.length==1?.5:(i?.78:.36)))})}));
function inst(geo,mat,list){const o=new T.InstancedMesh(geo,mat,list.length);const m=new T.Matrix4();list.forEach((p,i)=>{m.makeScale(p[3]||1,p[4]||1,p[5]||1);m.setPosition(p[0],p[1],p[2]);o.setMatrixAt(i,m)});o.castShadow=o.receiveShadow=true;return o}
export function fan(s,d,mf=M.blk,mb=M.blk2,n=9){const sh=new T.Shape();const a=s/2;sh.moveTo(-a,-a);sh.lineTo(a,-a);sh.lineTo(a,a);sh.lineTo(-a,a);const h=new T.Path();h.absarc(0,0,a*.93,0,7,true);sh.holes.push(h);const f=new T.Mesh(new T.ExtrudeGeometry(sh,{depth:d,bevelEnabled:false,curveSegments:40}),mf);f.position.z=-d/2;f.castShadow=f.receiveShadow=true;const r=new T.Group();r.add(zc(a*.3,d*.8,mf));const cap=zc(a*.2,.06,M.org);cap.position.z=d*.41;r.add(cap);
 for(let i=0;i<n;i++){const b=box(a*.62,a*.42,.12,mb);b.position.x=a*.58;b.rotation.x=.55;const p=G(b);p.rotation.z=i/n*Math.PI*2;r.add(p)}
 const g=G(f,r);for(let i=0;i<4;i++){const s2=box(a*1.8,.25,.25,mf);s2.position.z=-d*.45;s2.rotation.z=Math.PI/4*i;if(i%2)g.add(s2)}g.rotor=r;return g}

export function board(){const g=new T.Group();
 const t=tex(1639,2048,(c,W,H)=>{c.fillStyle='#17181b';c.fillRect(0,0,W,H);const k=W/24.4,P=(x,y)=>[(x+12.2)*k,(15.25-y)*k];
  c.strokeStyle='rgba(176,140,72,.62)';c.lineWidth=2.1;
  const run=(x0,y0,x1,y1,n,gx,gy)=>{for(let i=0;i<n;i++){const a=P(x0+gx*i,y0+gy*i),b=P(x1+gx*i,y1+gy*i);const dx=b[0]-a[0],dy=b[1]-a[1],m=Math.min(Math.abs(dx),Math.abs(dy))*Math.sign(1);c.beginPath();c.moveTo(...a);const h=(Math.abs(dx)-m)/2,v=(Math.abs(dy)-m)/2;const sx=Math.sign(dx),sy=Math.sign(dy);c.lineTo(a[0]+sx*h,a[1]+sy*v);c.lineTo(a[0]+sx*(h+m),a[1]+sy*(v+m));c.lineTo(...b);c.stroke()}};
  run(.6,9,4.6,12,22,0,-.24);run(.6,4.6,4.4,1.6,16,0,-.2);run(-3.4,4.2,-7,-1.6,20,.2,0);run(0,4,5,-6,18,.17,0);run(-6,-3.2,3.5,-8.5,16,.2,0);run(-9,-3,-6,-12,14,.17,0);run(8,-1,9.5,-7,12,.18,0);run(-2,-9,4,-13,14,.2,0);run(-8,11.6,-3.6,8.6,14,0,-.25);
  c.fillStyle='rgba(205,175,110,.9)';for(let i=0;i<420;i++){const[x,y]=P(rnd()*23.6-11.8,rnd()*29.6-14.8);c.beginPath();c.arc(x,y,2+rnd()*3,0,7);c.fill()}
  c.fillStyle='rgba(235,235,235,.75)';c.font='600 26px ID';[['PCIe x16',-7.2,-3.6],['M.2',-8.2,.3],['DDR5',5.2,-.9],['ATX 24',8.6,-.6],['CPU PWR',-7.6,14.1]].forEach(([s,x,y])=>c.fillText(s,...P(x,y)));});
 const p=box(24.4,30.5,.16,[M.dk,M.dk,M.dk,M.dk,new T.MeshStandardMaterial({map:t,roughness:.8,metalness:0,envMapIntensity:.35}),M.dk]);g.add(at(p,0,0,-.08));
 // holes
 for(const x of[-11.5,3.8,11.5])for(const y of[14.6,-1.2,-14.6]){if(x>11&&y==-1.2)continue;g.add(at(zc(.42,.03,M.sil),x,y,.01),at(zc(.2,.05,M.dk),x,y,.02))}
 // socket
 const sx=-1.5,sy=7;const sh=new T.Shape();const w=3.1,h=3.5;sh.moveTo(-w,-h);sh.lineTo(w,-h);sh.lineTo(w,h);sh.lineTo(-w,h);const ho=new T.Path();ho.moveTo(-2.05,-2.42);ho.lineTo(-2.05,2.42);ho.lineTo(2.05,2.42);ho.lineTo(2.05,-2.42);sh.holes.push(ho);
 const pl=new T.Mesh(new T.ExtrudeGeometry(sh,{depth:.16,bevelEnabled:true,bevelSize:.12,bevelThickness:.06,bevelSegments:3}),M.alu);pl.castShadow=pl.receiveShadow=true;g.add(at(pl,sx,sy,.28));
 g.add(at(box(4.5,5.2,.3,M.dk),sx,sy,.15));
 const pins=plane(3.7,4.44,tex(512,614,(c,W,H)=>{c.fillStyle='#1a1a1a';c.fillRect(0,0,W,H);c.fillStyle='#d8a94a';for(let y=8;y<H-6;y+=12)for(let x=8;x<W-6;x+=12){if(x>W*.33&&x<W*.67&&y>H*.36&&y<H*.64)continue;c.fillRect(x,y,6,6)}c.beginPath();c.moveTo(0,H);c.lineTo(120,H);c.lineTo(0,H-120);c.fillStyle='#ffc84a';c.fill()}),{metalness:.1,roughness:.85,envMapIntensity:.3});g.add(at(pins,sx,sy,.31));
 for(const a of[-1,1])for(const b of[-1,1])g.add(at(zc(.38,.14,M.sil),sx+a*2.75,sy+b*3.1,.52),at(zc(.2,.02,M.dk,6),sx+a*2.75,sy+b*3.1,.6));
 const lev=G(at(box(.16,6.2,.16,M.sil,.05),0,-3.1,0),at(box(.9,.16,.16,M.sil,.05),.4,-6.2,0));at(lev,sx+3.35,sy+3.2,.5);g.add(lev);g.lever=lev;
 // vrm heatsinks
 const hs=(x,y,w,h,z,n,vert)=>{g.add(at(box(w,h,z*.45,M.blk2,.1),x,y,z*.22));const L=[];for(let i=0;i<n;i++)L.push(vert?[x,y-h/2+(i+.5)*h/n,z*.65]:[x-w/2+(i+.5)*w/n,y,z*.65]);g.add(inst(new T.BoxGeometry(vert?w*.94:w/n*.55,vert?h/n*.55:h*.94,z*.8),M.blk,L))};
 hs(-8.4,6.6,2,10.4,2.5,15,true);hs(-1.6,13.5,8.8,1.7,2.4,16,false);
 const ch=[],cp=[],ct=[];for(let i=0;i<8;i++){ch.push([-6.4,2.6+i*1.18,.45])}for(let i=0;i<6;i++)ch.push([-5.2+i*1.3,12,.45]);
 for(let i=0;i<8;i++)cp.push([-5.25,2.4+i*1.1,.5]);for(let i=0;i<6;i++)cp.push([-3.9+i*1,11.1,.5]);cp.push([-10.6,-5,.5],[-10.6,-6.1,.5],[-10.6,-11,.5],[10.6,-3.3,.5],[9.6,-3.3,.5],[2.6,1.8,.5],[1.6,1.8,.5]);
 g.add(inst(new RoundedBoxGeometry(1,1,.9,2,.1),M.blk2,ch));const cg=new T.CylinderGeometry(.36,.36,1,22);cg.rotateX(Math.PI/2);g.add(inst(cg,M.capS,cp));const cg2=new T.CylinderGeometry(.27,.27,.02,18);cg2.rotateX(Math.PI/2);g.add(inst(cg2,M.dk,cp.map(p=>[p[0],p[1],1.005])));
 const sm=[],ic=[];for(let i=0;i<230;i++){const x=rnd()*23-11.5,y=rnd()*29-14.5;if(Math.abs(x-sx)<3.6&&Math.abs(y-sy)<4)continue;sm.push([x,y,.07,rnd()>.5?1:.55,rnd()>.5?.55:1])}g.add(inst(new T.BoxGeometry(.32,.32,.14),M.tan,sm));for(const q of[[9.6,-1.4],[-7.6,-5.6],[2.8,-3.9],[-4,-13.4],[9.8,-12.6],[-9.6,-9]])ic.push([...q,.09]);g.add(inst(new T.BoxGeometry(1.2,1,.18),M.dk,ic));
 // ram slots
 for(let i=0;i<4;i++){const x=4.6+i;g.add(at(box(.62,13.9,.75,i%2?M.blk2:M.gry,.05),x,7,.38),at(box(.16,13.2,.02,M.gold),x,7,.77),at(box(.6,.5,1.2,M.wht,.08),x,14.1,.6),at(box(.6,.5,1.2,M.wht,.08),x,-.1,.6))}
 // pcie
 [[-2.4,M.alu],[-8.2,M.blk2],[-12.4,M.blk2]].forEach(([y,m])=>g.add(at(box(9.4,.95,1.05,m,.07),-3.2,y,.52),at(box(8.8,.18,.02,M.gold),-3.2,y,1.06),at(box(.6,.8,.9,M.blk,.06),1.9,y,.45)));
 // m2
 g.add(at(box(.5,2.3,.55,M.blk,.05),3.1,.35,.27),at(zc(.32,.42,M.gold,6),-5.35,.35,.21));
 // chipset
 g.add(at(box(6,6,.9,M.blk2,.12),6.8,-8.6,.45));for(let i=0;i<5;i++){const b=box(.22,5.2+(i%2),.06,i==2?M.org:M.gry);b.rotation.z=-.7;g.add(at(b,5.2+i*.8,-8.6,.92))}
 // io cover + ports
 g.add(at(box(2.5,12.6,3.2,M.blk,.18),-11,7.9,1.6));g.add(at(box(.18,9,.04,M.org),-10.3,8,3.21));
 [[12.6,1.6],[10.4,1.4],[8.3,1.4],[6.2,1.4],[3.9,1.8]].forEach(([y,h])=>{g.add(at(box(.1,h,1.5,M.sil),-12.28,y,1.5),at(box(.12,h*.6,.9,M.dk),-12.3,y,1.5))});
 // power headers
 g.add(at(box(1.15,5.3,1.1,M.dk,.05),11.4,3.6,.55));g.add(at(box(2.1,1.05,1.1,M.dk,.05),-9.6,14.5,.55));
 const ph=[];for(let i=0;i<12;i++)for(const a of[-.24,.24])ph.push([11.4+a,1.2+i*.436,1.1]);for(let i=0;i<4;i++)for(const a of[-.22,.22])ph.push([-10.26+i*.44,14.5+a,1.1]);g.add(inst(new T.BoxGeometry(.26,.26,.05),M.gold,ph));
 for(let i=0;i<7;i++)g.add(at(box(1.5,.5,.8,i%3?M.dk:M.wht,.04),-10+i*2.4,-14.7,.4));
 return g}

export function cpu(){const g=new T.Group();g.add(at(box(3.75,4.5,.14,M.pcb),0,0,.07));g.add(at(box(3.3,3.95,.08,M.alu,.03),0,0,.17));g.add(at(box(2.75,3.35,.24,M.alu,.09),0,0,.28));
 const l=plane(2.4,2.9,tex(620,750,(c,W,H)=>{c.fillStyle='#55585d';c.font='700 92px ID';c.fillText('PROCESOR',20,120);c.font='600 44px ID';c.fillText('8 jadier · 5,2 GHz',24,190);c.fillText('KROK 2 / 8',24,250);for(let y=0;y<9;y++)for(let x=0;x<9;x++)if(rnd()>.45)c.fillRect(470+x*13,600+y*13,13,13)}),{metalness:.2});g.add(at(l,0,0,.41));
 const s=new T.Shape();s.moveTo(0,0);s.lineTo(.8,0);s.lineTo(0,.8);const tr=new T.Mesh(new T.ExtrudeGeometry(s,{depth:.02,bevelEnabled:false}),S(0xffc21a,.35,.3,{emissive:0xffa000,emissiveIntensity:.6}));g.add(at(tr,-1.83,-2.2,.14));g.tri=tr;
 const L=[];for(let i=0;i<16;i++)L.push([-1.2+i*.17,-2.12,.16],[-1.2+i*.17,2.12,.16]);g.add(inst(new T.BoxGeometry(.1,.14,.05),M.gold,L));return g}
export function ram(){const g=new T.Group();g.add(at(box(.14,13.1,3,M.dk),0,0,1.7),at(box(.15,12.6,.35,M.gold),0,0,.22));g.add(at(box(.62,13.3,2.7,M.blk,.06),0,0,2.1));g.add(at(box(.66,13.3,.55,M.wht,.08),0,0,3.55));for(let i=0;i<4;i++)for(const s of[-1,1])g.add(at(box(.03,1.7,1.7,M.blk2),s*.32,-4.6+i*3.1,2.1));
 for(const s of[-1,1]){const l=label('DDR5',5,1.3,190);l.rotation.set(Math.PI/2,s*Math.PI/2,0);g.add(at(l,s*.345,0,2.1));const o=box(.02,3,.14,M.org);g.add(at(o,s*.34,-4.9,1.3))}return g}
export function ssd(){const g=new T.Group();const p=box(8,2.2,.1,S(0x15264a,.5));g.add(at(p,-4,0,0));g.add(at(box(.45,2,.11,M.gold),-.15,0,0));g.add(at(box(1.4,1.4,.14,M.dk),-1.9,0,.1),at(box(1.8,1.6,.14,M.dk),-3.9,0,.1),at(box(1.8,1.6,.14,M.dk),-6.1,0,.1));
 const l=plane(5.6,1.7,tex(1024,310,(c,W,H)=>{c.fillStyle='#f3f3f3';c.fillRect(0,0,W,H);c.fillStyle='#ff7a00';c.fillRect(0,0,26,H);c.fillStyle='#17181b';c.font='800 150px ID';c.fillText('SSD 1 TB',70,165);c.font='600 62px ID';c.fillText('NVMe M.2 2280',74,250)}));g.add(at(l,-4.4,0,.19));return g}
export function screw(k=1){const g=G(at(zc(.42*k,.2*k,M.sil),0,0,.1*k),at(zc(.17*k,.7*k,M.sil),0,0,-.3*k),at(box(.5*k,.1*k,.03,M.dk),0,0,.2*k),at(box(.1*k,.5*k,.03,M.dk),0,0,.2*k));return g}
export function cooler(){const g=new T.Group();g.add(at(box(4,4.2,.9,M.cu,.05),0,0,.45),at(box(4.2,4.4,1,M.sil,.1),0,0,1.3));
 const F=[];for(let i=0;i<30;i++)F.push([-1.6,0,4.2+i*.37]);g.add(inst(new T.BoxGeometry(4.8,12,.09),M.alu,F));g.add(at(box(4.9,12.1,.35,M.blk,.08),-1.6,0,15.25));
 for(const y of[-1.5,-.5,.5,1.5])for(const s of[-1,1]){const c=new T.CatmullRomCurve3([new T.Vector3(-.6,y*.7,1.2),new T.Vector3(-1+s*.3,y*1.6+s*1,2),new T.Vector3(-1.6+s*1,y*2.4+s*1.2,3.6),new T.Vector3(-1.6+s*1,y*2.4+s*1.2,15.7)]);const m=new T.Mesh(new T.TubeGeometry(c,30,.3,10),M.cu);m.castShadow=true;g.add(m)}
 const f=fan(12,2.5,M.blk,M.blk2);f.rotation.y=Math.PI/2;g.add(at(f,2.25,0,9.6));g.rotor=f.rotor;const l=label('',1,1,1);
 const arm=(s)=>{g.add(at(box(8.4,.9,.28,M.sil,.05),0,s*3.6,1.5));};arm(1);arm(-1);g.add(at(box(1,7.6,.28,M.sil,.05),0,0,1.75));
 g.screws=[];for(const p of[[-3.8,3.6],[3.8,-3.6],[3.8,3.6],[-3.8,-3.6]]){const s=screw(1.25);at(s,p[0],p[1],1.65);g.add(s);g.add(at(zc(.3,1.3,M.blk),p[0],p[1],.75));g.screws.push(s)}
 const c=label('CHLADIČ',4,1.1,210,'#fff',{al:'center'});c.rotation.z=Math.PI/2;g.add(at(c,-1.6,0,15.44));return g}
export function syringe(){const g=G(at(zc(.55,4,S(0xf0f0f0,.25,0,{transparent:true,opacity:.75})),0,0,3.4),at(zc(.42,2.4,M.paste),0,0,2.7),at(zc(.16,1.4,M.org),0,0,.75),at(zc(.12,2.6,M.wht),0,0,6),at(zc(.7,.15,M.wht),0,0,7.2),at(box(2,.7,.15,M.wht,.05),0,0,5.4));return g}
export function gpu(){const g=new T.Group();// x -11.6..18.4, y -6.2..-1.4 , z 1.6..14
 g.add(at(box(29.6,4.3,12.2,M.blk,.35),3.6,-3.9,7.9));g.add(at(box(29.7,.22,12,M.blk2,.08),3.6,-1.65,7.9));g.add(at(box(8.6,.16,1.6,M.gold),-3.2,-2.4,1));g.add(at(box(16,.16,1,M.dk),-1,-2.4,1.8));
 g.rot=[];for(const x of[-6,3.6,13.2]){const f=fan(9.3,.8,M.blk2,M.gry,11);f.rotation.x=Math.PI/2;g.add(at(f,x,-6.05,7.9));g.rot.push(f.rotor)}
 const l=label('GRAFICKÁ KARTA',12,1.5,118);g.add(at(l,-1.5,-3.6,14.02));const s=box(8,.22,.06,M.led);g.add(at(s,11.5,-4.6,14.02));g.add(at(box(26,.14,.06,M.gry),3.6,-5.5,14));
 g.add(at(box(.2,4.6,12.6,M.sil),-11.9,-4.2,7.2));for(let i=0;i<4;i++)g.add(at(box(.2,.9,1.9,M.dk),-12.02,-3.2,3+i*2.6));for(let i=0;i<9;i++)g.add(at(box(.2,.9,.5,M.dk),-12.02,-5.3,3+i*1));
 g.add(at(box(2,.9,.6,M.dk,.05),7,-2.6,14));
 for(let i=0;i<5;i++){const b=box(.25,.05,9,M.gry);b.rotation.y=.5;g.add(at(b,8+i*1.1,-1.52,7.9))}return g}
export function psu(){const g=new T.Group();g.add(box(15,8.6,15,M.blk,.25));const l=label('850 W\n80 PLUS GOLD',11,4.4,210);g.add(at(l,0,.6,7.52));g.add(at(box(9,.25,.05,M.org),-.9,-2.6,7.51));const f=fan(12.5,.5,M.blk2,M.gry,9);f.rotation.x=Math.PI/2;g.add(at(f,0,-4.25,0));for(let i=0;i<4;i++)for(let j=0;j<2;j++)g.add(at(box(.15,1.6,2.4,M.dk),7.5,-2+j*3,-5+i*3.2));const H=[];for(let i=0;i<9;i++)for(let j=0;j<6;j++)H.push([-7.5,-2.6+j*1,-6+i*1]);g.add(inst(new T.BoxGeometry(.06,.65,.65),M.dk,H));g.add(at(box(.1,2,2.6,M.dk),-7.52,.5,5.2));return g}
export function pccase(){const g=new T.Group();// board-centred coords: board centre y=28.5 in case
 const W=M.wht,I=S(0x565b63,.6,.1);
 g.add(at(box(43,.8,22.4,W,.2),7.5,50,8));g.add(at(box(43,.8,22.4,W,.2),7.5,2,8));g.add(at(box(.7,47.6,22.4,W,.15),-14,26,8));g.add(at(box(43,48,.5,W),7.5,26,-2.9));g.add(at(box(42,47,.3,I),7.5,26,-1.75));
 g.add(at(box(.35,13.6,5.2,I),-13.55,36.2,1.6));g.add(at(box(.12,12.6,4,M.sil),-14.3,36.2,1.8));
 for(let i=0;i<7;i++)g.add(at(box(.12,1.2,11,i==0||i==1?M.dk:M.blk2),-14.36,26-i*2.05,7.5));
 g.add(at(box(.3,3.8,12,M.alu),-14.4,25.1,7.4));for(let i=0;i<4;i++)g.add(at(box(.1,.95,1.8,M.dk),-14.56,25.3,3+i*2.6));
 for(const [y,z,h,d,m] of[[41,1.8,1.5,2.6,M.dk],[38.8,1,1.2,.6,M.org],[38.8,2.6,1.2,.6,M.org],[36.6,1,1.2,.6,S(0x2f7fd8)],[36.6,2.6,1.2,.6,S(0x2f7fd8)],[34.2,1.8,1.5,1.7,M.dk],[31.8,.9,.9,.9,S(0x4bbf7a)],[31.8,2.7,.9,.9,S(0xe58aa0)]])g.add(at(box(.1,h,d,m),-14.4,y,z));
 {const r=new T.Mesh(new T.CircleGeometry(5.7,48),M.dk);r.rotation.y=-Math.PI/2;g.add(at(r,-14.37,42.6,11.6));for(let i=1;i<5;i++){const q=new T.Mesh(new T.TorusGeometry(i*1.3,.1,8,48),M.gry);q.rotation.y=Math.PI/2;g.add(at(q,-14.45,42.6,11.6))}for(let i=0;i<4;i++){const q=box(.1,11,.16,M.gry);q.rotation.x=i*Math.PI/4;g.add(at(q,-14.45,42.6,11.6))}}
 // front
 g.add(at(box(1.6,48.8,22.4,W,.4),29.4,26,8));const s=[];for(let i=0;i<21;i++)s.push([30.25,4.5+i*2.1,8]);g.add(inst(new T.BoxGeometry(.3,1.2,17.5),M.dk,s));g.add(at(box(.36,.5,17.5,M.led),30.3,47.9,8));
 // shroud
 g.add(at(box(42,.5,19.6,I),7.5,12.3,8));for(let i=0;i<16;i++)g.add(at(box(.5,.06,9,M.dk),-10+i*1.1,12.57,8));
 g.add(at(box(5.4,.12,2.6,M.dk,.05),16.4,12.6,1.2));g.add(at(box(2.4,9,.2,M.dk,.08),15.2,31.5,-1.6));g.add(at(box(6,1.6,.2,M.dk,.08),-9,46.3,-1.6));
 g.off=[];for(const x of[-11.5,3.8,11.5])for(const y of[14.6,-1.2,-14.6]){const o=zc(.4,1.5,M.gold,6);g.add(at(o,x,28.5+y,-.95));g.off.push(o)}
 g.rot=[];for(let i=0;i<3;i++){const f=fan(12,2.5,M.blk,M.gry);f.rotation.y=-Math.PI/2;g.add(at(f,27.1,19.5+i*12.2,8.5));g.rot.push(f.rotor)}const rf=fan(12,2.5,M.blk,M.gry);rf.rotation.y=Math.PI/2;g.add(at(rf,-12.2,42.6,11.6));g.rot.push(rf.rotor);
 for(const x of[-10,25])for(const z of[0,16])g.add(at(cyl(1.4,1.6,M.dk),x,.8,z));
 // power button on top front
 g.add(at(cyl(1,.12,M.blk2),25,50.42,14));const b=cyl(.75,.4,M.alu);g.add(at(b,25,50.6,14));const r=new T.Mesh(new T.TorusGeometry(.92,.09,10,40),M.led);r.rotation.x=Math.PI/2;g.add(at(r,25,50.5,14));g.btn=b;for(const x of[21,18.6])g.add(at(box(1.3,.1,.6,M.dk),x,50.42,14));
 const gl=new T.Mesh(new T.BoxGeometry(42.4,47,.35),new T.MeshStandardMaterial({color:0x9fb0c0,transparent:true,opacity:.1,roughness:.08,metalness:.3,depthWrite:false}));g.add(at(gl,7.5,26,19.1));g.glass=gl;return g}
export function carton(){const g=new T.Group();g.add(at(box(34,6,29,S(0x24262b,.75),.15),0,3,0));const l=plane(32,27,tex(1024,864,(c,W,H)=>{c.fillStyle='#24262b';c.fillRect(0,0,W,H);c.fillStyle='#ff7a00';c.fillRect(0,H-70,W,14);c.fillStyle='#fff';c.font='800 54px ID';c.fillText('ZÁKLADNÁ DOSKA',30,H-14)}));l.rotation.x=-Math.PI/2;g.add(at(l,0,6.03,0));const f=label('ZÁKLADNÁ DOSKA · ATX',22,3,82);g.add(at(f,-3,3,14.53));g.add(at(box(34.02,.4,.02,M.org),0,.9,14.52));return g}
export function monitor(){const g=new T.Group();g.add(at(box(56,33,2,M.blk,.4),0,30,0),at(box(6,18,1.6,M.blk2,.3),0,12,-2),at(box(24,.9,17,M.blk2,.3),0,.45,-1));
 const c=document.createElement('canvas');c.width=1280;c.height=740;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;const s=new T.Mesh(new T.PlaneGeometry(54.6,31.4),new T.MeshBasicMaterial({map:t,toneMapped:false}));g.add(at(s,0,30.1,1.03));g.cv=c;g.tx=t;return g}
export function cable(pts,n,r,mats,sp=.45,axis='z'){const g=new T.Group();g.tubes=[];for(let i=0;i<n;i++){const o=(i-(n-1)/2)*sp;const c=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(p[0]+(p[3]=='x'?o:0),p[1]+(p[3]=='y'?o:0),p[2]+(p[3]=='z'?o:0))),false,'centripetal');const m=new T.Mesh(new T.TubeGeometry(c,90,r,8),mats[i%mats.length]);m.castShadow=m.receiveShadow=true;g.add(m);g.tubes.push(m);g.curve=c}g.reveal=k=>g.tubes.forEach(m=>{m.visible=k>0;m.geometry.setDrawRange(0,Math.floor(90*Math.min(1,k))*8*6)});return g}
