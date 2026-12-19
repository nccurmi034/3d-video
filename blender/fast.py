import bpy,sys,time
bpy.ops.wm.open_mainfile(filepath='/home/claude/blend/N700S_taiwan.blend')
sc=bpy.context.scene
sc.cycles.samples=8; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=768; sc.render.resolution_y=432
sc.render.image_settings.media_type='IMAGE'; sc.render.image_settings.file_format='PNG'
wo=sc.world.node_tree
for l in list(wo.nodes['World Output'].inputs['Volume'].links): wo.links.remove(l)
for f in (60,200):
    sc.frame_set(f); sc.render.filepath=f"/tmp/fast_{f}.png"
    t=time.time(); bpy.ops.render.render(write_still=True); print("frame",f,round(time.time()-t,1),flush=True)
