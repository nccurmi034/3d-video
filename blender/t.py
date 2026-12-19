import bpy,time
bpy.ops.wm.read_factory_settings(use_empty=False)
s=bpy.context.scene
for eng in ("BLENDER_EEVEE","CYCLES"):
    s.render.engine=eng
    s.render.resolution_x=640;s.render.resolution_y=360
    if eng=="CYCLES":
        s.cycles.samples=16;s.cycles.device="CPU"
    s.render.filepath=f"/tmp/t_{eng}.png"
    t=time.time()
    try:
        bpy.ops.render.render(write_still=True)
        print(eng,"ok",round(time.time()-t,1))
    except Exception as e: print(eng,"fail",e)
