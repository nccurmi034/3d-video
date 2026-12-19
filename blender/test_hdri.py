import bpy, math, numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=1; sc.render.resolution_x=200; sc.render.resolution_y=200
sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree
et=nt.nodes.new('ShaderNodeTexEnvironment'); et.image=bpy.data.images.load('/mnt/user-data/outputs/hdr/qwantani_noon_puresky_2k.hdr')
bg=nt.nodes['Background']; nt.links.new(et.outputs[0],bg.inputs[0])
def sdirv(az,el):
    a,e=math.radians(az),math.radians(el); return Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))
cd=bpy.data.cameras.new('c'); cd.lens=18; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co
for az in range(-180,180,45):
    d=sdirv(az,49.8); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f'/tmp/h_{az}.png'; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath); px=np.array(im.pixels[:]).reshape(200,200,4)[:,:,:3].mean(2)
    print(az, 'max',px.max().round(2),'at',np.unravel_index(px.argmax(),px.shape))
