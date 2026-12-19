# ---- v12: oncoming 6-car train on track 2 (S1, S2, S4) ----
root2, tinfo2 = T.build_train(CC["Train"], n_mid=3)
root2.name = "Train_oncoming"
root2.rotation_euler = (0, 0, math.pi)
def _all(o):
    yield o
    for ch in o.children: yield from _all(ch)
red = mat("N700_red", (.30, .02, .02), .28, .1, coat=.6)
for o in _all(root2):
    if getattr(o, "type", "") in ("MESH",):
        for i, m_ in enumerate(o.data.materials):
            if m_ and m_.name.startswith("N700_blue"): o.data.materials[i] = red
sp2 = bpy.data.objects.new("headspot2", bpy.data.lights.new("headspot2", 'SPOT')); CC["Train"].objects.link(sp2)
sp2.data.energy = 25000; sp2.data.spot_size = math.radians(70); sp2.data.spot_blend = .6; sp2.data.shadow_soft_size = .3
sp2.data.color = (1, .93, .8); sp2.parent = root2; sp2.location = (-.5, 0, 1.3); sp2.rotation_euler = (0, math.radians(90), 0)
TCROSS = 3.9
for k in range(5):
    for f in range(SEG):
        tau = f / FPS
        if k in (0, 1, 3):
            x = train_x(k, TCROSS) + V * (TCROSS - tau) * 1.0 + 0.0
            root2.location = (x, DY, 0)
        else:
            root2.location = (BASE[k], DY, -1500)
        root2.keyframe_insert("location", frame=1 + k * SEG + f)
for fc in fcs(root2):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR' if kp.co[1] > -1000 else 'CONSTANT'
# no sub-frame blending across segment boundaries: make z constant
for fc in fcs(root2):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if fc.array_index == 2 else 'LINEAR'
# ---- v12b: stronger FX tame, soft shield ----
for nm_, v_ in (('fireball', 2.5), ('fire_core', 6.0), ('msl_core_S3_missile', 7.0), ('msl_glow_S3_missile', 2.5), ('spark_S3_sp', 3.0),
                ('msl_core_S4_missile', 7.0), ('msl_glow_S4_missile', 2.5), ('spark_S4_dbr', 3.0), ('spark_S4_sp', 3.0), ('ember_m', 1.5), ('crack_m', 2.5)):
    _emis(nm_, v_)
for ln_ in ('S3_flash', 'S4_flash_l'):
    o_ = bpy.data.objects.get(ln_)
    if o_ and o_.data.animation_data and o_.data.animation_data.action:
        for fc_ in fcs(o_.data):
            for kp_ in fc_.keyframe_points: kp_.co[1] *= .3; kp_.handle_left[1] *= .3; kp_.handle_right[1] *= .3
for n_ in _snt.nodes:
    if n_.type == 'MATH' and n_.operation == 'MULTIPLY':
        v0 = n_.inputs[1].default_value
        if abs(v0 - .85) < 1e-5: n_.inputs[1].default_value = .22
        elif abs(v0 - .12) < 1e-5: n_.inputs[1].default_value = .18
        elif abs(v0 - 1.5) < 1e-5: n_.inputs[1].default_value = 1.0
        elif abs(v0 - 2.6) < 1e-5: n_.inputs[1].default_value = 1.2
for n_ in _snt.nodes:
    if n_.type == 'MATH' and n_.operation == 'MULTIPLY' and abs(n_.inputs[1].default_value - 1.2) < 1e-5: pass
print('v12 done')
