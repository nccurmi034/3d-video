import bpy
bpy.ops.wm.open_mainfile(filepath='/home/claude/blend/N700S_taiwan.blend')
sc=bpy.context.scene
for f in (80,200,300):
    sc.frame_set(f)
    cam=sc.camera
    fwd=cam.matrix_world.to_quaternion()@__import__('mathutils').Vector((0,0,-1))
    print(f,cam.name,tuple(round(v,1) for v in cam.matrix_world.translation),tuple(round(v,2) for v in fwd))
    for n in ("Train","mid_target","nose_target"):
        o=bpy.data.objects[n]; print("  ",n,tuple(round(v,1) for v in o.matrix_world.translation))
