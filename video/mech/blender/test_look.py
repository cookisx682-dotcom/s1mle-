import sys; sys.path.insert(0, __file__.rsplit("/",1)[0])
from lib import *; from mech import *; from kid import *
import os
OUT=sys.argv[1]; which=sys.argv[2]
s=reset(); palette(); w=s.world; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.05,.08,.16,1); w.node_tree.nodes["Background"].inputs[1].default_value=.6
box("floor",(30,30,.1),(0,0,-.05),None,"navy",0)
area("key",(-4,-6,6),(0,0,2),(1,.85,.7),900,2); area("rim",(5,4,5),(0,0,2),(.2,.6,1),1200,2); area("fill",(5,-5,2),(0,0,2),(.4,.6,1),200,3); area("kk",(-1.3,-3.4,2.2),(.2,-1.6,1.1),(1,.9,.8),25,.6)
m=Mech(); m.pose(1); m.spin("L",1,0); m.spin("R",1,0)
k=Kid((0,-3.2,0) if which!="mech" else (-1.5,-1.0,0)); k.pose(1, open_=.0 if which!="kid2" else 1, brow=0 if which!="kid2" else 1, look=(0,.0))
c=bpy.data.cameras.new("c"); co=link(bpy.data.objects.new("c",c)); s.camera=co
if which=="mech": co.location=(3.6,-7.2,2.4); look(co,(0,0,2.05)); c.lens=42
elif which=="side": co.location=(9,0,2.2); look(co,(0,0,2.05)); c.lens=42
elif which=="back": co.location=(-4.5,7,3.2); look(co,(0,0,2.05)); c.lens=42
elif which=="knee":
    show(m.gear["L"]["cover"],False); co.location=(2.6,-.3,1.4); look(co,(.52,0,1.33)); c.lens=60; MATS; recolor(m.j["hipL"],glass("gl",(.1,.5,1)),skip=("silver","orange","brass","copper","dark","steel","strip"))
elif which=="face": co.location=(.35,-4.3,1.22); look(co,(0,-3.2,1.12)); c.lens=60
else: co.location=(.9,-5.4,1.1); look(co,(0,-3.2,.72)); c.lens=48
s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=4
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_x,s.render.resolution_y=960,720; s.render.filepath=f"{OUT}/t_{which}.png"; bpy.ops.render.render(write_still=True)
