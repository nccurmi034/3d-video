# ---- v8b: user art-direction pass (wet floors, window variation, fog, train glow, props, far backdrop, camera) ----
import random as _rnd
_rnd.seed(8)
def _PB(m):
    return [n_ for n_ in m.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED'][0]
def _lk(nt, a, b_): nt.links.new(a, b_)

# 1) wet/dry roughness variation + puddles (noise -> colour ramp -> roughness)
def wet(mname, scale=.07, rlo=.03, rhi=.62, t0=.42, t1=.58, dark=.55):
    m = bpy.data.materials.get(mname)
    if not m or not m.use_nodes: return
    nt = m.node_tree; b_ = _PB(m)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6; nz.inputs['Distortion'].default_value = .6
    _lk(nt, tc.outputs['Object'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = t0; e[0].color = (rlo, rlo, rlo, 1); e[1].position = t1; e[1].color = (rhi, rhi, rhi, 1)
    _lk(nt, nz.outputs['Fac'], cr.inputs['Fac'])
    r = b_.inputs['Roughness']
    if r.links:
        mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'
        _lk(nt, r.links[0].from_socket, mn.inputs[0]); _lk(nt, cr.outputs['Color'], mn.inputs[1]); _lk(nt, mn.outputs[0], r)
    else:
        _lk(nt, cr.outputs['Color'], r)
    # puddles are darker (more mirror-like)
    bc = b_.inputs['Base Color']
    if not bc.links:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        _lk(nt, cr.outputs['Color'], mx.inputs[0]); 
        c0 = tuple(bc.default_value)
        mx.inputs[6].default_value = (c0[0]*dark, c0[1]*dark, c0[2]*dark, 1); mx.inputs[7].default_value = c0
        _lk(nt, mx.outputs[2], bc)
for nm_ in ('g1', 'platform', 'slab', 'deck', 'g2', 'g3', 'g4', 'g5'): wet(nm_)
wet('platform', scale=.5, rlo=.025, rhi=.5, t0=.46, t1=.6)

# 2) neon signs / holo panels: less blown-out, with scanline / grid pattern
for i in range(5):
    m = bpy.data.materials.get(f'neon_sign{i}')
    if m: _PB(m).inputs['Emission Strength'].default_value = 2.4
def patterned(mname, base, ps=.5):
    m = bpy.data.materials.get(mname)
    if not m: return
    nt = m.node_tree; b_ = _PB(m)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); _lk(nt, tc.outputs['Object'], sp.inputs[0])
    def M(op, a, b2=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        if isinstance(a, (int, float)): n.inputs[0].default_value = a
        else: _lk(nt, a, n.inputs[0])
        if b2 is not None:
            if isinstance(b2, (int, float)): n.inputs[1].default_value = b2
            else: _lk(nt, b2, n.inputs[1])
        return n.outputs[0]
    st = M('LESS_THAN', M('PINGPONG', sp.outputs['Z'], ps), ps * .65)
    gr = M('LESS_THAN', M('PINGPONG', M('ADD', sp.outputs['X'], sp.outputs['Y']), ps * 3), ps * 2.3)
    pat = M('ADD', .22, M('MULTIPLY', M('MULTIPLY', st, gr), .78))
    _lk(nt, M('MULTIPLY', pat, base), b_.inputs['Emission Strength'])
patterned('fut_holo_panel', 2.6); patterned('sign_em', 3.0, .4)

# 3) world: volumetric haze (low density) for depth and neon halos
try:
    wnt = sc.world.node_tree
    wo = [n_ for n_ in wnt.nodes if n_.type == 'OUTPUT_WORLD'][0]
    vs_ = wnt.nodes.new('ShaderNodeVolumeScatter'); vs_.inputs['Density'].default_value = 0.0035
    vs_.inputs['Color'].default_value = (.6, .5, 1.0, 1); vs_.inputs['Anisotropy'].default_value = .35
    wnt.links.new(vs_.outputs[0], wo.inputs['Volume'])
except Exception as e: print('volume', e)

# 4) train: lit windows, glossy coated body
def setP(mname, **kw):
    m = bpy.data.materials.get(mname)
    if not m: return
    b_ = _PB(m)
    for k_, v_ in kw.items():
        if k_ in b_.inputs:
            try: b_.inputs[k_].default_value = v_
            except Exception: b_.inputs[k_].default_value = (*v_, 1)
setP('N700_glass', **{'Base Color': (.02, .02, .03), 'Emission Color': (1.0, .84, .55), 'Emission Strength': 3.0, 'Roughness': .05})
for mn_ in ('N700_white', 'N700_blue', 'N700_graphite'): setP(mn_, Roughness=.22, **{'Coat Weight': .8, 'Coat Roughness': .05})
setP('N700_door', Roughness=.5)
setP('pole', **{'Base Color': (.05, .055, .07), 'Metallic': .95, 'Roughness': .22})

# 5) extra bevel on structural pieces left sharp
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(('portal_frame', 'portal_conc', 'tunnel_side', 'gangway', 'pole', 'arm', 'pylon', 'gate_post')) \
       and not any(m_.type == 'BEVEL' for m_ in o.modifiers) and 'glow' not in o.name and 'ring' not in o.name:
        _bev(o, .08, .03, .5, 3)

# 6) S1 platform props: tactile strip, benches, bins, vending machines, signs
c = CC["S1_Station"]; b = BASE[0]; ZP = 1.26
tact = mat("tactile", (.95, .68, .05), .55, 0.)
box("tactile_strip", (262, .55, .03), (b + 143, -3.45, ZP + .015), tact, coll=c)
for i in range(0, 262, 1): pass
bench_m = mat("bench_m", (.06, .065, .08), .3, .8); bench_w = mat("bench_w", (.12, .09, .07), .45, .0)
bin_m = mat("bin_m", (.07, .08, .1), .3, .8)
vend_p = emission_mat("vend_p", (1.0, .2, .75), 3.0); vend_c = emission_mat("vend_c", (.1, .85, 1.0), 3.0)
for j in range(8):
    bx = b + 38 + j * 32; by = -7.5
    box("bench_seat", (2.4, .6, .09), (bx, by, ZP + .55), bench_w, coll=c)
    box("bench_back", (2.4, .08, .5), (bx, by - .3, ZP + .9), bench_w, coll=c)
    box("bench_leg", (.12, .55, .55), (bx - 1.0, by, ZP + .27), bench_m, coll=c); box("bench_leg", (.12, .55, .55), (bx + 1.0, by, ZP + .27), bench_m, coll=c)
    box("bench_neon", (2.4, .03, .03), (bx, by + .31, ZP + .5), vend_c if j % 2 else vend_p, coll=c)
    cyl("bin", .28, .95, (bx + 2.8, by - .2, ZP + .48), bin_m, coll=c, seg=16)
    box("bin_neon", (.04, .04, .6), (bx + 2.8, by + .08, ZP + .5), vend_p, coll=c)
for j in range(6):
    vx = b + 52 + j * 40; vy = -14.6
    box("vend_body", (1.0, .85, 2.0), (vx, vy, ZP + 1.0), bench_m, coll=c)
    box("vend_panel", (.9, .04, 1.3), (vx, vy + .44, ZP + 1.15), vend_c if j % 2 == 0 else vend_p, coll=c)
    box("vend_sign", (.9, .05, .3), (vx, vy + .44, ZP + 1.9), vend_p if j % 2 == 0 else vend_c, coll=c)
    box("sign_post", (.1, .1, 2.6), (vx + 7, -9.8, ZP + 1.3), bench_m, coll=c)
    box("sign_panel", (1.4, .06, .6), (vx + 7, -9.8, ZP + 2.7), vend_c if j % 2 else vend_p, coll=c)
    for o in c.objects:
        pass
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name.startswith(('bench_seat', 'bench_back', 'bench_leg', 'vend_body', 'bin', 'sign_post', 'tactile')) and not any(m_.type == 'BEVEL' for m_ in o.modifiers):
        _bev(o, .1, .01, .06, 2)

# 7) far backdrop: layered mountain ridges + far city skyline per scene
def ridge(k, name, y, H, x0, x1, col, em, seed):
    r = _rnd.Random(seed); n = int((x1 - x0) / 30) + 1
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    v = []; f = []
    for i in range(n):
        x = x0 + i * 30
        h = H * (.45 + .25 * math.sin(x * .0031 + ph[0]) + .18 * math.sin(x * .0087 + ph[1]) + .09 * math.sin(x * .021 + ph[2]) + .05 * math.sin(x * .05 + ph[3]))
        v += [(x, y, -40), (x, y, max(h, 20))]
    for i in range(n - 1): f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    m_ = mat(f"ridge_{name}", col, 1.0, 0., emit=em, estr=1.0)
    return from_data(f"ridge_{name}", v, f, [m_], None, False, CC["S%d_%s" % (k + 1, ['Station', 'Taipei', 'Alishan', 'SunMoonLake', 'Kenting'][k])] if False else None)
SN = ["S1_Station", "S2_Taipei", "S3_Alishan", "S4_SunMoonLake", "S5_Kenting"]
RC = [((.035, .03, .08), (.10, .03, .18)), ((.03, .035, .09), (.04, .06, .20)), ((.02, .04, .06), (.03, .08, .12)), ((.03, .03, .09), (.07, .05, .22)), ((.04, .03, .07), (.16, .06, .14))]
for k in range(5):
    b_ = BASE[k]
    for j, (y, H, mix) in enumerate(((1500, 260, 0), (2400, 480, .5), (-1700, 300, .25), (-2800, 520, .6))):
        col, em = RC[k]
        col2 = tuple(col[i] * (1 - mix) + em[i] * mix * .8 for i in range(3)); em2 = tuple(em[i] * (.4 + mix * 1.2) for i in range(3))
        o = ridge(k, f"S{k}_{j}", y, H, b_ - 900, b_ + 1500, col2, em2, 100 * k + j)
        CC[SN[k]].objects.link(o) if o.name not in CC[SN[k]].objects else None
        try: bpy.context.scene.collection.objects.unlink(o)
        except Exception: pass
# far skyline (S1, S2, S5 city; S4 sparse lights)
for k, cols in ((0, ((1, .2, .8), (.1, .8, 1))), (1, ((.2, .9, 1), (1, .3, .7))), (4, ((1, .5, .3), (.9, .2, .7)))):
    b_ = BASE[k]; r = _rnd.Random(55 + k)
    fm = [building_mat(f"farb{k}_{q}", (.025, .028, .05), cols[q], glow=.7, pitch_z=7.0, pitch_h=6.0) for q in range(2)]
    for i in range(70):
        x = b_ - 300 + i * 25 + r.uniform(-8, 8); y = (1100 if i % 2 else -1250) + r.uniform(-120, 120)
        w = r.uniform(25, 60); d = r.uniform(25, 55); h = r.uniform(70, 260) * (1.4 if k == 1 and r.random() < .15 else 1)
        o = box("farb", (w, d, h), (x, y, h / 2 - 5), fm[i % 2], coll=CC[SN[k]])
        if r.random() < .35: box("farb_tip", (1.5, 1.5, h * .25), (x, y, h + h * .12 - 5), emission_mat("beacon_red2", (1, .05, .05), 8.0), coll=CC[SN[k]])

# 8) cameras: clip, depth of field, shake
trainfocus = bpy.data.objects.get('HeadCar')
for o in bpy.data.objects:
    if o.type != 'CAMERA': continue
    cd = o.data; cd.clip_end = 12000
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6 if o.name.endswith('A') else 3.6
    if trainfocus: cd.dof.focus_object = trainfocus
    else: cd.dof.focus_distance = 25
    try:
        if o.animation_data is None or not any(fc.data_path == 'location' for fc in fcs(o)):
            o.keyframe_insert('location', frame=1)
        for fc in fcs(o):
            if fc.data_path == 'location':
                for md_ in list(fc.modifiers): fc.modifiers.remove(md_)
                mo = fc.modifiers.new('NOISE'); mo.scale = 5.0; mo.strength = .045 if o.name.endswith('C') else .03; mo.phase = _rnd.uniform(0, 50); mo.depth = 1
    except Exception as e: print('shake', o.name, e)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .7
print('v8b done')

# ---- v8c fixes ----
for m in bpy.data.materials:
    if m.name.startswith('fut_neon') or m.name in ('fut_band', 'fut_edge'):
        b_ = _PB(m) if m.use_nodes else None
        if b_ and b_.inputs['Emission Strength'].default_value > 3: b_.inputs['Emission Strength'].default_value = 2.8
for o in bpy.data.objects:
    if o.name.startswith(('gate_beam', 'gate_bar')):
        for sl in o.material_slots:
            if sl.material and sl.material.use_nodes: _PB(sl.material).inputs['Emission Strength'].default_value = 2.2
for m in bpy.data.materials:
    if m.use_nodes:
        for n_ in m.node_tree.nodes:
            if n_.type == 'BUMP': n_.inputs['Strength'].default_value = min(n_.inputs['Strength'].default_value, .12)
for m in bpy.data.materials:
    if m.name.startswith('ridge_'): _PB(m).inputs['Emission Strength'].default_value = 5.0

# ---- v8d fixes: undo white glow on gate frame, tame shield bloom ----
_PB(bpy.data.materials['fut_frame']).inputs['Emission Strength'].default_value = 0.0
for m in bpy.data.materials:
    if m.name.startswith('fut_neon'): _PB(m).inputs['Emission Strength'].default_value = min(_PB(m).inputs['Emission Strength'].default_value, 2.2)
_PB(bpy.data.materials['sh_flash']).inputs['Emission Strength'].default_value = 8.0
_PB(bpy.data.materials['sh_ring']).inputs['Emission Strength'].default_value = 4.0
for n_ in bpy.data.materials['Shield'].node_tree.nodes:
    if n_.type == 'EMISSION': n_.inputs['Strength'].default_value *= .3

# ---- v8e: translucent shield, brighter S3, calmer S5 ----
_nt = bpy.data.materials['Shield'].node_tree
_mx = _nt.nodes['Mix Shader']; _src = _mx.inputs['Fac'].links[0].from_socket
_sc = _nt.nodes.new('ShaderNodeMath'); _sc.operation = 'MULTIPLY'; _sc.inputs[1].default_value = .3
_nt.links.new(_src, _sc.inputs[0]); _nt.links.new(_sc.outputs[0], _mx.inputs['Fac'])
bpy.data.objects['fill_S3'].data.energy = 1.6; bpy.data.objects['sun_S3'].data.energy = 2.4
bpy.data.objects['sun_S5'].data.color = (.9, .45, .85)
for n_ in bpy.data.worlds[0].node_tree.nodes:
    pass

# ---- v8f: S3 brighter, fewer puddles ----
for _n in ('g3', 'hill3', 'mt3'):
    _m = bpy.data.materials.get(_n)
    if not _m: continue
    for _x in _m.node_tree.nodes:
        if _x.type == 'VALTORGB' and abs(_x.color_ramp.elements[0].position - .42) < .01:
            _x.color_ramp.elements[0].position = .62; _x.color_ramp.elements[1].position = .78
bpy.data.objects['fill_S3'].data.energy = 3.5; bpy.data.objects['sun_S3'].data.energy = 4.5
bpy.data.objects['sun_S3'].data.color = (1, .55, .6)

# ---- v8g: tunnel portal as dark metal; S3 night consistency ----
setP('portal_conc', **{'Base Color': (.05, .055, .075), 'Metallic': .85, 'Roughness': .3})
bpy.data.objects['sun_S3'].data.energy = 1.2; bpy.data.objects['fill_S3'].data.energy = 1.0
bpy.data.objects['sun_S3'].data.color = (.6, .6, 1.0)
