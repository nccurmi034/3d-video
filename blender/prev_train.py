import bpy,sys,math,time
sys.path.insert(0,'/home/claude/blend')
from lib import *
import train
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
col=collection("Train")
root,info=train.build_train(col,n_mid=2)
print("length",info['length'])
# ground + rails
g=box("ground",(300,60,.2),(-40,0,-.1),mat("gr",(.25,.27,.25),.9),coll=sc.collection)
for sy in(-.7175,.7175): box("rail",(300,.07,.18),(-40,sy,-.09),mat("rail",(.5,.5,.52),.3,1),coll=sc.collection)
# sky
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes["Background"]; bg.inputs[0].default_value=(.55,.7,.95,1); bg.inputs[1].default_value=1.2
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun",'SUN')); sc.collection.objects.link(sun)
sun.data.energy=4; sun.rotation_euler=(math.radians(55),math.radians(10),math.radians(-35))
cams={"nose":((14,-9,1.8),(math.radians(85),0,math.radians(57)),45),
      "top":((-8,-11,7.5),(math.radians(62),0,math.radians(-10)),40),
      "front":((22,2,2.0),(math.radians(88),0,math.radians(100)),40)}
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=960; sc.render.resolution_y=540
for k,(loc,rot,fl) in cams.items():
    c=bpy.data.cameras.new(k); c.lens=fl; o=bpy.data.objects.new(k,c); sc.collection.objects.link(o)
    o.location=loc;o.rotation_euler=rot; sc.camera=o
    sc.render.filepath=f"/tmp/tr_{k}.png"; t=time.time(); bpy.ops.render.render(write_still=True); print(k,round(time.time()-t,1))
