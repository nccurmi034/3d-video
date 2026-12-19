# ---- v11: reviewer fixes ----
# 1) S3 attack: tame over-exposed fireball / flash / missile / sparks
def _emis(mname, val):
    m = bpy.data.materials.get(mname)
    if not m: return
    for n_ in m.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED': n_.inputs['Emission Strength'].default_value = val
        elif n_.type == 'EMISSION': n_.inputs['Strength'].default_value = val
for nm_, v_ in (('fireball', 6.0), ('fire_core', 16.0), ('msl_core_S3_missile', 20.0), ('msl_glow_S3_missile', 8.0), ('spark_S3_sp', 8.0),
                ('msl_core_S4_missile', 20.0), ('msl_glow_S4_missile', 8.0), ('spark_S4_dbr', 8.0), ('spark_S4_sp', 8.0), ('ember_m', 3.0), ('crack_m', 5.0)):
    _emis(nm_, v_)
for ln_ in ('S3_flash', 'S4_flash_l'):
    o_ = bpy.data.objects.get(ln_)
    if o_ and o_.data.animation_data and o_.data.animation_data.action:
        for fc_ in fcs(o_.data):
            for kp_ in fc_.keyframe_points: kp_.co[1] *= .25; kp_.handle_left[1] *= .25; kp_.handle_right[1] *= .25
# 2) shield: bigger, softer cells, less 'cracked' look
_sm = bpy.data.materials['Shield']; _snt = _sm.node_tree
for n_ in _snt.nodes:
    if n_.type == 'VECT_MATH' and tuple(round(x, 1) for x in n_.inputs[1].default_value) == (37.2, 2.4, 2.0):
        n_.inputs[1].default_value = (119 / 6.5, 7.6 / 6.5, 6.4 / 6.5)
    if n_.type == 'MAP_RANGE': n_.inputs[2].default_value = .04
    if n_.type == 'MATH' and n_.operation == 'MULTIPLY' and abs(n_.inputs[1].default_value - 5.0) < 1e-6: n_.inputs[1].default_value = 2.6
# 3) calmer motion blur
sc.render.motion_blur_shutter = .5
print('v11 done')
