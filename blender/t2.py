import bpy,sys,math,time
sys.path.insert(0,'/home/claude/blend')
from lib import *
import train, world
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=collection("T")
root,info=train.build_train(col,n_mid=6)
root.location=(40,0,0)
gm=world.ground_mat("grass",(.12,.25,.08),(.2,.33,.1),scale=.3)
hill_m=world.ground_mat("hillm",(.1,.2,.07),(.18,.27,.1),scale=.15)
f=world.flat_corridor(lambda x,y: -1.2+ 1.5*math.sin(x*.01)*math.cos(y*.02)+ .03*abs(y))
world.terrain("terr",-100,500,-250,250,10,f,gm,col)
world.track(0,500,col,deck=False)
world.tunnel(0,-1,col,hill_m)
world.tunnel(450,1,col,hill_m)
wd=bpy.data.worlds.new("w"); sc.world=wd; wd.use_nodes=True
bg=wd.node_tree.nodes["Background"]; bg.inputs[0].default_value=(.55,.7,.95,1); bg.inputs[1].default_value=1.0
sun=bpy.data.objects.new("sun",bpy.data.lights.new("sun",'SUN')); sc.collection.objects.link(sun)
sun.data.energy=4; sun.rotation_euler=(math.radians(55),math.radians(10),math.radians(-35))
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=960; sc.render.resolution_y=540
c=bpy.data.cameras.new("c"); c.lens=35; o=bpy.data.objects.new("c",c); sc.collection.objects.link(o)
o.location=(70,-22,2.6); o.rotation_euler=(math.radians(88),0,math.radians(30)); sc.camera=o
sc.render.filepath="/tmp/t2.png"; t=time.time(); bpy.ops.render.render(write_still=True); print("done",round(time.time()-t,1))
