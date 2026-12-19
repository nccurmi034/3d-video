# executed inside build.py namespace
FXC = CC["FX"]
def vis(o, f0, f1):
    o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
    o.hide_render = False; o.keyframe_insert('hide_render', frame=f0)
    o.hide_render = True; o.keyframe_insert('hide_render', frame=f1 + 1)
    set_const_all(o)

def lerp3(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)

def fly_key(o, f0, f1, p0, p1):
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0); o.location = lerp3(p0, p1, t); o.keyframe_insert('location', frame=f)
    for fc in fcs(o):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

def missile(name, f0, f1, p0, p1, color=(1, .5, .1)):
    steel = mat("msl_body", (.5, .5, .52), .3, 1.0); glow = emission_mat(f"msl_glow_{name}", color, 40.0)
    body = cyl(name, .3, 5.0, (0, 0, 0), steel, coll=FXC, seg=12)
    nose = cyl(name + "_nose", .3, 1.5, (0, 0, 3.2), steel, coll=FXC, seg=12, r2=.02); nose.parent = body
    tr = cyl(name + "_trail", .55, 38, (0, 0, -21.5), glow, coll=FXC, seg=10, r2=.02); tr.parent = body
    fl = cyl(name + "_fl", .5, 1.0, (0, 0, -2.6), emission_mat(f"msl_core_{name}", (1, .95, .8), 90.0), coll=FXC, seg=10); fl.parent = body
    d = (Vector(p1) - Vector(p0)).normalized()
    body.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    fly_key(body, f0, f1, p0, p1)
    vis(body, f0, f1)
    for ch in (nose, tr, fl): pass
    return body

def pulse(o, keys, path='scale'):
    for f, v in keys:
        setattr(o, path, v); o.keyframe_insert(path, frame=f)

def flash_light(name, loc, f0, power, parent=None, color=(1, .6, .3)):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, 'POINT')); FXC.objects.link(l)
    l.data.color = color; l.data.shadow_soft_size = 2
    if parent: l.parent = parent
    l.location = loc
    for f, v in ((1, 0), (f0 - 1, 0), (f0, power), (f0 + 4, power * .35), (f0 + 14, 0)):
        l.data.energy = v; l.data.keyframe_insert('energy', frame=f)
    return l

def sparks(name, p, f0, n, speed, color, seed, gravity=-18, life=22, mat_=None, size=.12, vel0=(0, 0, 0)):
    rng = random.Random(seed)
    m = mat_ or emission_mat(f"spark_{name}", color, 25.0)
    for i in range(n):
        o = box(f"{name}{i}", (size, size, size * 2.4), p, m, coll=FXC)
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-.2, 1))).normalized() * rng.uniform(.4, 1) * speed
        for j in range(life):
            t = j / FPS
            pos = (p[0] + (d.x + vel0[0]) * t, p[1] + (d.y + vel0[1]) * t, p[2] + d.z * t + .5 * gravity * t * t)
            o.location = pos; o.keyframe_insert('location', frame=f0 + j)
            s = max(.01, 1 - j / life); o.scale = (s, s, s); o.keyframe_insert('scale', frame=f0 + j)
        o.rotation_euler = (rng.uniform(0, 3), rng.uniform(0, 3), 0)
        vis(o, f0, f0 + life)

def smoke(name, base_local_fn, f0, f1, step, root_obj, drift=(-4, -1, 6)):
    sm = mat("smoke_m", (.03, .03, .035), 1.0)
    i = 0
    for f in range(f0, f1, step):
        o = cyl_sphere(f"{name}{i}", sm)
        p = base_local_fn(f)
        life = 48
        for j in range(life):
            t = j / FPS
            o.location = (p[0] + drift[0] * t * .3, p[1] + drift[1] * t, p[2] + drift[2] * t * .6)
            o.keyframe_insert('location', frame=f + j)
            s = .8 + 5.0 * (1 - math.exp(-t * 1.6)); s *= (1 - smoothstep((j - 30) / 18.0))
            o.scale = (s, s, s * .85); o.keyframe_insert('scale', frame=f + j)
        vis(o, f, f + life); i += 1

def cyl_sphere(name, m, seg=14, rings=8, r=1.0):
    verts = []; faces = []
    for j in range(rings + 1):
        th = math.pi * j / rings
        for i in range(seg):
            ph = 2 * math.pi * i / seg
            verts.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
    for j in range(rings):
        for i in range(seg):
            a = j * seg + i; b_ = j * seg + (i + 1) % seg
            faces.append((a, b_, b_ + seg, a + seg))
    return from_data(name, verts, faces, [m], None, True, FXC)

def ring_mesh(name, m, seg=48, ri=.88):
    verts = []; faces = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append((math.cos(a), math.sin(a), 0)); verts.append((ri * math.cos(a), ri * math.sin(a), 0))
    for i in range(seg):
        j = (i + 1) % seg; faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    return from_data(name, verts, faces, [m], None, True, FXC)

# ---------------- S3: ATTACK / DAMAGE ----------------
k = 2; tau_hit = 2.9; f_hit = fr(k, tau_hit)
xh = train_x(k, tau_hit)
car_origin = -26.65 - 25.45 * 2; car_center = car_origin - 12.5
hit = (xh + car_center, -1.72, 2.15)
p0 = (hit[0] + 140, -230, 175)
missile("S3_missile", fr(k, 2.3), f_hit, p0, hit, (1.0, .35, .08))
fire_m = emission_mat("fireball", (1.0, .45, .08), 28.0)
fb = cyl_sphere("S3_fireball", fire_m); fb.location = hit
pulse(fb, ((1, (.01, .01, .01)), (f_hit, (.3, .3, .3)), (f_hit + 3, (5.5, 5.5, 5.5)), (f_hit + 9, (8, 8, 8)), (f_hit + 18, (.01, .01, .01))))
vis(fb, f_hit, f_hit + 18)
core = cyl_sphere("S3_core", emission_mat("fire_core", (1, .95, .8), 90.0)); core.location = hit
pulse(core, ((1, (.01, .01, .01)), (f_hit, (.5, .5, .5)), (f_hit + 3, (3, 3, 3)), (f_hit + 7, (.01, .01, .01)))); vis(core, f_hit, f_hit + 7)
flash_light("S3_flash", hit, f_hit, 4.5e6)
sparks("S3_sp", hit, f_hit, 36, 26, (1, .7, .2), 7, vel0=(V * .75, 0, 0))
# damage patch on the car, stays on the body
car = bpy.data.objects.get("MidCar2")
scorch = cyl_sphere("S3_scorch", mat("scorch_m", (.01, .01, .012), .95)); scorch.parent = car
scorch.location = (car_center - car_origin - 12.5 * 0 + 0, -1.70, 2.1) if False else (-12.5, -1.69, 2.1)
pulse(scorch, ((1, (.001, .001, .001)), (f_hit, (.01, .01, .01)), (f_hit + 3, (1.7, .06, 1.15))))
ember = cyl_sphere("S3_ember", emission_mat("ember_m", (1.0, .3, .05), 6.0)); ember.parent = car; ember.location = (-12.5, -1.70, 2.1)
pulse(ember, ((1, (.001, .001, .001)), (f_hit, (.01, .01, .01)), (f_hit + 3, (1.2, .05, .8)), (f_hit + 20, (.9, .05, .55)), (SEG * 3, (.6, .05, .4))))
# window crack lines (emissive strips)
for i, (dx, dz, sx, sz) in enumerate(((.8, .4, .06, .9), (-.7, .3, .06, 1.1), (.0, -.5, 1.3, .05))):
    cr = box(f"S3_crack{i}", (sx, .03, sz), (-12.5 + dx, -1.72, 2.1 + dz), emission_mat("crack_m", (1, .5, .1), 10.0), coll=FXC); cr.parent = car
    pulse(cr, ((1, (.001, .001, .001)), (f_hit + 1, (.01, .01, .01)), (f_hit + 4, (1, 1, 1))))
def smoke_local(f):
    tt = (f - 1 - k * SEG) / FPS
    xx = train_x(k, tt) + car_center - 3
    return (xx, -2.1, 2.4)
smoke("S3_smoke", smoke_local, f_hit + 2, fr(k, 5.9) - 48, 2, root)
# shake
for name_ in ("S3_B",):
    cam = bpy.data.objects[name_]
    for f in (1, SEG * 5):
        cam.keyframe_insert('location', frame=f)
    for fc in fcs(cam):
        md = fc.modifiers.new('NOISE'); md.scale = 4.0; md.strength = 1.1; md.phase = 3
        md.use_restricted_range = True; md.frame_start = f_hit - 1; md.frame_end = f_hit + 40; md.blend_in = 2; md.blend_out = 10

# ---------------- S4: SHIELD DEFENCE ----------------
k = 3; t_on = 1.75; t_imp = 2.75; t_off = 4.0
f_on = fr(k, t_on); f_imp = fr(k, t_imp); f_off = fr(k, t_off)
# shield dome (ellipsoid parented to train)
def ellipsoid(name, m, seg=64, rings=28):
    verts = []; faces = []
    for j in range(rings + 1):
        th = math.pi * j / rings
        for i in range(seg):
            ph = 2 * math.pi * i / seg
            verts.append((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
    for j in range(rings):
        for i in range(seg):
            a = j * seg + i; b_ = j * seg + (i + 1) % seg; faces.append((a, b_, b_ + seg, a + seg))
    return from_data(name, verts, faces, [m], None, True, FXC)

def shield_material():
    m = bpy.data.materials.new("Shield"); m.use_nodes = True; nt_ = m.node_tree; nt_.nodes.clear()
    out = N(nt_, 'ShaderNodeOutputMaterial'); mix = N(nt_, 'ShaderNodeMixShader'); tr = N(nt_, 'ShaderNodeBsdfTransparent'); em = N(nt_, 'ShaderNodeEmission')
    tc = N(nt_, 'ShaderNodeTexCoord')
    sc_ = N(nt_, 'ShaderNodeVectorMath', operation='MULTIPLY'); sc_.inputs[1].default_value = (119 / 3.2, 7.6 / 3.2, 6.4 / 3.2)
    nt_.links.new(tc.outputs['Object'], sc_.inputs[0])
    vor = N(nt_, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', voronoi_dimensions='3D'); vor.inputs['Scale'].default_value = 1.0
    nt_.links.new(sc_.outputs[0], vor.inputs['Vector'])
    ln = N(nt_, 'ShaderNodeMapRange'); ln.inputs[1].default_value = .0; ln.inputs[2].default_value = .07; ln.inputs[3].default_value = 1.0; ln.inputs[4].default_value = 0.0; ln.clamp = True
    nt_.links.new(vor.outputs['Distance'], ln.inputs[0])
    fr_ = N(nt_, 'ShaderNodeFresnel'); fr_.inputs['IOR'].default_value = 1.8
    val = N(nt_, 'ShaderNodeValue', label="intensity")
    def MM(op, a, b_):
        n = N(nt_, 'ShaderNodeMath', operation=op)
        for i_, v_ in enumerate((a, b_)):
            if isinstance(v_, (int, float)): n.inputs[i_].default_value = v_
            else: nt_.links.new(v_, n.inputs[i_])
        return n.outputs[0]
    line = ln.outputs[0]; fres = fr_.outputs[0]
    alpha_raw = MM('ADD', MM('MULTIPLY', line, .85), MM('ADD', .02, MM('MULTIPLY', fres, .12)))
    vclamp = MM('MINIMUM', val.outputs[0], 1.2)
    alpha = MM('MINIMUM', MM('MULTIPLY', alpha_raw, vclamp), .95)
    strength = MM('MULTIPLY', MM('ADD', MM('ADD', MM('MULTIPLY', line, 5.0), MM('MULTIPLY', fres, 1.5)), .15), val.outputs[0])
    em.inputs['Color'].default_value = (.12, .75, 1.0, 1)
    nt_.links.new(strength, em.inputs['Strength']); nt_.links.new(alpha, mix.inputs[0])
    nt_.links.new(tr.outputs[0], mix.inputs[1]); nt_.links.new(em.outputs[0], mix.inputs[2]); nt_.links.new(mix.outputs[0], out.inputs[0])
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m, val
shm, sval = shield_material()
sh = ellipsoid("Shield", shm); sh.parent = root
sh.location = (-TL / 2 + 2, 0, 2.0)
for f, s_ in ((1, .001), (f_on, .001), (f_on + 8, 1.0), (f_off, 1.0), (f_off + 6, 1.06), (f_off + 7, .001)):
    sh.scale = (s_ * (TL / 2 + 16), s_ * 7.6, s_ * 6.4); sh.keyframe_insert('scale', frame=f)
for f, v in ((1, 0), (f_on, 0), (f_on + 8, 2.0), (f_imp - 1, 2.0), (f_imp, 9.0), (f_imp + 4, 4.0), (f_imp + 14, 2.2), (f_off - 4, 2.0), (f_off + 6, 0.0)):
    sval.outputs[0].default_value = v; sval.outputs[0].keyframe_insert('default_value', frame=f)
# threat missile
xi = train_x(k, t_imp)
imp_local = (-TL / 2 + 24, -7.2, 2.9)
imp_world = (xi + imp_local[0], imp_local[1], imp_local[2])
p0 = (imp_world[0] + 130, -165, 150)
missile("S4_missile", fr(k, 2.15), f_imp, p0, imp_world, (1.0, .15, .1))
# impact flash and ripples (parented to the train, travel with the shield)
fl = cyl_sphere("S4_flash", emission_mat("sh_flash", (.7, .95, 1.0), 40.0)); fl.parent = root; fl.location = imp_local
pulse(fl, ((1, (.01, .01, .01)), (f_imp, (.2, .2, .2)), (f_imp + 2, (2.2, 2.2, 2.2)), (f_imp + 8, (.01, .01, .01)))); vis(fl, f_imp, f_imp + 8)
for i in range(3):
    rm = ring_mesh(f"S4_ring{i}", emission_mat("sh_ring", (.3, .9, 1.0), 14.0)); rm.parent = root
    rm.location = imp_local; rm.rotation_euler = (math.radians(90), 0, 0)
    f0 = f_imp + i * 3
    pulse(rm, ((1, (.01, .01, .01)), (f0, (.5, .5, .5)), (f0 + 16, (22, 22, 22))))
    vis(rm, f0, f0 + 16)
flash_light("S4_flash_l", imp_local, f_imp, 2.2e6, parent=root, color=(.4, .85, 1))
sparks("S4_sp", imp_world, f_imp, 40, 30, (.3, .9, 1.0), 9, gravity=-6, life=26, vel0=(V * .8, 0, 0))
sparks("S4_dbr", imp_world, f_imp, 18, 14, (1, .5, .15), 13, gravity=-14, life=22, vel0=(V * .8, 0, 0), size=.2)
# cyan headlight pulse during shield (accent glow ring on nose)
