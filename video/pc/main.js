import * as T from 'three';import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import * as P from './parts.js';const {M,at,box,cyl,G,tex}=P;
const q=new URLSearchParams(location.search),K=+(q.get('k')||1),W=1080,H=1920;
await Promise.all([600,700,800].map(w=>document.fonts.load(w+' 40px ID','Ččľšžý')));
const TM=await(await fetch('timing.json')).json();
const R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R.setSize(W*K,H*K,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.12;
const sc=new T.Scene(),cam=new T.PerspectiveCamera(32,W/H,1,900);
const pm=new T.PMREMGenerator(R);sc.environment=pm.fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.42;
sc.add(new T.HemisphereLight(0xffffff,0x3a3a40,.55));
const key=new T.DirectionalLight(0xfff4e6,2.7);key.castShadow=true;key.shadow.mapSize.set(4096,4096);key.shadow.bias=-.0004;key.shadow.normalBias=.05;key.shadow.radius=3;sc.add(key,key.target);
const rim=new T.DirectionalLight(0xbcd2ff,1.1);rim.position.set(40,40,-80);sc.add(rim);const fil=new T.DirectionalLight(0xffffff,.45);fil.position.set(60,30,70);sc.add(fil);
// floor
{const t=tex(2048,2048,(c,w)=>{c.fillStyle='#3a4046';c.fillRect(0,0,w,w);const s=w/48;for(let i=0;i<=48;i++){c.strokeStyle=i%4?'rgba(200,210,220,.12)':'rgba(215,225,235,.36)';c.lineWidth=i%4?1.5:2.6;c.beginPath();c.moveTo(i*s,0);c.lineTo(i*s,w);c.moveTo(0,i*s);c.lineTo(w,i*s);c.stroke()}c.fillStyle='rgba(235,240,245,.6)';c.font='600 20px ID';for(let i=0;i<48;i+=4){c.fillText(i*5,i*s+6,s*32-6)}c.globalCompositeOperation='destination-in';const g=c.createRadialGradient(w/2,w/2,w*.12,w/2,w/2,w*.5);g.addColorStop(0,'#000');g.addColorStop(.55,'rgba(0,0,0,.8)');g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(0,0,w,w)});
 const f=new T.Mesh(new T.PlaneGeometry(340,340),new T.MeshStandardMaterial({map:t,transparent:true,roughness:.85}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;f.renderOrder=-1;sc.add(f)}
// parts
const bd=P.board(),cpu=P.cpu(),r1=P.ram(),r2=P.ram(),sd=P.ssd(),co=P.cooler(),gp=P.gpu(),ps=P.psu(),cs=P.pccase(),ct=P.carton(),mo=P.monitor(),sy=P.syringe(),s2=P.screw(.62);
const pas=new T.Mesh(new T.SphereGeometry(1,32,20),M.paste);pas.castShadow=pas.receiveShadow=true;
const bs=[];for(const o of cs.off){const s=P.screw(1);bs.push(s);s.userData.p=[o.position.x,o.position.y,.05]}
const CP=[-7.5,0,-8];
const wm=[M.wht],bk=[M.blk2,M.blk2,M.org,M.blk2];
const c24=P.cable([[2,7,7,'y'],[9,7,6,'y'],[15.6,8,3,'z'],[16.4,12.5,1.2,'x'],[16.2,20,1.4,'x'],[15.8,27,2.6,'x'],[14.4,31.6,3.8,'y'],[11.5,32.1,2.2,'y'],[11.4,32.1,1.3,'y']],10,.2,[M.wht,M.wht,M.wht,M.org,M.wht],.46);
const cE=P.cable([[-9,45.6,-2.4,'x'],[-9,46.3,-.6,'x'],[-9.2,46.6,2,'x'],[-9.5,45.2,3.4,'x'],[-9.6,43.6,2.6,'x'],[-9.6,43,1.3,'x']],4,.2,[M.wht,M.org,M.wht,M.wht],.46);
const cG=P.cable([[18,12,1.2,'x'],[19.6,15,5,'x'],[18.5,17.5,12,'x'],[13,20,17.5,'x'],[8,23.6,17.6,'x'],[7,25.7,16,'x'],[7,25.9,14.3,'x']],4,.2,[M.wht,M.wht,M.org,M.wht],.46);
const cM=P.cable([[-14.4,25.3,5.6],[-20,25,5],[-27,14,2],[-34,3,-2],[-44,1,-5],[-52,6,-6],[-55,20,-3.2]],1,.42,[M.blk]);
const plug=G(at(box(3,.9,1.9,M.blk,.1),-1.6,0,0),at(box(.8,.5,1.4,M.gold),.1,0,0));
const cl=(a,b,x)=>Math.min(b,Math.max(a,x)),pr=(t,a,b)=>cl(0,1,(t-a)/(b-a)),eo=x=>1-Math.pow(1-x,3),io=x=>x*x*x*(x*(6*x-15)+10),ei=x=>x*x*x,mix=(a,b,k)=>a+(b-a)*k,ob=x=>{const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const all=[bd,cpu,r1,r2,sd,co,gp,ps,cs,ct,mo,sy,s2,pas,c24,cE,cG,cM,plug,...bs];
const put=(o,p,x,y,z,rx=0,ry=0,rz=0,s=1)=>{p.add(o);o.visible=true;o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.scale.setScalar(s)};
const HOME={cpu:[-1.5,7,.33],r1:[5.6,7,.5],r2:[7.6,7,.5],sd:[3.05,.35,.36],co:[-1.5,7,.75],gp:[0,0,0]};
const desk=(y=6.05)=>put(bd,sc,0,y+.17,0,-Math.PI/2);
const inC=()=>{put(cs,sc,...CP);put(bd,cs,0,28.5,0)};
const home=(o,n,dx=0,dy=0,dz=0)=>put(o,bd,HOME[n][0]+dx,HOME[n][1]+dy,HOME[n][2]+dz);
const lever=k=>{bd.lever.rotation.set(-k*1.75,0,0)};
const spin=(t,v)=>{co.rotor.rotation.z=t*v;gp.rot.forEach((r,i)=>r.rotation.z=t*v*(i==1?-1:1)*1.1);cs.rot.forEach((r,i)=>r.rotation.z=t*v*.9+i)};
const Wd=(x,y,z)=>[x,6.2+z,-y];
let ov=[];const tag=(txt,p,dx,dy,k,o={})=>k>0&&ov.push({txt,p:p instanceof T.Vector3?p:new T.Vector3(...p),dx,dy,k,...o});
const wp=(o,x=0,y=0,z=0)=>{o.updateWorldMatrix(true,false);return o.localToWorld(new T.Vector3(x,y,z))};
const ping=(p,t,t0)=>{const k=pr(t,t0,t0+.45);if(k>0&&k<1)ov.push({ping:k,p:p instanceof T.Vector3?p:new T.Vector3(...p)})};
const camr=(a,b,k,A,B,f=32,sh=75)=>{cam.position.set(...a.map((v,i)=>mix(v,b[i],k)));cam.fov=f;cam.updateProjectionMatrix();cam.lookAt(...A.map((v,i)=>mix(v,(B||A)[i],k)));const c=A.map((v,i)=>mix(v,(B||A)[i],k));key.target.position.set(...c);key.position.set(c[0]-45*sh/75*1.0,c[1]+95*sh/75,c[2]+58*sh/75);const s=key.shadow.camera;s.left=s.bottom=-sh;s.right=s.top=sh;s.near=1;s.far=sh*4;s.updateProjectionMatrix()};
const S=TM.S,L=TM.L;
export const CUES=[];const cue=(t,n)=>CUES.push([t,n]);
const sh=[];const shot=(a,b,f)=>sh.push([a,b,f]);
const asm=()=>{home(cpu,'cpu');home(r1,'r1');home(r2,'r2');home(sd,'sd');home(co,'co');put(s2,bd,-5.05,.35,.62)};
const bscr=()=>bs.forEach(s=>put(s,bd,...[s.userData.p[0],s.userData.p[1]-0,.05]));
bs.forEach(s=>s.userData.p[1]-=28.5);
// ---------- 0 intro
const g1=S[0][1]-.05;
shot(0,g1,(t,k)=>{inC();asm();bscr();home(gp,'gp');put(ps,cs,-5.5,7,8);c24.k=cE.k=cG.k=0;const e=1-io(pr(t,.15,1.7)),w=Math.sin(t*2)*.5*e;
 bd.position.z+=e*34;bd.position.y+=w;bd.rotation.y=e*.25;co.position.z+=e*26;co.position.y+=e*9;cpu.position.z+=e*15;cpu.position.y+=e*9;r1.position.z+=e*17;r1.position.x+=e*7;r2.position.z+=e*20;r2.position.x+=e*13;gp.position.z+=e*17;gp.position.y-=e*15;gp.rotation.y=-e*.3;sd.position.z+=e*13;sd.position.y-=e*3;s2.visible=e<.05;ps.position.z+=e*42;ps.position.x-=e*8;ps.position.y+=e*1;ps.rotation.y=e*.4;cs.glass.visible=false;
 camr([74,60,222],[64,54,192],eo(k),[0,31,2],[0,31,0],31)});
cue(.1,'whoosh');cue(1.62,'thunk');
const names=['Základná doska','Procesor','Pamäte','SSD disk','Chladič','Skrinka','Zdroj','Grafická karta'];
shot(g1,L[1],(t,k)=>{const X=[-12,12.5],Y=i=>64-i*15.6;const pos=i=>[X[i%2],Y(i>>1)+Math.sin(t*1.6+i)*.4,0];
 const A=[[bd,.5,-.15,.35,0,0],[cpu,2.5,-.2,.35,0,0],[r1,1.15,-.25,.3,0,-1.8],[sd,1.75,-.5,.25,4,0],[co,.85,-.5,.75,0,-8],[cs,.29,.1,-.45,-7.5,-26],[ps,.86,.25,-.4,0,0],[gp,.48,.35,-.25,-3.4,4]];
 A.forEach(([o,s,rx,ry,ox,oy],i)=>{const p=pos(i),e=ob(pr(t,g1+i*.09,g1+i*.09+.42));const h=new T.Group();h.position.set(...p);h.rotation.set(rx,ry+Math.sin(t*1.1+i*.7)*.1,0);h.scale.setScalar(Math.max(.001,s*e*.76));sc.add(h);h.userData.tmp=1;let oz=0;if(i==2){{const w=new T.Group();w.rotation.z=Math.PI/2;w.userData.tmp=1;h.add(w);put(o,w,0,0,0,0,Math.PI/2,0);o.position.set(-2,0,0)}}else if(i==4)put(o,h,1.6,0,-8);else if(i==5)put(o,h,-7.5,-26,-8);else if(i==7)put(o,h,-3.4,4,-8);else put(o,h,ox,oy,0);
  tag(String(i+1),[p[0]-8.6,p[1]+5.6,8],0,0,pr(t,g1+i*.09+.15,g1+i*.09+.35),{num:1});tag(names[i],[p[0],p[1]-7.4,8],0,0,pr(t,g1+i*.09+.2,g1+i*.09+.4),{plain:1})});cs.glass.visible=false;lever(0);
 camr([0,48,172],[0,48,164],k,[0,48,0],[0,48,0],31,75)});
for(let i=0;i<8;i++)cue(g1+i*.09+.1,'pop');
// ---------- 1 board
shot(L[1],S[1][2],(t,k)=>{put(ct,sc,0,0,0);const e=eo(pr(t,L[1]+.1,L[1]+.95));desk(6.05+(1-e)*22);bd.rotation.z=(1-e)*.35;lever(0);camr([34,72,78],[28,64,70],k,[0,9,0],[0,9,0],32,34)});cue(L[1]+.72,'thud');
shot(S[1][2],L[2],(t,k)=>{put(ct,sc,0,0,0);desk();lever(0);camr([-40,44,58],[-18,46,62],io(k)*.6+k*.4,[1,9,0],[0,9,0],32,34);
 const a=(d)=>pr(t,S[1][2]+d,S[1][2]+d+.25);tag('pätica procesora',Wd(-1.5,7,1),-150,-250,a(1.3));tag('sloty na pamäte',Wd(6.2,10,1),110,-330,a(1.7));tag('slot na grafiku',Wd(-1,-2.4,1.2),60,330,a(2.1))});cue(S[1][2]+1.35,'tick');cue(S[1][2]+1.75,'tick');cue(S[1][2]+2.15,'tick');
// ---------- 2 cpu
const c2=S[2][2],c3=S[2][3];
shot(L[2],c2,(t,k)=>{put(ct,sc,0,0,0);desk();lever(1);home(cpu,'cpu',0,0,mix(13,3.6,eo(pr(t,L[2]+.05,c2))));cpu.rotation.z=(1-eo(k))*.6;camr([15,31,18],[12,26,14],eo(k),Wd(-1.5,7,5),Wd(-1.5,7,3.6),32,20)});cue(L[2],'whoosh');
shot(c2,c3,(t,k)=>{put(ct,sc,0,0,0);desk();lever(1);home(cpu,'cpu',0,0,mix(2.9,1.9,io(k)));camr([-15,21,9],[-11.5,20,8.5],io(k),Wd(-2,6.2,3),Wd(-2.1,6,2.7),30,18);
 const a=d=>pr(t,c2+d,c2+d+.25);tag('trojuholník na procesore',wp(cpu,-1.65,-2,.18),-160,-190,a(.35),{hot:1});tag('trojuholník na pätici',Wd(-3.2,4.95,.4),40,330,a(1.2),{hot:1})});cue(c2+.35,'tick');cue(c2+1.2,'tick');
shot(c3,L[3],(t,k)=>{put(ct,sc,0,0,0);desk();const e=ei(pr(t,c3,c3+.55));lever(1-io(pr(t,c3+.85,c3+1.35)));home(cpu,'cpu',0,0,1.9*(1-e));ping(Wd(-1.5,7,.8),t,c3+.55);camr([9,19,8],[7,18.5,6.5],k,Wd(-1,6.6,.6),Wd(-1,6.6,.6),32,18)});cue(c3+.52,'click');cue(c3+1.3,'click');
// ---------- 3 ram
const r0=S[3][2],rr=S[3][3];
shot(L[3],r0,(t,k)=>{put(ct,sc,0,0,0);desk();lever(0);home(cpu,'cpu');const e=eo(k);home(r1,'r1',-.6*(1-e),0,mix(17,5.5,e));home(r2,'r2',1.6*(1-e),0,mix(20,6.5,e));camr([36,34,26],[32,30,22],e,Wd(4.6,7,6),Wd(4.6,7,6),32,26)});cue(L[3],'whoosh');
shot(r0,rr,(t,k)=>{put(ct,sc,0,0,0);desk();home(cpu,'cpu');home(r1,'r1',0,0,mix(6.5,1.4,io(pr(t,r0+1,r0+1.8))));home(r2,'r2',0,0,mix(7.5,1.4,io(pr(t,r0+1.6,r0+2.5))));camr([15,31,19],[13,29,17],k,Wd(5,6,3.6),Wd(5.2,6,3.4),32,24);
 for(let i=0;i<4;i++)tag(String(i+1),Wd(4.6+i,-.6,1.4),(i-1.5)*46,95,pr(t,r0+.15+i*.12,r0+.35+i*.12),{num:1,off:i%2==0})});for(let i=0;i<4;i++)cue(r0+.18+i*.12,'tick');
shot(rr,L[4],(t,k)=>{put(ct,sc,0,0,0);desk();home(cpu,'cpu');home(r1,'r1',0,0,1.6*(1-ei(pr(t,rr+.25,rr+.55))));home(r2,'r2',0,0,1.6*(1-ei(pr(t,rr+.8,rr+1.1))));ping(Wd(5.6,.2,1.6),t,rr+.55);ping(Wd(7.6,.2,1.6),t,rr+1.1);camr([22,15,17],[18,15,19],k,Wd(5.6,5,2.4),Wd(5.6,5,2.4),32,22)});cue(rr+.53,'snap');cue(rr+1.08,'snap');
// ---------- 4 ssd
const base4=()=>{put(ct,sc,0,0,0);desk();home(cpu,'cpu');home(r1,'r1');home(r2,'r2')},s4=S[4][2];
shot(L[4],s4,(t,k)=>{base4();const e=eo(k);home(sd,'sd',-6*(1-e)-2.5,0,mix(9,3.2,e));sd.rotation.y=.42;camr([-7,32,19],[-6,28,16],e,Wd(-3.6,.4,3.6),Wd(-3.4,.4,2.4),34,22)});cue(L[4],'whoosh');
shot(s4,L[5],(t,k)=>{base4();const a=io(pr(t,s4+.05,s4+.75)),b=ob(pr(t,s4+1.05,s4+1.5)),c=pr(t,s4+1.75,s4+2.5);home(sd,'sd',-2.5*(1-a),0,3.2*(1-a)*.36+.02);sd.position.z+=0;sd.rotation.y=.42*(1-b)*1;
 const z=mix(5,.62,eo(c));put(s2,bd,-5.05,.35,z,0,0,-c*14);s2.visible=t>s4+1.5;ping(Wd(-5.05,.35,.8),t,s4+2.45);tag('30°',wp(sd,-4,0,.3),-60,250,pr(t,s4+.2,s4+.4)*(1-pr(t,s4+1.05,s4+1.2)));tag('1 skrutka',Wd(-5.05,.35,1),90,300,pr(t,s4+2,s4+2.2));camr([-9,18,19],[-10,21,14],io(k),Wd(-1.4,.4,2.2),Wd(-2.4,.4,1.6),30,18)});cue(s4+.7,'click');cue(s4+1.4,'click');cue(s4+1.8,'screw');
// ---------- 5 cooler
const base5=()=>{base4();home(sd,'sd');put(s2,bd,-5.05,.35,.62)},p5=S[5][2],q5=S[5][3];
shot(L[5],p5,(t,k)=>{base5();put(co,sc,2,24,2,-Math.PI/2,0,0);co.rotation.z=.5+k*.5;const e=eo(k);co.position.y=mix(34,17,e);spin(t,2);camr([38,46,60],[34,42,54],e,[1,19,-2],[1,19,-2],32,34)});cue(L[5],'whoosh');
shot(p5,q5,(t,k)=>{base5();const a=eo(pr(t,p5,p5+.4)),g=eo(pr(t,p5+.4,p5+1.15)),o=pr(t,p5+1.35,p5+1.7);put(sy,bd,-1.5+o*5,7,1.1+(1-a)*8+g*.35+ei(o)*9,0,.18,0);put(pas,bd,-1.5,7,.76);pas.scale.set(.02+.42*g,.02+.42*g,.02+.26*g);tag('veľkosť hrášku',Wd(-1.5,7,1),110,250,pr(t,p5+1.2,p5+1.4));camr([8,14.5,3],[6.5,12.5,1],io(k),Wd(-1.4,7,1.6),Wd(-1.5,7,.9),30,18)});cue(p5+.4,'squish');
const cr=q5+.55;
shot(q5,L[6],(t,k)=>{base5();const e=io(pr(t,q5-.1,cr));home(co,'co',0,0,13*(1-e));const f=[0,1,2,3];put(pas,bd,-1.5,7,.76);pas.scale.set(.44,.44,.28*(1-e)+.01);co.screws.forEach((s,i)=>{const c=pr(t,cr+.1+i*.28,cr+.36+i*.28);s.position.z=1.65+1.6*(1-eo(c));s.rotation.z=-c*9;tag(String(i+1),wp(s,0,0,.4),[-95,95,150,-150][i],[-50,70,-40,60][i],c,{num:1,ln:1})});ping(Wd(-1.5,7,2),t,cr);camr([-35,20,19],[-31,19,23],k,Wd(-1.6,6.8,5.4),Wd(-1.6,6.8,5),32,28)});cue(cr,'thud');for(let i=0;i<4;i++)cue(cr+.12+i*.28,'screwS');
// ---------- 6 case
const d6=S[6][2],m6=d6+1.75;
shot(L[6],d6,(t,k)=>{put(cs,sc,...CP);const e=eo(pr(t,L[6],L[6]+.8));cs.position.y=(1-e)*30;cs.rotation.y=(1-e)*-.5;cs.glass.visible=false;cs.off.forEach((o,i)=>tag('',wp(o,0,0,0),0,0,pr(t,L[6]+.9+i*.04,L[6]+1.05+i*.04),{dot:1}));camr([66,56,190],[58,54,176],e,[0,31,-4],[0,31,-4],31)});cue(L[6]+.62,'thud');
const caseB=()=>{inC();asm();cs.glass.visible=false};
shot(d6,m6,(t,k)=>{caseB();const e=io(pr(t,d6-.1,m6-.1));bd.position.z=50*(1-e);bd.position.y=28.5+7*(1-e);bd.rotation.x=-.5*(1-e);bd.rotation.y=.35*(1-e);camr([56,62,168],[44,50,128],io(k),[0,33,2],[-2,32,-4],31)});cue(d6,'whoosh');cue(m6-.12,'thud');
shot(m6,L[7],(t,k)=>{caseB();bs.forEach((s,i)=>{const c=eo(pr(t,m6+.05+i*.12,m6+.4+i*.12));put(s,bd,s.userData.p[0],s.userData.p[1],.05+7*(1-c),0,0,-c*10);tag('',wp(s,0,0,.2),0,0,pr(t,m6+.35+i*.12,m6+.5+i*.12),{dot:1})});camr([22,44,98],[8,40,94],k,[-7,32,-6],[-7,32,-6],31,45)});for(let i=0;i<9;i++)cue(m6+.1+i*.12,'screwS');
// ---------- 7 psu
const k7=S[7][3],e7=k7+(L[8]-k7)*.6;const cS=()=>{caseB();bscr()};
shot(L[7],k7,(t,k)=>{cS();const e=io(pr(t,L[7]+.5,S[7][2]+.75));put(ps,cs,-5.5+(1-e)*5,7+(1-e)*7*(1-e),8+42*(1-e),0,.35*(1-e),0);tag('ventilátor dole',wp(ps,0,-4.3,6),190,120,pr(t,L[7]+1.1,L[7]+1.3)*(1-pr(t,S[7][2]+.2,S[7][2]+.35)));camr([40,40,134],[20,28,104],io(k),[-6,22,4],[-9,19,0],31,60)});cue(L[7]+.2,'whoosh');cue(S[7][2]+.7,'thud');
shot(k7,e7,(t,k)=>{cS();put(ps,cs,-5.5,7,8);put(c24,cs,0,0,0);const c=io(pr(t,k7,k7+1.35));c24.k=c;tag('24 pinov',wp(cs,11.4,32,2),130,-230,pr(t,k7+1.3,k7+1.5));ping(wp(cs,11.4,32,2),t,k7+1.35);camr([42,34,80],[38,44,72],io(k),[0,18,-6],[2,31,-6],31,45)});cue(k7+.1,'whoosh');cue(k7+1.33,'click');
shot(e7,L[8],(t,k)=>{cS();put(ps,cs,-5.5,7,8);put(c24,cs,0,0,0);c24.k=1;put(cE,cs,0,0,0);cE.k=io(pr(t,e7+.05,e7+.85));tag('8 pinov',wp(cs,-9.6,43,2),150,-170,pr(t,e7+.85,e7+1.05));ping(wp(cs,-9.6,43,2),t,e7+.87);camr([-2,55,44],[-6,51,38],k,[-15,42,-8],[-15,42,-8],31,34)});cue(e7+.85,'click');
// ---------- 8 gpu
const cC=()=>{cS();put(ps,cs,-5.5,7,8);put(c24,cs,0,0,0);c24.k=1;put(cE,cs,0,0,0);cE.k=1};
const g8=S[8][2],p8=g8+(L[9]-g8)*.5;
shot(L[8],g8,(t,k)=>{cC();const e=eo(k);home(gp,'gp',2,-3*(1-e),mix(62,30,e));gp.rotation.set(-.55*(1-e)-.12,-.35+.15*e,0);spin(t,3);camr([36,50,152],[28,46,138],e,[-6,30,10],[-6,30,8],31,60)});cue(L[8],'whoosh');
shot(g8,p8,(t,k)=>{cC();const e=io(pr(t,g8-.05,g8+1.05));home(gp,'gp',2*(1-e),-3*(1-e)*0,30*(1-e));gp.rotation.set(-.12*(1-e),-.2*(1-e),0);tag('horný slot PCIe x16',wp(cs,-2,26.2,1),150,-300,pr(t,g8+.05,g8+.25)*(1-pr(t,g8+1.1,g8+1.3)),{hot:1});ping(wp(cs,-3,26,8),t,g8+1.05);camr([22,58,98],[14,52,84],io(k),[-5,30,0],[-5,30,-2],31,45)});cue(g8+1.02,'snap');
shot(p8,L[9],(t,k)=>{cC();home(gp,'gp');put(cG,cs,0,0,0);cG.k=io(pr(t,p8,p8+1));tag('vlastný kábel zo zdroja',wp(cs,7,25.9,15.5),-60,-260,pr(t,p8+1,p8+1.2),{hot:1});ping(wp(cs,7,25.9,15),t,p8+1);camr([38,40,92],[30,38,82],io(k),[-2,26,2],[-3,26,2],31,45)});cue(p8+.98,'click');
// ---------- 9 monitor + power
const D=()=>{cC();home(gp,'gp');put(cG,cs,0,0,0);cG.k=1};
const p9=S[9][1],on=p9+.72;
shot(L[9],p9,(t,k)=>{D();const e=io(pr(t,L[9]+.2,L[9]+1.15));put(plug,cs,-14.3-16*(1-e),25.3,5.6+3*(1-e),0,0,0);put(cM,cs,0,0,0);cM.position.set(-3.4-16*(1-e),0,3*(1-e));cM.k=1;tag('sem',wp(cs,-14.4,25.3,5.6),170,-230,pr(t,L[9]+1.1,L[9]+1.3),{hot:1});tag('sem nie',wp(cs,-14.3,36,2),150,-190,pr(t,L[9]+1.9,L[9]+2.1),{no:1});ping(wp(cs,-14.4,25.3,5.6),t,L[9]+1.15);camr([-98,50,44],[-88,48,50],k,[-23,32,-2],[-23,32,-2],31,50)});cue(L[9]+1.12,'click');cue(L[9]+1.95,'tick');
shot(p9,on+.25,(t,k)=>{D();const b=pr(t,on-.18,on)*(1-pr(t,on+.05,on+.2));cs.btn.position.y=50.6-b*.22;M.led.emissiveIntensity=t>on?1.6:0;ping(wp(cs,25,50.7,14),t,on);camr([44,72,44],[36,67,34],io(k),[17,50,5],[17.5,50,6],30,30)});cue(on-.03,'click');cue(on+.02,'power');
shot(on+.25,99,(t,k)=>{D();const p=eo(pr(t,on+.25,on+1.1));M.led.emissiveIntensity=1.5*p;spin((t-on),14);put(mo,sc,-17,0,-36,0,.12);scr(t,on+.35);cs.position.x=CP[0]+15;lit.intensity=900*p;lit.position.set(14,34,8);const z=eo(pr(t,on+.25,TM.end));camr([18,54,282],[10,48,252],z,[-1,35,-8],[-1,35,-8],31,85)});
const lit=new T.PointLight(0xff8a2a,0,60,1.8);sc.add(lit);
function scr(t,t0){const c=mo.cv.getContext('2d'),w=1280,h=740,a=pr(t,t0,t0+.35);c.fillStyle='#050506';c.fillRect(0,0,w,h);if(a>0){c.save();c.globalAlpha=a;let g=c.createLinearGradient(0,0,0,h*.62);g.addColorStop(0,'#1d2a4a');g.addColorStop(.7,'#d9693a');g.addColorStop(1,'#ffc27a');c.fillStyle=g;c.fillRect(0,0,w,h*.62);c.fillStyle='#ffe7b8';c.beginPath();c.arc(w*.5,h*.5,95,0,7);c.fill();const u=t-t0;[['#4a3550',.44,130,90,6],['#2c2338',.52,110,150,14]].forEach(([col,y,am,s,v])=>{c.fillStyle=col;c.beginPath();c.moveTo(0,h*.62);for(let x=0;x<=w;x+=20)c.lineTo(x,h*y-Math.abs(Math.sin((x+u*v)/s))*am*.5-Math.sin(x/47)*10);c.lineTo(w,h*.62);c.fill()});c.fillStyle='#1b1d22';c.fillRect(0,h*.62,w,h);c.fillStyle='#2b2e35';c.beginPath();c.moveTo(w*.47,h*.62);c.lineTo(w*.53,h*.62);c.lineTo(w*1.05,h);c.lineTo(-w*.05,h);c.fill();c.fillStyle='#ffb060';for(let i=0;i<9;i++){const z=((i/9+u*1.3)%1),y=h*(.62+.38*z*z),s=z*z;c.fillRect(w/2-9*s,y,18*s,46*s)}
 c.fillStyle='#ff7a00';c.beginPath();c.roundRect(w/2-90,h*.8,180,62,16);c.fill();c.fillStyle='#16171a';c.beginPath();c.roundRect(w/2-64,h*.755,128,46,14);c.fill();c.fillStyle='#ff3b20';c.fillRect(w/2-80,h*.82,34,14);c.fillRect(w/2+46,h*.82,34,14);c.fillStyle='#0b0b0c';c.fillRect(w/2-84,h*.875,36,26);c.fillRect(w/2+48,h*.875,36,26);
 c.fillStyle='rgba(0,0,0,.55)';c.beginPath();c.roundRect(34,30,210,76,14);c.fill();c.fillStyle='#fff';c.font='800 46px ID';c.fillText(Math.round(cl(0,144,u*260))+' FPS',54,84);c.restore()}mo.tx.needsUpdate=true}
// ---------- overlay
const out=document.createElement('canvas');out.width=W;out.height=H;document.body.append(out);out.style.height='100vh';const X=out.getContext('2d');
const pill=(x,y,w,h,r,c)=>{X.fillStyle=c;X.beginPath();X.roundRect(x,y,w,h,r);X.fill()};
function overlay(t){const v=new T.Vector3();X.textBaseline='middle';
 for(const o of ov){v.copy(o.p).project(cam);const x=(v.x+1)/2*W,y=(1-v.y)/2*H;X.save();
  if(o.ping!=null){X.globalAlpha=1-o.ping;X.strokeStyle='#ff7a00';X.lineWidth=10*(1-o.ping)+2;X.beginPath();X.arc(x,y,20+eo(o.ping)*110,0,7);X.stroke();X.restore();continue}
  X.globalAlpha=o.k;if(o.dot){X.fillStyle='rgba(255,122,0,.3)';X.beginPath();X.arc(x,y,20*o.k,0,7);X.fill();X.strokeStyle='#ff7a00';X.lineWidth=4;X.beginPath();X.arc(x,y,20+(1-o.k)*30,0,7);X.stroke();X.restore();continue}
  const px=x+o.dx,py=o.num||o.plain?y+o.dy:Math.max(545,y+o.dy);const hot=o.hot||o.num&&!o.off;
  if(o.dx||o.dy){X.strokeStyle=o.no?'#ff4438':'rgba(255,255,255,.9)';X.lineWidth=3;X.beginPath();X.moveTo(x,y);X.lineTo(mix(x,px,o.k),mix(y,py,o.k));X.stroke();X.fillStyle=o.no?'#ff4438':'#ff7a00';X.beginPath();X.arc(x,y,8,0,7);X.fill()}
  if(o.num){X.fillStyle=o.off?'#33373d':'#ff7a00';X.beginPath();X.arc(px,py,33*ob(o.k),0,7);X.fill();X.fillStyle=o.off?'#b9bec5':'#fff';X.font='800 38px ID';X.textAlign='center';X.fillText(o.txt,px,py+2)}
  else{X.font=`600 ${o.plain?34:38}px ID`;X.textAlign='center';const w=X.measureText(o.txt).width;let cx=cl(w/2+60,W-w/2-60,px);if(!o.plain){pill(cx-w/2-24,py-34,w+48,68,18,o.no?'#ff4438':hot?'#ff7a00':'#f4f4f5');X.fillStyle=hot||o.no?'#fff':'#17181b'}else{X.fillStyle='#fff';X.shadowColor='rgba(0,0,0,.8)';X.shadowBlur=10}X.fillText(o.txt,cx,py+2)}X.restore()}
 // caption
 const c=TM.caps.find(c=>t>=c[0]&&t<c[1]);if(c){const tk=c[2].split('*').map((s,i)=>[s,i%2]).filter(a=>a[0].trim()||a[0]==' ');let fs=80;const ms=()=>{X.font=`700 ${fs}px ID`;return tk.map(([s,h])=>X.measureText(h?s:s).width+(h?44:0))};X.save();let w=ms(),tot=w.reduce((a,b)=>a+b,0);if(tot>940){fs*=940/tot;w=ms();tot=w.reduce((a,b)=>a+b,0)}const k=ob(pr(t,c[0]-.02,c[0]+.13)),y=338;X.translate(W/2,y);X.scale(.86+.14*k,.86+.14*k);X.globalAlpha=pr(t,c[0]-.03,c[0]+.06);X.textAlign='left';let x=-tot/2;tk.forEach(([s,h],i)=>{if(h){X.shadowColor='transparent';pill(x+2,-fs*.66,w[i]-4,fs*1.32,20,'#ff7a00');X.fillStyle='#fff';X.fillText(s,x+22,3)}else{X.shadowColor='rgba(0,0,0,.65)';X.shadowBlur=18;X.fillStyle='#fff';X.fillText(s,x,3)}x+=w[i]});X.restore()}
 // step chip
 let n=0;for(let i=1;i<=8;i++)if(t>=L[i]&&t<L[i+1])n=i;if(n){X.save();const k=eo(pr(t,L[n],L[n]+.25));X.globalAlpha=k;X.font='600 34px ID';X.textAlign='left';const s=names[n-1],w=X.measureText(s).width,tw=w+92+60,x=W/2-tw/2,y=446;pill(x,y-30,tw,60,30,'rgba(16,17,20,.72)');X.fillStyle='#ff7a00';X.beginPath();X.arc(x+30,y,22,0,7);X.fill();X.fillStyle='#fff';X.fillText(s,x+66,y+2);X.font='800 28px ID';X.textAlign='center';X.fillText(n,x+30,y+2);X.fillStyle='rgba(255,255,255,.6)';X.font='600 26px ID';X.fillText(n+'/8',x+tw-34,y+2);X.restore()}}
window.CUES=CUES;window.END=TM.end;
window.renderAt=t=>{ov=[];all.forEach(o=>{o.visible=false;sc.add(o)});sc.children.filter(o=>o.userData.tmp).forEach(o=>sc.remove(o));lever(0);cs.rotation.set(0,0,0);cs.glass.visible=true;M.led.emissiveIntensity=0;cs.btn.position.y=50.6;lit.intensity=0;spin(0,0);co.screws.forEach(s=>s.position.z=1.65);
 const s=sh.find(s=>t>=s[0]&&t<s[1])||sh[sh.length-1];s[2](t,pr(t,s[0],Math.min(s[1],TM.end)));[c24,cE,cG,cM].forEach(c=>c.visible&&c.reveal(c.k??0));cam.updateMatrixWorld();R.render(sc,cam);
 const g=X.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0e0f11');g.addColorStop(.38,'#25262a');g.addColorStop(.62,'#2e2f33');g.addColorStop(1,'#1a1b1e');X.fillStyle=g;X.fillRect(0,0,W,H);X.drawImage(R.domElement,0,0,W,H);
 const d=X.createLinearGradient(0,0,0,620);d.addColorStop(0,'rgba(10,10,12,.85)');d.addColorStop(1,'rgba(10,10,12,0)');X.fillStyle=d;X.fillRect(0,0,W,620);const vg=X.createRadialGradient(W/2,H*.55,500,W/2,H*.55,1250);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.5)');X.fillStyle=vg;X.fillRect(0,0,W,H);overlay(t)};
window.shots=sh.map(s=>[s[0],Math.min(s[1],TM.end)]);window.jpg=()=>out.toDataURL('image/jpeg',.94);window.ready=1;
