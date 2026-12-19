# ---- v13: doors, passengers, consequences, S5 lights, hills/water, camera rhythm ----
import re as _re
def _setk(m, key, vals):
    for nd in m.node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED' or nd.type == 'EMISSION':
            sock = nd.inputs['Emission Strength'] if nd.type == 'BSDF_PRINCIPLED' else nd.inputs['Strength']
            for f_, v_ in vals:
                sock.default_value = v_; sock.keyframe_insert('default_value', frame=f_)
            return
def _const(idt):
    ad = idt.animation_data
    if not ad or not ad.action: return
    for f_ in fcs(idt):
        for kp in f_.keyframe_points: kp.interpolation = 'LINEAR'
# ---------- 6. doors ----------
door_mat_in = emission_mat("door_interior", (1.0, .86, .62), 2.2)
doors = [o for o in root.children_recursive if _re.match(r'^(HD1|TD1|MD\dz?[ab])(\.\d+)?$', o.name)]
f_close0 = fr(0, 1.0); f_close1 = fr(0, 1.6)
f_open0 = fr(4, 5.5); f_open1 = fr(4, 5.95)
for d in doors:
    if d.type != 'MESH': continue
    ys = [v.co.y for v in d.data.vertices]; yc = sum(ys) / len(ys)
    inn = d.copy(); inn.data = d.data.copy(); CC["Train"].objects.link(inn); inn.parent = d.parent
    for v in inn.data.vertices: v.co.y = yc - .004 + (v.co.y - yc) * .2
    inn.data.materials.clear(); inn.data.materials.append(door_mat_in); inn.name = "door_in"
    x0 = d.location.x
    for f_, dx in ((1, 1.5), (f_close0, 1.5), (f_close1, 0.0), (f_open0, 0.0), (f_open1, 1.5), (SEG * 5, 1.5)):
        d.location.x = x0 - dx; d.keyframe_insert('location', index=0, frame=f_)
    d.location.x = x0
    for fc in fcs(d):
        for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
# ---------- 7. passengers ----------
ZP = 1.26
rngp = random.Random(5)
pcols = [(1.0, .55, .2), (.2, .9, 1.0), (1.0, .3, .7), (.8, .85, 1.0)]
pmats = [emission_mat(f"pax_{i}", c_, .5) for i, c_ in enumerate(pcols)]
pdark = mat("pax_dark", (.02, .02, .03), .8, emit=(.5, .6, .8), estr=.25)
def person(coll, x, y, hgt, m):
    body = cyl("pax_body", .17, hgt * .78, (x, y, ZP + hgt * .39), pdark, coll=coll, seg=10, r2=.14)
    head = cyl_sphere("pax_head", m, seg=10, rings=6, r=.12); coll.objects.link(head) if head.name not in coll.objects else None
    head.location = (x, y, ZP + hgt * .78 + .14)
    return body, head
for cname, b_, n_ in (("S1_Station", BASE[0], 30), ("S5_Kenting", BASE[4], 26)):
    cc_ = CC[cname]
    for i in range(n_):
        x = b_ + (95 if cname == 'S5_Kenting' else 55) + rngp.random() * 185; y = -(4.4 + rngp.random() * 6.5)
        m = pmats[rngp.randrange(4)]
        if cname == "S5_Kenting" and abs(x - (b_ + 232)) < 8 and y > -6: x += 10
        parts = person(cc_, x, y, 1.55 + rngp.random() * .3, m)
        if rngp.random() < .4:   # a few stroll along the platform
            vx = (rngp.random() - .5) * 18
            for p_ in parts:
                p_.keyframe_insert('location', frame=1)
                p_.location.x += vx; p_.keyframe_insert('location', frame=SEG * 5 if cname == "S5_Kenting" else SEG)
                for fc in fcs(p_):
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
                p_.location.x -= vx
# ---------- 8. consequences ----------
warn_m = emission_mat("warn_red", (1.0, .04, .02), 0.0)
car2 = bpy.data.objects.get("MidCar2")
wb = box("S3_warn", (3.0, .5, .12), (-12.5, 0, 3.78), warn_m, coll=CC["Train"]); wb.parent = car2
wl = bpy.data.objects.new("S3_warn_l", bpy.data.lights.new("S3_warn_l", 'POINT')); CC["Train"].objects.link(wl)
wl.data.color = (1, .1, .05); wl.data.shadow_soft_size = 1.0; wl.parent = car2; wl.location = (-12.5, -3, 3.0)
for j in range(12):
    on = (j % 2 == 0); f_ = f_hit + 6 + j * 4
    wl.data.energy = 5000 if on else 0; wl.data.keyframe_insert('energy', frame=f_)
_setk(warn_m, 'e', [(f_hit + 6 + j * 4, 40.0 if j % 2 == 0 else 0.0) for j in range(12)] + [(1, 0.0)])
wl.data.energy = 0; wl.data.keyframe_insert('energy', frame=1); wl.data.keyframe_insert('energy', frame=f_hit + 60)
for idt in (wl.data,):
    for fc in fcs(idt):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for nd in warn_m.node_tree.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if False else []: pass
sl = bpy.data.objects.new("S4_shield_l", bpy.data.lights.new("S4_shield_l", 'POINT')); CC["Train"].objects.link(sl)
sl.data.color = (.2, .8, 1); sl.data.shadow_soft_size = 2.0; sl.parent = root; sl.location = (-30, 0, 4)
for f_, e_ in ((1, 0), (f_on, 0), (f_on + 10, 250000), (f_off, 250000), (f_off + 8, 0), (SEG * 5, 0)):
    sl.data.energy = e_; sl.data.keyframe_insert('energy', frame=f_)
cyan_m = bpy.data.materials.get("N700_cyan")
if cyan_m: _setk(cyan_m, 'c', [(1, 6.0), (f_on, 6.0), (f_on + 10, 16.0), (f_off, 16.0), (f_off + 8, 6.0)])
# ---------- 10. S5 station lights come on when the train stops ----------
f_dim = fr(4, 3.8); f_lit = fr(4, 5.3)
for nm_, hi in (("fut_edge5", 9.0), ("fut_dome_light5", 6.0), ("sign_em5", 5.0), ("stn_facade5", None)):
    m_ = bpy.data.materials.get(nm_)
    if m_ and hi: _setk(m_, 's', [(1, .6), (f_dim, .6), (f_lit, hi)])
for j in range(6):
    L_ = bpy.data.objects.new(f"S5_plat_l{j}", bpy.data.lights.new(f"S5_plat_l{j}", 'POINT')); CC["S5_Kenting"].objects.link(L_)
    L_.location = (BASE[4] + 90 + j * 28, -8, 6.5); L_.data.color = (1, .82, .6); L_.data.shadow_soft_size = 1.5
    for f_, e_ in ((1, 0), (f_dim, 0), (f_lit, 5000), (SEG * 5, 5000)):
        L_.data.energy = e_; L_.data.keyframe_insert('energy', frame=f_)
# ---------- 11. hills and water ----------
tx = bpy.data.textures.new("hill_fine", 'CLOUDS'); tx.noise_scale = 9; tx.noise_depth = 4
tx2 = bpy.data.textures.new("hill_ridge", 'VORONOI'); tx2.noise_scale = 26
for o in bpy.data.objects:
    if o.name.startswith("hill") and o.type == 'MESH':
        names = [m_.name for m_ in o.modifiers]
        d2 = o.modifiers.new("dfine", 'DISPLACE'); d2.texture = tx; d2.strength = 2.6; d2.mid_level = .5
        d3 = o.modifiers.new("dridge", 'DISPLACE'); d3.texture = tx2; d3.strength = 1.3; d3.mid_level = .4
        dp_i = names.index("dp") if "dp" in names else len(names) - 1
        o.modifiers.move(len(o.modifiers) - 2, dp_i + 1); o.modifiers.move(len(o.modifiers) - 1, dp_i + 2)
lake = bpy.data.materials.get("lake4")
if lake:
    for nd in lake.node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            nd.inputs['Roughness'].default_value = .03
cl_ = CC["S4_SunMoonLake"]; rg = random.Random(9)
gl_cols = [(.2, .9, 1.0), (1.0, .3, .7), (1.0, .65, .2)]
for i in range(90):
    gx = BASE[3] + 20 + rg.random() * 380; gy = 60 + rg.random() * 260
    box("glint", (.5 + rg.random() * 1.5, 5 + rg.random() * 22, .04), (gx, gy, -2.82), emission_mat(f"glint_{i % 3}", gl_cols[i % 3], 1.8), coll=cl_)
# ---------- 12. camera rhythm ----------
for m_ in list(sc.timeline_markers): sc.timeline_markers.remove(m_)
shots.clear()
# S1: side hero first (doors close), then exit-view crane, then chase
b = S(0)
a1 = bpy.data.objects["S1_A"]; b1 = bpy.data.objects["S1_B"]
for f_, z_ in ((fr(0, 2.2), 2.2), (fr(0, 4.2), 5.0)):
    a1.location.z = z_; a1.keyframe_insert('location', index=2, frame=f_)
b1.location = (b + 200, 38, 5.0); b1.keyframe_insert('location', frame=1)
b1.location = (b + 215, 30, 4.0); b1.keyframe_insert('location', frame=fr(0, 2.4))
for o_ in (a1, b1): _const(o_)
shot(0, 0.0, b1); shot(0, 2.4, a1); shot(0, 4.2, bpy.data.objects["S1_C"])
for k in range(1, 5):
    b = S(k)
    A = bpy.data.objects[f"S{k+1}_A"]; B_ = bpy.data.objects[f"S{k+1}_B"]; C_ = bpy.data.objects[f"S{k+1}_C"]
    if k == 1:   # S2: aerial swing
        D = new_cam("S2_D", (b, -26, 30), 24, k, target=mid_e)
        for f_ in range(fr(k, 2.8), fr(k, 4.3)):
            tt = (f_ - 1 - k * SEG) / FPS
            D.location = (train_x(k, tt) - 10, -30 + 8 * (tt - 2.8), 34 - 6 * (tt - 2.8)); D.keyframe_insert('location', frame=f_)
        for fc in fcs(D):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        shot(k, 0.0, A); shot(k, 1.6, B_); shot(k, 2.8, D); shot(k, 4.2, C_)
    elif k in (2, 3):  # S3/S4: keep B for the event, add low trackside flyby at the end
        D = new_cam(f"S{k+1}_D", (train_x(k, 5.3) + 24, -9.5, 1.1), 24, k, target=mid_e)
        shot(k, 0.0, A); shot(k, 1.6, B_); shot(k, 4.2, C_); shot(k, 5.2, D)
    else:
        dd = bpy.data.objects["S5_D"]
        shot(k, 0.0, A); shot(k, 1.6, B_); shot(k, 2.8, C_); shot(k, 4.2, dd)
shots.sort(key=lambda s: s[0])
for f, cam in shots:
    mk = sc.timeline_markers.new(cam.name, frame=f); mk.camera = cam
sc.camera = shots[0][1]
print('v13 done')
