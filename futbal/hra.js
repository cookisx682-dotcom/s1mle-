'use strict';
const $=i=>document.getElementById(i), rnd=(a,b)=>a+Math.random()*(b-a), clamp=(v,a,b)=>v<a?a:v>b?b:v, hyp=Math.hypot;
const FONT='"Barlow Condensed","Arial Narrow",sans-serif';

/* ---------- Tímy ---------- */
const PATS=[['plain','Jednofarebný'],['stripes','Zvislé pásy'],['hoops','Vodorovné'],['halves','Polovice'],['sash','Šerpa'],['check','Šachovnica'],['sleeves','Iné rukávy'],['band','Pás na hrudi']];
const SHAPES=[['shield','Štít'],['circle','Kruh'],['hex','Šesťuholník'],['diamond','Kosoštvorec'],['pennant','Vlajka']];
const ICONS=[['abc','Písmená'],['star','Hviezda'],['bolt','Blesk'],['crown','Koruna'],['mount','Hory'],['flame','Oheň'],['ball','Lopta'],['paw','Labka'],['wave','Vlny']];
const SWATCH=['#ffffff','#111827','#8a94a0','#d7192a','#7a1230','#ff6b1a','#ffd60a','#1f9d4d','#0b4d2c','#22b8cf','#1457d9','#12235c','#6d35c9','#f277b6'];
const mk=(name,c1,c2,sh,num,pat,shape,icon,l1,l2,pl)=>({name,c1,c2,sh,num,pat,logo:{shape,icon,c1:l1,c2:l2},players:pl.split(',').map(s=>{const [n,...m]=s.trim().split(' ');return{n:+n,name:m.join(' ')}})});
const DEFAULTS=[
 mk('Tatranskí vlci','#1457d9','#ffffff','#12235c','#ffffff','sash','shield','mount','#12235c','#ffffff','1 Hudák,4 Kováč,7 Novák,8 Baláž,10 Varga'),
 mk('Ohnivé kométy','#d7192a','#ffd60a','#111827','#ffffff','sleeves','circle','flame','#ffd60a','#d7192a','1 Šimko,3 Polák,6 Tóth,11 Urban,9 Molnár'),
 mk('Zelený blesk','#1f9d4d','#ffffff','#ffffff','#111827','stripes','hex','bolt','#0b4d2c','#ffd60a','1 Krajčí,5 Oravec,14 Lukáč,17 Hruška,9 Benko'),
 mk('Kráľovskí','#ffffff','#6d35c9','#6d35c9','#6d35c9','band','diamond','crown','#6d35c9','#ffffff','1 Gajdoš,2 Mráz,8 Sokol,22 Bielik,10 Král'),
 mk('Riečne vydry','#22b8cf','#12235c','#12235c','#ffffff','halves','circle','wave','#12235c','#22b8cf','1 Vrba,4 Rybár,7 Potočný,18 Blaho,11 Dunaj'),
 mk('Čierne laby','#111827','#ff6b1a','#111827','#ff6b1a','hoops','shield','paw','#ff6b1a','#111827','1 Čierny,13 Medveď,6 Hora,20 Skala,99 Tiger')
];
// skutočné kluby: názov, farby a zostava zo sezóny 2025/26; znaky sú vlastné, nie oficiálne
const club=(txt,...a)=>{const t=mk(...a);t.logo.txt=txt;return t};
const CLUBS=[
 club('RMA','Real Madrid','#ffffff','#d9b44a','#ffffff','#12235c','plain','circle','abc','#12235c','#f3d27a','1 Courtois,3 Militão,7 Vinícius,5 Bellingham,10 Mbappé'),
 club('BAR','FC Barcelona','#a50044','#004d98','#0b2a5b','#ffd60a','stripes','shield','abc','#004d98','#ffd60a','13 J. García,5 Cubarsí,11 Raphinha,10 Yamal,9 Lewandowski'),
 club('ATM','Atlético Madrid','#d7192a','#ffffff','#1b3a8c','#12235c','stripes','shield','abc','#1b3a8c','#ffffff','13 Oblak,2 Giménez,10 Baena,20 Simeone,19 Álvarez'),
 club('MCI','Manchester City','#6cabdd','#ffffff','#ffffff','#12235c','plain','circle','abc','#6cabdd','#12235c','25 Donnarumma,3 Dias,11 Doku,47 Foden,9 Haaland'),
 club('MUN','Manchester United','#d7192a','#111827','#ffffff','#ffffff','plain','shield','abc','#d7192a','#ffd60a','31 Lammens,4 de Ligt,10 Cunha,19 Mbeumo,30 Šeško'),
 club('LIV','Liverpool','#c8102e','#ffffff','#c8102e','#ffffff','plain','shield','abc','#c8102e','#ffffff','1 Alisson,4 van Dijk,7 Wirtz,11 Salah,9 Isak'),
 club('ARS','Arsenal','#e3202f','#ffffff','#ffffff','#ffffff','sleeves','shield','abc','#e3202f','#ffffff','1 Raya,2 Saliba,41 Rice,7 Saka,14 Gyökeres'),
 club('CHE','Chelsea','#1747b5','#ffffff','#1747b5','#ffffff','plain','circle','abc','#1747b5','#ffffff','1 Sánchez,6 Colwill,7 Neto,10 Palmer,20 João Pedro'),
 club('BAY','Bayern Mníchov','#dc052d','#ffffff','#dc052d','#ffffff','plain','circle','abc','#dc052d','#ffffff','1 Neuer,4 Tah,14 Díaz,17 Olise,9 Kane'),
 club('BVB','Borussia Dortmund','#fde100','#111827','#111827','#111827','plain','circle','abc','#fde100','#111827','1 Kobel,4 Schlotterbeck,27 Adeyemi,10 Brandt,9 Guirassy'),
 club('PSG','Paris Saint-Germain','#12235c','#d7192a','#12235c','#ffffff','band','circle','abc','#12235c','#ffffff','30 Chevalier,5 Marquinhos,7 Kvaracchelia,14 Doué,10 Dembélé'),
 club('JUV','Juventus','#ffffff','#111827','#ffffff','#d9a514','stripes','shield','abc','#111827','#ffffff','16 Di Gregorio,3 Bremer,10 Yıldız,7 Conceição,9 Vlahović'),
 club('INT','Inter Miláno','#0b5cb8','#111827','#111827','#ffffff','stripes','circle','abc','#0b5cb8','#ffffff','1 Sommer,95 Bastoni,32 Dimarco,23 Barella,10 Lautaro'),
 club('MIL','AC Miláno','#c8102e','#111827','#ffffff','#ffffff','stripes','shield','abc','#c8102e','#ffffff','16 Maignan,23 Tomori,10 Leão,11 Pulisic,7 Giménez'),
 club('SLO','Slovan Bratislava','#6fb7e9','#ffffff','#6fb7e9','#12235c','plain','shield','abc','#1457d9','#ffffff','71 Takáč,4 Kashia,7 Weiss,11 Barseghyan,10 Tolić')
];
const copy=o=>JSON.parse(JSON.stringify(o));
const KEY='maly-futbal-1';
let S={v:2,teams:copy([...CLUBS,...DEFAULTS]),h:0,a:1,goals:5,diff:0,mute:false};
try{const o=JSON.parse(localStorage.getItem(KEY));if(o&&o.teams&&o.teams.length>1&&o.teams.every(t=>t.players&&t.players.length===5&&t.logo)){
 if(!o.v){ // staršie uloženie: nechaj upravené tímy a pridaj kluby
  const same=i=>o.teams[i]&&DEFAULTS.some(d=>JSON.stringify(d)===JSON.stringify(o.teams[i])),n=o.teams.length;
  if(same(o.h)&&same(o.a)){o.h=n;o.a=n+1}o.teams.push(...copy(CLUBS));o.v=2}
 S=Object.assign(S,o)}}catch(e){}
S.h=clamp(S.h|0,0,S.teams.length-1);S.a=clamp(S.a|0,0,S.teams.length-1);if(S.h===S.a)S.a=(S.h+1)%S.teams.length;
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}};
const rgb=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
const lum=h=>{const c=rgb(h);return c[0]*.3+c[1]*.59+c[2]*.11};
const cdist=(a,b)=>{const p=rgb(a),q=rgb(b);return hyp(p[0]-q[0],p[1]-q[1],p[2]-q[2])};
const code=t=>(t.logo.txt||t.name.normalize('NFC').replace(/[^\p{L}\d]/gu,'').slice(0,3)||'TÍM').toUpperCase();
const initials=t=>{const w=t.name.trim().split(/\s+/).filter(Boolean);return ((w.length>1?w[0][0]+w[1][0]:(w[0]||'T').slice(0,2))).toUpperCase()};

/* ---------- Kreslenie znaku a dresu ---------- */
const SHP={shield:'M50 4C64 12 78 15 91 15C93 55 82 82 50 97C18 82 7 55 9 15C22 15 36 12 50 4Z',circle:'M50 4A46 46 0 1 1 49.9 4Z',hex:'M50 3L91 26V74L50 97L9 74V26Z',diamond:'M50 2L96 50L50 98L4 50Z',pennant:'M12 6H88V72L50 97L12 72Z'};
const ICO={star:'M50 22L58 41L79 43L63 56L68 77L50 66L32 77L37 56L21 43L42 41Z',bolt:'M56 18L28 55H47L42 83L72 44H53Z',crown:'M24 68L20 34L36 48L50 26L64 48L80 34L76 68ZM24 72H76V78H24Z',mount:'M16 72L40 32L52 52L60 41L84 72Z',flame:'M52 18C56 34 74 42 72 60C71 74 61 81 50 81C38 81 28 73 28 60C28 50 35 45 37 36C42 40 44 44 44 49C51 42 54 31 52 18Z',paw:'M50 50C62 50 70 62 68 71C66 79 57 76 50 76C43 76 34 79 32 71C30 62 38 50 50 50ZM25 42a7 9 0 1 0 14 0a7 9 0 1 0 -14 0ZM61 42a7 9 0 1 0 14 0a7 9 0 1 0 -14 0ZM41 31a7 9 0 1 0 14 0a7 9 0 1 0 -14 0Z',wave:'M18 38q8 -10 16 0t16 0t16 0t16 0v8q-8 10 -16 0t-16 0t-16 0t-16 0ZM18 58q8 -10 16 0t16 0t16 0t16 0v8q-8 10 -16 0t-16 0t-16 0t-16 0Z'};
function drawLogo(g,t,x,y,s){
 const l=t.logo,p=new Path2D(SHP[l.shape]||SHP.shield);
 g.save();g.translate(x,y);g.scale(s/100,s/100);
 g.fillStyle=l.c1;g.fill(p);g.save();g.clip(p);g.lineWidth=12;g.strokeStyle=l.c2;g.stroke(p);g.restore();
 g.lineWidth=2;g.strokeStyle='rgba(0,0,0,.35)';g.stroke(p);
 g.fillStyle=l.c2;
 if(l.icon==='abc'){g.font='800 46px '+FONT;g.textAlign='center';g.textBaseline='middle';const a=l.txt||initials(t);if(a.length>2)g.font='800 38px '+FONT;g.fillText(a,50,51,64)}
 else if(l.icon==='ball'){g.beginPath();g.arc(50,49,25,0,7);g.fill();g.fillStyle=l.c1;g.strokeStyle=l.c1;g.lineWidth=3;
  const pt=(r,i)=>[50+r*Math.sin(i*1.2566),49-r*Math.cos(i*1.2566)];
  g.beginPath();for(let i=0;i<5;i++)g.lineTo(...pt(10,i));g.fill();
  for(let i=0;i<5;i++){g.beginPath();g.moveTo(...pt(10,i));g.lineTo(...pt(20,i));g.stroke()}}
 else g.fill(new Path2D(ICO[l.icon]||ICO.star));
 g.restore();
}
function logoURL(t){const c=document.createElement('canvas');c.width=c.height=128;drawLogo(c.getContext('2d'),t,2,2,124);return c.toDataURL()}
function drawShirt(g,k,W,H){
 // W = celý obvod; predok je v prvej polovici, chrbát v druhej
 const half=W/2;g.fillStyle=k.c1;g.fillRect(0,0,W,H);g.fillStyle=k.c2;
 for(let s=0;s<2;s++){g.save();g.beginPath();g.rect(s*half,0,half,H);g.clip();g.translate(s*half,0);
  if(k.pat==='stripes')for(let i=0;i<4;i++)g.fillRect(half*(i*2+.5)/8,0,half/8,H);
  if(k.pat==='hoops')for(let i=0;i<5;i++)g.fillRect(0,H*(.12+i*.2),half,H*.1);
  if(k.pat==='halves')g.fillRect(s?0:half/2,0,half/2,H);
  if(k.pat==='band')g.fillRect(0,H*.52,half,H*.24);
  if(k.pat==='check')for(let a=0;a<6;a++)for(let b=0;b<9;b++)if((a+b)%2)g.fillRect(a*half/6,b*H/9,half/6,H/9);
  if(k.pat==='sash'){g.beginPath();if(s){g.moveTo(half*.12,H*.25);g.lineTo(half*.42,H*.25);g.lineTo(half,H*.9);g.lineTo(half,H*1.2);g.lineTo(half*.8,H*1.1)}else{g.moveTo(half*.88,H*.25);g.lineTo(half*.58,H*.25);g.lineTo(0,H*.9);g.lineTo(0,H*1.2);g.lineTo(half*.2,H*1.1)}g.fill()}
  g.restore()}
}
function shirtTex(t,k,pl){
 const c=document.createElement('canvas');c.width=512;c.height=384;const g=c.getContext('2d');
 drawShirt(g,k,512,384);
{ // tiene a záhyby látky
  for(const[x,a]of[[0,.2],[256,.2],[512,.2]]){const l=g.createLinearGradient(x-70,0,x+70,0);l.addColorStop(0,'rgba(0,0,20,0)');l.addColorStop(.5,'rgba(0,0,20,'+a+')');l.addColorStop(1,'rgba(0,0,20,0)');g.fillStyle=l;g.fillRect(x-70,0,140,384)}
  const b=g.createLinearGradient(0,280,0,384);b.addColorStop(0,'rgba(0,0,20,0)');b.addColorStop(1,'rgba(0,0,20,.22)');g.fillStyle=b;g.fillRect(0,280,512,104);
  g.lineCap='round';for(let i=0;i<16;i++){const x=(i*67)%512,y=230+(i*41)%130,d=i%2?1:-1;for(const[c,o]of[['rgba(0,0,20,.10)',0],['rgba(255,255,255,.13)',5]]){g.strokeStyle=c;g.lineWidth=5;g.beginPath();g.moveTo(x,y+o);g.quadraticCurveTo(x+d*22,y+10+o,x+d*48,y+34+o);g.stroke()}}}
 g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.fillStyle=k.num;g.strokeStyle=lum(k.num)>130?'#0b1220':'#ffffff';
 const w=(s,x,y,px,m,lw)=>{g.font='800 '+px+'px '+FONT;g.lineWidth=lw;g.strokeText(s,x,y,m);g.fillText(s,x,y,m)};
 w(pl.name.toUpperCase(),384,176,40,176,7);w(String(pl.n),384,268,146,150,9);w(String(pl.n),112,268,84,90,7);
 drawLogo(g,t,150,158,58);
 const x=new THREE.CanvasTexture(c);x.anisotropy=8;x.encoding=THREE.sRGBEncoding;return x;
}

/* ---------- 3D scéna ---------- */
const HW=14,HL=23,GW=3.3,GH=2.6;
const R=new THREE.WebGLRenderer({canvas:$('c'),antialias:true,powerPreference:'high-performance'});
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.outputEncoding=THREE.sRGBEncoding;
const col=c=>new THREE.Color(c).convertSRGBToLinear();
let PR=Math.min(devicePixelRatio||1,2);
const scene=new THREE.Scene();scene.background=new THREE.Color('#8fd0f2');scene.fog=new THREE.Fog(0,55,170);scene.fog.color=col('#bfe4f7');
const cam=new THREE.PerspectiveCamera(50,1,.1,220);
scene.add(new THREE.HemisphereLight(col('#dcefff'),col('#7fae78'),.62));
const sun=new THREE.DirectionalLight(col('#fff0d0'),1.02);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;scene.add(sun,sun.target);
const lam=(c,o)=>new THREE.MeshLambertMaterial(Object.assign({color:col(c)},o));
const mesh=(g,m,x,y,z,sh)=>{const o=new THREE.Mesh(g,m);o.position.set(x||0,y||0,z||0);o.castShadow=sh!==false;return o};
function canvasTex(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.anisotropy=8;t.encoding=THREE.sRGBEncoding;return t}
// obloha: prechod, slnko a odlesky na postavách a lopte
let ENV;{
 const sky=canvasTex(512,512,(g,W,H)=>{const l=g.createLinearGradient(0,0,0,H*.52);l.addColorStop(0,'#1f7fd1');l.addColorStop(.55,'#6dbdf0');l.addColorStop(1,'#d9f1fb');g.fillStyle=l;g.fillRect(0,0,W,H);
  const s=g.createRadialGradient(150,150,0,150,150,130);s.addColorStop(0,'rgba(255,250,225,1)');s.addColorStop(.12,'rgba(255,246,210,.75)');s.addColorStop(1,'rgba(255,246,210,0)');g.fillStyle=s;g.fillRect(0,0,W,H);g.fillStyle='#4f9a57';g.fillRect(0,H*.53,W,H)});
 const dome=new THREE.Mesh(new THREE.SphereGeometry(150,32,20),new THREE.MeshBasicMaterial({map:sky,side:1,fog:false,depthWrite:false}));dome.renderOrder=-1;
 const es=new THREE.Scene();es.add(dome.clone());const pg=new THREE.PMREMGenerator(R);ENV=pg.fromScene(es,.03,.1,300).texture;pg.dispose();scene.add(dome)}
const std=(c,o)=>new THREE.MeshStandardMaterial(Object.assign({color:col(c),roughness:.72,envMap:ENV,envMapIntensity:.38},o));
const detail=canvasTex(256,256,(g)=>{g.fillStyle='#808080';g.fillRect(0,0,256,256);g.lineWidth=1.6;for(let i=0;i<5200;i++){const x=Math.random()*256,y=Math.random()*256,v=Math.random()*255|0,a=rnd(-3,3),b=rnd(4,10);g.strokeStyle=`rgba(${v},${v},${v},.55)`;for(const X of[0,-256])for(const Y of[0,-256]){g.beginPath();g.moveTo(x+X,y+Y);g.lineTo(x+a+X,y+b+Y);g.stroke()}}});detail.encoding=THREE.LinearEncoding;detail.wrapS=detail.wrapT=THREE.RepeatWrapping;
function grass(m,a,b){m.onBeforeCompile=h=>{h.uniforms.dt={value:detail};h.fragmentShader='uniform sampler2D dt;\n'+h.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\nfloat dd=texture2D(dt,vUv*vec2('+a+'.,'+b+'.)).r*.6+texture2D(dt,vUv*vec2(2.7,4.1)).r*.4;diffuseColor.rgb*=.5+dd*1.;')};return m}
{ // trávnik a čiary
 const P=2,s=1024/((HW+P)*2),h=Math.round((HL+P)*2*s);
 const t=canvasTex(1024,h,(g,W,H)=>{
  g.fillStyle='#3f9c46';g.fillRect(0,0,W,H);
  for(let i=0;i<10;i++)if(i%2){g.fillStyle='#56b554';g.fillRect(0,H*i/10,W,H/10)}
  for(let i=0;i<8;i+=2){g.fillStyle='rgba(255,255,190,.075)';g.fillRect(W*i/8,0,W/8,H)}
  for(const y of[0,H/2,H]){const q=g.createRadialGradient(W/2,y,10,W/2,y,170);q.addColorStop(0,'rgba(150,140,70,.28)');q.addColorStop(1,'rgba(150,140,70,0)');g.fillStyle=q;g.fillRect(0,y-170,W,340)}
  for(let i=0;i<9000;i++){g.fillStyle=i%2?'rgba(255,255,255,.05)':'rgba(0,40,0,.06)';g.fillRect(Math.random()*W,Math.random()*H,2,5)}
  g.translate(W/2,H/2);g.scale(s,s);g.strokeStyle='#fff';g.fillStyle='#fff';g.lineWidth=.14;
  g.strokeRect(-HW,-HL,HW*2,HL*2);g.beginPath();g.moveTo(-HW,0);g.lineTo(HW,0);g.stroke();
  g.beginPath();g.arc(0,0,3.6,0,7);g.stroke();g.beginPath();g.arc(0,0,.22,0,7);g.fill();
  for(const d of[-1,1]){g.strokeRect(-6.5,d>0?HL-6:-HL,13,6);g.beginPath();g.arc(0,d*(HL-7.5),.18,0,7);g.fill();
   g.beginPath();if(d>0)g.arc(0,HL-6,2.6,Math.PI,0);else g.arc(0,-HL+6,2.6,0,Math.PI);g.stroke()}
 });
 const f=mesh(new THREE.PlaneGeometry((HW+P)*2,(HL+P)*2),grass(lam('#fff',{map:t}),12,19),0,0,0,false);f.rotation.x=-Math.PI/2;f.receiveShadow=true;scene.add(f);
 const o=mesh(new THREE.PlaneGeometry(260,260),grass(lam('#3a8a40',{map:canvasTex(4,4,g=>{g.fillStyle='#fff';g.fillRect(0,0,4,4)})}),90,90),0,-.03,0,false);o.rotation.x=-Math.PI/2;scene.add(o);
}
const netTex=canvasTex(64,64,(g)=>{g.strokeStyle='#fff';g.lineWidth=5;g.strokeRect(0,0,64,64)});netTex.wrapS=netTex.wrapT=THREE.RepeatWrapping;
function net(w,h,cell,op){const g=new THREE.PlaneGeometry(w,h),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*w/cell,u.getY(i)*h/cell);
 return mesh(g,new THREE.MeshBasicMaterial({map:netTex,transparent:true,opacity:op,side:2,depthWrite:false}),0,0,0,false)}
const white=std('#f4f6f5',{roughness:.35});
for(const d of[-1,1]){ // bránky
 const G=new THREE.Group();G.position.z=d*HL;if(d<0)G.rotation.y=Math.PI;
 const c=(l)=>new THREE.CylinderGeometry(.09,.09,l,10);
 for(const x of[-GW,GW])G.add(mesh(c(GH),white,x,GH/2,0));
 const b=mesh(c(GW*2+.18),white,0,GH,0);b.rotation.z=Math.PI/2;G.add(b);
 const n=net(GW*2,GH,.32,.75);n.position.set(0,GH/2,1.7);G.add(n);
 for(const x of[-GW,GW]){const q=net(1.7,GH,.32,.6);q.rotation.y=Math.PI/2;q.position.set(x,GH/2,.85);G.add(q)}
 const r=net(GW*2,1.7,.32,.6);r.rotation.x=Math.PI/2;r.position.set(0,GH,.85);G.add(r);
 for(const x of[-1,1]){const w=HW+.7-GW,k=net(w,3.2,.8,.28);k.position.set(x*(GW+w/2),2.6,.1);G.add(k);} // sieť za bránkou
 const k=net(GW*2,4.2-GH,.8,.28);k.position.set(0,GH+(4.2-GH)/2,.1);G.add(k);scene.add(G);
}
{ // rohové zástavky a stožiare s reflektormi
 const red=lam('#ff3d1f',{side:2}),fg=new THREE.BufferGeometry();fg.setAttribute('position',new THREE.BufferAttribute(new Float32Array([0,1.7,0,0,1.25,0,.55,1.48,0]),3));fg.computeVertexNormals();
 for(const x of[-1,1])for(const z of[-1,1]){const G=new THREE.Group();G.add(mesh(new THREE.CylinderGeometry(.035,.035,1.7,6),white,0,.85,0),mesh(fg,red));if(x>0)G.scale.x=-1;G.position.set(x*HW,0,z*HL);scene.add(G)}
 const pole=lam('#c9d2ce'),box=lam('#5c6864'),lampM=new THREE.MeshBasicMaterial({color:'#fffbe8',fog:false});
 for(const x of[-1,1]){const G=new THREE.Group();G.add(mesh(new THREE.CylinderGeometry(.3,.5,24,8),pole,0,12,0,false),mesh(new THREE.BoxGeometry(6,3.4,.5),box,0,25,0,false));for(let i=0;i<12;i++)G.add(mesh(new THREE.CircleGeometry(.55,14),lampM,(i%4-1.5)*1.4,24+(i/4|0)*1.05,.27,false));G.position.set(x*23,0,-(HL+13));G.rotation.y=-x*.55;scene.add(G)}
}
/* mantinely s názvami tímov */
const boards=[];
function board(w,x,z,ry,who){const m=mesh(new THREE.BoxGeometry(w,1,.16),[white,white,white,white,lam('#fff'),lam('#fff')],x,.5,z,true);m.rotation.y=ry;m.userData={who,w};boards.push(m);scene.add(m)}
for(const x of[-1,1])for(let i=0;i<4;i++)board(HL/2,x*(HW+.75),-HL+HL/4+i*HL/2,-x*Math.PI/2,(i+(x>0?1:0))%2);
for(const d of[-1,1])for(const x of[-1,1]){const w=HW+.75-GW;board(w,x*(GW+w/2),d*(HL+.12),d>0?Math.PI:0,x>0?1:0)}
function paintBoards(A,B){
 [A,B].forEach((t,i)=>{const T=canvasTex(1024,96,(g,W,H)=>{g.fillStyle=t.logo.c1;g.fillRect(0,0,W,H);g.fillStyle=t.logo.c2;g.font='800 66px '+FONT;g.textBaseline='middle';g.textAlign='center';g.fillText(t.name.toUpperCase(),W/2,H/2+4,W-240);drawLogo(g,t,14,8,80);drawLogo(g,t,W-94,8,80)});
  boards.forEach(b=>{if(b.userData.who===i){const o=b.material[4].map;b.material[4].map=T;b.material[4].needsUpdate=true;if(o)o.dispose()}})});
}
/* tribúny a diváci */
const crowds=[];
{ const conc=lam('#c4ccc8'),side=lam('#8d9b96'),edge=lam('#1457d9'),glow=new THREE.MeshBasicMaterial({color:'#fffbe8'}),seatM=[lam('#1d4fb8'),lam('#2a61cf')],seats=[];
 const stand=(len,x,z,ry)=>{const G=new THREE.Group();G.position.set(x,0,z);G.rotation.y=ry;
  for(let r=0;r<7;r++){const s=mesh(new THREE.BoxGeometry(len,.8+r*.8,1.2),conc,0,(.8+r*.8)/2,-r*1.2,false);G.add(s,mesh(new THREE.BoxGeometry(len-.3,.62,.12),seatM[r%2],0,1.1+r*.8,-r*1.2-.42,false))}
  for(const e of[-1,1])G.add(mesh(new THREE.BoxGeometry(.25,7.2,9),side,e*(len/2+.12),3.6,-3.6,false));G.add(mesh(new THREE.BoxGeometry(len,11,.2),side,0,5.5,-8.9,false),mesh(new THREE.BoxGeometry(len,.55,.12),edge,0,10.75,.05,false));
  for(let i=0;i<len/6;i++)G.add(mesh(new THREE.BoxGeometry(3,.12,.4),glow,(i+.5)*6-len/2,10.6,-1.2,false));
  const roof=mesh(new THREE.BoxGeometry(len,.25,9),lam('#ffffff'),0,11,-4.5,false);roof.rotation.x=.08;G.add(roof);
  for(let i=0;i<=4;i++)G.add(mesh(new THREE.CylinderGeometry(.14,.14,11,6),conc,(i/4-.5)*(len-1),5.5,-8.6,false));
  G.updateMatrixWorld(true);
  for(let r=0;r<7;r++)for(let i=0;i<len/.85;i++)if(Math.random()<.8)seats.push(new THREE.Vector3((i+.5)*.85-len/2+rnd(-.1,.1),.8+r*.8,-r*1.2).applyMatrix4(G.matrixWorld));
  scene.add(G)};
 stand(48,-(HW+5),0,Math.PI/2);stand(48,HW+5,0,-Math.PI/2);stand(30,0,-(HL+6),0);
 const bg=new THREE.CylinderGeometry(.2,.29,.75,8),hg=new THREE.SphereGeometry(.18,9,7),ag=new THREE.CylinderGeometry(.06,.07,.62,5),hr=new THREE.SphereGeometry(.195,8,5,0,6.3,0,1.5);
 for(let k=0;k<2;k++){const L=seats.filter((_,i)=>i%2===k),G=new THREE.Group(),b=new THREE.InstancedMesh(bg,lam('#fff'),L.length),h=new THREE.InstancedMesh(hg,lam('#fff'),L.length),m=new THREE.Matrix4(),c=new THREE.Color();
  L.forEach((p,i)=>{m.makeTranslation(p.x,p.y+.38,p.z);b.setMatrixAt(i,m);m.makeTranslation(p.x,p.y+.92,p.z);h.setMatrixAt(i,m);h.setColorAt(i,c.set(['#f2c9a5','#d9a377','#a86f47','#6e4529'][Math.random()*4|0]).convertSRGBToLinear());b.setColorAt(i,c.set('#fff'))});
  const U=L.filter((_,i)=>i%3===0),am=new THREE.InstancedMesh(ag,lam('#fff'),U.length*2),hm=new THREE.InstancedMesh(hr,lam('#fff'),L.length),q=new THREE.Object3D();
  U.forEach((p,i)=>{for(const e of[0,1]){q.position.set(p.x+(e?.27:-.27),p.y+.95,p.z);q.rotation.z=e?-.35:.35;q.updateMatrix();am.setMatrixAt(i*2+e,q.matrix);am.setColorAt(i*2+e,c.set('#d9a377').convertSRGBToLinear())}});
  L.forEach((p,i)=>{m.makeTranslation(p.x,p.y+.96,p.z-.02);hm.setMatrixAt(i,m);hm.setColorAt(i,c.set(['#2a1a12','#6b3f1d','#14110f','#c98f3a','#1457d9','#d7192a'][Math.random()*6|0]).convertSRGBToLinear())});
  for(const x of[b,h,am,hm])x.frustumCulled=false;G.add(b,h,am,hm);G.userData={L,b};crowds.push(G);scene.add(G)}
 // stromy a mraky v pozadí
 const tg=new THREE.IcosahedronGeometry(3,2),tm=[lam('#2c7040'),lam('#47894a')];
 for(let i=0;i<34;i++){const a=i/34*6.283,t=mesh(tg,tm[i%2],Math.sin(a)*rnd(52,62),rnd(1,3),Math.cos(a)*rnd(56,68),false);t.scale.setScalar(rnd(1,1.9));if(t.position.z<20)scene.add(t)}
 const cm=new THREE.MeshBasicMaterial({color:'#fff',fog:false});
 for(let i=0;i<7;i++){const G=new THREE.Group();for(let j=0;j<4;j++){const s=mesh(tg,cm,j*3.6-5,rnd(-.5,.6),0,false);s.scale.set(1.2,rnd(.5,.9),.6);G.add(s)}G.position.set(i*24-72,rnd(24,38),-100);scene.add(G)}
}
function paintCrowd(k0,k1){const c=new THREE.Color();for(const G of crowds){const{L,b}=G.userData;L.forEach((p,i)=>{const h=p.x<0?k0:k1;b.setColorAt(i,c.set(Math.random()<.18?'#f4f4f4':Math.random()<.7?h.c1:h.c2).convertSRGBToLinear())});b.instanceColor.needsUpdate=true}}

/* ---------- Postavička ---------- */
// časti každého kĺbu sa spoja do jednej siete s farbami vo vrcholoch, aby mobil kreslil málo objektov
const bakeO=new THREE.Object3D();
function bake(parts){
 const P=[],N=[],C=[];
 for(const [geo,c,x=0,y=0,z=0,rx=0,ry=0,rz=0,sx=1,sy=sx,sz=sx] of parts){bakeO.position.set(x,y,z);bakeO.rotation.set(rx,ry,rz);bakeO.scale.set(sx,sy,sz);bakeO.updateMatrix();
  const g=(geo.index?geo.toNonIndexed():geo.clone()).applyMatrix4(bakeO.matrix),k=col(c),p=g.attributes.position.array,n=g.attributes.normal.array;
  for(let i=0;i<p.length;i++){P.push(p[i]);N.push(n[i])}for(let i=0;i<p.length/3;i++)C.push(k.r,k.g,k.b)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));return g}
const GEO=(()=>{const cy=(a,b,h,y,n)=>{const g=new THREE.CylinderGeometry(a,b,h,n||14);g.translate(0,y,0);return g},la=(p,n)=>new THREE.LatheGeometry(new THREE.SplineCurve(p.map(q=>new THREE.Vector2(q[0],q[1]))).getPoints(p.length*2),n||14);
 const torso=new THREE.LatheGeometry([[.2,-.05],[.207,.08],[.216,.18],[.238,.28],[.258,.38],[.255,.47],[.212,.55],[.12,.6],[.07,.62]].map(p=>new THREE.Vector2(p[0],p[1])),32,-Math.PI/2);torso.scale(1,1,.66);torso.computeVertexNormals();
 const pelvis=new THREE.SphereGeometry(.218,20,12);pelvis.scale(1,.75,.72);
 const S=(r,a,b)=>new THREE.SphereGeometry(r,a||12,b||9);
 return{torso,pelvis,ball:S(1),low:S(1,8,6),head:S(.17,22,16),hair:new THREE.SphereGeometry(.184,20,12,0,6.3,0,1.72),neck:cy(.066,.08,.13,.64),
 collar:new THREE.TorusGeometry(.085,.017,8,20),sleeve:cy(.082,.098,.25,-.1),cuff:cy(.0995,.1,.03,-.225),arm:la([[.05,-.38],[.05,-.33],[.058,-.25],[.05,-.18]]),fore:la([[.034,-.27],[.044,-.18],[.054,-.08],[.048,.01]]),
 sLeg:cy(.112,.138,.3,-.12,16),trim:cy(.139,.14,.025,-.265,16),thigh:la([[.062,-.4],[.074,-.32],[.09,-.22]]),sock:la([[.046,-.38],[.05,-.3],[.073,-.17],[.07,-.08],[.062,-.03]]),band:cy(.069,.073,.045,-.075),box:new THREE.BoxGeometry(1,1,1),cone:new THREE.ConeGeometry(1,1,7)}})();
const SKIN=['#f0bf98','#dda274','#a86c42','#6d4228','#eab48a'],HAIR=['#2a1a12','#5e3517','#14110f','#c48a35','#7a3f1a'],BOOT=['#ff4d1f','#f4f6f5','#b8f000','#15171a','#22b8cf'];
const VM=std('#ffffff',{vertexColors:true}),shade=(c,f)=>'#'+rgb(c).map(v=>clamp(Math.round(v*f),0,255).toString(16).padStart(2,'0')).join('');
const HST=['Krátke','Ježko','Kučery','Číro','Cop'];
const looks=p=>{let h=p.n*7;for(const c of p.name)h=(h*31+c.charCodeAt(0))%9973;const ok=(v,d)=>Number.isInteger(v)&&v>=0&&v<5?v:d;return{sk:ok(p.sk,h%5),hs:ok(p.hs,[0,1,0,2,3,0,4,1][h%8]),hc:ok(p.hc,(h>>3)%5)}};
function hairs(st,h){const G=GEO;
 if(st===0)return[[G.hair,h,0,.012,-.014,-.42]];
 if(st===1)return[[G.hair,h,0,.01,-.016,-.45],...[-.09,-.03,.03,.09].map((x,i)=>[G.cone,h,x,.17-Math.abs(x)*.35,.07,.9,0,-x*3,.05,.13,.05]),...[-.06,0,.06].map(x=>[G.cone,h,x,.19-Math.abs(x)*.3,-.01,.4,0,-x*3,.055,.12,.055])];
 if(st===2)return Array.from({length:22},(_,i)=>{const a=i*2.4,y=1-i/22*.95,q=Math.sqrt(1-y*y);return[G.low,h,Math.cos(a)*q*.155,.03+y*.15,Math.sin(a)*q*.15-.035,0,0,0,.062]});
 if(st===3)return[[G.head,shade(h,1.15),0,.009,-.012,0,0,0,1.02,.99,1.0],...Array.from({length:6},(_,i)=>[G.low,h,0,.1+Math.sin(i*.55)*.09,.1-i*.048,0,0,0,.04,.05,.045])];
 return[[G.hair,h,0,.012,-.014,-.38],[G.ball,h,0,-.05,-.1,0,0,0,.15,.13,.09],[G.ball,h,0,.06,-.2,0,0,0,.06]]}
function figure(t,k,pl,idx){
 const g=new THREE.Group(),body=new THREE.Group(),up=new THREE.Group(),tex=shirtTex(t,k,pl),lk=looks(pl),sk=SKIN[lk.sk],hc=HAIR[lk.hc],bt=BOOT[pl.n%5],G=GEO,geos=[];
 const J=(par,parts)=>{const q=bake(parts);geos.push(q);const m=new THREE.Mesh(q,VM);m.castShadow=m.receiveShadow=true;par.add(m)};
 const tm=std('#fff',{map:tex,roughness:.8});body.add(up);g.add(body);body.position.y=.84;
 const slL=k.pat==='sleeves'||k.pat==='halves'?k.c2:k.c1,slR=k.pat==='sleeves'?k.c2:k.c1,tr=k.pat==='sleeves'?k.c1:k.c2;
 const to=mesh(G.torso,tm);to.receiveShadow=true;up.add(to);J(up,[[G.neck,sk],[G.collar,tr,0,.607,.002,Math.PI/2+.12,0,0,1,.8,1]]);J(body,[[G.pelvis,k.sh,0,-.02,0]]);
 const head=new THREE.Group();head.position.y=.82;up.add(head);const dk=shade(sk,.78);
 J(head,[[G.head,sk,0,0,0,0,0,0,.95,1.05,1],[G.ball,sk,0,-.085,.045,0,0,0,.105,.085,.105],[G.ball,sk,-.165,-.01,-.005,0,0,0,.022,.042,.032],[G.ball,sk,.165,-.01,-.005,0,0,0,.022,.042,.032],[G.ball,shade(sk,.95),0,-.03,.168,0,0,0,.021,.03,.026],
  ...[-1,1].flatMap(e=>[[G.ball,'#ffffff',e*.058,.012,.143,0,0,0,.029,.022,.02],[G.ball,'#1b2430',e*.056,.012,.157,0,0,0,.013,.016,.01],[G.box,hc,e*.06,.056,.153,-.2,e*.3,-e*.1,.058,.013,.02]]),
  [G.ball,shade(sk,.62),0,-.095,.141,0,0,0,.036,.008,.012],[G.ball,dk,0,-.062,.156,0,0,0,.014,.005,.01],...hairs(lk.hs,hc)]);
 const limb=(x,cl)=>{const a=new THREE.Group(),f=new THREE.Group(),e=Math.sign(x);a.position.set(x,.475,0);f.position.y=-.34;a.add(f);
  J(a,[[G.ball,cl,0,.01,0,0,0,0,.09,.085,.085],[G.sleeve,cl],[G.cuff,tr],[G.arm,sk]]);const hd=k.gk?'#f4f6f5':sk,q=k.gk?1.65:1;
  J(f,[[G.ball,sk,0,0,0,0,0,0,.05],[G.fore,sk],[G.ball,hd,0,-.3,0,0,0,0,.034*q,.06*q,.048*q],[G.ball,hd,-e*.02*q,-.285,.045*q,.4,0,0,.018*q,.038*q,.018*q]]);up.add(a);return[a,f]};
 const leg=x=>{const a=new THREE.Group(),f=new THREE.Group(),e=Math.sign(x);a.position.set(x,-.06,0);f.position.y=-.38;a.add(f);
  J(a,[[G.sLeg,k.sh],[G.trim,k.c1===k.sh?k.c2:k.c1],[G.thigh,sk]]);
  J(f,[[G.ball,sk,0,-.005,.004,0,0,0,.066,.07,.068],[G.sock,k.c1],[G.band,k.c2],[G.ball,bt,0,-.4,-.015,0,0,0,.062,.055,.075],[G.ball,bt,0,-.415,.075,0,0,0,.064,.042,.115],[G.box,shade(bt,.35),0,-.449,.045,0,0,0,.085,.016,.2],[G.box,'#ffffff',e*.052,-.405,.04,0,0,.2,.012,.012,.07]]);body.add(a);return[a,f]};
 const [aL,fL]=limb(.285,slL),[aR,fR]=limb(-.285,slR),[lL,kL]=leg(.11),[lR,kR]=leg(-.11);
 return{g,body,up,head,aL,aR,fL,fR,lL,lR,kL,kR,ph:Math.random()*6,free(){tex.dispose();tm.dispose();geos.forEach(q=>q.dispose());if(g.parent)g.parent.remove(g)}};
}
function pose(f,sp,dt,o){ // sp = rýchlosť, o = stav
 o=o||{};f.ph+=dt*(sp>.4?3.2+sp*1.55:1.6);const s=Math.sin(f.ph),a=clamp(sp/6,0,1)*.95,L=(j,v)=>{j.rotation.x+=(v-j.rotation.x)*Math.min(1,dt*18)};
 let bx=clamp(sp/7,0,1)*.16,by=.84+Math.abs(Math.cos(f.ph))*.05*a,bz=0,z=.1;
 let A=[-s*a-.05,s*a-.05],G=[s*a,-s*a],K=[a*Math.max(0,-Math.cos(f.ph))*1.3+.04,a*Math.max(0,Math.cos(f.ph))*1.3+.04],F=-.25-a*1.1;
 if(o.kick>0){const q=o.kick/.3;G[1]=q>.6?.8:-1.3;K[1]=q>.6?1.2:.05;A=[-.9,.7]}
 if(o.slide>0){bx=-1.05;by=.34;G=[-1.15,-.5];K=[.05,.9];A=[.6,.6]}
 if(o.dive){bz=-o.dive*1.35;by=.62;A=[-2.9,-2.9];F=-.1;G=[.2,-.3]}
 if(o.hd>0){bx=o.hd>.17?-.35:.55;by=1.25;G=[.3,-.4];K=[.8,1];A=[-1,-1]}
 if(o.hold){A=[-1.15,-1.15];F=-.6;z=-.1}
 if(o.joy){A=[-2.8,-2.8];F=-.15;z=.35;by+=Math.abs(Math.sin(f.ph*1.2))*.25}
 if(o.stun>0&&!o.slide){bx=.35}
 L(f.aL,A[0]);L(f.aR,A[1]);L(f.fL,F);L(f.fR,F);L(f.lL,G[0]);L(f.lR,G[1]);L(f.kL,K[0]);L(f.kR,K[1]);
 f.aL.rotation.z=z;f.aR.rotation.z=-z;L(f.body,bx);f.body.rotation.z+=(bz-f.body.rotation.z)*Math.min(1,dt*14);f.body.position.y+=(by-f.body.position.y)*Math.min(1,dt*16);
}

/* ---------- Lopta ---------- */
const BR=.27,ballM=mesh(new THREE.SphereGeometry(BR,28,20),std('#fff',{roughness:.32,envMapIntensity:.6,map:canvasTex(256,128,(g,W,H)=>{g.fillStyle='#fff';g.fillRect(0,0,W,H);g.fillStyle='#16181c';for(const[y,n,o]of[[0,1,0],[38,5,0],[90,5,.5],[128,1,0]])for(let i=0;i<n;i++){const x=(i+o)*W/n+(n>1?20:0);g.beginPath();if(n===1)g.rect(0,y-9,W,18);else for(let j=0;j<5;j++)g.lineTo(x+13*Math.sin(j*1.257),y-12*Math.cos(j*1.257));g.fill()}})}));scene.add(ballM);
const B={x:0,y:BR,z:0,vx:0,vy:0,vz:0};
const blob=new THREE.InstancedMesh(new THREE.PlaneGeometry(1.5,1.5).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({transparent:true,depthWrite:false,opacity:.42,map:canvasTex(64,64,g=>{const q=g.createRadialGradient(32,32,2,32,32,32);q.addColorStop(0,'rgba(5,30,12,1)');q.addColorStop(1,'rgba(5,30,12,0)');g.fillStyle=q;g.fillRect(0,0,64,64)})}),11);blob.frustumCulled=false;blob.position.y=.012;scene.add(blob);
const TR=10,trail=new THREE.InstancedMesh(new THREE.SphereGeometry(BR,10,8),new THREE.MeshBasicMaterial({color:'#ffffff',transparent:true,opacity:.16,depthWrite:false}),TR),tq=[];trail.frustumCulled=false;scene.add(trail);
const fxm=new THREE.Matrix4();
function fx(){const L=M?M.P:show3.map(f=>f.g.position);for(let i=0;i<10;i++){const p=L[i];fxm.makeScale(p?1:0,1,p?1:0);if(p)fxm.setPosition(p.x,0,p.z);blob.setMatrixAt(i,fxm)}
 const q=ballM.visible?clamp(.5-B.y*.06,.15,.5):0;fxm.makeScale(q,1,q);fxm.setPosition(B.x,.004,B.z);blob.setMatrixAt(10,fxm);blob.instanceMatrix.needsUpdate=true;
 const fast=M&&!M.own&&hyp(B.vx,B.vz)>15;if(!paused){tq.unshift(fast?[B.x,B.y,B.z]:null);tq.length=TR}trail.visible=tq.some(Boolean);
 if(trail.visible){for(let i=0;i<TR;i++){const p=tq[i],k=p?.95-i*.085:0;fxm.makeScale(k,k,k);if(p)fxm.setPosition(...p);trail.setMatrixAt(i,fxm)}trail.instanceMatrix.needsUpdate=true}}
const mark=new THREE.Group();{const c=mesh(new THREE.ConeGeometry(.26,.42,4),new THREE.MeshBasicMaterial({color:col('#ffd60a')}),0,2.75,0,false);c.rotation.x=Math.PI;const r=mesh(new THREE.RingGeometry(.55,.7,28),new THREE.MeshBasicMaterial({color:col('#ffd60a'),transparent:true,opacity:.95}),0,.03,0,false);r.rotation.x=-Math.PI/2;mark.add(c,r)}mark.visible=false;scene.add(mark);

const flat=(g,c,o)=>new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:col(c),transparent:true,opacity:o||1,depthTest:false,depthWrite:false,side:2}));
const target=new THREE.Group();target.add(flat(new THREE.RingGeometry(.4,.56,32),'#ff3d1f'),flat(new THREE.RingGeometry(.56,.63,32),'#ffffff'),flat(new THREE.CircleGeometry(.15,20),'#ff3d1f'));target.visible=false;target.renderOrder=9;target.children.forEach(m=>m.renderOrder=9);scene.add(target);
const pmark=flat(new THREE.RingGeometry(.62,.84,32),'#ffffff',.95),pline=flat(new THREE.PlaneGeometry(.16,1),'#ffffff',.6);
for(const m of[pmark,pline]){m.rotation.order='YXZ';m.rotation.x=-Math.PI/2;m.position.y=.04;m.material.depthTest=true;m.visible=false;scene.add(m)}
function guides(dt){
 const o=M&&mode==='match'&&M.phase==='play'?M.own:null,me=o&&o.s===0&&o.i;
 target.visible=!!me&&(inp.charge>=0||B.z<-HL+17);if(!o&&M&&M.phase==='play'&&mode==='match'&&M.recv&&M.recv.s===0&&(inp.charge>=0||(M.q&&M.q.k==='s')))target.visible=true;
 if(target.visible){if(!o&&M.q){aim.x=M.q.x;aim.y=M.q.y}else aimAt(o||M.recv,dt);target.position.set(aim.x,aim.y,-HL+.1);target.scale.setScalar(inp.charge>=0?1.15:.8)}
 const q=me?bestPass(o,...passDir()):null;pmark.visible=pline.visible=!!q;
 if(q){pmark.position.x=q.x;pmark.position.z=q.z;const X=q.x-B.x,Z=q.z-B.z,d=hyp(X,Z),l=Math.max(.1,d-1.4);pline.position.set(B.x+X/d*(l/2+.4),.04,B.z+Z/d*(l/2+.4));pline.rotation.y=Math.atan2(X,Z);pline.scale.y=l;pline.material.opacity=inp.pd?.9:.35}
}

/* ---------- Zvuk ---------- */
let AC,crowdG;
function audio(){if(AC||S.mute)return AC&&AC.resume();try{AC=new(window.AudioContext||window.webkitAudioContext)();const n=AC.sampleRate*3,b=AC.createBuffer(1,n,AC.sampleRate),d=b.getChannelData(0);let l=0;for(let i=0;i<n;i++){l+=(Math.random()*2-1-l)*.12;d[i]=l*2}
 const s=AC.createBufferSource(),f=AC.createBiquadFilter();s.buffer=b;s.loop=true;f.type='bandpass';f.frequency.value=650;f.Q.value=.5;crowdG=AC.createGain();crowdG.gain.value=0;s.connect(f).connect(crowdG).connect(AC.destination);s.start()}catch(e){AC=null}}
const crowd=(v,t)=>{if(AC&&crowdG)crowdG.gain.setTargetAtTime(S.mute?0:v,AC.currentTime,t||.3)};
function tone(ty,f0,f1,d,v,at){if(!AC||S.mute)return;const t=AC.currentTime+(at||0),o=AC.createOscillator(),g=AC.createGain();o.type=ty;o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f1,t+d);g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+d);o.connect(g).connect(AC.destination);o.start(t);o.stop(t+d)}
const sKick=p=>tone('sine',190,55,.13,.25+p*.35),sWhistle=n=>{for(let i=0;i<n;i++){tone('square',2350,2300,.22,.05,i*.3);tone('square',2420,2380,.22,.04,i*.3)}},sPost=()=>tone('triangle',900,820,.4,.25);

/* ---------- Zápas ---------- */
const DIFF=[{n:'Ľahká',sp:.84,steal:.6,slide:1,think:.5,err:1.3,react:.34,gk:4.4,dive:4.6,shoot:.55},{n:'Stredná',sp:.96,steal:1.8,slide:.75,think:.3,err:.8,react:.22,gk:5.4,dive:6.2,shoot:.85},{n:'Ťažká',sp:1.06,steal:3.2,slide:.55,think:.18,err:.45,react:.14,gk:6.4,dive:7.6,shoot:1}];
const FORM=[[0,-1],[0,-.52],[-.6,-.06],[.6,-.06],[0,.42]],SPD=6.7;
let M=null,mode='menu',paused=false;
const inp={x:0,z:0,charge:-1,drag:null,pd:null};
function kits(){
 const H=S.teams[S.h],W=S.teams[S.a],k0={c1:H.c1,c2:H.c2,sh:H.sh,num:H.num,pat:H.pat},k1={c1:W.c1,c2:W.c2,sh:W.sh,num:W.num,pat:W.pat};
 if(cdist(k0.c1,k1.c1)<110){ // príliš podobné dresy: hostia si oblečú náhradné
  if(cdist(k0.c1,W.c2)>=110){k1.c1=W.c2;k1.c2=W.c1;k1.num=cdist(W.c1,W.c2)>90?W.c1:(lum(W.c2)>130?'#111827':'#ffffff')}
  else{const w=lum(k0.c1)<130;k1.c1=w?'#ffffff':'#111827';k1.num=w?'#111827':'#ffffff'}
  k1.sh=k1.c1}
 const used=[k0.c1,k1.c1],opt=['#ffd60a','#f277b6','#1f9d4d','#ff6b1a','#22b8cf','#8a94a0'].map(c=>[c,Math.min(...used.map(u=>cdist(u,c)))]).sort((a,b)=>b[1]-a[1]);
 const gk=c=>({c1:c,c2:'#111827',sh:'#111827',num:'#111827',pat:'plain',gk:true});
 return[[k0,gk(opt[0][0])],[k1,gk(opt[1][0])]];
}
function startMatch(){
 endMatch();clearShow();const K=kits(),T=[S.teams[S.h],S.teams[S.a]];
 M={T,K,P:[],sc:[0,0],goals:[],t:0,phase:'kick',ph:0,own:null,recv:null,act:null,last:null,shotT:-9,sw:0,D:DIFF[S.diff],to:S.goals};
 for(let s=0;s<2;s++)for(let i=0;i<5;i++){const f=figure(T[s],K[s][i?0:1],T[s].players[i],i+s*2);f.g.scale.setScalar(1.18);scene.add(f.g);M.P.push({s,i,d:s?1:-1,f,pl:T[s].players[i],x:0,z:0,vx:0,vz:0,yaw:s?0:Math.PI,cd:0,stun:0,slide:0,dive:0,diveT:0,kick:0,think:0,hold:0,wob:Math.random()*9})}
 paintBoards(T[0],T[1]);paintCrowd(K[0][0],K[1][0]);kickoff(0);mode='match';paused=false;
 $('s0i').src=$('f0').src=logoURL(T[0]);$('s1i').src=$('f1').src=logoURL(T[1]);$('s0n').textContent=code(T[0]);$('s1n').textContent=code(T[1]);$('gxt').textContent='Hrá sa do '+M.to;
 show('hud');hudScore();sWhistle(1);crowd(.06,1);camSnap=true;
}
function endMatch(){if(M){M.P.forEach(p=>p.f.free());M=null}mark.visible=false;conf.visible=false}
function kickoff(side){
 for(const p of M.P){const [x,f]=FORM[p.i];p.x=x*HW*.8;p.z=p.d*(p.i?Math.min(f,-.12)*HL:-HL+.9);if(p.i===4)p.z=-p.d*(p.s===side?.5:4.4);
  p.vx=p.vz=p.cd=p.stun=p.slide=p.dive=p.diveT=p.kick=p.hold=p.hd=0;p.yaw=p.d>0?0:Math.PI;p.joy=false}
 Object.assign(B,{x:0,y:BR,z:0,vx:0,vy:0,vz:0});M.own=M.P[side*5+4];M.recv=null;M.last=null;M.act=M.P[4];M.phase='kick';M.ph=.9;M.kickPass=side;M.q=M.land=null;inp.pd=null;inp.drag=null;msg('','');
}
const mates=p=>M.P.filter(q=>q.s===p.s&&q!==p),opps=p=>M.P.filter(q=>q.s!==p.s);
const D2=(a,b)=>hyp(a.x-b.x,a.z-b.z);
function give(p){M.land=null;M.own=p;M.recv=null;p.think=rnd(.15,.4);p.hold=0;if(p.s===0&&p.i)M.act=p}
function release(p,vx,vy,vz){M.land=null;M.own=null;B.vx=vx;B.vy=vy;B.vz=vz;B.y=Math.max(B.y,BR);p.cd=.38;p.kick=.3;p.yaw=Math.atan2(vx,vz);M.last=p}
function bestPass(p,dx,dz){
 let b=null,bs=-1e9;for(const q of mates(p)){if(!q.i)continue;const X=q.x-p.x,Z=q.z-p.z,d=hyp(X,Z);if(d<2)continue;
  let open=4;for(const o of opps(p)){const t=clamp(((o.x-p.x)*X+(o.z-p.z)*Z)/(d*d),0,1);if(t>.05)open=Math.min(open,hyp(o.x-p.x-X*t,o.z-p.z-Z*t))}
  let s=open*1.2+Z*p.d*.12-Math.abs(d-10)*.08;if(dx||dz)s+=(X*dx+Z*dz)/d*14;
  if(s>bs){bs=s;b=q;b.open=open}}
 return b}
function pass(p,dx,dz){const q=bestPass(p,dx,dz);if(!q)return;const tx=clamp(q.x+q.vx*.45,-HW+.5,HW-.5),tz=clamp(q.z+q.vz*.45+p.d*.6,-HL+1,HL-1),X=tx-B.x,Z=tz-B.z,d=hyp(X,Z)||1,v=Math.min(25,d*.85+6.5);
 release(p,X/d*v,p.i?0:2.5,Z/d*v);M.recv=q;M.recvT=2;if(p.s===0)M.act=q;sKick(.3)}
function crossTo(p,dx,dz){ // najlepší hráč na vysokú loptu
 let b=null,bs=-1e9;const gz=p.d*HL;for(const q of mates(p)){if(!q.i)continue;const X=q.x-p.x,Z=q.z-p.z,d=hyp(X,Z)||1;if(d<3)continue;let s=-Math.abs(gz-q.z)*.5-Math.abs(q.x)*.25;if(dx||dz)s+=(X*dx+Z*dz)/d*8;if(s>bs){bs=s;b=q}}return b}
function landing(p,q){let x=q.x+q.vx*.6,z=q.z+q.vz*.6;const gz=p.d*HL;if((gz-q.z)*p.d<17){x*=.55;z+=clamp(gz-p.d*6.5-z,-5,5)}return[clamp(x,-HW+1,HW-1),clamp(z,-HL+3,HL-3)]}
function cross(p,dx,dz){const q=crossTo(p,dx,dz);if(!q)return;const[x,z]=landing(p,q),X=x-B.x,Z=z-B.z,d=hyp(X,Z)||1,t=clamp(d/13,.85,1.35);
 release(p,X/t,(1.75-B.y+.5*19*t*t)/t,Z/t);M.recv=q;M.recvT=t+.5;M.land=[x,z];M.hd=Math.random()<M.D.shoot;if(p.s===0)M.act=q;sKick(.6)}
function header(p){const user=p.s===0,q=M.q;M.q=null;M.land=null;p.hd=.34;if(user)shoot(p,.38,q.x/(GW-.4),.12,Math.min(q.y,1.9));else shoot(p,.35,rnd(-1,1),M.D.err);p.kick=0}
function shoot(p,pw,ax,err,hy){ // ax: -1..1 miesto v bráne
 const gz=p.d*HL,ty=hy===undefined?.35+pw*1.75:hy,tx=ax*(GW-.4)+rnd(-err,err)*.55,X=tx-B.x,Z=gz-B.z,d=hyp(X,Z)||1,v=17+pw*11,t=d/v;
 release(p,X/d*v,(ty-B.y+.5*19*t*t)/t+rnd(-err,err)*.35,Z/d*v);M.recv=null;M.shotT=M.t;M.P.forEach(q=>{if(!q.i)q.rx=rnd(.8,1.2)});sKick(pw)}
function go(p,tx,tz,sp,dt){const X=tx-p.x,Z=tz-p.z,d=hyp(X,Z),v=d<.15?0:Math.min(sp,d*4);run(p,d?X/d*v:0,d?Z/d*v:0,dt)}
function run(p,vx,vz,dt){const k=Math.min(1,dt*9);p.vx+=(vx-p.vx)*k;p.vz+=(vz-p.vz)*k}
function pressA(){ // strela alebo sklz
 if(!M||M.phase!=='play')return;const o=M.own;if(o&&o.s===0)inp.charge=0;
 else if(!o&&M.recv&&M.recv.s===0)inp.charge=0;
 else{const p=M.act;if(p.slide<=0&&p.stun<=0&&p.cd<=0){let X=B.x-p.x,Z=B.z-p.z,d=hyp(X,Z)||1;if(d>4.5&&(inp.x||inp.z)){X=inp.x;Z=inp.z;d=hyp(X,Z)}p.slide=.42;p.sl=undefined;p.vx=X/d*10.5;p.vz=Z/d*10.5}}}
// kam mieri strela: potiahnutie tlačidla > smer páčky > voľný roh
const aim={x:0,y:.9};
function aimAt(o,dt){
 let x,y=.35+clamp(inp.charge/.75,0,1)*1.45;const m=GW-.4,d=inp.drag;
 if(d){x=clamp(d.x/48,-1,1)*m;y=clamp(.95-d.y/45,.3,2.15)}
 else if(inp.x||inp.z){const dz=Math.abs(-HL-B.z);x=inp.z<-.12?clamp(B.x+inp.x/-inp.z*dz,-m,m):Math.sign(inp.x||.01)*m}
 else x=(M.P[5].x>.15?-1:M.P[5].x<-.15?1:aim.x<0?-1:1)*m*.9;
 const k=dt===undefined?1:1-Math.exp(-dt*22);aim.x+=(x-aim.x)*k;aim.y+=(y-aim.y)*k}
function releaseA(){if(inp.charge<0||!M)return;const pw=clamp(inp.charge/.75,0,1),o=M.own;
 if(M.phase==='play'&&o&&o.s===0){aimAt(o);inp.charge=-1;inp.drag=null;shoot(o,Math.max(.15,pw),aim.x/(GW-.4),.08,aim.y)}
 else{if(M.phase==='play'&&!o&&M.recv&&M.recv.s===0){aimAt(M.recv);M.q={k:'s',t:M.land?1.8:.9,x:aim.x,y:aim.y}}inp.charge=-1;inp.drag=null}}
const passDir=()=>inp.pd&&hyp(inp.pd.x,inp.pd.y)>14?[inp.pd.x/hyp(inp.pd.x,inp.pd.y),inp.pd.y/hyp(inp.pd.x,inp.pd.y)]:[inp.x,inp.z];
function doPass(){if(!M||M.phase!=='play'){inp.pd=null;return}const o=M.own,[x,z]=passDir();inp.pd=null;
 if(o&&o.s===0){inp.charge=-1;inp.drag=null;pass(o,x,z)}
 else if(!o&&M.recv&&M.recv.s===0)M.q={k:'p',x,z,t:.9}} // prihrávka na prvý dotyk
function switchP(){const L=M.P.filter(q=>q.s===0&&q.i&&q!==M.act).sort((a,b)=>D2(a,B)-D2(b,B));M.act=L[0];M.sw=1.6}
function pressC(){if(!M||M.phase!=='play'||!ours())return;if(M.own){inp.charge=-1;inp.drag=null;cross(M.own,inp.x,inp.z)}else M.q={k:'c',x:inp.x,z:inp.z,t:.9}}
const ours=()=>M&&((M.own&&M.own.s===0)||(!M.own&&M.recv&&M.recv.s===0));
function pressB(){if(!M||M.phase!=='play')return;if(ours())inp.pd={x:0,y:0};else switchP()}
function releaseB(){if(inp.pd)doPass()}

function step(dt){
 M.t+=dt;const P=M.P,D=M.D;
 if(M.phase==='kick'){M.ph-=dt;if(M.ph<=0){M.phase='play';if(M.kickPass===1)M.own.think=.1}P.forEach(p=>{p.vx=p.vz=0})}
 else if(M.phase==='goal'){M.ph-=dt;P.forEach(p=>{const s=M.scorer;if(p.s===M.won&&p.i){p.joy=D2(p,s)<2.4||p===s;p===s?go(p,s.cx,s.cz,5,dt):go(p,s.x+Math.sin(p.i*2)*1.5,s.z+Math.cos(p.i*2)*1.5,5.5,dt)}else go(p,p.x,p.z,0,dt)});
  if(M.ph<=0){if(M.sc[M.won]>=M.to)return finish();kickoff(1-M.won)}}
 else play(dt,P,D);
 // pohyb
 for(const p of P){for(const k of['cd','stun','kick','hd'])if(p[k]>0)p[k]-=dt;
  if(p.slide>0){p.slide-=dt;if(p.slide<=0)p.stun=.35}
  if(p.diveT>0){p.diveT-=dt;if(p.diveT<=0){p.dive=0;p.stun=.3}}
  p.x=clamp(p.x+p.vx*dt,-HW,HW);p.z=clamp(p.z+p.vz*dt,-HL+.3,HL-.3);
  const sp=hyp(p.vx,p.vz);if(!p.dive){let y=sp>.7?Math.atan2(p.vx,p.vz):M.own===p||p.joy?p.yaw:Math.atan2(B.x-p.x,B.z-p.z);if(p.kick>0)y=p.yaw;let e=(y-p.yaw)%6.2832;if(e>Math.PI)e-=6.2832;if(e<-Math.PI)e+=6.2832;p.yaw+=e*Math.min(1,dt*12)}}
 for(let i=0;i<10;i++)for(let j=i+1;j<10;j++){const a=P[i],b=P[j],X=b.x-a.x,Z=b.z-a.z,d=hyp(X,Z);if(d<.85&&d>.001&&!(a.slide>0||b.slide>0)){const q=(.85-d)/2/d;a.x-=X*q;a.z-=Z*q;b.x+=X*q;b.z+=Z*q}}
 ballStep(dt,P);
}
function play(dt,P,D){
 const o=M.own;if(M.sw>0)M.sw-=dt;if(M.recv){M.recvT-=dt;if(M.recvT<=0)M.recv=null}
 if(M.q){M.q.t-=dt;if(o&&o.s===0&&o.i){const q=M.q;M.q=null;if(q.k==='p')pass(o,q.x,q.z);else if(q.k==='c')cross(o,q.x,q.z);else shoot(o,.5,q.x/(GW-.4),.08,q.y);return}if(M.q.t<=0||(o&&o.s))M.q=null}
 if(inp.charge>=0){if((!o&&!M.recv)||(o&&o.s))inp.charge=-1;else if(o||M.land)inp.charge+=dt}
 // automatické prepnutie hráča pri bránení
 if(!(o&&o.s===0)&&!(M.recv&&M.recv.s===0)&&M.sw<=0&&M.act.slide<=0){const f={x:B.x+B.vx*.3,z:B.z+B.vz*.3+(o?1:0)};let b=M.act,bd=D2(b,f)-2;for(const q of P)if(q.s===0&&q.i&&q.stun<=0&&D2(q,f)<bd){b=q;bd=D2(q,f)}if(b!==M.act){M.act=b;M.sw=.7}}
 const near=s=>{let b=null,d=99;for(const q of P)if(q.s===s&&q.i&&q.stun<=0){const e=D2(q,B);if(e<d){d=e;b=q}}return b},press=near(1),pressH=near(0);
 for(const p of P){
  if(p.slide>0||p.dive)continue;
  const sp=SPD*(p.s?D.sp:1);
  if(p.stun>0){run(p,0,0,dt);continue}
  if(!p.i){keeper(p,dt,D);continue}
  const user=p===M.act;
  if(user&&(inp.x||inp.z)&&!(M.recv===p&&!o&&(M.land||hyp(B.vx,B.vz)>9))){const v=sp*(o===p?.93:1.03);run(p,inp.x*v,inp.z*v,dt);continue}
  if(o===p){if(user){run(p,0,0,dt);continue}carry(p,dt,D,sp);continue}
  if(!o){const c=p.s?press:pressH;if(M.recv===p||(p===c&&!(M.recv&&M.recv.s===p.s))){if(M.land){go(p,M.land[0],M.land[1],sp*1.12,dt);continue}const lead=clamp(D2(p,B)/12,.1,.6);go(p,B.x+B.vx*lead,B.z+B.vz*lead,sp*1.04,dt);continue}}
  if(user){run(p,0,0,dt);continue}
  if(o&&o.s!==p.s&&o.i&&((p.s===1&&p===press)||(p.s===0&&D2(p,o)<3.5))){go(p,o.x+o.vx*.15,o.z+o.vz*.15-p.d*.5,sp,dt);continue}
  // postavenie
  const f=FORM[p.i],have=(o&&o.s===p.s)||(!o&&M.recv&&M.recv.s===p.s);p.wob+=dt;
  let tx=f[0]*HW*(have?1.15:.8)+B.x*(have?.15:.38)+Math.sin(p.wob*.8)*(have?1.8:.4),tz=p.d*(f[1]*HL*.85+(have?4.5:-3.5))+B.z*.5+Math.cos(p.wob*.6)*(have?1.4:.3);
  if(!have){let m=null,md=6;for(const q of P)if(q.s!==p.s&&q.i&&q!==o&&hyp(q.x-tx,q.z-tz)<md){md=hyp(q.x-tx,q.z-tz);m=q}if(m){tx=tx*.45+m.x*.55;tz=tz*.45+(m.z-p.d*1.4)*.55}}
  go(p,clamp(tx,-HW+1,HW-1),clamp(tz,-HL+3,HL-3),sp*.92,dt)
 }
 // odoberanie lopty
 if(o&&o.i)for(const p of P)if(p.s!==o.s&&p.i&&p.stun<=0&&p.cd<=0){const d=Math.min(D2(p,B),D2(p,o));
  if(p.slide>0?d<1.15&&(p.sl===undefined?(p.sl=Math.random()<D.slide):p.sl):d<1.05&&Math.random()<dt*(p.s?D.steal:p===M.act?1.5:.7)){o.stun=p.slide>0?.75:.4;o.cd=.8;if(o.slide>0)o.slide=0;give(p);sKick(.1);break}}
}
function carry(p,dt,D,sp){
 p.think-=dt;const gz=p.d*HL,dist=hyp(p.x*.8,gz-p.z);let near=null,nd=99;for(const q of opps(p))if(q.i){const e=D2(p,q);if(e<nd){nd=e;near=q}}
 if(p.think<=0){p.think=D.think*rnd(.7,1.4);
  if(dist<14&&Math.random()<D.shoot*(dist<8?1.3:.55)){shoot(p,rnd(.25,.8),rnd(.35,1)*(Math.random()<.5?-1:1),D.err);return}
  if(dist<17&&Math.abs(p.x)>6.5&&Math.random()<.45){cross(p,0,0);return}
  if(Math.random()<(nd<2.6?.75:.16)){const q=bestPass(p,0,0);if(q&&q.open>.9){pass(p,0,0);return}}}
 let X=-p.x*.35,Z=gz-p.z;const l=hyp(X,Z)||1;X/=l;Z/=l;
 if(near&&nd<3.6&&(near.z-p.z)*p.d>-.4){const s=Math.sign(p.x-near.x)||1;X+=s*(3.6-nd)*.55}
 if(Math.abs(p.x)>HW-1.5)X-=Math.sign(p.x)*.8;const n=hyp(X,Z)||1;run(p,X/n*sp*.92,Z/n*sp*.92,dt)
}
function keeper(p,dt,D){
 const gz=-p.d*HL,G=p.s?D:{react:.25,gk:5.2,dive:5.8},o=M.own;
 if(o===p){p.hold+=dt;run(p,0,0,dt);if(p.hold>1.1)pass(p,0,0);return}
 const toward=B.vz*-p.d,free=!o;
 if(free&&toward>6&&M.t-M.shotT>G.react*(p.rx||1)){const t=(gz-B.z)/B.vz-.04,x=B.x+B.vx*t;
  if(t>0&&t<1.7&&Math.abs(x)<GW+.7){const e=x-p.x;if(t<.4&&Math.abs(e)>.55){p.dive=Math.sign(e)*(p.d>0?1:-1);p.diveT=.7;p.vx=Math.sign(e)*Math.min(Math.abs(e)/Math.max(t,.12),G.dive);p.vz=0;p.yaw=p.d>0?0:Math.PI}else go(p,x,gz+p.d*.6,G.gk,dt);return}}
 if(free&&D2(p,B)<5&&hyp(B.vx,B.vz)<8&&!M.recv){go(p,B.x,B.z,G.gk*1.1,dt);return}
 const X=B.x,Z=B.z-gz,l=hyp(X,Z)||1,out=clamp(l*.12,.7,2.4);go(p,clamp(X/l*out*1.3,-GW+.6,GW-.6),gz+Z/l*out,G.gk*.8,dt)
}
function ballStep(dt,P){
 const o=M.own;
 if(o){const hold=!o.i,k=Math.min(1,dt*18),r=hold?.42:.62+Math.sin(o.f.ph*2)*.1*clamp(hyp(o.vx,o.vz)/5,0,1),x=o.x+Math.sin(o.yaw)*r,z=o.z+Math.cos(o.yaw)*r;
  B.vx=o.vx;B.vz=o.vz;B.vy=0;B.x=clamp(B.x+(x-B.x)*k,-HW-.3,HW+.3);B.z=clamp(B.z+(z-B.z)*k,-HL+.1,HL-.1);B.y+=((hold?1.25:BR)-B.y)*k;return}
 const pz=B.z;B.vy-=19*dt;B.x+=B.vx*dt;B.y+=B.vy*dt;B.z+=B.vz*dt;
 if(B.y<BR){B.y=BR;B.vy=B.vy<-1.6?-B.vy*.55:0}
 if(B.y<BR+.04){const f=Math.exp(-.85*dt);B.vx*=f;B.vz*=f}
 const inG=Math.abs(B.z)>HL;
 if(Math.abs(B.x)>HW+.4&&!inG){B.x=Math.sign(B.x)*(HW+.4);B.vx*=-.62}
 const sd=Math.sign(B.z);
 if(inG&&Math.abs(pz)<=HL){ // prechod cez bránkovú čiaru
  const ax=Math.abs(B.x);
  if(ax<GW-.12&&B.y<GH-.1){if(M.phase==='play')goal(sd>0?1:0)}
  else{if(ax<GW+.3&&B.y<GH+.3){sPost();crowd(.2,.05);setTimeout(()=>crowd(.06,.6),500)}B.z=sd*(HL-.01);B.vz*=-.55;B.vx+=rnd(-1,1)}}
 else if(inG){if(Math.abs(B.z)>HL+1.45){B.z=sd*(HL+1.45);B.vz*=-.12;B.vx*=.4}if(Math.abs(B.x)>GW-.25){B.x=Math.sign(B.x)*(GW-.25);B.vx*=-.2}if(Math.abs(B.z)<HL+.3&&M.phase==='goal'&&B.vz*sd<0)B.vz=0}
 if(M.phase!=='play')return;
 const v=hyp(B.vx,B.vz);
 for(const p of P){if(p.cd>0||p.stun>0)continue;const X=B.x-p.x,Z=B.z-p.z;
  if(!p.i){const re=.62+(p.dive?.55:0),c=p.dive?Math.sign(p.vx)*.45:0;if(Math.abs(Z)<.7&&Math.abs(X-c)<re&&B.y<2.45&&Math.abs(p.x)<6.5){
    if(v<23||Math.random()<.55){give(p);p.dive=0;p.diveT=0}else{B.vz*=-.4;B.vx=(Math.sign(X)||1)*rnd(4,8);B.vy=rnd(1,4);p.cd=.5}
    if(v>12){crowd(.2,.05);setTimeout(()=>crowd(.06,.6),600)}return}}
  else if(M.land&&p===M.recv&&B.vy<0&&B.y>1.1&&B.y<2.5&&hyp(X,Z)<1.15&&(p.s?M.hd&&p.d*B.z>HL-15:M.q&&M.q.k==='s')){header(p);return}
  else if(M.land&&p===M.recv&&B.y>1.15)continue;
  else if(hyp(X,Z)<(p.slide>0?1.1:.88)&&B.y<1.5){
   if(v>15&&M.recv!==p&&p.s!==(M.last?M.last.s:-1)){B.vx=B.vx*.3+rnd(-3,3);B.vz*=-.25;p.cd=.3;return} // zblokovaná strela
   if(v>15&&M.last&&p.s===M.last.s&&M.recv!==p)continue;
   give(p);return}}
}
function goal(side){
 M.sc[side]++;M.won=side;M.phase='goal';M.ph=2.9;const l=M.last&&M.last.s!==undefined?M.last:M.P[side*5+4],own=l.s!==side;M.scorer=own?M.P[side*5+4]:l;M.scorer.cx=clamp(M.scorer.x+(M.scorer.x>0?4:-4),-HW+2,HW-2);M.scorer.cz=clamp(M.scorer.z-M.scorer.d*2,-HL+3,HL-3);
 M.goals.push({s:side,t:l.pl.n+' '+l.pl.name+(own?' (vlastný)':'')});M.own=null;M.recv=null;inp.charge=-1;
 hudScore();msg('GÓL!',(own?'Vlastný gól, ':'')+l.pl.n+' '+l.pl.name);crowd(side?.22:.42,.05);setTimeout(()=>crowd(.06,1),2300);sWhistle(2);if(!side)burst(B.x,B.z)
}
function finish(){
 const w=M.sc[0]>M.sc[1];mode='end';msg('','');sWhistle(3);crowd(w?.35:.12,.1);setTimeout(()=>crowd(mode==='end'?.04:.06,1),3000);
 $('ft').textContent=w?'Vyhral si!':M.T[1].name+' vyhráva';$('fs').textContent=M.sc.join(' : ');$('f0n').textContent=M.T[0].name;$('f1n').textContent=M.T[1].name;
 $('fg').replaceChildren(...M.goals.map(g=>{const l=document.createElement('li');l.textContent=g.t;if(g.s)l.className='r';return l}));
 show('hud','fin');if(w)burst(0,B.z)
}
/* konfety */
const conf=new THREE.InstancedMesh(new THREE.PlaneGeometry(.2,.3),new THREE.MeshBasicMaterial({side:2}),160),CF=[];conf.frustumCulled=false;conf.visible=false;scene.add(conf);
function burst(x,z){if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;const c=new THREE.Color(),k=M.K[0][0];for(let i=0;i<160;i++){CF[i]={x:x+rnd(-4,4),y:rnd(1,3),z:z+rnd(-1,3),a:rnd(-3,3),b:rnd(6,14),c:rnd(-3,3),r:rnd(0,6)};conf.setColorAt(i,c.set([k.c1,k.c2,'#ffd60a','#ffffff'][i%4]).convertSRGBToLinear())}conf.instanceColor.needsUpdate=true;conf.visible=true;conf.userData.t=4}
const dum=new THREE.Object3D();
function confStep(dt){if(!conf.visible)return;conf.userData.t-=dt;if(conf.userData.t<=0){conf.visible=false;return}CF.forEach((p,i)=>{p.b-=9*dt;if(p.b<-2.5)p.b=-2.5;p.x+=p.a*dt;p.y=Math.max(.05,p.y+p.b*dt);p.z+=p.c*dt;p.r+=dt*5;dum.position.set(p.x,p.y,p.z);dum.rotation.set(p.r,p.r*.7,0);dum.updateMatrix();conf.setMatrixAt(i,dum.matrix)});conf.instanceMatrix.needsUpdate=true}

/* ---------- Menu a editor ---------- */
let show3=[],ed=null,edSpin=0,edTarget=0,dirty=false,ei=0;
function clearShow(){show3.forEach(f=>f.free());show3=[]}
function buildShow(){
 clearShow();ballM.visible=mode==='menu';
 if(mode==='edit'){const t=S.teams[ed.i],f=figure(t,{c1:t.c1,c2:t.c2,sh:t.sh,num:t.num,pat:t.pat},t.players[ei],ei+(ed.side*2));f.g.position.set(0,0,0);show3=[f]}
 else{const K=kits();[S.h,S.a].forEach((n,s)=>{const t=S.teams[n],f=figure(t,K[s][0],t.players[4],4+s*2);f.g.position.set(s?.72:-.72,0,0);f.g.rotation.y=s?-.28:.28;show3.push(f)});paintBoards(S.teams[S.h],S.teams[S.a]);paintCrowd(K[0][0],K[1][0]);Object.assign(B,{x:0,y:BR,z:.55})}
 show3.forEach(f=>scene.add(f.g));
}
const SCR=['menu','edit','pickt','hud','pz','fin'];
function show(...a){SCR.forEach(s=>$(s).hidden=!a.includes(s))}
const el=(tag,txt,cls)=>{const e=document.createElement(tag);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;return e};
const btn=(txt,f,on,cls)=>{const b=el('button',txt,cls);if(on!=null)b.setAttribute('aria-pressed',!!on);b.onclick=f;return b};
function menu(){
 endMatch();mode='menu';show('menu');crowd(0);buildShow();drawMenu()}
function drawMenu(){
 $('vs').replaceChildren(...['h','a'].map((k,s)=>{const t=S.teams[S[k]],d=el('div',null,'side'),p=el('div',null,'pick'),im=el('img');im.src=logoURL(t);im.alt='Znak: '+t.name;
  const mv=v=>()=>{const n=S.teams.length;do S[k]=(S[k]+v+n)%n;while(S.h===S.a);save();buildShow();drawMenu()};
  const l=btn('‹',mv(-1)),r=btn('›',mv(1));l.ariaLabel='Predošlý tím';r.ariaLabel='Ďalší tím';const c=btn(null,()=>openPick(k,s),null,'crest');c.ariaLabel='Vybrať tím, teraz '+t.name;c.append(im);p.append(l,c,r);
  d.append(p,el('div',t.name,'nm'),btn(s?'Upraviť súpera':'Upraviť môj tím',()=>openEdit(S[k],s)));return d}));
 $('gx').textContent=S.goals;$('diff').replaceChildren(...DIFF.map((d,i)=>btn(d.n,()=>{S.diff=i;save();drawMenu()},S.diff===i)));
}
function openPick(k,s){
 $('pt').textContent=s?'Vyber súpera':'Vyber svoj tím';const o=S[s?'h':'a'];
 $('pl').replaceChildren(...S.teams.map((t,i)=>{const b=btn(null,()=>{if(i===o)S[s?'h':'a']=S[k];S[k]=i;save();show('menu');buildShow();drawMenu()},S[k]===i),m=el('img');m.src=logoURL(t);m.alt='';b.append(m,el('span',t.name));return b}));show('menu','pickt')}
$('px').onclick=()=>show('menu');
$('gm').onclick=()=>{S.goals=Math.max(1,S.goals-1);save();$('gx').textContent=S.goals};
$('gp').onclick=()=>{S.goals=Math.min(30,S.goals+1);save();$('gx').textContent=S.goals};
$('play').onclick=()=>{audio();startMatch()};
function openEdit(i,side){ed={i,side,tab:0,col:'c1',lc:'c1'};ei=4;edSpin=edTarget=0;mode='edit';show('edit');buildShow();drawEdit()}
const changed=()=>{save();dirty=true;$('et').textContent=S.teams[ed.i].name||'Bez názvu'};
function swatches(cur,set){const w=el('div',null,'sw');SWATCH.forEach(c=>{const b=btn('',()=>set(c,true));b.style.background=c;b.ariaLabel='Farba '+c;if(c===cur)b.style.boxShadow='0 0 0 3px #fff,0 0 0 6px var(--ink)';w.append(b)});
 const i=el('input');i.type='color';i.id='own';i.value=cur;i.ariaLabel='Vlastná farba';i.oninput=()=>set(i.value,false);i.onchange=()=>set(i.value,true);w.append(i);return w}
function colorRow(list,obj,key){const w=el('div',null,'cols');list.forEach(([k,n])=>{const b=btn(null,()=>{ed[key]=k;drawEdit()},ed[key]===k),i=el('i');i.style.background=obj[k];b.append(i,el('span',n));w.append(b)});
 return[w,swatches(obj[ed[key]],(c,re)=>{obj[ed[key]]=c;changed();if(re)drawEdit()})]}
function tiles(list,cur,img,set){const w=el('div',null,'tiles');list.forEach(([k,n])=>{const b=btn(null,()=>{set(k);changed();drawEdit()},cur===k),i=el('img');i.src=img(k);i.alt='';b.append(i,el('span',n));w.append(b)});return w}
function shirtIcon(t,pat){const c=document.createElement('canvas');c.width=c.height=96;const g=c.getContext('2d'),p=new Path2D('M30 8L10 20L2 44L20 50L24 42V90H72V42L76 50L94 44L86 20L66 8C60 18 36 18 30 8Z');g.save();g.clip(p);const o=document.createElement('canvas');o.width=192;o.height=96;drawShirt(o.getContext('2d'),{c1:t.c1,c2:t.c2,pat},192,96);g.fillStyle=t.c1;g.fillRect(0,0,96,96);g.drawImage(o,0,0,96,96,24,4,48,88);if(pat==='sleeves'||pat==='halves'){g.fillStyle=t.c2;if(pat==='sleeves')g.fillRect(0,0,24,96);g.fillRect(72,0,24,96)}g.restore();g.strokeStyle='#0007';g.lineWidth=2;g.stroke(p);return c.toDataURL()}
function field(lab,val,max,f,id){const l=el('label',lab),i=el('input');i.type='text';i.id=id;i.maxLength=max;i.value=val;i.autocomplete='off';i.oninput=()=>f(i.value);l.append(i);return l}
function drawEdit(){
 const t=S.teams[ed.i],P=$('pane'),y=P.scrollTop;$('et').textContent=t.name||'Bez názvu';
 $('tabs').replaceChildren(...['Tím','Dres','Logo','Hráči'].map((n,i)=>btn(n,()=>{ed.tab=i;edTarget=i===3?Math.PI:0;P.scrollTop=0;drawEdit()},ed.tab===i)));
 const out=[];
 if(ed.tab===0){out.push(field('Názov tímu',t.name,20,v=>{t.name=v;changed()},'tname'));
  const a=btn('Vytvoriť nový tím',()=>{const n=JSON.parse(JSON.stringify(t)),c=SWATCH[2+Math.random()*12|0];n.name='Nový tím '+(S.teams.length+1);n.c1=c;n.c2=n.num=lum(c)>140?'#111827':'#ffffff';n.sh=n.c2;n.pat=PATS[Math.random()*PATS.length|0][0];n.logo={txt:'',shape:SHAPES[Math.random()*5|0][0],icon:'abc',c1:c,c2:n.c2};n.players.forEach((p,i)=>p.name='Hráč '+(i+1));S.teams.push(n);ed.i=S.teams.length-1;S[ed.side?'a':'h']=ed.i;changed();drawEdit()});out.push(a);
  if(S.teams.length>2){const d=btn('Zmazať tento tím',()=>{if(!d.sure){d.sure=true;d.textContent='Naozaj zmazať?';return}const x=ed.i,k=ed.side?'a':'h',o=ed.side?'h':'a';S.teams.splice(x,1);if(S[o]>x)S[o]--;S[k]=(S[o]+1)%S.teams.length;save();menu()},null,'warn');out.push(d)}}
 if(ed.tab===1){out.push(...colorRow([['c1','Dres'],['c2','Druhá'],['sh','Trenky'],['num','Číslo']],t,'col'),tiles(PATS,t.pat,k=>shirtIcon(t,k),k=>t.pat=k))}
 if(ed.tab===2){const L=k=>logoURL({name:t.name,logo:Object.assign({},t.logo,k)});
  if(t.logo.icon==='abc')out.push(field('Písmená v logu',t.logo.txt||initials(t),3,v=>{t.logo.txt=v.trim().toUpperCase();changed()},'ltxt'));
  out.push(tiles(SHAPES,t.logo.shape,k=>L({shape:k}),k=>t.logo.shape=k),tiles(ICONS,t.logo.icon,k=>L({icon:k}),k=>t.logo.icon=k),...colorRow([['c1','Pozadie'],['c2','Symbol']],t.logo,'lc'))}
 if(ed.tab===3)t.players.forEach((p,i)=>{const r=el('div',null,'pl'),n=el('input'),m=el('input');n.type='number';n.inputMode='numeric';n.min=1;n.max=99;n.value=p.n;n.id='n'+i;n.ariaLabel='Číslo hráča';
  n.onchange=()=>{const v=clamp(Math.round(+n.value)||p.n,1,99),q=t.players.find(q=>q!==p&&q.n===v);if(q)q.n=p.n;p.n=v;ei=i;changed();drawEdit()};
  m.type='text';m.id='m'+i;m.maxLength=14;m.value=p.name;m.autocomplete='off';m.ariaLabel='Meno hráča';m.oninput=()=>{p.name=m.value;ei=i;changed()};m.onfocus=()=>{if(ei!==i){ei=i;dirty=true}};
  r.append(n,m,btn(['Brankár','Obranca','Ľavý','Pravý','Útočník'][i],()=>{ei=i;dirty=true;drawEdit()},ei===i));out.push(r)});
 if(ed.tab===3){const p=t.players[ei],l=looks(p),fix=(k,v)=>{Object.assign(p,l);p[k]=v;edTarget=Math.round(edTarget/6.2832)*6.2832;changed();drawEdit()};
  const dots=(lab,arr,k)=>{const L=el('div',lab,'lab'),w=el('div',null,'sw');arr.forEach((c,i)=>{const b=btn('',()=>fix(k,i),l[k]===i);b.style.background=c;b.ariaLabel=lab+' '+(i+1);if(l[k]===i)b.style.boxShadow='0 0 0 3px #fff,0 0 0 6px var(--ink)';w.append(b)});L.append(w);return L};
  const h=el('div','Účes','lab'),g=el('div',null,'seg');HST.forEach((n,i)=>g.append(btn(n,()=>fix('hs',i),l.hs===i)));h.append(g);
  out.push(el('b','Vzhľad: '+(p.name||'hráč')),dots('Pleť',SKIN,'sk'),h,dots('Farba vlasov',HAIR,'hc'))}
 P.replaceChildren(...out);P.scrollTop=y}
$('done').onclick=()=>{const t=S.teams[ed.i];if(!t.name.trim())t.name='Tím';save();menu()};
$('turn').onclick=()=>{edTarget=Math.round(edTarget/Math.PI)*Math.PI+Math.PI};
{let lx=null;const c=$('c');c.addEventListener('pointerdown',e=>{lx=e.clientX});addEventListener('pointermove',e=>{if(lx!==null&&mode==='edit'){edTarget+=(e.clientX-lx)*.012;edSpin=edTarget;lx=e.clientX}});addEventListener('pointerup',()=>lx=null);addEventListener('pointercancel',()=>lx=null)}

/* ---------- Ovládanie ---------- */
const cache={};const txt=(id,v)=>{if(cache[id]!==v){cache[id]=v;$(id).textContent=v}};
const hudScore=()=>{txt('sc',M.sc.join(' : '))};
function msg(a,b){const m=$('msg');m.hidden=!a;m.children[0].textContent=a;m.children[1].textContent=b}
{const z=$('zone'),j=$('joy'),k=$('knob');let id=null,ox,oy,ax,ay,ax2,ay2;
 z.addEventListener('pointerdown',e=>{if(id!==null)return;id=e.pointerId;try{z.setPointerCapture(id)}catch(_){}ox=e.clientX;oy=e.clientY;j.style.left=ox+'px';j.style.top=oy+'px';k.style.transform='';j.hidden=false;e.preventDefault()});
 z.addEventListener('pointermove',e=>{if(e.pointerId!==id)return;let X=e.clientX-ox,Y=e.clientY-oy,d=hyp(X,Y);if(d>52){X*=52/d;Y*=52/d}k.style.transform=`translate(${X}px,${Y}px)`;if(d<9){inp.x=inp.z=0;return}const m=clamp(d/40,.45,1);inp.x=X/hyp(X,Y)*m;inp.z=Y/hyp(X,Y)*m});
 const up=e=>{if(e.pointerId!==id)return;id=null;inp.x=inp.z=0;j.hidden=true};z.addEventListener('pointerup',up);z.addEventListener('pointercancel',up);z.addEventListener('lostpointercapture',up);
 const A=$('bA');A.addEventListener('pointerdown',e=>{e.preventDefault();try{A.setPointerCapture(e.pointerId)}catch(_){}ax=e.clientX;ay=e.clientY;inp.drag=null;pressA()});
 A.addEventListener('pointermove',e=>{if(inp.charge<0)return;const x=e.clientX-ax,y=e.clientY-ay;if(inp.drag||hyp(x,y)>12)inp.drag={x,y}});
 A.addEventListener('pointerup',releaseA);A.addEventListener('pointercancel',()=>{inp.charge=-1;inp.drag=null});
 const Q=$('bB');Q.addEventListener('pointerdown',e=>{e.preventDefault();try{Q.setPointerCapture(e.pointerId)}catch(_){}ax2=e.clientX;ay2=e.clientY;pressB()});
 $('bC').addEventListener('pointerdown',e=>{e.preventDefault();pressC()});
 Q.addEventListener('pointermove',e=>{if(inp.pd)inp.pd={x:e.clientX-ax2,y:e.clientY-ay2}});Q.addEventListener('pointerup',releaseB);Q.addEventListener('pointercancel',()=>inp.pd=null);
 addEventListener('contextmenu',e=>{if(mode==='match')e.preventDefault()});
 const K={};const upd=()=>{let x=(K.ArrowRight||K.KeyD?1:0)-(K.ArrowLeft||K.KeyA?1:0),y=(K.ArrowDown||K.KeyS?1:0)-(K.ArrowUp||K.KeyW?1:0),d=hyp(x,y)||1;inp.x=x/d;inp.z=y/d};
 addEventListener('keydown',e=>{if(mode!=='match'||e.repeat)return;if(e.code==='Escape')return paused?resume():pause();if(paused)return;K[e.code]=1;if(e.code==='Space'){e.preventDefault();pressA()}else if(e.code==='KeyX'||e.code==='Enter'){e.preventDefault();pressB();releaseB()}else if(e.code==='KeyC')pressC();else upd()});
 addEventListener('keyup',e=>{if(!K[e.code])return;K[e.code]=0;if(e.code==='Space')releaseA();else upd()});addEventListener('blur',()=>{for(const k in K)K[k]=0;inp.x=inp.z=0})}
function pause(){if(mode!=='match')return;paused=true;inp.charge=-1;inp.drag=inp.pd=null;$('snd').textContent=S.mute?'Zapnúť zvuk':'Vypnúť zvuk';show('hud','pz');crowd(0,.1)}
function resume(){paused=false;show('hud');crowd(.06)}
$('pause').onclick=pause;$('res').onclick=resume;$('quit').onclick=menu;$('home').onclick=menu;$('again').onclick=startMatch;
$('snd').onclick=()=>{S.mute=!S.mute;save();if(!S.mute)audio();$('snd').textContent=S.mute?'Zapnúť zvuk':'Vypnúť zvuk'};
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(!paused)pause();if(AC)AC.suspend()}else if(AC)AC.resume()});

/* ---------- Slučka ---------- */
let W=0,H=0,camSnap=true;const cp=new THREE.Vector3(),ct=new THREE.Vector3(),tp=new THREE.Vector3(),tt=new THREE.Vector3();
function size(){W=innerWidth;H=innerHeight;if(!W||!H)return;R.setPixelRatio(PR);R.setSize(W,H,false);cam.aspect=W/H;camSnap=true}
addEventListener('resize',size);size();
function camera(dt){
 const as=W/H,tall=clamp((1.25-as)/.75,0,1);
 if(mode==='match'||mode==='end'){cam.clearViewOffset();cam.fov=44+tall*15;const h=15+tall*9,b=16+tall*4.5,x=clamp(B.x,-HW,HW)*(.55+tall*.27),z=clamp(B.z,-HL+4,HL-3);tt.set(x,0,z+tall*.4);tp.set(x*.96,h,z+b)}
 else{ // postava v strede voľnej plochy nad panelom
  const sh=document.querySelector((mode==='edit'?'#edit':'#menu')+' .sheet').getBoundingClientRect(),side=sh.left>4,fw=side?sh.left:W,fh=side?H:sh.top,top=mode==='menu'?62:40;
  cam.fov=34;const need=2.15*H/Math.max(120,fh-top),wide=(mode==='edit'?1.5:2.5)*H/fw,span=Math.max(need,wide),d=span/2/Math.tan(.2967);
  tt.set(0,.95,0);tp.set(0,1.25+d*.04,d);cam.setViewOffset(W,H,side?(W-fw)/2:0,side?-top/3:(H-fh-top*.8)/2,W,H)}
 const k=camSnap?1:1-Math.exp(-dt*5);cp.lerp(tp,k);ct.lerp(tt,k);camSnap=false;cam.position.copy(cp);cam.lookAt(ct);cam.updateProjectionMatrix();
 const c=mode==='match'||mode==='end',r=c?20:4;if(sun.shadow.camera.right!==r){Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:1,far:90});sun.shadow.camera.updateProjectionMatrix()}
 sun.target.position.set(c?ct.x:0,0,c?ct.z-3:0);sun.position.copy(sun.target.position).add(c?tp.set(-14,26,12):tp.set(-7,11,16));
}
let lastMode='';let last=performance.now(),acc=0,slow=0,fr=0,lastB={x:0,z:0};
function draw(now){
 requestAnimationFrame(draw);const raw=(now-last)/1000,dt=Math.min(.05,Math.max(0,raw));last=now;
 if(dirty){dirty=false;buildShow()}
 if(mode!==lastMode){lastMode=mode;camSnap=true}
 if(M&&!paused){acc+=dt;while(acc>=1/60&&M&&mode==='match'){acc-=1/60;step(1/60)}if(mode!=='match')acc=0}
 if(M){const T=M.act;for(const p of M.P){p.f.g.position.set(p.x,0,p.z);p.f.g.rotation.y=p.yaw;if(!paused)pose(p.f,mode==='end'?0:hyp(p.vx,p.vz),dt,{kick:p.kick,slide:p.slide,dive:p.dive,hd:p.hd,stun:p.stun,hold:M.own===p&&!p.i,joy:(M.phase==='goal'&&p.joy)||(mode==='end'&&p.s===M.won)})}
  mark.visible=mode==='match'&&M.phase!=='goal';mark.position.set(T.x,0,T.z);mark.children[0].position.y=2.75+Math.sin(now*.006)*.08;
  if(mode==='match'){txt('who',T.pl.n+' '+T.pl.name);const at=(M.own&&M.own.s===0)||(!M.own&&M.recv&&M.recv.s===0)||M.phase!=='play';const a=at?'Strela':'Sklz',b=at?'Prihraj':'Prepni';if(cache.a!==a){cache.a=a;$('bA').children[1].textContent=a;$('bB').children[0].textContent=b;$('bC').hidden=!at}
   const h=inp.charge<0?0:Math.round(clamp(inp.charge/.75,0,1)*100);if(cache.h!==h){cache.h=h;$('bA').children[0].style.height=h+'%'}}
  confStep(paused?0:dt);const j=M.phase==='goal'?.5:.06;crowds.forEach((g,i)=>g.position.y=paused?0:Math.abs(Math.sin(now*.007+i*1.6))*j)}
 else{edSpin+=(edTarget-edSpin)*Math.min(1,dt*7);show3.forEach(f=>{pose(f,0,dt);if(mode==='edit')f.g.rotation.y=edSpin+Math.sin(now*.0012)*.16});crowds.forEach((g,i)=>g.position.y=Math.abs(Math.sin(now*.003+i*1.6))*.06)}
 const X=B.x-lastB.x,Z=B.z-lastB.z,d=hyp(X,Z);if(d>.0005&&d<3){tp.set(Z/d,0,-X/d);ballM.rotateOnWorldAxis(tp,d/BR)}lastB.x=B.x;lastB.z=B.z;ballM.position.set(B.x,B.y,B.z);if(M)ballM.visible=true;
 fx();guides(dt);camera(dt);R.render(scene,cam);
 // pomalší telefón: uber kvalitu
 if(mode==='match'&&raw<.25){fr++;slow+=raw;if(fr===90){const a=slow/90;fr=slow=0;if(a>.024){if(sun.shadow.mapSize.x>1024){sun.shadow.mapSize.set(1024,1024);if(sun.shadow.map){sun.shadow.map.dispose();sun.shadow.map=null}R.shadowMap.type=THREE.PCFShadowMap;scene.traverse(o=>{if(o.material)[].concat(o.material).forEach(m=>m.needsUpdate=true)});if(PR>1.5){PR=1.5;size()}}else if(PR>1.25){PR=1.25;size()}else if(PR>1){PR=1;size()}else if(R.shadowMap.enabled&&a>.034){R.shadowMap.enabled=false;sun.castShadow=false;scene.traverse(o=>{if(o.material)[].concat(o.material).forEach(m=>m.needsUpdate=true)})}}}}
}
menu();requestAnimationFrame(draw);
if(document.fonts&&document.fonts.load)Promise.all([document.fonts.load('800 40px "Barlow Condensed"','AŠČ1'),document.fonts.load('800 40px "Barlow Condensed"','abc')]).then(()=>{if(!M){dirty=true;if(mode==='menu')drawMenu()}}).catch(()=>{});
