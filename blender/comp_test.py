import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.render.resolution_x=320; sc.render.resolution_y=180
bpy.ops.mesh.primitive_uv_sphere_add(); bpy.ops.object.light_add(type='SUN'); bpy.ops.object.camera_add(location=(0,-6,0),rotation=(1.5708,0,0)); sc.camera=bpy.context.object
ng=bpy.data.node_groups.new("Comp",'CompositorNodeTree'); sc.compositing_node_group=ng
ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
rl=ng.nodes.new('CompositorNodeRLayers'); go=ng.nodes.new('NodeGroupOutput')
print([o.name for o in rl.outputs])
gl=ng.nodes.new('CompositorNodeGlare')
for i in gl.inputs: print(i.name, i.type, getattr(i,'default_value',None) if i.type!='CUSTOM' else '')
ng.links.new(rl.outputs['Image'],gl.inputs['Image']); ng.links.new(gl.outputs[0],go.inputs[0])
sc.render.filepath='/tmp/ct.png'; bpy.ops.render.render(write_still=True); print('rendered')
