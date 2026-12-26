# Tomy: hlava. Vsetko v mm. Predok je -Y, os krku je Z, spodok hlavy je z = 0.
import bpy, math, os, sys
from mathutils import Matrix
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=.001; sc.unit_settings.length_unit='MILLIMETERS'

# ---- rozmery, ktore sa daju menit ----
SIRKA,HLBKA,VYSKA,STENA=155,146,136,3
DNO=5            # hrubka spodnej dosky
KRK_IN,KRK_OUT=61,64   # polomer otvoru a goliera
VOLA=.6          # vola krku medzi telom a krúžkom
VEKO_TELA=3      # hrubka vrchnej dosky tela, diera v nej ma polomer 64.5
OKO_X,OKO_Z,OKO=50,111,28
UST_Z,UST_W,UST_H=67,72,34
UHOL=20          # kolko stupnov sa hlava otaca na kazdu stranu
# --------------------------------------
def col(n):
    c=bpy.data.collections.new(n); sc.collection.children.link(c); return c
C1,C2=col('HLAVA'),col('TELO (len ukážka)')
def mat(n,c,e=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.55
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    m.diffuse_color=(*c,1); return m
BLACK,GREY,PINK,GLOW,BODY=mat('čierna',(.018,.02,.026)),mat('sivá',(.11,.12,.15)),mat('ružová',(.9,.08,.3)),mat('biela, svieti LED',(.05,.9,.18),1.2),mat('telo ukážka',(.32,.34,.38))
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
        m=a.modifiers.new('x','BOOLEAN'); m.operation=op; m.solver='EXACT'; m.object=b
        me=bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get())); a.modifiers.clear()
        a.data=me; bpy.data.objects.remove(b)
    return a
add=lambda a,*b:boo(a,b,'UNION')
cut=lambda a,*b:boo(a,b,'DIFFERENCE')
def fin(o,n,m): o.name=n; o.data.name=n; o.data.materials.clear(); o.data.materials.append(m); return o
W,D=SIRKA/2,HLBKA/2; T=STENA; E=1
S=[(sx*(W-T-4),sy*(D-T-4)) for sx in(-1,1) for sy in(-1,1)]          # skrutky v rohoch
P=[(57*math.sin(math.radians(a)),-57*math.cos(math.radians(a))) for a in(40,-40,110,-110)]  # skrutky krku

# 1 skrupina
h=box(-W,W,-D,D,DNO,VYSKA)
h=cut(h,box(-W+T,W-T,-D+T,D-T,DNO-E,VYSKA-T))
for x,y in S:
    a,b=sorted((math.copysign(W-T-8,x),math.copysign(W-1,x))); c,d=sorted((math.copysign(D-T-8,y),math.copysign(D-1,y)))
    h=add(h,box(a,b,c,d,DNO,VYSKA-1))
h=add(h,box(-7,7,-7,7,VYSKA-10,VYSKA-1))
for x,y in S: h=cut(h,cyl(1.25,x,y,DNO-E,DNO+12,24))
F0,F1=-D-E,-D+T+E; ST=-D+1.5
for s in(-1,1):
    q=OKO/2; h=cut(h,box(s*OKO_X-q,s*OKO_X+q,F0,F1,OKO_Z-q,OKO_Z+q),box(s*OKO_X-q-2,s*OKO_X+q+2,ST,F1,OKO_Z-q-2,OKO_Z+q+2))
a,b=UST_W/2+6,UST_H/2+6
h=cut(h,box(-a,a,F0,F1,UST_Z-b,UST_Z+b),box(-a-2,a+2,ST,F1,UST_Z-b-2,UST_Z+b+2))
h=cut(h,box(-4.15,4.15,-4.15,4.15,VYSKA-7,VYSKA+E))
h=cut(h,box(-15,15,38,62,VYSKA-T-E,VYSKA+E))
k=cyl(4,0,0,-5,5); k.data.transform(Matrix.Translation((0,-D+1,OKO_Z))@Matrix.Rotation(math.pi/2,4,'X')); h=cut(h,k)
fin(h,'01 hlava',BLACK)
# 2 spodna doska s krkom
KD=VEKO_TELA+VOLA
f=box(-W,W,-D,D,0,DNO); f=add(f,cyl(KRK_OUT,0,0,-KD,1,160)); f=cut(f,cyl(KRK_IN,0,0,-KD-E,DNO+E,160))
for x,y in P: f=add(f,cyl(4.6,x,y,-KD,DNO)); 
for x,y in P: f=cut(f,cyl(1.25,x,y,-KD-E,DNO-1.2,24))
for x,y in S: f=cut(f,cyl(1.7,x,y,-E,DNO+E,24),cyl(3.2,x,y,-E,3.2,32))
fin(f,'02 spodok s krkom',BLACK)
# 3 poistny kruzok
r=cyl(68,0,0,-KD-3,-KD,160); r=cut(r,cyl(KRK_IN,0,0,-KD-4,-KD+E,160))
for x,y in P: r=add(r,cyl(4.6,x,y,-KD-3,-KD))
r=add(r,box(-5,5,-62,-51,-KD-3,-KD))
for x,y in P: r=cut(r,cyl(1.7,x,y,-KD-4,-KD+E,24))
r=cut(r,cyl(1.1,0,-55,-KD-4,-KD+E,24)); fin(r,'03 poistný krúžok',PINK)
# 4-8 male diely
c=.25
for i,s in enumerate((-1,1)):
    x=s*OKO_X;q=OKO/2
    fin(add(box(x-q+c,x+q-c,-D,ST+.3,OKO_Z-q+c,OKO_Z+q-c),box(x-q-2+c,x+q+2-c,ST+.1,ST+1.5,OKO_Z-q-2+c,OKO_Z+q+2-c)),f'04 oko {"ĽP"[i]}',GLOW)
    fin(box(x-7,x+7,-D-1.5,-D,OKO_Z-7,OKO_Z+7),f'05 zrenička {"ĽP"[i]}',BLACK)
m=add(box(-a+c,a-c,-D,ST+.3,UST_Z-b+c,UST_Z+b-c),box(-a-2+c,a+2-c,ST+.1,ST+1.5,UST_Z-b-2+c,UST_Z+b+2-c))
fin(cut(m,box(-UST_W/2,UST_W/2,F0,F1,UST_Z-UST_H/2,UST_Z+UST_H/2)),'06 rámik papule',GLOW)
fin(add(box(-4,4,-4,4,VYSKA-7,VYSKA+32),box(-4,17,-4,4,VYSKA+24,VYSKA+32)),'07 anténka',GREY)
fin(add(box(-18,18,35,65,VYSKA,VYSKA+2),box(-14.7,14.7,38.3,61.7,VYSKA-T,VYSKA+.5)),'08 veko na dopĺňanie',GREY)
parts=list(C1.objects)
# STL v polohe na tlac
sys.path.insert(0,OUT)
Rx=lambda d:Matrix.Rotation(math.radians(d),4,'X')
rot={'01':180,'02':180,'03':0,'04':-90,'05':-90,'06':-90,'07':90,'08':180}
import unicodedata
for o in parts:
    if o.name.endswith(' P') and o.name[:2] in('04','05'): continue
    t=o.copy(); t.data=o.data.copy(); sc.collection.objects.link(t); t.data.transform(Rx(rot[o.name[:2]]))
    v=[p.co for p in t.data.vertices]; mn=[min(p[i] for p in v) for i in range(3)]; mx=[max(p[i] for p in v) for i in range(3)]
    t.data.transform(Matrix.Translation((-(mn[0]+mx[0])/2,-(mn[1]+mx[1])/2,-mn[2])))
    bpy.ops.object.select_all(action='DESELECT'); t.select_set(True)
    n=unicodedata.normalize('NFKD',o.name).encode('ascii','ignore').decode().replace(' ','-')
    if n[:2] in('04','05'): n=n.rsplit('-',1)[0]+'-2x'
    bpy.ops.wm.stl_export(filepath=f'{OUT}/stl/{n}.stl',export_selected_objects=True,global_scale=1,use_scene_unit=False)
    bpy.data.objects.remove(t)
# telo len ako ukazka
b=box(-72,72,-73,73,-118,0); b=cut(b,box(-69,69,-70,70,-115,-VEKO_TELA),cyl(64.5,0,0,-VEKO_TELA-E,E,160))
fin(b,'telo (netlačiť, len ukážka)',BODY); C1.objects.unlink(b); C2.objects.link(b)
# otacanie
e=bpy.data.objects.new('OTÁČANIE HLAVY',None); C1.objects.link(e); e.empty_display_size=90; e.empty_display_type='CIRCLE'
for o in parts: o.parent=e
for fr,g in((1,0),(30,UHOL),(90,-UHOL),(120,0)): e.rotation_euler[2]=math.radians(g); e.keyframe_insert('rotation_euler',index=2,frame=fr)
l=e.constraints.new('LIMIT_ROTATION'); l.use_limit_z=True; l.min_z,l.max_z=-math.radians(UHOL),math.radians(UHOL); l.owner_space='LOCAL'
sc.frame_end=120; sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/tomy-hlava.blend')
