# Tomy: hlava. Vsetko v mm. Predok je -Y, os krku je Z, spodok hlavy je z = 0.
import bpy, math, os, sys
from mathutils import Matrix
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=.001; sc.unit_settings.length_unit='MILLIMETERS'

# ---- rozmery, ktore sa daju menit ----
W,D,H,T=77.5,73,136,2.4      # pol sirky, pol hlbky, vyska, stena
DNO=5                      # hrubka spodnej dosky
KRK_IN,KRK_OUT=61,64       # otvor a golier krku
VOLA,VEKO_TELA=.6,3        # vola krku, hrubka vrchu tela (diera ma polomer 64.5)
OX,OZ,O=44.5,108,14        # oko: stred a pol sirky
UZ,UW,UH,RAM=61,36,21,7    # papula: stred, pol sirky, pol vysky, sirka svietiaceho ramika
C=.25                      # vola medzi dielmi
UHOL=15                    # otacanie hlavy na kazdu stranu (viac paka SG90 nedovoli)
# --------------------------------------
import bmesh, random
random.seed(11)
def col(n):
    c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
C1,C2=col('HLAVA'),col('TELO (len ukážka)')
def mat(n,c,e=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.55
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    m.diffuse_color=(*c,1); return m
BLACK,GREY,PINK,GLOW,BODY=mat('čierna',(.018,.02,.026)),mat('sivá',(.11,.12,.15)),mat('tyrkysová',(.0,.42,.42)),mat('biela, svieti LED',(.05,.9,.18),1.2),mat('telo ukážka',(.32,.34,.38))
def obj(me,n): o=bpy.data.objects.new(n,me); C1.objects.link(o); return o
def box(x0,x1,y0,y1,z0,z1):
    v=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    me=bpy.data.meshes.new('b'); me.from_pydata(v,[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]); return obj(me,'b')
def cyl(r,x,y,z0,z1,n=48):
    v=[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for z in(z0,z1) for i in range(n)]
    f=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    me=bpy.data.meshes.new('c'); me.from_pydata(v,[],f); return obj(me,'c')
def boo(a,bs,op):
    for b in bs:
        m=a.modifiers.new('x','BOOLEAN'); m.operation=op; m.solver='MANIFOLD'; m.object=b
        me=bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get())); a.modifiers.clear()
        a.data=me; bpy.data.objects.remove(b)
    return a
add=lambda a,*b:boo(a,b,'UNION')
cut=lambda a,*b:boo(a,b,'DIFFERENCE')
def fin(o,n,m): o.name=n; o.data.name=n; o.data.materials.clear(); o.data.materials.append(m); return o
def hull(*sets):
    bm=bmesh.new()
    for p in {tuple(round(c,4) for c in p) for q in sets for p in q}: bm.verts.new(p)
    r=bmesh.ops.convex_hull(bm,input=bm.verts); 
    junk={v for v in r['geom_interior']+r['geom_unused'] if isinstance(v,bmesh.types.BMVert)}
    if junk: bmesh.ops.delete(bm,geom=list(junk),context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new('h'); bm.to_mesh(me); bm.free(); return obj(me,'h')
def rr(x0,x1,z0,z1,y,r=0,rb=0,n=10):      # obdlznik v rovine XZ, hore zaobleny r, dole rb
    P=[]
    for cx,cz,a0,q in((x1,z1,0,r),(x0,z1,90,r),(x0,z0,180,rb),(x1,z0,270,rb)):
        sx,sz=(-1 if cx==x1 else 1),(-1 if cz==z1 else 1)
        if q<=0: P.append((cx,y,cz)); continue
        for i in range(n+1):
            a=math.radians(a0+90*i/n); P.append((cx+sx*q+q*math.cos(a),y,cz+sz*q+q*math.sin(a)))
    return P
def sq(cx,cz,hx,hz,y): return rr(cx-hx,cx+hx,cz-hz,cz+hz,y)
def ycyl(r,x,z,y0,y1,n=32):
    o=cyl(r,0,0,0,y1-y0,n); o.data.transform(Matrix.Translation((x,y1,z))@Matrix.Rotation(math.pi/2,4,'X')); return o
E=1
FS=[(sx*69,z) for sx in(-1,1) for z in(125,27)]                 # skrutky tvare
S=[(sx*70,y) for sx in(-1,1) for y in(64,-40)]                  # skrutky dna
LS=[(-20,97),(20,97),(-49,61),(49,61)]                          # skrutky svetelneho boxu
P=[(57*math.sin(math.radians(a)),-57*math.cos(math.radians(a))) for a in(40,-40,110,-110)]

def OT(d,z): return [(x*(15+d),62+d,z) for x in(-1,1)]+[(x*(15+d),42-.41*d,z) for x in(-1,1)]+[(x*(4+.41*d),31-d,z) for x in(-1,1)]   # otvor na zuvacky, vpredu zuzeny 45 st.
# 1 SKRUPINA: tlaci sa zadnou stenou na podlozke, vsetky vystupky maju nabeh 45 stupnov
h=hull(rr(-W+1.2,W-1.2,DNO,H-1.2,-D,7.3,0,1),rr(-W,W,DNO,H,-D+1.2,8,0,1),rr(-W,W,DNO,H,D-3,8,0,1),rr(-W+3,W-3,DNO,H-3,D,6.24,0,1))
h=cut(h,hull(rr(-W+T,W-T,DNO-9,H-T,-D-E,6.6,0,1),rr(-W+T,W-T,DNO-9,H-T,D-T,6.6,0,1)))
def zub(sx,y0,y1,z0,z1,nab):              # drziak skrutky na bocnej stene
    a,b=sorted((sx*65,sx*76)); w=sx*76; e=[(w,y1+nab,z) for z in(z0,z1)]
    return hull([(x,y,z) for x in(a,b) for y in(y0,y1) for z in(z0,z1)],e)
for sx in(-1,1): h=add(h,zub(sx,-67+C,-54,119.5,129,15),zub(sx,-67+C,-54,21.5,32.5,15),zub(sx,-46,-34,DNO,18,15),zub(sx,58,71,DNO,18,0.01))
h=cut(h,*[ycyl(1.3,x,z,-68,-55.5) for x,z in FS],*[cyl(1.3,x,y,DNO-E,DNO+11,24) for x,y in S])
PX=(2*D-6)/8; ZR=[DNO+(H-DNO)*i/8 for i in range(9)]
h=cut(h,box(-4.15,4.15,-4.15,4.15,H-T-E,H+E),hull(OT(0,H-T-E),OT(0,H+E)))
UY,UZ2=-D+PX*4.5,(ZR[3]+ZR[5])/2
for sx in(-1,1):
    for dz in(-12,12):
        k=cyl(1.7,0,0,70,80,24); k.data.transform(Matrix.Translation((0,UY,UZ2+dz))@Matrix.Rotation(sx*math.pi/2,4,'Y')); h=cut(h,k)
fin(h,'01 skrupina',BLACK)

# 2 TVAR: tlaci sa chrbtom na podlozke, reliefom hore, diery su zvislo
A,B0,B1=W-T-C,DNO+C,H-T-C
t=hull(rr(-A+.8,A-.8,B0+.8,B1-.8,-70,6.4,0,1),rr(-A,A,B0,B1,-69.2,6.4,0,1),rr(-A,A,B0,B1,-67,6.4,0,1))
def ram(cx,cz,a,b,s=3): return cut(hull(sq(cx,cz,a+s-1,b+s-1,-72.6),sq(cx,cz,a+s,b+s,-71.6),sq(cx,cz,a+s,b+s,-69.5)),hull(sq(cx,cz,a,b,-74),sq(cx,cz,a,b,-69)))
MW,MH=UW+RAM,UH+RAM
def klin(cx,cz,a,b,c): return hull(sq(cx,cz,a-c,b-c,-70),sq(cx,cz,a+1.5-c,b+1.5-c,-68.5),sq(cx,cz,a+1.5-c,b+1.5-c,-67))
def otvor(cx,cz,a,b): return [box(cx-a,cx+a,-75,-69,cz-b,cz+b),hull(sq(cx,cz,a,b,-70),sq(cx,cz,a+1.5,b+1.5,-68.5),sq(cx,cz,a+1.5,b+1.5,-66))]

t=cut(t,*otvor(-OX,OZ,O,O),*otvor(OX,OZ,O,O),*otvor(0,UZ,MW,MH))
t=cut(t,ycyl(4,0,OZ,-75,-66))
t=cut(t,*[ycyl(1.7,x,z,-75,-66) for x,z in FS+LS])
fin(t,'02 tvár',BLACK)

# 3 SVETELNY BOX: LED pasik dnu, lem pritlaca biele diely k tvari (ziadne lepidlo)
l=hull(sq(0,UZ,MW+1.6,MH+1.6,-67),sq(0,UZ,MW+1.6,MH+1.6,-53))
for s in(-1,1): l=add(l,box(s*OX-18.6,s*OX+18.6,-67,-53,OZ-15.6,OZ+15.6))
l=add(l,*[ycyl(4.6,x,z,-67,-53) for x,z in LS],box(-60,60,-67,-53,UZ+MH-1,93.5))
l=cut(l,box(-MW,MW,-70,-54.6,UZ-MH,UZ+MH),box(-UW-1.6,UW+1.6,-70,-50,UZ-UH-1.6,UZ+UH+1.6))
for s in(-1,1): l=cut(l,box(s*OX-17,s*OX+17,-70,-54.6,OZ-14,OZ+14),ycyl(2.5,s*33,OZ-10,-60,-50),ycyl(2.5,s*40,UZ-24,-60,-50))
l=cut(l,*[ycyl(1.3,x,z,-68,-54.5) for x,z in LS]); fin(l,'03 svetelný box',BLACK)

# 4 OCI, 5 ZRENICKY, 6 PAPULA
for s,q in((-1,'Ľ'),(1,'P')):
    o=klin(s*OX,OZ,O,O,C); o=cut(o,box(s*OX-12.6,s*OX+12.6,-68.8,-66,OZ-12.6,OZ+12.6),box(s*(OX-3)-3.1,s*(OX-3)+3.1,-71,-66,OZ-5.1,OZ+1.1))
    fin(o,f'04 oko {q}',GLOW)
    x=s*(OX-3); fin(add(box(x-6.5,x+6.5,-71.8,-70,OZ-8.5,OZ+4.5),box(x-3,x+3,-70.2,-67.5,OZ-5,OZ+1)),f'05 zrenička {q}',BLACK)
u=klin(0,UZ,MW,MH,C); u=cut(u,box(-MW+1.2,MW-1.2,-68.8,-66,UZ-MH+1.2,UZ+MH-1.2))
u=add(u,box(-UW-1.2,UW+1.2,-69.5,-53.4,UZ-UH-1.2,UZ+UH+1.2)); u=cut(u,box(-UW,UW,-75,-50,UZ-UH,UZ+UH))
fin(u,'06 papuľa',GLOW)

# 12 KRYT OCI: doska s okrajom, ktory tieni LED; tlaci sa chrbtom na podlozke
VX,V0,V1=64,91.2,126
def lich(d,y0,y1,k=0): return hull(rr(-VX+d,VX-d,V0+d-k,V1-d,y0,9-d*.6,9-d*.6,1),rr(-VX+d,VX-d,V0+d-k,V1-d,y1,9-d*.6,9-d*.6,1))
g=hull(rr(-VX+1,VX-1,V0+1,V1-1,-84,8,8,1),rr(-VX,VX,V0,V1,-83,9,9,1),rr(-VX,VX,V0,V1,-70,9,9,1))
g=cut(g,hull(rr(-VX+2.4,VX-2.4,V0+2.4,V1-2.4,-90,7.6,7.6,1),rr(-VX+2.4,VX-2.4,V0+2.4,V1-2.4,-72.4,7.6,7.6,1)))
g=cut(g,hull([(x,y,z) for x in(-80,80) for y,z in((-90,V0-9),(-74.5,V0-9),(-90,V1-7))]))      # skosenie: hore dlhsi, dole kratky
g=cut(g,*[box(q*OX-O,q*OX+O,-80,-60,OZ-O,OZ+O) for q in(-1,1)],ycyl(4,0,OZ,-80,-60),*[ycyl(1.7,x,z,-80,-60) for x,z in LS[:2]])
fin(g,'12 kryt očí',PINK)

# 7 DNO S KRKOM, 8 KRUZOK
KD=VEKO_TELA+VOLA
f=hull([(x,y,DNO) for x in(-W,W) for y in(-D,D)],[(x,y,2.5) for x in(-W,W) for y in(-D,D)],[(x,y,0) for x in(-W+2.5,W-2.5) for y in(-D+2.5,D-2.5)])
f=add(f,cyl(KRK_OUT,0,0,-KD,1,160)); f=cut(f,cyl(KRK_IN,0,0,-KD-E,DNO+E,160))
f=add(f,*[cyl(4.6,x,y,-KD,DNO) for x,y in P]); f=cut(f,*[cyl(1.3,x,y,-KD-E,DNO-1,24) for x,y in P])
f=cut(f,*[cyl(1.7,x,y,-E,DNO+E,24) for x,y in S],*[cyl(3.2,x,y,-E,3.2,32) for x,y in S]); fin(f,'07 dno s krkom',BLACK)
r=cut(cyl(68,0,0,-KD-3,-KD,160),cyl(KRK_IN,0,0,-KD-4,-KD+E,160))
r=add(r,*[cyl(4.6,x,y,-KD-3,-KD) for x,y in P],box(-5,5,-62,-47.5,-KD-3,-KD))
r=cut(r,*[cyl(1.7,x,y,-KD-4,-KD+E,24) for x,y in P],cyl(.9,0,-52,-KD-4,-KD+E,24)); fin(r,'08 poistný krúžok',GREY)

# 9 ANTENKA, 10 VEKO, 11 UCHO
def hb(x,y,q,z): return [(x+a*q,y+b*q,z) for a in(-1,1) for b in(-1,1)]
n=add(hull([(x,y,z) for q,z in((8,H),(8,H+2),(5,H+5)) for x in(-q,q) for y in(-4,4)]),box(-4,4,-4,4,H-T+.3,H+30),box(-4,15,-4,4,H+22,H+30))
fin(cut(n,cyl(1.3,0,0,H-9,H+12,24)),'09 anténka',PINK)
fin(add(hull(OT(3,H),OT(3,H+1),OT(1.6,H+2.4)),cut(hull(OT(-.3,H-T-1),OT(-.3,H+.5)),hull(OT(-1.8,H-T-2),OT(-1.8,H)))),'10 veko na dopĺňanie',GREY)
for sx,q in((-1,'Ľ'),(1,'P')):
    o=add(hull(*[[(q*math.cos(math.pi*i/32),q*math.sin(math.pi*i/32),z) for i in range(64)] for q,z in((22,0),(22,3),(20,5))]),cyl(10,0,0,4,7.5,8))
    o=cut(o,cyl(6,0,0,6,9,8)); o=add(o,*[cyl(2.8,15.3*math.cos(math.radians(a)),15.3*math.sin(math.radians(a)),4.5,6.6,6) for a in range(0,360,60)])
    o=cut(o,*[cyl(1.3,0+dz,0,-1,4.2,24) for dz in(-12,12)])
    o.data.transform(Matrix.Translation((sx*W,UY,UZ2))@Matrix.Rotation(sx*math.pi/2,4,'Y')); fin(o,f'11 ucho {q}',GREY)
# 13 BOCNY PANEL so schodikovou hranou, drzi ho ucho a dve skrutky
SCH=[(-66,14),(66,14),(66,44),(50,44),(50,60),(34,60),(34,92),(18,92),(18,108),(-34,108),(-34,92),(-50,92),(-50,76),(-66,76)]
def pan(pts,z0,z1):
    k=len(pts); me=bpy.data.meshes.new('p'); me.from_pydata([(x,y,z) for z in(z0,z1) for x,y in pts],[],[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]); return obj(me,'p')
def off(pts,d):
    o=[]; k=len(pts)
    for i in range(k):
        a,b,c=pts[i-1],pts[i],pts[(i+1)%k]; n=[0,0]
        for p,q in((a,b),(b,c)):
            l=math.hypot(q[0]-p[0],q[1]-p[1]); n[0]+=-(q[1]-p[1])/l; n[1]+=(q[0]-p[0])/l
        o.append((b[0]+n[0]*d,b[1]+n[1]*d))
    return o
def panel():
    a,b=SCH,off(SCH,.8); k=len(a); me=bpy.data.meshes.new('p')
    me.from_pydata([(x,y,0) for x,y in a]+[(x,y,1.6) for x,y in a]+[(x,y,2.4) for x,y in b],[],[tuple(range(k))[::-1],tuple(range(2*k,3*k))]+[(m+i,m+(i+1)%k,m+k+(i+1)%k,m+k+i) for m in(0,k) for i in range(k)]); return obj(me,'p')
for sx,q in((-1,'Ľ'),(1,'P')):
    o=panel(); o=cut(o,*[cyl(1.7,UY,UZ2+dz,-1,4,24) for dz in(-12,12)],*[cyl(1.7,x,z,-1,4,24) for x,z in((-58,22),(58,22))])
    M=Matrix(((0,0,sx,sx*W),(1,0,0,0),(0,1,0,0),(0,0,0,1))); o.data.transform(M)
    if sx<0: o.data.flip_normals()
    fin(o,f'13 bočný panel {q}',PINK)
    u=[u for u in C1.objects if u.name==f'11 ucho {q}'][0]; u.data.transform(Matrix.Translation((sx*2.4,0,0)))
for sx in(-1,1):
    o=[o for o in C1.objects if o.name=='01 skrupina'][0]; ks=[]
    for y in(-58,58):
        k=cyl(1.3,0,0,70,80,24); k.data.transform(Matrix.Translation((0,y,22))@Matrix.Rotation(sx*math.pi/2,4,'Y')); ks.append(k)
    cut(o,*ks); o.data.materials.clear(); o.data.materials.append(BLACK)
for o in [o for o in C1.objects if len(o.name)<2 or not o.name[:2].isdigit()]: bpy.data.objects.remove(o)
parts=list(C1.objects)
# STL v polohe na tlac
sys.path.insert(0,OUT)
Rx=lambda d:Matrix.Rotation(math.radians(d),4,'X')
Ry=lambda d:Matrix.Rotation(math.radians(d),4,'Y')
rot={'01':Rx(-90),'02':Rx(-90),'03':Rx(-90),'04':Rx(90),'05':Rx(90),'06':Rx(90),'07':Rx(180),'08':Rx(0),'09':Rx(90),'10':Rx(180),'11':Ry(90),'12':Rx(-90),'13':Ry(90)}
import unicodedata
for o in parts:
    if o.name.endswith(' P') and o.name[:2] in('04','05','11'): continue
    t=o.copy(); t.data=o.data.copy(); sc.collection.objects.link(t); t.data.transform(Ry(-90) if o.name=='13 bočný panel P' else Ry(90) if o.name[:2]=='13' else rot[o.name[:2]])
    v=[p.co for p in t.data.vertices]; mn=[min(p[i] for p in v) for i in range(3)]; mx=[max(p[i] for p in v) for i in range(3)]
    t.data.transform(Matrix.Translation((-(mn[0]+mx[0])/2,-(mn[1]+mx[1])/2,-mn[2])))
    bpy.ops.object.select_all(action='DESELECT'); t.select_set(True)
    n=unicodedata.normalize('NFKD',o.name).encode('ascii','ignore').decode().replace(' ','-')
    if n[:2] in('04','05','11'): n=n.rsplit('-',1)[0]+'-2x'
    bpy.ops.wm.stl_export(filepath=f'{OUT}/stl/{n}.stl',export_selected_objects=True,global_scale=1,use_scene_unit=False)
    bpy.data.objects.remove(t)
# telo len ako ukazka
zz=lambda z,q=0:[(x*(72-q),y*73-y*q,z) for x,y in((1,.9),(1,-.9),(-1,.9),(-1,-.9))]+[(x*(72-q)*.9,y*(73-q),z) for x,y in((1,1),(1,-1),(-1,1),(-1,-1))]
b=hull(zz(-1.2),zz(-116),zz(0,1.2),zz(-118,2)); b=cut(b,box(-65,65,-66,66,-110,-VEKO_TELA),box(-69,69,-70,70,-20,-VEKO_TELA) if 0 else cyl(68.6,0,0,-12,-VEKO_TELA,160),cyl(64.5,0,0,-VEKO_TELA-E,E,160))
fin(b,'telo (netlačiť, len ukážka)',BODY); C1.objects.unlink(b); C2.objects.link(b)
# skrutky M3 (kupene, netlacit) - iba na pohlad
C3=col('SKRUTKY M3 (kúpené)'); STL_=mat('skrutka',(.01,.01,.012)); STL_.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.9; STL_.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.3
skr=[]
def skrut(x,y,z,R):
    o=cut(cyl(2.75,0,0,0,3,40),cyl(1.45,0,0,1.4,4,6)); o.data.transform(Matrix.Translation((x,y,z))@R); fin(o,'M3',STL_); C1.objects.unlink(o); C3.objects.link(o); skr.append(o)
RX=Matrix.Rotation(math.pi/2,4,'X')
for x,z in FS+LS[2:]: skrut(x,-70,z,RX)
for x,z in LS[:2]: skrut(x,-72.4,z,RX)
for sx in(-1,1):
    for y in(-58,58): skrut(sx*(W+2.4),y,22,Matrix.Rotation(sx*math.pi/2,4,'Y'))
parts+=skr
# otacanie
e=bpy.data.objects.new('OTÁČANIE HLAVY',None); C1.objects.link(e); e.empty_display_size=90; e.empty_display_type='CIRCLE'
for o in parts: o.parent=e
for fr,g in((1,0),(30,UHOL),(90,-UHOL),(120,0)): e.rotation_euler[2]=math.radians(g); e.keyframe_insert('rotation_euler',index=2,frame=fr)
l=e.constraints.new('LIMIT_ROTATION'); l.use_limit_z=True; l.min_z,l.max_z=-math.radians(UHOL),math.radians(UHOL); l.owner_space='LOCAL'
sc.frame_end=120; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/tomy-hlava.blend')
