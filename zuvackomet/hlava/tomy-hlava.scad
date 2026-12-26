// TOMY - hlava. Vsetko v mm. Predok je -Y, spodok hlavy je z = 0.
// F5 = nahlad, F6 = presny vypocet, F7 = ulozit STL

/* [Zobrazenie] */
Pohlad = "zlozene"; // [zlozene, rozlozene, jeden_diel]
Diel = 1;           // [1:13]
Otocenie_hlavy = 0; // [-15:15]
Telo = true;

/* [Rozmery] */
Sirka = 155;
Hlbka = 146;
Vyska = 136;
Stena = 2.4;
Oko_x = 44.5;
Oko_z = 108;
Oko = 28;
Papula_z = 61;
Papula_sirka = 72;
Papula_vyska = 42;
Ramik = 7;

/* [Farby] */
Cierna = "#2b2e35";
Akcent = "#19b8b4";
Biela = "#d8ffe6";
Siva = "#9aa0ab";

/* [Hidden] */
$vpr = [68,0,28]; $vpt = [0,0,25]; $vpd = Pohlad=="rozlozene" ? 1250 : 960;   // kamera
$fn = 48; e = 1; c = .25;
W = Sirka/2; D = Hlbka/2; H = Vyska; T = Stena; DNO = 5;
O = Oko/2; UW = Papula_sirka/2; UH = Papula_vyska/2; MW = UW+Ramik; MH = UH+Ramik;
KD = 3.6;                                   // dlzka krku
UY = 6.75; UZ = 70.5;                       // stred ucha
FS = [[-69,125],[69,125],[-69,27],[69,27]]; // skrutky tvare
LS = [[-20,97],[20,97],[-49,61],[49,61]];   // skrutky svetelneho boxu
S  = [[-70,64],[70,64],[-70,-40],[70,-40]]; // skrutky dna
P  = [for (a=[40,-40,110,-110]) [57*sin(a), -57*cos(a)]]; // skrutky krku

// ---------- pomocky ----------
module kvader(x0,x1,y0,y1,z0,z1) translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);
module rez(y) translate([0,y,0]) rotate([90,0,0]) linear_extrude(.001) children();
module skos(x0,x1,z0,z1,h=0,d=0) polygon([[x0+d,z0],[x1-d,z0],[x1,z0+d],[x1,z1-h],[x1-h,z1],[x0+h,z1],[x0,z1-h],[x0,z0+d]]);
module stv(x,z,a,b) translate([x-a,z-b]) square([2*a,2*b]);
module dieraY(r,x,z,y0,y1) translate([x,y1,z]) rotate([90,0,0]) cylinder(r=r,h=y1-y0);
module dieraZ(r,x,y,z0,z1) translate([x,y,z0]) cylinder(r=r,h=z1-z0);
module obe() { children(); mirror([1,0,0]) children(); }
module klin(x,z,a,b,v=0) hull() { rez(-70) stv(x,z,a-v,b-v); rez(-68.5) stv(x,z,a+1.5-v,b+1.5-v); rez(-67) stv(x,z,a+1.5-v,b+1.5-v); }
module otvor(x,z,a,b) { kvader(x-a,x+a,-75,-69,z-b,z+b); klin(x,z,a,b); kvader(x-a-1.5,x+a+1.5,-67.1,-66,z-b-1.5,z+b+1.5); }
module drziak(y0,y1,z0,z1,n) hull() { kvader(65,76,y0,y1,z0,z1); kvader(75.9,76,y0,y1+n,z0,z1); }
module zuv(d) polygon([[-15-d,62+d],[-15-d,42-.41*d],[-4-.41*d,31-d],[4+.41*d,31-d],[15+d,42-.41*d],[15+d,62+d]]);

// ---------- diely ----------
module skrupina() color(Cierna) difference() {
  union() {
    difference() {
      hull() { rez(-D) skos(-W+1.2,W-1.2,DNO,H-1.2,7.3); rez(-D+1.2) skos(-W,W,DNO,H,8);
               rez(D-3) skos(-W,W,DNO,H,8); rez(D) skos(-W+3,W-3,DNO,H-3,6.24); }
      hull() { rez(-D-e) skos(-W+T,W-T,DNO-9,H-T,6.6); rez(D-T) skos(-W+T,W-T,DNO-9,H-T,6.6); }
    }
    obe() { drziak(-66.75,-54,119.5,129,15); drziak(-66.75,-54,21.5,32.5,15);
            drziak(-46,-34,DNO,18,15); drziak(58,71,DNO,18,0); }
  }
  for (p=FS) dieraY(1.3,p[0],p[1],-68,-55.5);
  for (p=S)  dieraZ(1.3,p[0],p[1],DNO-e,DNO+11);
  kvader(-4.15,4.15,-4.15,4.15,H-T-e,H+e);
  translate([0,0,H-T-e]) linear_extrude(T+2*e) zuv(0);
  obe() { for (d=[-12,12]) translate([70,UY,UZ+d]) rotate([0,90,0]) cylinder(r=1.7,h=10);
          for (y=[-58,58]) translate([70,y,22]) rotate([0,90,0]) cylinder(r=1.3,h=10); }
}
module tvar() color(Cierna) difference() {
  A=W-T-c; b0=DNO+c; b1=H-T-c;
  hull() { rez(-70) skos(-A+.8,A-.8,b0+.8,b1-.8,6.4); rez(-69.2) skos(-A,A,b0,b1,6.4); rez(-67) skos(-A,A,b0,b1,6.4); }
  obe() otvor(Oko_x,Oko_z,O,O);
  otvor(0,Papula_z,MW,MH);
  dieraY(4,0,Oko_z,-75,-66);
  for (p=concat(FS,LS)) dieraY(1.7,p[0],p[1],-75,-66);
}
module svetelny_box() color(Cierna) difference() {
  union() {
    kvader(-MW-1.6,MW+1.6,-67,-53,Papula_z-MH-1.6,Papula_z+MH+1.6);
    obe() kvader(Oko_x-18.6,Oko_x+18.6,-67,-53,Oko_z-15.6,Oko_z+15.6);
    kvader(-60,60,-67,-53,Papula_z+MH-1,93.5);
    for (p=LS) dieraY(4.6,p[0],p[1],-67,-53);
  }
  kvader(-MW,MW,-70,-54.6,Papula_z-MH,Papula_z+MH);
  kvader(-UW-1.6,UW+1.6,-70,-50,Papula_z-UH-1.6,Papula_z+UH+1.6);
  obe() { kvader(Oko_x-17,Oko_x+17,-70,-54.6,Oko_z-14,Oko_z+14); dieraY(2.5,33,Oko_z-10,-60,-50); dieraY(2.5,40,Papula_z-24,-60,-50); }
  for (p=LS) dieraY(1.3,p[0],p[1],-68,-54.5);
}
module oko() color(Biela) difference() {
  klin(Oko_x,Oko_z,O,O,c);
  kvader(Oko_x-12.6,Oko_x+12.6,-68.8,-66,Oko_z-12.6,Oko_z+12.6);
  kvader(Oko_x-6.1,Oko_x+.1,-71,-66,Oko_z-5.1,Oko_z+1.1);
}
module zrenicka() color(Cierna) { x=Oko_x-3; kvader(x-6.5,x+6.5,-71.8,-70,Oko_z-8.5,Oko_z+4.5); kvader(x-3,x+3,-70.2,-67.5,Oko_z-5,Oko_z+1); }
module papula() color(Biela) difference() {
  union() {
    difference() { klin(0,Papula_z,MW,MH,c); kvader(-MW+1.2,MW-1.2,-68.8,-66,Papula_z-MH+1.2,Papula_z+MH-1.2); }
    kvader(-UW-1.2,UW+1.2,-69.5,-53.4,Papula_z-UH-1.2,Papula_z+UH+1.2);
  }
  kvader(-UW,UW,-75,-50,Papula_z-UH,Papula_z+UH);
}
module dno() color(Cierna) difference() {
  union() {
    difference() {
      union() {
        hull() { kvader(-W,W,-D,D,2.5,DNO); translate([0,0,.0005]) cube([2*W-5,2*D-5,.001],center=true); }
        dieraZ(64,0,0,-KD,1,$fn=160);
      }
      cylinder(r=61,h=30,center=true,$fn=160);
    }
    for (p=P) dieraZ(4.6,p[0],p[1],-KD,DNO);
  }
  for (p=P) dieraZ(1.3,p[0],p[1],-KD-e,DNO-1);
  for (p=S) { dieraZ(1.7,p[0],p[1],-e,DNO+e); dieraZ(3.2,p[0],p[1],-e,3.2); }
}
module kruzok() color(Siva) translate([0,0,-KD-3]) difference() {
  union() {
    difference() { cylinder(r=68,h=3,$fn=160); translate([0,0,-e]) cylinder(r=61,h=5,$fn=160); }
    for (p=P) dieraZ(4.6,p[0],p[1],0,3);
    kvader(-5,5,-62,-47.5,0,3);
  }
  for (p=P) dieraZ(1.7,p[0],p[1],-e,4);
  dieraZ(.9,0,-52,-e,4);                    // drotik od serva SG90
}
module antenka() color(Akcent) difference() {
  union() {
    hull() { kvader(-8,8,-4,4,H,H+2); kvader(-5,5,-4,4,H+4.99,H+5); }
    kvader(-4,4,-4,4,H-T+.3,H+30); kvader(-4,15,-4,4,H+22,H+30);
  }
  dieraZ(1.3,0,0,H-9,H+12);
}
module veko() color(Siva) translate([0,0,H]) {
  hull() { linear_extrude(1) zuv(3); translate([0,0,2.399]) linear_extrude(.001) zuv(1.6); }
  translate([0,0,-T-1]) difference() { linear_extrude(T+1.5) zuv(-.3); translate([0,0,-1]) linear_extrude(T+2) zuv(-1.8); }
}
module ucho() color(Siva) translate([W+2.4,UY,UZ]) rotate([0,90,0]) difference() {
  union() {
    cylinder(r=22,h=3,$fn=64); translate([0,0,3]) cylinder(r1=22,r2=20,h=2,$fn=64);
    difference() { translate([0,0,4]) cylinder(r=10,h=3.5,$fn=8); translate([0,0,6]) cylinder(r=6,h=3,$fn=8); }
    for (a=[0:60:300]) rotate(a) translate([15.3,0,4.5]) cylinder(r=2.8,h=2.1,$fn=6);
  }
  for (d=[-12,12]) translate([d,0,-1]) cylinder(r=1.3,h=5.2);
}
module kryt_oci() color(Akcent) difference() {
  V=64; v0=91.2; v1=126;
  hull() { rez(-83.999) skos(-V+1,V-1,v0+1,v1-1,8,8); rez(-83) skos(-V,V,v0,v1,9,9); rez(-70) skos(-V,V,v0,v1,9,9); }
  hull() { rez(-90) skos(-V+2.4,V-2.4,v0+2.4,v1-2.4,7.6,7.6); rez(-72.4) skos(-V+2.4,V-2.4,v0+2.4,v1-2.4,7.6,7.6); }
  translate([-80,0,0]) rotate([90,0,90]) linear_extrude(160) polygon([[-90,v0-9],[-74.5,v0-9],[-90,v1-7]]);
  obe() kvader(Oko_x-O,Oko_x+O,-80,-60,Oko_z-O,Oko_z+O);
  dieraY(4,0,Oko_z,-80,-60);
  for (i=[0,1]) dieraY(1.7,LS[i][0],LS[i][1],-80,-60);
}
module bocny_panel() color(Akcent) translate([W,0,0]) rotate([90,0,90]) difference() {
  union() { linear_extrude(1.6) schody(); hull_vrstvy(); }
  for (p=[[UY,UZ-12],[UY,UZ+12],[-58,22],[58,22]]) translate([p[0],p[1],-1]) cylinder(r=1.7,h=5);
}
module schody() polygon([[-66,14],[66,14],[66,44],[50,44],[50,60],[34,60],[34,92],[18,92],[18,108],[-34,108],[-34,92],[-50,92],[-50,76],[-66,76]]);
module hull_vrstvy() for (i=[0:3]) translate([0,0,1.6+i*.2]) linear_extrude(.2) offset(delta=-.2*(i+.5)) schody();

module skrutka() color("#111") difference() { cylinder(r=2.75,h=3); translate([0,0,1.4]) cylinder(r=1.45,h=3,$fn=6); }
module skrutky() {
  for (p=concat(FS,[LS[2],LS[3]])) translate([p[0],-70,p[1]]) rotate([90,0,0]) skrutka();
  for (i=[0,1]) translate([LS[i][0],-72.4,LS[i][1]]) rotate([90,0,0]) skrutka();
  obe() for (y=[-58,58]) translate([W+2.4,y,22]) rotate([0,90,0]) skrutka();
}
module telo() color("#7d838f") difference() {   // len ukazka, netlacit
  hull() { kvader(-72,72,-64,64,-118,0); kvader(-63,63,-73,73,-118,0); }
  dieraZ(64.5,0,0,-20,e,$fn=160);
}
module tomy_diel(n) diel(n);   // pre tomy-telo.scad
module diel(n) {
  if (n==1) skrupina();      if (n==2) tvar();        if (n==3) svetelny_box();
  if (n==4) oko();           if (n==5) zrenicka();    if (n==6) papula();
  if (n==7) dno();           if (n==8) kruzok();      if (n==9) antenka();
  if (n==10) veko();         if (n==11) ucho();       if (n==12) kryt_oci();
  if (n==13) bocny_panel();
}
PARY = [4,5,11,13];   // tieto diely su dva
POS = [0,[0,70,0],[0,-85,0],[0,15,0],[0,-32,0],[0,-185,0],[0,-32,0],[0,0,-85],[0,0,-135],[0,70,40],[0,70,30],[70,70,0],[0,-140,0],[30,70,0]];

if (Pohlad=="jeden_diel") diel(Diel);
else {
  r = Pohlad=="rozlozene" ? 1 : 0;
  rotate(r ? 0 : Otocenie_hlavy) {
    for (n=[1:13]) if (len(search(n,PARY))>0) obe() translate(r*POS[n]) diel(n); else translate(r*POS[n]) diel(n);
    if (!r) skrutky();
  }
  if (!r && Telo) telo();
}
