import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/claude/blend/N700S_taiwan.blend')
sc=bpy.context.scene; sc.frame_set(649)
cam=sc.camera; dg=bpy.context.evaluated_depsgraph_get()
from bpy_extras.object_utils import world_to_camera_view
import mathutils
for (px,py) in ((325,130),(300,200),(420,160)):
    # pixel -> ray
    fx=px/960; fy=1-py/540
    frame=[cam.matrix_world@v for v in cam.data.view_frame(scene=sc)]
    # view_frame: top-right, bottom-right, bottom-left, top-left
    tr,br,bl,tl=frame
    pt=bl+(br-bl)*fx+(tl-bl)*fy
    d=(pt-cam.matrix_world.translation).normalized()
    ok,loc,n,i,ob,m=sc.ray_cast(dg,cam.matrix_world.translation,d)
    print((px,py),ob.name if ob else None, tuple(round(v) for v in loc) if ok else None)
