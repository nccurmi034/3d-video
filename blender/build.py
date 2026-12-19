import bpy, sys, math, random
sys.path.insert(0, '/home/claude/blend')
from lib import *
import world as W
import train as T
from scenes import *

FPS = 24; SEG = 144
V = 66.0
QUALITY = sys.argv[sys.argv.index('--q') + 1] if '--q' in sys.argv else 'preview'

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = 5 * SEG
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
CC = {k: collection(k) for k in ("Train", "S1_Station", "S2_Taipei", "S3_Alishan", "S4_SunMoonLake", "S5_Kenting", "FX", "Cameras")}

def fr(k, tau): return 1 + k * SEG + int(round(tau * FPS))

def const(fc):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def key_const(owner, path, vals, index=-1):
    """vals: list of (frame, value)"""
    for f, v in vals:
        setattr(owner, path, v) if index == -1 else None
        owner.keyframe_insert(path, frame=f)
    ad = owner.id_data.animation_data
    if ad and ad.action:
        for fc in bpy.data.actions[ad.action.name].fcurves if hasattr(ad.action, 'fcurves') else []:
            pass

def fcs(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except Exception:
        out = []
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out

def set_const_all(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action: return
    try:
        fcs = list(ad.action.fcurves)
    except Exception:
        fcs = []
        for layer in ad.action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: fcs += list(cb.fcurves)
    for fc in fcs: const(fc)

# ================= TRAIN =================
root, tinfo = T.build_train(CC["Train"], n_mid=6)
TL = tinfo['length']
nose_e = bpy.data.objects.new("nose_target", None); CC["Train"].objects.link(nose_e); nose_e.parent = root; nose_e.location = (-6, 0, 2.2)
mid_e = bpy.data.objects.new("mid_target", None); CC["Train"].objects.link(mid_e); mid_e.parent = root; mid_e.location = (-TL * .45, 0, 2.2)
ahead_e = bpy.data.objects.new("ahead_target", None); CC["Train"].objects.link(ahead_e); ahead_e.parent = root; ahead_e.location = (70, 0, 3.0)
spot = bpy.data.objects.new("headspot", bpy.data.lights.new("headspot", 'SPOT')); CC["Train"].objects.link(spot)
spot.data.energy = 25000; spot.data.spot_size = math.radians(70); spot.data.spot_blend = .6; spot.data.shadow_soft_size = .3
spot.data.color = (1, .93, .8); spot.parent = root; spot.location = (-.5, 0, 1.3); spot.rotation_euler = (0, math.radians(90), 0)
# rotation_euler Y 90deg points -Z toward +X

def train_x(k, tau):
    if k == 0: return BASE[0] + 262.0 + 5.5 * tau * tau
    if k == 4:      # arrives at the Kenting terminus and stops (nose at b+232)
        t0, T = 2.0, 3.5
        if tau <= t0: return BASE[4] - 12.0 + V * tau
        u = min((tau - t0) / T, 1.0)
        return BASE[4] - 12.0 + V * t0 + V * T * (u - u ** 3 + u ** 4 / 2)
    return BASE[k] - 12.0 + V * tau

for k in range(5):
    for f in range(SEG):
        tau = f / FPS
        root.location = (train_x(k, tau), 0, 0)
        root.keyframe_insert("location", frame=1 + k * SEG + f)
for fc in fcs(root):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ================= WORLD / SKY =================
wd = bpy.data.worlds.new("Sky"); sc.world = wd; wd.use_nodes = True
nt = wd.node_tree; nt.nodes.clear()
def wn(t, **k): return N(nt, t, **k)
wout = wn('ShaderNodeOutputWorld'); bgn = wn('ShaderNodeBackground')
tcn = wn('ShaderNodeTexCoord'); nrm = wn('ShaderNodeVectorMath', operation='NORMALIZE')
nt.links.new(tcn.outputs['Generated'], nrm.inputs[0])
sepw = wn('ShaderNodeSeparateXYZ'); nt.links.new(nrm.outputs[0], sepw.inputs[0])
hor = wn('ShaderNodeRGB', label="hor"); zen = wn('ShaderNodeRGB', label="zen")
sdir = [wn('ShaderNodeValue', label=f"sd{i}") for i in range(3)]
cmb = wn('ShaderNodeCombineXYZ')
for i in range(3): nt.links.new(sdir[i].outputs[0], cmb.inputs[i])
gl = wn('ShaderNodeValue', label="glow"); night = wn('ShaderNodeValue', label="night"); strg = wn('ShaderNodeValue', label="strength")
gcol = wn('ShaderNodeRGB', label="gcol")
mdir = [wn('ShaderNodeValue', label=f"md{i}") for i in range(3)]; cmb2 = wn('ShaderNodeCombineXYZ')
for i in range(3): nt.links.new(mdir[i].outputs[0], cmb2.inputs[i])
def M2(op, a, b=None, clamp=False):
    n = wn('ShaderNodeMath', operation=op, use_clamp=clamp)
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
zc = M2('POWER', M2('MAXIMUM', sepw.outputs['Z'], 0.0), .45)
mixc = wn('ShaderNodeMix', data_type='RGBA'); nt.links.new(zc, mixc.inputs[0]); nt.links.new(hor.outputs[0], mixc.inputs[6]); nt.links.new(zen.outputs[0], mixc.inputs[7])
dots = wn('ShaderNodeVectorMath', operation='DOT_PRODUCT'); nt.links.new(nrm.outputs[0], dots.inputs[0]); nt.links.new(cmb.outputs[0], dots.inputs[1])
sd = M2('MAXIMUM', dots.outputs['Value'], 0.0)
core = M2('MULTIPLY', M2('POWER', sd, 400.0), 60.0)
halo = M2('MULTIPLY', M2('POWER', sd, 8.0), .45)
glowv = M2('MULTIPLY', M2('ADD', core, halo), gl.outputs[0])
gadd = wn('ShaderNodeMix', data_type='RGBA', blend_type='ADD'); gadd.inputs[0].default_value = 1.0
nt.links.new(mixc.outputs[2], gadd.inputs[6])
gmul = wn('ShaderNodeVectorMath', operation='SCALE'); nt.links.new(gcol.outputs[0], gmul.inputs[0]); nt.links.new(glowv, gmul.inputs['Scale'])
nt.links.new(gmul.outputs[0], gadd.inputs[7])
# clouds (day only)
cs = wn('ShaderNodeVectorMath', operation='MULTIPLY'); cs.inputs[1].default_value = (2.6, 2.6, 7.0)
nt.links.new(nrm.outputs[0], cs.inputs[0])
cn = wn('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 1.4; cn.inputs['Detail'].default_value = 6; cn.inputs['Roughness'].default_value = .6
nt.links.new(cs.outputs[0], cn.inputs['Vector'])
cmr = wn('ShaderNodeMapRange'); cmr.inputs[1].default_value = .50; cmr.inputs[2].default_value = .72
nt.links.new(cn.outputs['Fac'], cmr.inputs[0])
cz = M2('MULTIPLY', M2('MINIMUM', M2('MAXIMUM', M2('MULTIPLY', sepw.outputs['Z'], 5.0), 0.0), 1.0), M2('SUBTRACT', 1.0, night.outputs[0]))
cfac = M2('MULTIPLY', cmr.outputs[0], M2('MULTIPLY', cz, .8))
ccol = wn('ShaderNodeVectorMath', operation='SCALE'); ccol.inputs['Scale'].default_value = 1.35
nt.links.new(hor.outputs[0], ccol.inputs[0])
cmix = wn('ShaderNodeMix', data_type='RGBA'); nt.links.new(cfac, cmix.inputs[0])
nt.links.new(gadd.outputs[2], cmix.inputs[6]); nt.links.new(ccol.outputs[0], cmix.inputs[7])
# stars
sn = wn('ShaderNodeTexNoise'); sn.inputs['Scale'].default_value = 420; sn.inputs['Detail'].default_value = 0
nt.links.new(nrm.outputs[0], sn.inputs['Vector'])
star = M2('MULTIPLY', M2('POWER', sn.outputs['Fac'], 24.0), M2('MULTIPLY', night.outputs[0], 900.0))
star = M2('MULTIPLY', star, M2('MAXIMUM', sepw.outputs['Z'], 0.0, True))
sadd = wn('ShaderNodeMix', data_type='RGBA', blend_type='ADD'); sadd.inputs[0].default_value = 1.0
nt.links.new(cmix.outputs[2], sadd.inputs[6])
sm = wn('ShaderNodeVectorMath', operation='SCALE'); sm.inputs[0].default_value = (1, 1, 1); nt.links.new(star, sm.inputs['Scale'])
nt.links.new(sm.outputs[0], sadd.inputs[7])
# moon
dm = wn('ShaderNodeVectorMath', operation='DOT_PRODUCT'); nt.links.new(nrm.outputs[0], dm.inputs[0]); nt.links.new(cmb2.outputs[0], dm.inputs[1])
mr = wn('ShaderNodeMapRange'); mr.inputs[1].default_value = .9990; mr.inputs[2].default_value = .9994; nt.links.new(dm.outputs['Value'], mr.inputs[0])
mm = wn('ShaderNodeVectorMath', operation='SCALE'); mm.inputs[0].default_value = (1.0, .97, .88); nt.links.new(M2('MULTIPLY', mr.outputs[0], M2('MULTIPLY', night.outputs[0], 14.0)), mm.inputs['Scale'])
madd = wn('ShaderNodeMix', data_type='RGBA', blend_type='ADD'); madd.inputs[0].default_value = 1.0
nt.links.new(sadd.outputs[2], madd.inputs[6]); nt.links.new(mm.outputs[0], madd.inputs[7])
nt.links.new(madd.outputs[2], bgn.inputs['Color']); nt.links.new(strg.outputs[0], bgn.inputs['Strength'])
nt.links.new(bgn.outputs[0], wout.inputs[0])

def sdirv(az, el):
    a, e = math.radians(az), math.radians(el)
    return (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))

SKY = [  # horizon, zenith, sun(az,el), glow, glowcol, night, strength, moon(az,el)
    dict(hor=(.78, .86, .95), zen=(.20, .42, .85), sun=(-35, 38), glow=2.5, gcol=(1, .93, .8), night=0, st=1.0, moon=(0, -30)),
    dict(hor=(.72, .84, .96), zen=(.14, .36, .82), sun=(160, 55), glow=2.5, gcol=(1, .96, .88), night=0, st=1.1, moon=(0, -30)),
    dict(hor=(1.0, .50, .22), zen=(.10, .13, .36), sun=(70, 3), glow=6.0, gcol=(1, .45, .12), night=0, st=1.0, moon=(0, -30)),
    dict(hor=(.035, .055, .12), zen=(.004, .008, .03), sun=(0, -40), glow=0.0, gcol=(0, 0, 0), night=1, st=1.0, moon=(-150, 38)),
    dict(hor=(1.0, .62, .55), zen=(.22, .32, .6), sun=(40, 4), glow=6.0, gcol=(1, .62, .3), night=0, st=1.0, moon=(0, -30)),
]
def keyed(node_out, vals, idx=None):
    pass
for k in range(5):
    f = 1 + k * SEG; s = SKY[k]
    hor.outputs[0].default_value = (*s['hor'], 1); hor.outputs[0].keyframe_insert('default_value', frame=f)
    zen.outputs[0].default_value = (*s['zen'], 1); zen.outputs[0].keyframe_insert('default_value', frame=f)
    gcol.outputs[0].default_value = (*s['gcol'], 1); gcol.outputs[0].keyframe_insert('default_value', frame=f)
    v = sdirv(*s['sun']); m_ = sdirv(*s['moon'])
    for i in range(3):
        sdir[i].outputs[0].default_value = v[i]; sdir[i].outputs[0].keyframe_insert('default_value', frame=f)
        mdir[i].outputs[0].default_value = m_[i]; mdir[i].outputs[0].keyframe_insert('default_value', frame=f)
    for nd, val in ((gl, s['glow']), (night, s['night']), (strg, s['st'])):
        nd.outputs[0].default_value = val; nd.outputs[0].keyframe_insert('default_value', frame=f)
set_const_all(wd.node_tree)
exec(open('/home/claude/blend/hdri.py').read())

# ================= LIGHTS =================
def sun_lamp(name, az, el, energy, color, k, fill=False):
    o = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN')); sc.collection.objects.link(o)
    d = Vector(sdirv(az, el))
    o.rotation_euler = Vector((0, 0, -1)).rotation_difference(-d).to_euler()
    o.data.energy = energy; o.data.color = color; o.data.angle = math.radians(2.5 if not fill else 20)
    for kk in range(5):
        o.hide_render = (kk != k); o.keyframe_insert('hide_render', frame=1 + kk * SEG)
    set_const_all(o); return o
sun_lamp("sun_S1", -35, 38, 4.5, (1, .95, .88), 0); sun_lamp("sun_S2", 160, 55, 5.0, (1, .97, .92), 1)
sun_lamp("sun_S3", 70, 3, 5.5, (1, .52, .2), 2); sun_lamp("fill_S3", -90, 30, 0.9, (.6, .7, 1), 2, True)
sun_lamp("moon_S4", -150, 38, 0.45, (.55, .68, 1), 3); sun_lamp("fill_S4", 10, 25, .25, (.6, .7, 1), 3, True)
sun_lamp("sun_S5", 40, 4, 4.8, (1, .7, .45), 4); sun_lamp("fill_S5", -120, 30, .8, (.7, .78, 1), 4, True)
sun_lamp("fill_S1", 150, 25, .8, (.8, .88, 1), 0, True); sun_lamp("fill_S2", 20, 25, .6, (.8, .88, 1), 1, True)

# ================= SCENES =================
def S(k): return BASE[k]
HZ = [((.30, .10, .36), .0011), ((.05, .07, .16), .0009), ((.55, .2, .35), .0011), ((.03, .05, .12), .0009), ((.5, .22, .4), .0008)]

# ---- S1 station ----
b = S(0); c = CC["S1_Station"]
gm = gmat("g1", (.07, .07, .09), (.13, .13, .16), HZ[0], scale=.2, rough=.22, tex="concrete_wall_009", tsize=3.0)
h1 = flat_corridor(lambda x, y: -1.2 + .0 * x, half=13, blend=4, zc=-.5)
terrain("terr1", b - 300, b + 700, -500, 500, 20, lambda x, y: -1.2 if abs(y) > 17 else -.5, gm, c)
track(b - 200, b + 520, c, deck=False)
station(c, b, HZ[0])
tunnel(b + 420, 1, c, apply_haze(ground_mat("hill1", (.16, .27, .10), (.24, .34, .14), scale=.15, tex="rocky_terrain_02", tsize=14.0), *HZ[0]), hill_h=24)
city(c, b, 140, (b - 400, b + 800), (45, 520), 11, 25, 140, HZ[0], -1.2, lambda x, y: False)
city(c, b, 40, (b - 400, b + 800), (-420, -60), 12, 20, 90, HZ[0], -1.2, lambda x, y: False)
mountains("far1", b, 1300, 3600, 60, 520, apply_haze(ground_mat("mt1", (.12, .26, .12), (.22, .36, .18), scale=.002), (.72, .8, .9), .0004), c, 5, rise=1.0, base=-8)

# ---- S2 Taipei viaduct ----
b = S(1); c = CC["S2_Taipei"]
gm2 = gmat("g2", (.2, .2, .2), (.3, .3, .29), HZ[1], scale=.4)
terrain("terr2", b - 300, b + 800, -600, 700, 25, lambda x, y: -14.0, gm2, c)
track(b - 150, b + 560, c, deck=True)
hm2 = apply_haze(ground_mat("hill2", (.13, .27, .10), (.20, .35, .13), scale=.12, tex="rocky_terrain_02", tsize=14.0), *HZ[1])
tunnel(b, -1, c, hm2, hill_h=30)
tunnel(b + L_OPEN, 1, c, hm2, hill_h=30)
for o in c.objects:
    if o.name.startswith("hill"):
        o.data.transform(Matrix.Translation((0, 0, 0)))
taipei101(c, b + 130, 720, -14)
city(c, b, 380, (b - 500, b + 900), (60, 950), 21, 30, 200, HZ[1], -14, lambda x, y: (abs(x - (b + 130)) < 110 and abs(y - 720) < 110), near_y=420)
city(c, b, 120, (b - 500, b + 900), (-700, -260), 22, 25, 110, HZ[1], -14, lambda x, y: False)
mountains("far2", b, 1500, 4200, 70, 650, apply_haze(ground_mat("mt2", (.1, .22, .1), (.2, .34, .17), scale=.002), (.74, .84, .94), .0003), c, 8, base=-8)

# ---- S3 Alishan ----
b = S(2); c = CC["S3_Alishan"]
def hf3(x, y):
    ay = abs(y); n = float(ridged(np.array([x * .01]), np.array([y * .01]), 3, 1.0, 1.0)[0])
    return -1.0 + 2.0 * n + max(0.0, ay - 125) * (.5 + .1 * n)
hf3c = flat_corridor(hf3, half=13, blend=20, zc=-.6)
gm3 = gmat("g3", (.08, .17, .06), (.14, .24, .08), HZ[2], scale=.25, rock=(.14, .11, .09), tex="rocky_terrain_02", tsize=7.0)
terrain("terr3", b - 250, b + 700, -420, 420, 7, hf3c, gm3, c)
track(b - 100, b + 560, c, deck=False)
hm3 = apply_haze(ground_mat("hill3", (.07, .16, .05), (.12, .22, .08), scale=.12, tex="rocky_terrain_02", tsize=14.0), *HZ[2])
tunnel(b, -1, c, hm3, hill_h=34); tunnel(b + L_OPEN, 1, c, hm3, hill_h=34)
trm = apply_haze(mat("tree3", (.03, .09, .04), .9), *HZ[2])
cedar = tree_mesh("cedar3", 'cedar'); cedar.materials.append(trm)
con = tree_mesh("con3", 'conifer'); con.materials.append(trm)
for me_, n_ in ((cedar, 420), (con, 520)):
    scatter_objs(c, me_, n_, (b - 220, b + 640, -400, 400), hf3c, lambda x, y: abs(y) < 11 or (-40 < x - b < 60 and abs(y) < 90) or (L_OPEN - 60 < x - b < L_OPEN + 60 and abs(y) < 90) or (-20 < x - b < 300 and -150 < y < -14), 31 + n_, (1.0, 1.7) if me_ is cedar else (.9, 1.5))
mountains("far3", b, 700, 3400, 55, 760, apply_haze(ground_mat("mt3", (.05, .11, .06), (.1, .17, .08), scale=.002), (.95, .55, .35), .0006), c, 14, rise=1.15, base=-20)
cl = cloud_mat("cloud3", (1.0, .62, .4), dens=.75)
for zz, col_ in ((120, (1.0, .6, .4)), (210, (1.0, .72, .55))):
    pl = box("cloud", (6000, 2800, .5), (b + 400, 2200, zz), cloud_mat(f"cloud3_{zz}", col_, dens=.8, scale=.0016), coll=c)

# ---- S4 Sun Moon Lake ----
b = S(3); c = CC["S4_SunMoonLake"]
def hf4(x, y): return -1.2 + max(0, (-y - 30)) * .006 + 1.5 * float(ridged(np.array([x * .01]), np.array([y * .01]), 4, 1.0, 1.0)[0]) if y < 26 else -3.8
gm4 = gmat("g4", (.035, .05, .035), (.06, .08, .05), HZ[3], scale=.25, tex="forest_ground_06", tsize=4.0)
hf4c = flat_corridor(hf4, half=13, blend=6, zc=-.6)
def hf4g(x, y):
    u = (x - (b + 60)) / 185.0
    sx = max(0.0, min(1.0, min(u, 1 - u) * 7)); sy = max(0.0, min(1.0, (48 - abs(y)) / 14))
    sx = sx * sx * (3 - 2 * sx); sy = sy * sy * (3 - 2 * sy)
    return hf4c(x, y) - 20 * sx * sy
terrain("terr4", b - 250, b + 700, -450, 40, 7, hf4g, gm4, c)
track(b - 100, b + 58, c, deck=False); track(b + 58, b + 247, c, deck=True); track(b + 247, b + 560, c, deck=False)
hm4 = apply_haze(ground_mat("hill4", (.03, .06, .035), (.06, .1, .05), scale=.12, tex="rocky_terrain_02", tsize=14.0), *HZ[3])
tunnel(b, -1, c, hm4, hill_h=30); tunnel(b + L_OPEN, 1, c, hm4, hill_h=30)
sea4 = box("lake", (7000, 4000, .3), (b + 400, 2050, -3.0), apply_haze(sea_mat("lake4", (.01, .02, .05), (.02, .05, .1), .06), (.03, .05, .1), .0004), coll=c)
def pen(x, y): return 78 * math.exp(-(((x - (b + 170)) / 170) ** 2 + ((y - 400) / 170) ** 2)) - 3.6
pm4 = apply_haze(ground_mat("pen4", (.03, .06, .035), (.07, .11, .05), scale=.05), *HZ[3])
terrain("pen", b - 60, b + 400, 200, 600, 8, pen, pm4, c)
pagoda(c, b + 170, 400, 70)
roundm = tree_mesh("round4", 'round'); roundm.materials.append(apply_haze(mat("tree4", (.02, .06, .03), .9), *HZ[3]))
scatter_objs(c, roundm, 160, (b + 20, b + 340, 260, 540), pen, lambda x, y: ((x - b - 170) ** 2 + (y - 400) ** 2) < 26 ** 2 or pen(x, y) < 0, 41, (1.3, 2.4))
con4 = tree_mesh("con4", 'conifer'); con4.materials.append(apply_haze(mat("tree4c", (.02, .05, .03), .9), *HZ[3]))
scatter_objs(c, con4, 260, (b - 200, b + 640, -300, -16), hf4c, lambda x, y: abs(y) < 16 or (b + 40 < x < b + 270 and abs(y) < 52), 43, (.9, 1.5))
mountains("far4", b, 1100, 3600, 55, 620, apply_haze(ground_mat("mt4", (.02, .045, .03), (.045, .08, .05), scale=.002), (.03, .05, .1), .0005), c, 17, base=-4)
mountains("far4b", b, 1100, 3600, 55, 620, apply_haze(ground_mat("mt4b", (.02, .045, .03), (.045, .08, .05), scale=.002), (.03, .05, .1), .0005), c, 18, base=-4).scale = (1, -1, 1)

# ---- S5 Kenting ----
b = S(4); c = CC["S5_Kenting"]
def hf5(x, y):
    if y > 14: return -4.0 - (y - 14) * .02 if y > 38 else -1.0 - (y - 14) * .12
    return -1.0 + 1.2 * float(ridged(np.array([x * .01]), np.array([y * .01]), 5, 1.0, 1.0)[0]) + max(0, -y - 40) * .02
hf5c = flat_corridor(hf5, half=13, blend=6, zc=-.6)
gm5 = gmat("g5", (.22, .27, .1), (.3, .34, .14), HZ[4], scale=.3, tex="grass_ground", tsize=3.0)
terrain("terr5", b - 250, b + 700, -450, 40, 7, hf5c, gm5, c)
sand = gmat("sand5", (.7, .6, .45), (.78, .68, .52), HZ[4], scale=.4)
terrain("sand", b - 250, b + 700, 8, 44, 6, lambda x, y: -.9 - max(0, y - 10) * .09 + .15 * math.sin(x * .08), sand, c)
track(b - 100, b + 560, c, deck=False)
hm5 = apply_haze(ground_mat("hill5", (.14, .26, .08), (.2, .33, .1), scale=.12, tex="rocky_terrain_02", tsize=14.0), *HZ[4])
tunnel(b, -1, c, hm5, hill_h=28)
sea5 = box("sea", (9000, 4000, .3), (b + 400, 2080, -4.0), apply_haze(sea_mat("sea5", (.03, .12, .2), (.05, .2, .3), .1), (.95, .7, .62), .0003), coll=c)
def head5(x, y): return 16 * math.exp(-(((x - (b + 210)) / 60) ** 2 + ((y - 150) / 60) ** 2)) - 3.0
terrain("head", b + 90, b + 340, 60, 240, 6, head5, gmat("g5h", (.16, .26, .09), (.24, .33, .12), HZ[4], scale=.15), c)
lighthouse(c, b + 210, 150, 12.5)
pm = palm_mesh(); pm.materials.append(apply_haze(mat("palm", (.06, .2, .05), .8), *HZ[4]))
scatter_objs(c, pm, 40, (b - 60, b + 520, -60, -9), hf5c, lambda x, y: (b + 15 < x < b + 320 and y > -48), 51, (.9, 1.3))
scatter_objs(c, pm, 22, (b + 60, b + 520, 14, 30), lambda x, y: -.9, lambda x, y: False, 52, (.8, 1.1))
rockm = tree_mesh("rock5", 'round'); rockm.materials.append(apply_haze(mat("rock5", (.17, .14, .12), .9), *HZ[4]))
scatter_objs(c, rockm, 50, (b - 100, b + 560, 20, 50), lambda x, y: -2.0, lambda x, y: False, 53, (.5, 1.4))
mountains("far5", b, -3800, -700, 55, 520, apply_haze(ground_mat("mt5", (.1, .22, .08), (.2, .32, .12), scale=.002), (.95, .7, .62), .0004), c, 23, base=-20).scale = (1, 1, 1)

# ================= CAMERAS =================
def new_cam(name, loc, lens, k, target=None, parent=None, rot=None, keys=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36
    cd.clip_end = 5000; cd.clip_start = .3
    o = bpy.data.objects.new(name, cd); CC["Cameras"].objects.link(o)
    o.location = loc
    if parent is not None: o.parent = parent
    if target is not None:
        tc = o.constraints.new('TRACK_TO'); tc.target = target; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    if rot is not None: o.rotation_euler = rot
    return o

shots = []   # (frame, camera)
def shot(k, t0, cam):
    shots.append((fr(k, t0), cam))

LM = {1: ((130, 720, 230), .16), 2: ((150, 120, 40), .0), 3: ((170, 400, 60), .22), 4: ((210, 150, 18), .5)}
comp = {}
for kk, ((lx, ly, lz), a_) in LM.items():
    e = bpy.data.objects.new(f"comp_S{kk+1}", None); CC["Cameras"].objects.link(e)
    for f_ in range(SEG):
        tt = f_ / FPS; mx_ = train_x(kk, tt) - TL * .45
        e.location = (mx_ * (1 - a_) + (S(kk) + lx) * a_ * 1.0 + 0 * mx_, ly * a_, 2.2 * (1 - a_) + lz * a_)
        # keep x tied to the train but pulled toward the landmark by a_ in x only for the landmark's own x offset
        e.location[0] = mx_ + (S(kk) + lx - mx_) * a_
        e.keyframe_insert('location', frame=1 + kk * SEG + f_)
    for fc in fcs(e):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    comp[kk] = e
# S1
b = S(0)
a1 = new_cam("S1_A", (b + 312, -4.6, 2.2), 30, 0, rot=(math.radians(88.5), 0, math.radians(95)))
b1 = new_cam("S1_B", (b + 200, 38, 5.0), 30, 0, target=mid_e)
c1 = new_cam("S1_C", (-46, 2.2, 7.5), 28, 0, target=ahead_e, parent=root)
shot(0, 0.0, a1); shot(0, 2.0, b1); shot(0, 4.2, c1)
# S2..S5
CAMB = {1: ((160, -125, 11), 36), 2: ((150, -80, 7), 38), 3: ((170, -68, 5), 36), 4: ((170, 60, 9), 34)}
for k in range(1, 5):
    b = S(k)
    a = new_cam(f"S{k+1}_A", (b + 58, -3.2, 2.6 if k == 4 else 1.3), 22, k, rot=(math.radians(88.5), 0, math.radians(92)))
    (loc, lens) = CAMB[k]
    bb = new_cam(f"S{k+1}_B", (b + loc[0], loc[1], loc[2]), lens, k, target=(mid_e if k == 4 else comp.get(k, mid_e)))
    cc = new_cam(f"S{k+1}_C", (-46, 2.2, 7.5), 28, k, target=ahead_e, parent=root)
    if k == 4:
        dd = new_cam("S5_D", (b + 264, -4.6, 2.6), 26, k, rot=(math.radians(88.5), 0, math.radians(95)))
        shot(k, 0.0, a); shot(k, 1.6, bb); shot(k, 2.8, cc); shot(k, 4.2, dd)
    else:
        shot(k, 0.0, a); shot(k, 1.6, bb); shot(k, 4.2, cc)
for f, cam in shots:
    mk = sc.timeline_markers.new(cam.name, frame=f); mk.camera = cam
sc.camera = shots[0][1]

# ================= FX =================
exec(open('/home/claude/blend/fx.py').read())
exec(open('/home/claude/blend/polish.py').read())
exec(open('/home/claude/blend/futuristic.py').read())
exec(open('/home/claude/blend/cyberpunk.py').read())
exec(open('/home/claude/blend/detail.py').read())
exec(open('/home/claude/blend/smooth.py').read())
exec(open('/home/claude/blend/v8b.py').read())
exec(open('/home/claude/blend/v10.py').read())
exec(open('/home/claude/blend/v11.py').read())
exec(open('/home/claude/blend/v12.py').read())
exec(open('/home/claude/blend/v13.py').read())

exec(open('/home/claude/blend/render_cfg.py').read())
sc.render.filepath = "//N700S_taiwan_clean.mp4"
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/blend/N700S_taiwan.blend')
print("SAVED")
