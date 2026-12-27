import sys,time; sys.path.insert(0, __file__.rsplit("/",1)[0])
from lib import *; from mech import *; from kid import *; from workshop import *; from studio import *
OUT=sys.argv[1]; which=sys.argv[2]
s=reset(); palette(); W=workshop(); lights("build"); m=Mech(); m.pose(1); m.spin("L",1,0); m.spin("R",1,0)
k=Kid((-1.6,-2.6,0),2.7); k.pose(1)
c=camera(28,None)
if which=="wide": cam(c,1,(3.2,-6.3,1.5),(-.3,0,2.1),24)
if which=="desk": cam(c,1,(-3.4,-2.4,1.9),(-6,-.4,1.2),26)
if which=="front": cam(c,1,(-1.5,4.2,2.2),(0,-3,1.8),24)
setup(1,8); t=time.time(); s.render.filepath=f"{OUT}/s_{which}.jpg"; bpy.ops.render.render(write_still=True); print("TIME",time.time()-t)
