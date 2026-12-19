import bpy,sys,time
frames=[int(a) for a in sys.argv[sys.argv.index('--')+1:]]
bpy.ops.wm.open_mainfile(filepath='/home/claude/blend/N700S_taiwan.blend')
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=960; sc.render.resolution_y=540; sc.render.resolution_percentage=100
sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
for f in frames:
    sc.frame_set(f); sc.render.filepath=f"/tmp/pv_{f}.png"
    t=time.time(); bpy.ops.render.render(write_still=True); print("frame",f,round(time.time()-t,1),flush=True)
