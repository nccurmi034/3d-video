# ===== post-build polish: material variation, DOF, compositor =====
def _bsdf(m):
    if not m.use_nodes: return None
    for n in m.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled': return n
def tint_by_height(m, z0, z1, lo, hi, noise=0.0, rough_var=0.0):
    b = _bsdf(m)
    if not b or b.inputs['Base Color'].links: return
    nt = m.node_tree
    base = tuple(b.inputs['Base Color'].default_value)
    tc = N(nt, 'ShaderNodeTexCoord'); sp = N(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0])
    mr = N(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = z0; mr.inputs[2].default_value = z1
    mr.inputs[3].default_value = lo; mr.inputs[4].default_value = hi; mr.clamp = True
    nt.links.new(sp.outputs['Z'], mr.inputs[0])
    fac = mr.outputs[0]
    if noise:
        nn = N(nt, 'ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 3.5; nn.inputs['Detail'].default_value = 5
        nt.links.new(tc.outputs['Object'], nn.inputs['Vector'])
        mm = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(fac, mm.inputs[0]); 
        ad = N(nt, 'ShaderNodeMath', operation='ADD'); ad.inputs[1].default_value = 1 - noise
        mu = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); mu.inputs[1].default_value = noise; nt.links.new(nn.outputs['Fac'], mu.inputs[0]); nt.links.new(mu.outputs[0], ad.inputs[0])
        nt.links.new(ad.outputs[0], mm.inputs[1]); fac = mm.outputs[0]
    mx = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1.0
    mx.inputs[6].default_value = base
    ve = N(nt, 'ShaderNodeCombineXYZ'); 
    for i in range(3): nt.links.new(fac, ve.inputs[i])
    nt.links.new(ve.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    if rough_var:
        nn2 = N(nt, 'ShaderNodeTexNoise'); nn2.inputs['Scale'].default_value = 1.2; nn2.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], nn2.inputs['Vector'])
        r0 = b.inputs['Roughness'].default_value
        mr2 = N(nt, 'ShaderNodeMapRange'); mr2.inputs[3].default_value = r0; mr2.inputs[4].default_value = min(1, r0 + rough_var)
        nt.links.new(nn2.outputs['Fac'], mr2.inputs[0]); nt.links.new(mr2.outputs[0], b.inputs['Roughness'])

for m in list(bpy.data.materials):
    if m.name.startswith(('tree', 'palm')) or m.name == 'rock5':
        # haze wrapper keeps the BSDF; base colour darker at root, lighter at tips, speckled
        tint_by_height(m, 0.5, 11.0, .55, 1.35, noise=.45)
for nm in ('N700_white', 'N700_blue'):
    if nm in bpy.data.materials:
        tint_by_height(bpy.data.materials[nm], .3, 1.4, .72, 1.0, noise=.12, rough_var=.12)

# depth of field
for cd in bpy.data.cameras:
    cd.dof.use_dof = False; cd.dof.focus_object = mid_e; cd.dof.aperture_fstop = 2.0

# compositor
def build_comp():
    ng = bpy.data.node_groups.new("Comp", 'CompositorNodeTree'); sc.compositing_node_group = ng
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers'); go = ng.nodes.new('NodeGroupOutput')
    prev = rl.outputs['Image']
    def chain(node, inname='Image'):
        nonlocal prev
        ng.links.new(prev, node.inputs[inname]); prev = node.outputs[0]
    gl = ng.nodes.new('CompositorNodeGlare')
    try: gl.inputs['Type'].default_value = 'Bloom'
    except Exception as e: print('glare type', e)
    for k, v in (('Threshold', 1.3), ('Strength', .35), ('Size', .5), ('Saturation', 1.0)):
        try: gl.inputs[k].default_value = v
        except Exception as e: print('glare', k, e)
    chain(gl)
    hs = ng.nodes.new('CompositorNodeHueSat'); hs.inputs['Saturation'].default_value = 1.3; chain(hs)
    bc = ng.nodes.new('CompositorNodeBrightContrast'); bc.inputs['Contrast'].default_value = .10; bc.inputs['Brightness'].default_value = .0; chain(bc)
    ld = ng.nodes.new('CompositorNodeLensdist')
    try: ld.inputs['Dispersion'].default_value = .012; ld.inputs['Distortion'].default_value = 0.0; ld.inputs['Fit'].default_value = False
    except Exception as e: print('lens', e)
    chain(ld)
    # vignette
    try:
        em = ng.nodes.new('CompositorNodeEllipseMask'); em.inputs['Size'].default_value = (.92, .92)
        bl = ng.nodes.new('CompositorNodeBlur'); ng.links.new(em.outputs[0], bl.inputs['Image'])
        try: bl.inputs['Size'].default_value = (160, 160)
        except Exception: bl.inputs['Size'].default_value = 160
        iv = ng.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; ng.links.new(bl.outputs[0], iv.inputs[1])
        sc_ = ng.nodes.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = .45; ng.links.new(iv.outputs[0], sc_.inputs[0])
        mx = ng.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs[7].default_value = (.35, .35, .35, 1)
        ng.links.new(sc_.outputs[0], mx.inputs[0]); ng.links.new(prev, mx.inputs[6]); prev = mx.outputs[2]
    except Exception as e: print('vignette skipped', e)
    ng.links.new(prev, go.inputs[0])
build_comp()

for nm in ('N700_steel', 'N700_dark'):
    m_ = bpy.data.materials.get(nm); b_ = _bsdf(m_) if m_ else None
    if b_: b_.inputs['Metallic'].default_value = min(b_.inputs['Metallic'].default_value, .5); b_.inputs['Roughness'].default_value = max(b_.inputs['Roughness'].default_value, .6)
