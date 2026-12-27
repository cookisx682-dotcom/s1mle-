// TOMY - telo s ramienkom, jednoducha verzia: 2 motorceky. Vsetko v mm.
// Predok je -Y, spodok hlavy je z = 0. F5 = nahlad, F6 = vypocet, F7 = ulozit STL
use <../hlava/tomy-hlava.scad>

/* [Zobrazenie] */
Pohlad = "zlozene"; // [zlozene, mechanizmus, rozlozene, na_tlac, diel]
Diel = 14;          // [14:23]
Uhol_ramienka = 0;  // [0:52]
Otocenie_hlavy = 0; // [-15:15]
Motorceky = true;

/* [Farby] */
Cierna = "#2b2e35";
Akcent = "#19b8b4";
Siva = "#9aa0ab";
Oranz = "#f0712c";

/* [Hidden] */
$vpr = [68,0,28]; $vpt = [0,0,Pohlad=="mechanizmus" ? -25 : 0]; $vpd = Pohlad=="rozlozene" ? 1500 : Pohlad=="mechanizmus" ? 720 : 1150;
$fn = 48; e = 1;
BW = 72; BD = 73; T = 2.4; VR = 3.3; DZ = -118;  // telo: pol sirky, pol hlbky, stena, vrch, spodok
PY = -50; PZ = -68;                              // os ramienka
M = 1.5; Z1 = 9; Z2 = 36; XS = .5;               // ozubenie, prevod 4:1
A = M*(Z1+Z2)/2;                                 // vzdialenost osi 33,75
GY = PY+28; GZ = PZ-sqrt(A*A-28*28);             // os motorceka hodu
TC = atan2(PZ-GZ,PY-GY);                         // smer od motorceka k osi ramienka
STOP = 52; R = 116;                              // uhol dorazu, volny polomer pre misku
RZ = -16;                                        // vrch ramu
XL = -19; XP = 25.5; XZ = 19; S = 4.5;           // vnutorne strany bocnic, hrubka
SK = [for (x=[-62,62], y=[-58,58]) [x,y]];       // skrutky tela
CS = [[-21.5,44],[-21.5,62],[21.5,44],[21.5,62]];// skrutky smyklavky
NM = [52,-52];                                   // stred motorceka krku

module kv(x0,x1,y0,y1,z0,z1) translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);
module osX(r,y,z,x0,x1) translate([x0,y,z]) rotate([0,90,0]) cylinder(r=r,h=x1-x0);
module bok(x0,x1) translate([x0,0,0]) rotate([90,0,90]) linear_extrude(x1-x0) children(); // 2D: [y,z]
module obrys(o=0) { a=BW-o; b=BD-o; c=9-.59*o; polygon([[-a+c,-b],[a-c,-b],[a,-b+c],[a,b-c],[a-c,b],[-a+c,b],[-a,b-c],[-a,-b+c]]); }

// evolventne ozubenie s posunutim profilu
function inv(a) = tan(a)*180/PI-a;
module ozub(z,x,vola=.12) {
  rp=M*z/2; rb=rp*cos(20); rf=M*(z/2-1.25+x); ra=M*(z/2+.95+x);
  h0=(90+2*x*tan(20)*180/PI)/z-vola/rp*90/PI*1; n=8; r0=max(rb,rf);
  f=function(r) h0+inv(20)-inv(acos(min(1,rb/r)));
  union() { circle(r=rf+.01,$fn=z*6);
    for (i=[0:z-1]) rotate(i*360/z) polygon(concat([[(rf-.6)*cos(f(r0)),-(rf-.6)*sin(f(r0))]],
      [for (k=[0:n]) let(r=r0+(ra-r0)*k/n) [r*cos(f(r)),-r*sin(f(r))]],
      [for (k=[n:-1:0]) let(r=r0+(ra-r0)*k/n) [r*cos(f(r)),r*sin(f(r))]], [[(rf-.6)*cos(f(r0)),(rf-.6)*sin(f(r0))]])); }
}

// 14 SKRINKA TELA: tlaci sa vrchom na podlozke
module skrinka() color(Cierna) difference() {
  union() {
    difference() {
      union() { translate([0,0,DZ]) linear_extrude(-DZ-1) obrys(); hull() { translate([0,0,-1.01]) linear_extrude(.01) obrys(); translate([0,0,-.01]) linear_extrude(.01) obrys(1); } }
      translate([0,0,DZ-e]) linear_extrude(-DZ-VR+e) obrys(T);
    }
    for (p=SK) let(s=sign(p[0]),t=sign(p[1])) hull() {
      intersection() { translate([0,0,DZ]) linear_extrude(11) obrys(.5); translate([p[0]-5+(s>0?0:-8),p[1]-5+(t>0?0:-8),DZ]) cube([18,18,11]); }
      translate([s*66.6,t*67.6,DZ+31]) cylinder(r=.6,h=.01);
    }
    for (d=[-14,14]) let(p=NM+d*[cos(45),sin(45)]) hull() { translate([p[0],p[1],-25.1]) cylinder(r=4,h=23); }
  }
  translate([0,0,-10]) cylinder(r=64.5,h=20,$fn=160);
  for (p=SK) translate([p[0],p[1],DZ-e]) cylinder(r=1.3,h=11);
  for (d=[-14,14]) let(p=NM+d*[cos(45),sin(45)]) translate([p[0],p[1],-26]) cylinder(r=.8,h=11,$fn=16);
  hrud_diery(-BD-e,-BD+T+e);
  translate([NM[0],NM[1],-30]) rotate(45) translate([-11.8,-6.5,0]) cube([23.6,13,14.4]);
  kv(-56,-34,BD-T-e,BD+e,DZ-e,DZ+14);                       // kable vzadu
}
module hrud_diery(y0,y1) { translate([0,y1,-98]) rotate([90,0,0]) cylinder(r=6.1,h=y1-y0);
  for (x=[-36,36]) translate([x,y1,-52]) rotate([90,0,0]) cylinder(r=1.7,h=y1-y0); }

// 15 RAM: drzi cely mechanizmus, da sa skusat aj bez tela
module ram() color(Siva) difference() {
  union() {
    translate([0,0,DZ-4]) linear_extrude(4) obrys(.2);
    bok(XL-S,XL) bocnica();
    difference() { bok(XP,XP+S+.2) bocnica(); kv(XP-e,40,34,80,DZ,0); }
    difference() { bok(XZ,XZ+S) bocnica(); kv(XZ-e,40,-80,28,DZ,0); }
    difference() { bok(XZ,XP+S+.2) bocnica(); kv(XZ-e,40,-80,28,DZ,0); kv(XZ-e,40,34,80,DZ,0); }
    bok(XL-1,XZ+1) difference() {                            // zadna stena okolo misky
      union() { translate([PY,PZ]) intersection() { circle(r=R+2.4,$fn=240); square([200,-PZ+RZ]); } translate([60,DZ-e]) square([PY+R+2.4-60,PZ-DZ+e]); }
      translate([PY,PZ]) circle(r=R,$fn=240); translate([0,DZ-e-1]) square([PY+R,PZ-DZ+e+1.01]);
    }
    for (p=CS) hull() { translate([p[0],p[1],RZ-9]) cylinder(r=4.8,h=9); translate([sign(p[0])*(19+S/2),p[1],RZ-16]) cylinder(r=2,h=9); }
    kv(XL-1,6,12,16,DZ-e,PZ-7); kv(-6,6,9,19,DZ-e,PZ-7); // opierka ramienka v pokoji
  }
  osX(2.15,PY,PZ,-40,40);
  kv(XP-e,40,GY-10.25,GY+10.25,GZ-10.4,GZ+31);               // okno motorceka hodu
  for (y=[-5,5], z=[-24.75,24.75]) osX(1.7,GY+y,GZ+10.3+z,XP-e,40);
  for (u=[-4,4]) let(p=dz(40+u,12)) osX(1.7,p[0],p[1],-40,40);
  translate([0,0,RZ]) for (p=CS) translate([p[0],p[1],-14]) cylinder(r=1.3,h=20);
  for (p=SK) translate([p[0],p[1],DZ-5]) cylinder(r=1.7,h=8);
  osXmiska();
  for (x=[-60,-32], y=[0,40]) kv(x-1.8,x+1.8,y-2,y+4,DZ-5,DZ+e); // stahovacie pasky
}
module osXmiska() translate([-17.6,PY,PZ]) rotate([0,90,0]) difference() { cylinder(r=R,h=35.2,$fn=240); translate([0,0,-e]) cylinder(r=80,h=40); translate([0,-200,-e]) cube([200,400,60]); translate([-200,-200,-e]) cube([400,200,60]); }
module bocnica() polygon([[-64,DZ-e],[68.4,DZ-e],[68.4,RZ],[38,RZ],[34,-34],[24,-72],[4,-72],[-2,-44],[-14,RZ-3],[-50,RZ-3],[-64,-40]]);
function dz(u,w) = [PY+u*cos(STOP)-w*sin(STOP), PZ+u*sin(STOP)+w*cos(STOP)];

// 16 RAMIENKO s malym kolesom z jedneho kusa (poloha v pokoji)
module ramienko() color(Akcent) difference() {
  union() {
    osX(10,PY,PZ,-6,6);
    bok(-6,6) polygon([[PY,PZ-6],[PY+45,PZ-4],[PY+80,PZ-7],[PY+113,PZ-7],[PY+114,PZ-6],[PY+114,PZ-1],[PY+82,PZ-1],[PY+76,PZ+4],[PY,PZ+4]]);
    translate([5.9,PY,PZ]) rotate([90,0,90]) linear_extrude(12.1) rotate(TC+180+180/Z1) ozub(Z1,XS);
    osX(5,PY,PZ,17.9,25);
  }
  osX(2.1,PY,PZ,-10,40);
  for (q=[-8,8]) translate([0,PY+99.5+q,PZ-10]) { cylinder(r=1.7,h=20); rotate(30) cylinder(r=3.35,h=5.6,$fn=6); }
}
// 17 MISKA
module miska() color("#d8ffe6") translate([0,PY+99.5,PZ-1]) difference() {
  translate([-15,-14.5,0]) cube([30,29,9]);
  hull() { translate([-12,-11.5,2.2]) cube([24,23,.01]); translate([-13.6,-13.1,9.01]) cube([27.2,26.2,.01]); }
  for (q=[-8,8]) translate([0,q,0]) { translate([0,0,-e]) cylinder(r=1.7,h=5); translate([0,0,.6]) cylinder(r1=1.7,r2=3.3,h=1.7); }
}
// 18 VELKE KOLESO (staci vysek, motorcek sa pootoci len o 13 stupnov)
module koleso(u=0) color(Oranz) translate([8,GY,GZ]) rotate([90,0,90]) rotate(-u/4) difference() {
  linear_extrude(8) union() { circle(r=14.5);
    intersection() { rotate(TC) ozub(Z2,-XS); polygon([[0,0],each [for (a=[TC-22:4:TC+36]) 60*[cos(a),sin(a)]]]); } }
  translate([0,0,-e]) cylinder(r=4,h=12);
  for (a=[0:90:270]) rotate(a+TC+45) { hull() for (r=[5.8,9.5]) translate([r,0,-e]) cylinder(r=1.15,h=12,$fn=20); hull() for (r=[6.2,9.5]) translate([r,0,-e]) cylinder(r=2.3,h=5,$fn=24); }
}
// 19 RURKA na os
module rurka() color(Siva) difference() { osX(5,PY,PZ,XL+.3,-6.2); osX(2.1,PY,PZ,-30,0); }
// 20 DORAZ: na spodok sa lepi guma 3 mm
module doraz() color(Cierna) translate([0,PY,PZ]) rotate([STOP,0,0]) difference() {
  kv(XL+.1,XP-.1,33,47,7,17);
  for (u=[36,44]) { osX(1.3,u,12,XL-e,XL+13); osX(1.3,u,12,XP-13,XP+e); }
}
// 21 SMYKLAVKA: zuvacka sa vhodi vekom a spadne do misky
module smyklavka() color(Siva) difference() {
  union() {
    kv(-13.2,13.2,41.4,58.6,RZ,104);
    hull() { kv(-13.2,13.2,41.4,58.6,103,104); kv(-15.5,15.5,30,58.6,124,128); }
    kv(-27,27,39.2,67.6,RZ,RZ+3.4);
    for (s=[-1,1]) hull() { kv(s*20-6.5,s*20+6.5,50,53.5,RZ,RZ+4); kv(s*12.6-.5,s*12.6+.5,50,53.5,30,34); }
  }
  kv(-12,12,42.6,57.4,RZ-e,105);
  hull() { kv(-12,12,42.6,57.4,103,104); kv(-14.3,14.3,31.2,57.4,124.4,129); }
  translate([-17.6,PY,PZ]) rotate([0,90,0]) cylinder(r=R,h=35.2,$fn=240);
  for (p=CS) translate([p[0],p[1],RZ-e]) cylinder(r=1.7,h=8);
  for (p=CS) translate([p[0],p[1],RZ+3.4]) cylinder(r=3.3,h=12);
}
// 22 NOHA 2x
module noha() color(Akcent) difference() {
  hull() { kv(33,69,-78,76,DZ-20,DZ-8); kv(37,67,-74,72,DZ-4.01,DZ-4); kv(35,67,-76,74,DZ-21,DZ-20); }
  for (y=[-58,58]) translate([62,y,DZ-22]) { cylinder(r=1.7,h=30); translate([0,0,-e]) cylinder(r=3.2,h=13); }
}
// 23 HRUDNY PANEL
module hrud() color(Akcent) difference() {
  translate([0,-BD,0]) rotate([90,0,0]) union() { linear_extrude(1.6) hp(); translate([0,0,1.5]) linear_extrude(.9,scale=.985) hp(); }
  hrud_diery(-BD-5,-BD+e);
}
module hp() translate([0,-76]) polygon([[-46,36],[46,36],[46,12],[34,12],[34,-4],[22,-4],[22,-20],[14,-20],[14,-34],[-14,-34],[-14,-20],[-22,-20],[-22,-4],[-34,-4],[-34,12],[-46,12]]);

// 26 SKUSKA: tenka doska, na ktorej overis motorceky, skrutky a tlacidlo
module skuska() difference() {
  union() { cube([82,64,2.4]); translate([68,54,0]) cylinder(r=4,h=9); }
  translate([15-10.25,32-10.4-10.3,-e]) cube([20.5,41.4,9]);
  for (x=[-5,5], y=[-24.75,24.75]) translate([15+x,32+y,-e]) cylinder(r=1.7,h=9);
  translate([42-6.5,32-11.8,-e]) cube([13,23.6,9]);
  for (y=[-14,14]) translate([42,32+y,-e]) cylinder(r=.8,h=9,$fn=16);
  translate([68,14,-e]) cylinder(r=6.1,h=9);
  translate([62,34,-e]) cylinder(r=1.7,h=9); translate([73,34,-e]) cylinder(r=2.15,h=9);
  translate([68,54,-e]) cylinder(r=1.3,h=12);
}
// ---------- motorceky na ukazku ----------
module mg996r() color(Oranz) { kv(16+43.5-37,59.5,GY-10,GY+10,GZ-10.2,GZ+30.7); kv(30.2,32.8,GY-10,GY+10,GZ-17,GZ+37.6); osX(3,GY,GZ,16.5,30); osX(10,GY,GZ,16.1,18.5); }
module sg90(u=0) color(Oranz) translate([NM[0],NM[1],0]) rotate(45) { kv(-11.4,11.4,-6.1,6.1,-43.5,-21); kv(-16.1,16.1,-6.1,6.1,-27.6,-25.15);
  translate([-5.5,0,-21]) { cylinder(r=5.8,h=4.2); cylinder(r=2.3,h=8); translate([0,0,5.8]) rotate(45+u) hull() { cylinder(r=3,h=2.4); translate([0,16,0]) cylinder(r=2,h=2.4); } } }

module diel(n,u=0) {
  if (n==14) skrinka(); if (n==15) ram(); if (n==16) toc(u) ramienko(); if (n==17) toc(u) miska(); if (n==18) koleso(u);
  if (n==19) rurka(); if (n==20) doraz(); if (n==21) smyklavka(); if (n==22) noha(); if (n==23) hrud();
}
module toc(u) translate([0,PY,PZ]) rotate([u,0,0]) translate([0,-PY,-PZ]) children();
module na_tlac(n) {
  if (n==14) rotate([180,0,0]) skrinka(); if (n==15) translate([0,0,-DZ+4]) { ram(); translate([XP,GY,0]) rotate([90,0,90]) linear_extrude(S+.2) polygon([[-2,GZ-10.5],[2,GZ-10.5],[2,GZ+25.1],[8,GZ+31.1],[-8,GZ+31.1],[-2,GZ+25.1]]); } // stlpik v okne sa po tlaci odpili
  if (n==16) rotate([0,-90,0]) translate([6,0,0]) ramienko();  if (n==17) translate([0,0,-PZ+1]) miska();
  if (n==18) rotate([0,-90,0]) translate([-8,0,0]) koleso();    if (n==19) rotate([0,-90,0]) translate([-XL,0,0]) rurka();
  if (n==20) rotate([-STOP,0,0]) translate([0,-PY,-PZ]) doraz(); if (n==21) translate([0,0,-RZ]) smyklavka();
  if (n==26) skuska(); if (n==22) rotate([180,0,0]) noha(); if (n==23) rotate([-90,0,0]) hrud();
}
module hlava() for (n=[1:13]) { tomy_diel(n); if (len(search(n,[4,5,11,13]))>0) mirror([1,0,0]) tomy_diel(n); }

if (Pohlad=="na_tlac") na_tlac(Diel);
else if (Pohlad=="diel") { diel(Diel); if (Diel==24) mg996r(); if (Diel==25) sg90(); }
else {
  r = Pohlad=="rozlozene" ? 1 : 0; me = Pohlad=="mechanizmus";
  if (!me) translate([0,0,r*330]) rotate(Otocenie_hlavy) hlava();
  if (!me) { translate([0,0,r*190]) skrinka(); translate([0,-r*70,r*190]) hrud(); }
  translate([0,0,-r*60]) { diel(15);
    for (n=[16:20]) translate(r*[0,-150,40]) diel(n,Uhol_ramienka); translate([0,0,r*60]) diel(21);
    if (Motorceky) translate(r*[90,0,0]) mg996r(); }
  if (Motorceky && !me) translate(r*[90,-60,190]) sg90();
  if (!me) { translate([0,0,-r*110]) noha(); translate([0,0,-r*110]) mirror([1,0,0]) noha(); }
}
