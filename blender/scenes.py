from lib import *
from world import *
import numpy as np

L_OPEN = 300.0           # distance between exit portal and entrance portal (S2..S5)
BASE = [0, 12000, 24000, 36000, 48000]

# ---------- haze ----------
HAZE_K = 0.45
def apply_haze(m, color, k):
    k = k * HAZE_K
    nt = m.node_tree
    out = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputMaterial'][0]
    link = out.inputs['Surface'].links[0]
    src = link.from_socket
    em = N(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = 1.0
    tc = N(nt, 'ShaderNodeTexCoord'); ln = N(nt, 'ShaderNodeVectorMath', operation='LENGTH')
    nt.links.new(tc.outputs['Camera'], ln.inputs[0])
    mu = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); mu.inputs[1].default_value = -k
    nt.links.new(ln.outputs['Value'], mu.inputs[0])
    ex = N(nt, 'ShaderNodeMath', operation='EXPONENT'); nt.links.new(mu.outputs[0], ex.inputs[0])
    inv = N(nt, 'ShaderNodeMath', operation='SUBTRACT'); inv.inputs[0].default_value = 1.0; nt.links.new(ex.outputs[0], inv.inputs[1])
    mx = N(nt, 'ShaderNodeMixShader'); nt.links.new(inv.outputs[0], mx.inputs[0])
    nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m

def gmat(name, c1, c2, haze, **kw):
    m = ground_mat(name, c1, c2, **kw)
    return apply_haze(m, haze[0], haze[1]) if haze else m

def ridged(x, y, seed, amp, f0):
    rng = np.random.RandomState(seed)
    h = np.zeros_like(x, dtype=float); f = f0; a = amp
    for i in range(6):
        p1, p2, p3 = rng.uniform(0, 6.28, 3)
        n = np.sin(x * f + p1 + np.sin(y * f * .7 + p2)) * np.sin(y * f * 1.1 + p3 + np.sin(x * f * .6))
        h += (1 - np.abs(n)) ** 2 * a
        f *= 2.05; a *= .48
    return h

def mountains(name, bx, y0, y1, step, amp, m, coll, seed, rise=1.0, x_lo=-1800, x_hi=2300, base=-6.0, sign=1):
    xs = np.arange(bx + x_lo, bx + x_hi, step); ys = np.arange(y0, y1, step)
    X, Y = np.meshgrid(xs, ys)
    t = np.clip(np.abs(Y) / max(abs(y1), 1), 0, 1)
    H = base + ridged(X * .0011, Y * .0011, seed, amp, 1.0) * (.15 + t ** 1.2 * rise)
    nx = len(xs); ny = len(ys)
    verts = [(float(X[j, i]), float(Y[j, i]), float(H[j, i])) for j in range(ny) for i in range(nx)]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    return from_data(name, verts, faces, [m], None, True, coll)

def scatter_objs(coll, me, n, region, hf, avoid, seed, scale=(.8, 1.4)):
    rng = random.Random(seed); x0, x1, y0, y1 = region; c = 0; tr = 0
    while c < n and tr < n * 8:
        tr += 1
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1)
        if avoid(x, y): continue
        o = bpy.data.objects.new(me.name, me); coll.objects.link(o)
        s = rng.uniform(*scale)
        o.location = (x, y, hf(x, y) - .4); o.scale = (s, s, s * rng.uniform(.9, 1.35)); o.rotation_euler[2] = rng.uniform(0, 6.28); c += 1

def sea_mat(name, deep, shallow, rough=.12):
    def b(nt, bsdf):
        tc = N(nt, 'ShaderNodeTexCoord')
        no = N(nt, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .09; no.inputs['Detail'].default_value = 4
        nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
        bp = N(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .25
        nt.links.new(no.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
        bsdf.inputs['Base Color'].default_value = (*deep, 1); bsdf.inputs['Roughness'].default_value = rough
        bsdf.inputs['Metallic'].default_value = 0.0
        if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value = 1.0
    return node_mat(name, b)

def cloud_mat(name, color, dens=.55, scale=.0025):
    def b(nt, bsdf):
        for n in list(nt.nodes):
            if n.bl_idname != 'ShaderNodeOutputMaterial': nt.nodes.remove(n)
        out = [n for n in nt.nodes if n.bl_idname == 'ShaderNodeOutputMaterial'][0]
        tc = N(nt, 'ShaderNodeTexCoord'); no = N(nt, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale * 100
        no.inputs['Detail'].default_value = 7; no.inputs['Roughness'].default_value = .65
        nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
        mr = N(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = .38; mr.inputs[2].default_value = .72
        nt.links.new(no.outputs['Fac'], mr.inputs[0])
        e = N(nt, 'ShaderNodeEmission'); e.inputs['Color'].default_value = (*color, 1)
        tr = N(nt, 'ShaderNodeBsdfTransparent')
        mx = N(nt, 'ShaderNodeMixShader')
        mu = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); mu.inputs[1].default_value = dens
        nt.links.new(mr.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m = node_mat(name, b)
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

# ---------- landmarks ----------
def taipei101(coll, x, y, ground=-14):
    glass = mat("t101_glass", (.10, .33, .30), .12, .6, coat=.5)
    gold = mat("t101_gold", (.85, .62, .15), .3, 1.0)
    dark = mat("t101_dark", (.03, .07, .08), .3, .5)
    def frustum(name, zb, h, wb, wt, m):
        v = [(-wb, -wb, zb), (wb, -wb, zb), (wb, wb, zb), (-wb, wb, zb), (-wt, -wt, zb + h), (wt, -wt, zb + h), (wt, wt, zb + h), (-wt, wt, zb + h)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        o = from_data(name, v, f, [m], None, False, coll); o.location = (x, y, 0); return o
    frustum("t101_podium", ground, 60 - ground, 55, 50, dark)
    z = 60.0
    for i in range(8):
        frustum(f"t101_seg{i}", z, 38, 20, 25, glass); frustum(f"t101_belt{i}", z + 38, 4, 25.5, 25.5, gold); z += 42
    frustum("t101_neck", z, 20, 18, 14, glass); z += 20
    for k, (w, h) in enumerate(((13, 14), (10, 14), (7, 12))):
        frustum(f"t101_cap{k}", z, h, w, w * .8, gold if k % 2 else glass); z += h
    cy = cyl("t101_spire", 1.6, 70, (x, y, z + 35), gold, coll=coll, r2=.3)
    return z + 70

def station(coll, bx, haze):
    plat = mat("platform", (.62, .62, .6), .7)
    line = mat("yline", (.9, .75, .05), .6)
    steel = mat("canopy_steel", (.8, .82, .85), .45, .6)
    glass = mat("canopy_glass", (.35, .5, .6), .1, .0)
    box("platform", (260, 14, 1.25), (bx + 140, -9.0, .625 - .0), plat, coll=coll)
    box("pl_line", (260, .35, .02), (bx + 140, -2.4, 1.26), line, coll=coll)
    box("pl_line2", (260, 2.2, .018), (bx + 140, -3.6, 1.265), mat("tactile", (.85, .85, .35), .8), coll=coll)
    col = box("col", (.8, .8, 8.5), (bx + 20, -11.5, 4.5), steel, coll=coll)
    md = col.modifiers.new("a", 'ARRAY'); md.count = 14; md.use_relative_offset = False; md.use_constant_offset = True; md.constant_offset_displace = (20, 0, 0)
    box("roof", (260, 17, .45), (bx + 140, -9.0, 9.0), steel, coll=coll, rot=(math.radians(-3), 0, 0))
    box("roof_glass", (260, 3, .15), (bx + 140, -5.5, 9.35), glass, coll=coll)
    box("station_bldg", (260, 24, 22), (bx + 140, -30, 11), mat("stn_wall", (.75, .78, .8), .35, .3), coll=coll)
    box("stn_glass", (258, .3, 12), (bx + 140, -17.9, 8.0), mat("stn_glass", (.1, .2, .3), .05, .1), coll=coll)
    sign = box("sign", (6, .25, 1.4), (bx + 60, -4.5, 5.6), emission_mat("sign_em", (.1, .5, 1.0), 4.0), coll=coll)
    md = sign.modifiers.new("a", 'ARRAY'); md.count = 6; md.use_relative_offset = False; md.use_constant_offset = True; md.constant_offset_displace = (36, 0, 0)

CYBER = True
NEONS = [(1.0, .08, .6), (.05, .9, 1.0), (1.0, .45, .08), (.55, .15, 1.0), (.1, 1.0, .45)]
def city(coll, bx, n, xr, yr, seed, hmin, hmax, haze, ground, avoid, near_y=0):
    rng = random.Random(seed)
    if CYBER:
        palette = [((.035, .04, .055), (1.0, .15, .65)), ((.04, .045, .06), (.1, .85, 1.0)), ((.03, .035, .05), (1.0, .55, .2)), ((.045, .04, .065), (.6, .25, 1.0))]
    else:
        palette = [((.75, .77, .8), (.1, .17, .24)), ((.62, .6, .55), (.13, .2, .26)), ((.8, .75, .68), (.1, .16, .22)), ((.55, .62, .66), (.08, .14, .2))]
    mats = []
    for i, (t, w) in enumerate(palette):
        m = building_mat(f"bldg{seed}_{i}", t, w, glow=(.6 if CYBER else 0.0), pitch_z=rng.choice([3.4, 3.8]), pitch_h=rng.choice([3, 3.5]))
        mats.append(apply_haze(m, haze[0], haze[1]) if haze else m)
    ROOFM = mat('roof_metal', (.05, .055, .07), .35, .85)
    BEACON = emission_mat('beacon_red', (1.0, .08, .08), 12.0)
    nm = [emission_mat(f"neon_sign{i}", c_, 5.0) for i, c_ in enumerate(NEONS)]
    for i in range(n):
        x = rng.uniform(*xr); y = rng.uniform(*yr)
        if avoid(x, y): continue
        w = rng.uniform(14, 40); d = rng.uniform(14, 36); h = rng.uniform(hmin, hmax) * (0.3 if abs(y) < near_y else 1.0)
        b = box("bldg", (w, d, h + 20), (x, y, ground + h / 2 - 10), rng.choice(mats), coll=coll)
        if CYBER:
            fy = y - math.copysign(d / 2 + .15, y)      # facade facing the track
            top = ground + h
            r_ = rng.random()
            if r_ < .75:
                sw = rng.uniform(2.5, 6.0); sh = rng.uniform(10, min(60, max(12, h * .7)))
                box("neon_v", (sw, .3, sh), (x + rng.uniform(-w / 3, w / 3), fy, top - sh / 2 - rng.uniform(2, 12)), rng.choice(nm), coll=coll)
            if rng.random() < .6:
                cc_ = rng.choice(nm)
                for zz in (top - 2, top - 14):
                    box("neon_h", (w * .95, .3, .7), (x, fy, zz), cc_, coll=coll)
            if rng.random() < .35:
                sw = rng.uniform(10, 18)
                box("neon_board", (sw, .3, sw * .5), (x, fy, top * .55), rng.choice(nm), coll=coll)
            # architectural detail: setback tier, rooftop gear, antenna + beacon, corner pillars
            th = rng.uniform(5, max(6, h * .16)); tw, td = w * rng.uniform(.5, .72), d * rng.uniform(.5, .72)
            tm = rng.choice(mats)
            box("bldg_tier", (tw, td, th), (x + rng.uniform(-w * .1, w * .1), y, top + th / 2), tm, coll=coll)
            for _ in range(rng.randint(1, 3)):
                box("roof_unit", (rng.uniform(2, 4), rng.uniform(2, 4), rng.uniform(1.2, 2.5)), (x + rng.uniform(-w / 3, w / 3), y + rng.uniform(-d / 3, d / 3), top + th + .6), ROOFM, coll=coll)
            if rng.random() < .7:
                ah = rng.uniform(8, 22)
                cyl("antenna", .22, ah, (x, y, top + th + ah / 2), ROOFM, coll=coll, seg=8)
                box("beacon", (.7, .7, .7), (x, y, top + th + ah + .35), BEACON, coll=coll)
            for sx in (-1, 1):
                box("corner_pillar", (1.3, 1.3, h + 22), (x + sx * w / 2, fy + math.copysign(.35, y), ground + h / 2 - 10 + 1), ROOFM, coll=coll)

def pagoda(coll, x, y, z0):
    wall = mat("pag_wall", (.78, .55, .35), .6); roof = mat("pag_roof", (.75, .5, .15), .4, .3)
    lit = emission_mat("pag_lit", (1.0, .62, .25), 3.0)
    w = 7.0; z = z0
    for i in range(7):
        h = 7.2; ww = w * (1 - i * .09)
        c = cyl(f"pag_w{i}", ww, h, (x, y, z + h / 2), wall, coll=coll, seg=8, rot=(0, 0, math.pi / 8))
        r = cyl(f"pag_r{i}", ww * 1.55, 1.6, (x, y, z + h + .4), roof, coll=coll, seg=8, r2=ww * .75, rot=(0, 0, math.pi / 8))
        e = cyl(f"pag_e{i}", ww * 1.6, .35, (x, y, z + h - .1), lit, coll=coll, seg=8, rot=(0, 0, math.pi / 8))
        z += h + 1.0
    cyl("pag_top", .35, 9, (x, y, z + 4), roof, coll=coll)
    # lit steps / base
    cyl("pag_base", 12, 3, (x, y, z0 - 1.2), mat("pag_base", (.6, .6, .58), .8), coll=coll, seg=8)

def lighthouse(coll, x, y, z0):
    white = mat("lh_white", (.95, .95, .92), .5); blk = mat("lh_black", (.03, .03, .035), .6)
    lamp = emission_mat("lh_lamp", (1.0, .92, .6), 30.0)
    cyl("lh_base", 6.5, 5, (x, y, z0 + 2.5), white, coll=coll, seg=24, r2=5.6)
    cyl("lh_tower", 5.0, 14, (x, y, z0 + 12), white, coll=coll, seg=24, r2=3.6)
    cyl("lh_band", 4.2, 1.6, (x, y, z0 + 13), blk, coll=coll, seg=24, r2=4.1)
    cyl("lh_gallery", 4.8, .6, (x, y, z0 + 19.4), blk, coll=coll, seg=24)
    cyl("lh_lantern", 2.0, 3.2, (x, y, z0 + 21.4), lamp, coll=coll, seg=16)
    cyl("lh_cap", 2.6, 1.6, (x, y, z0 + 23.8), blk, coll=coll, seg=16, r2=.2)

def palm_mesh():
    verts = []; faces = []
    rng = random.Random(3)
    for i in range(14):  # trunk segments
        z = i * .75; r = .22 - i * .005; k = .08 * i * i * .12
        for a in range(6):
            t = 2 * math.pi * a / 6; verts.append((k + r * math.cos(t), r * math.sin(t), z))
    for i in range(13):
        for a in range(6):
            b = a * 1; faces.append((i * 6 + a, i * 6 + (a + 1) % 6, (i + 1) * 6 + (a + 1) % 6, (i + 1) * 6 + a))
    top = (.08 * 13 * 13 * .12, 0, 13 * .75)
    for f in range(9):
        a = 2 * math.pi * f / 9; b0 = len(verts)
        L = 3.4
        for j, (d, dz, w) in enumerate(((0, 0, .1), (.35, .35, .45), (.7, .45, .5), (1.0, .2, .4), (1.2, -.35, .2), (1.3, -1.1, .02))):
            cx = top[0] + math.cos(a) * d * L; cy = math.sin(a) * d * L; cz = top[2] + dz * L * .5
            px, py = -math.sin(a) * w * L * .35, math.cos(a) * w * L * .35
            verts.append((cx + px, cy + py, cz)); verts.append((cx - px, cy - py, cz))
        for j in range(5):
            faces.append((b0 + 2 * j, b0 + 2 * j + 1, b0 + 2 * j + 3, b0 + 2 * j + 2))
    me = bpy.data.meshes.new("palm"); me.from_pydata(verts, [], faces); me.update()
    return me
