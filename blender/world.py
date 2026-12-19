from lib import *

# ---------- procedural materials ----------
def node_mat(name, build):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    build(nt, bsdf)
    return m

def N(nt, t, **k):
    n = nt.nodes.new(t)
    for a, b in k.items(): setattr(n, a, b)
    return n

import os, cv2
TEXD = '/home/claude/tex'
_timg = {}
def _tex(tn):
    if tn not in _timg:
        p = f'{TEXD}/{tn}/textures/{tn}_diff_1k.jpg'
        im = bpy.data.images.load(p); im.pack()
        a = cv2.imread(p).astype('float32') / 255.0
        a = ((a + .055) / 1.055) ** 2.4
        lum = float((a[:, :, 2] * .2126 + a[:, :, 1] * .7152 + a[:, :, 0] * .0722).mean())
        _timg[tn] = (im, lum)
    return _timg[tn]

def tex_detail(nt, tn, tsize):
    """returns scalar socket: texture luminance / its mean (detail around 1.0), two scales to hide tiling"""
    im, lum = _tex(tn)
    tc = N(nt, 'ShaderNodeTexCoord'); tot = None
    for sc_, rot in ((1.0, 0.0), (0.27, .6)):
        mp = N(nt, 'ShaderNodeMapping'); mp.vector_type = 'POINT'
        mp.inputs['Scale'].default_value = (sc_ / tsize,) * 3; mp.inputs['Rotation'].default_value = (0, 0, rot)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        it = N(nt, 'ShaderNodeTexImage'); it.image = im; it.projection = 'BOX'; it.projection_blend = .25
        nt.links.new(mp.outputs[0], it.inputs['Vector'])
        bw = N(nt, 'ShaderNodeRGBToBW'); nt.links.new(it.outputs['Color'], bw.inputs[0])
        dv = N(nt, 'ShaderNodeMath', operation='DIVIDE'); dv.inputs[1].default_value = lum
        nt.links.new(bw.outputs[0], dv.inputs[0])
        if tot is None: tot = dv.outputs[0]
        else:
            m_ = N(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(tot, m_.inputs[0]); nt.links.new(dv.outputs[0], m_.inputs[1]); tot = m_.outputs[0]
    return tot

def ground_mat(name, c1, c2, rough=.95, scale=3.0, rock=None, snow=None, tex=None, tsize=4.0, tpow=1.0):
    def b(nt, bsdf):
        tc = N(nt, 'ShaderNodeTexCoord')
        no = N(nt, 'ShaderNodeTexNoise'); no.inputs['Scale'].default_value = scale; no.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
        cr = N(nt, 'ShaderNodeValToRGB')
        cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
        nt.links.new(no.outputs['Fac'], cr.inputs['Fac'])
        out = cr.outputs['Color']
        # fine detail: speckle colour variation + bump
        n2 = N(nt, 'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = max(scale * 5, 1.0); n2.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
        dk = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
        dk.inputs[0].default_value = 0.85
        nt.links.new(out, dk.inputs[6])
        gr = N(nt, 'ShaderNodeValToRGB'); gr.color_ramp.elements[0].color = (.55, .55, .55, 1); gr.color_ramp.elements[1].color = (1.15, 1.15, 1.15, 1)
        nt.links.new(n2.outputs['Fac'], gr.inputs['Fac']); nt.links.new(gr.outputs['Color'], dk.inputs[7])
        out = dk.outputs[2]
        hsrc = n2.outputs['Fac']
        if tex:
            det = tex_detail(nt, tex, tsize)
            if tpow != 1.0:
                pw = N(nt, 'ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = tpow; nt.links.new(det, pw.inputs[0]); det = pw.outputs[0]
            dm = N(nt, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); dm.inputs[0].default_value = 1.0
            nt.links.new(cr.outputs['Color'], dm.inputs[6]); nt.links.new(det, dm.inputs[7])
            out = dm.outputs[2]; hsrc = det
        bp = N(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = .5 if not tex else .9; bp.inputs['Distance'].default_value = .25
        nt.links.new(hsrc, bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
        if rock:
            geo = N(nt, 'ShaderNodeNewGeometry'); sep = N(nt, 'ShaderNodeSeparateXYZ')
            nt.links.new(geo.outputs['Normal'], sep.inputs[0])
            mr = N(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = .55; mr.inputs[2].default_value = .85
            mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0
            nt.links.new(sep.outputs['Z'], mr.inputs[0])
            mx = N(nt, 'ShaderNodeMix', data_type='RGBA')
            nt.links.new(mr.outputs[0], mx.inputs[0])
            nt.links.new(out, mx.inputs[6]); mx.inputs[7].default_value = (*rock, 1)
            nt.links.new(cr.outputs['Color'], mx.inputs[6])
            out = mx.outputs[2]
        nt.links.new(out, bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = rough
    return node_mat(name, b)

def building_mat(name, tint, win=(.15, .22, .3), glow=0.0, pitch_z=3.6, pitch_h=3.2):
    def b(nt, bsdf):
        tc = N(nt, 'ShaderNodeTexCoord'); sp = N(nt, 'ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Object'], sp.inputs[0])
        def M(op, a, b_=None):
            n = N(nt, 'ShaderNodeMath', operation=op)
            if isinstance(a, (int, float)): n.inputs[0].default_value = a
            else: nt.links.new(a, n.inputs[0])
            if b_ is not None:
                if isinstance(b_, (int, float)): n.inputs[1].default_value = b_
                else: nt.links.new(b_, n.inputs[1])
            return n.outputs[0]
        fz = M('LESS_THAN', M('PINGPONG', sp.outputs['Z'], pitch_z), pitch_z * .6)
        hh = M('ADD', sp.outputs['X'], sp.outputs['Y'])
        fh = M('LESS_THAN', M('PINGPONG', hh, pitch_h), pitch_h * .65)
        w = M('MULTIPLY', fz, fh)
        mx = N(nt, 'ShaderNodeMix', data_type='RGBA')
        if glow:
            # per-window random lit/unlit
            cz_ = M('FLOOR', M('DIVIDE', sp.outputs['Z'], pitch_z)); ch_ = M('FLOOR', M('DIVIDE', hh, pitch_h))
            cv = N(nt, 'ShaderNodeCombineXYZ'); nt.links.new(cz_, cv.inputs['X']); nt.links.new(ch_, cv.inputs['Y'])
            wn_ = N(nt, 'ShaderNodeTexWhiteNoise'); wn_.noise_dimensions = '3D'; nt.links.new(cv.outputs[0], wn_.inputs['Vector'])
            lit = M('GREATER_THAN', wn_.outputs['Value'], .42)
            wl = M('MULTIPLY', w, lit)
            wd = N(nt, 'ShaderNodeMix', data_type='RGBA')
            nt.links.new(wl, wd.inputs[0]); wd.inputs[6].default_value = (.015, .02, .035, 1); wd.inputs[7].default_value = (*win, 1)
            nt.links.new(w, mx.inputs[0]); mx.inputs[6].default_value = (*tint, 1); nt.links.new(wd.outputs[2], mx.inputs[7])
        else:
            nt.links.new(w, mx.inputs[0]); mx.inputs[6].default_value = (*tint, 1); mx.inputs[7].default_value = (*win, 1)
        nt.links.new(mx.outputs[2], bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = .25; bsdf.inputs['Metallic'].default_value = .2
        if glow:
            cv2_ = N(nt, 'ShaderNodeCombineXYZ'); nt.links.new(cz_, cv2_.inputs['X']); nt.links.new(ch_, cv2_.inputs['Y']); cv2_.inputs['Z'].default_value = 7.0
            wn2_ = N(nt, 'ShaderNodeTexWhiteNoise'); wn2_.noise_dimensions = '3D'; nt.links.new(cv2_.outputs[0], wn2_.inputs['Vector'])
            var_ = M('ADD', .35, M('MULTIPLY', wn2_.outputs['Value'], .65))
            blind_ = M('ADD', .55, M('MULTIPLY', M('LESS_THAN', M('PINGPONG', sp.outputs['Z'], pitch_z * .12), pitch_z * .07), .45))
            em = M('MULTIPLY', M('MULTIPLY', wl, glow), M('MULTIPLY', var_, blind_))
            nt.links.new(wd.outputs[2], bsdf.inputs['Emission Color']); nt.links.new(em, bsdf.inputs['Emission Strength'])
    return node_mat(name, b)

# ---------- terrain ----------
def terrain(name, x0, x1, y0, y1, step, hf, m, coll):
    nx = int((x1 - x0) / step) + 1; ny = int((y1 - y0) / step) + 1
    verts = [(x0 + i * step, y0 + j * step, hf(x0 + i * step, y0 + j * step)) for j in range(ny) for i in range(nx)]
    faces = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    return from_data(name, verts, faces, [m], None, True, coll)

def flat_corridor(h, half=7., blend=14., zc=-.5):
    def f(x, y):
        k = smoothstep((abs(y) - half) / blend)
        return zc * (1 - k) + h(x, y) * k
    return f

# ---------- track ----------
def ballast_mat():
    return ground_mat("ballast", (.30, .29, .27), (.46, .44, .41), rough=.95, scale=1.6, tex='stadium_limestone_gravel_floor', tsize=1.6)

def track(x0, x1, coll, deck=False, poles=True, ground_z=-.5):
    L = x1 - x0; cx = (x0 + x1) / 2
    conc = mat("slab", (.5, .5, .52), .8)
    steel = mat("rail", (.55, .55, .58), .3, 1.0)
    bal = ballast_mat()
    wire = mat("wire", (.05, .05, .05), .6)
    for yo in TY:
        box("slab", (L, 3.9, .32), (cx, yo, -.18), conc, coll=coll)
        box("ballast", (L, 4.9, .24), (cx, yo, -.17), bal, coll=coll)
        for sy in (-.7175, .7175): box("rail", (L, .07, .17), (cx, yo + sy, -.085), steel, coll=coll)
        fast = box("fastener", (.22, 1.9, .06), (x0, yo, -.02), mat("fast", (.1, .1, .12), .6), coll=coll)
        md = fast.modifiers.new("a", 'ARRAY'); md.count = int(L / .65); md.use_relative_offset = False
        md.use_constant_offset = True; md.constant_offset_displace = (.65, 0, 0)
        if poles:
            box("contact", (L, .035, .035), (cx, yo, 5.0), wire, coll=coll)
            box("messenger", (L, .03, .03), (cx, yo, 5.75), wire, coll=coll)
            d = box("dropper", (.012, .012, .75), (x0 + 12, yo, 5.38), wire, coll=coll)
            md = d.modifiers.new("a", 'ARRAY'); md.count = int(L / 8) + 1; md.use_relative_offset = False
            md.use_constant_offset = True; md.constant_offset_displace = (8, 0, 0)
    if deck:
        dk = mat("deck", (.55, .55, .56), .85)
        box("deck", (L, 11.2 + 2 * DY, 1.5), (cx, DY, -1.15), dk, coll=coll)
        for sy in (-5.4, 2 * DY + 5.4): box("parapet", (L, .35, 1.1), (cx, sy, .1), dk, coll=coll)
        pil = cyl("pillar", 1.5, 40, (x0 + 15, DY, -21), dk, coll=coll)
        md = pil.modifiers.new("a", 'ARRAY'); md.count = int(L / 30) + 1; md.use_relative_offset = False
        md.use_constant_offset = True; md.constant_offset_displace = (30, 0, 0)
        box("cap", (L, 6 + 2 * DY, 1.2), (cx, DY, -2.2), dk, coll=coll)
    if poles:
        pm = mat("pole", (.35, .37, .4), .5, .8)
        p = box("pole", (.28, .28, 6.6), (x0 + 5, DY / 2, 3.0), pm, coll=coll)
        md = p.modifiers.new("a", 'ARRAY'); md.count = int(L / 50) + 1; md.use_relative_offset = False
        md.use_constant_offset = True; md.constant_offset_displace = (50, 0, 0)
        p2 = box("pole", (.28, .28, 6.6), (x0 + 5, 1.5 * DY, 3.0), pm, coll=coll)
        md = p2.modifiers.new("a", 'ARRAY'); md.count = int(L / 50) + 1; md.use_relative_offset = False
        md.use_constant_offset = True; md.constant_offset_displace = (50, 0, 0)
        for yc in (DY / 4, DY * .75, DY * 1.75):
            a = box("arm", (.18, DY / 2, .18), (x0 + 5, yc, 5.7), pm, coll=coll)
            md = a.modifiers.new("a", 'ARRAY'); md.count = int(L / 50) + 1; md.use_relative_offset = False
            md.use_constant_offset = True; md.constant_offset_displace = (50, 0, 0)

# ---------- tunnel ----------
def tunnel(x_portal, direction, coll, hill_mat, hill_h=26., depth=320., hill_w=70., lining=None, hb=-60.):
    """direction=+1: tunnel body lies at x > x_portal (train enters).  -1: body at x < x_portal (train exits)."""
    d = direction
    lining = lining or mat("lining", (.42, .42, .44), .85)
    conc = mat("portal_conc", (.62, .62, .6), .8)
    # hill
    hv = [(-d * 16, -hill_w, hb), (-d * 16, hill_w, hb), (d * depth, hill_w + 50, hb), (d * depth, -hill_w - 50, hb),
          (-d * 8, -hill_w * .55, hill_h * 1.7), (-d * 8, hill_w * .55, hill_h * 1.7), (d * depth, hill_w * .6 + 40, hill_h * 1.6), (d * depth, -hill_w * .6 - 40, hill_h * 1.6)]
    hf = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    if d < 0: hf = [tuple(reversed(f)) for f in hf]
    hill = from_data("hill", hv, hf, [hill_mat], None, False, coll)
    hill.location = (x_portal, 0, 0)
    ss = hill.modifiers.new("ss", 'SUBSURF'); ss.levels = 3; ss.render_levels = 3
    tex = bpy.data.textures.get("hill_clouds") or bpy.data.textures.new("hill_clouds", 'CLOUDS'); tex.noise_scale = 40
    dp = hill.modifiers.new("dp", 'DISPLACE'); dp.texture = tex; dp.strength = 9; dp.mid_level = .5
    # cutter tube (arched)
    seg = 28; R = 5.4; zc = 2.4
    tv = []; tf = []
    for k in range(2):
        for i in range(seg + 1):
            a = math.pi * i / seg
            tv.append((k * d * (depth + 20) - d * 6 if k == 0 else d * (depth + 20), R * math.cos(a), zc + R * math.sin(a) * 1.0))
    # build as extruded polygon: arch + floor
    prof = [(R * math.cos(math.pi * i / seg), zc + R * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
    prof += [(-R, -1.0), (R, -1.0)]
    n = len(prof)
    v = [(d * (-8), y, z) for (y, z) in prof] + [(d * (depth + 30), y, z) for (y, z) in prof]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [tuple(range(n)), tuple(range(n, 2 * n))]
    cut = from_data("tunnel_cut", v, f, [lining], None, False, coll)
    cut.location = (x_portal, 0, 0)
    bm = hill.modifiers.new("cut", 'BOOLEAN'); bm.operation = 'DIFFERENCE'; bm.object = cut; bm.solver = 'EXACT'
    cut_b = bpy.data.objects.new("tunnel_cut_b", cut.data); coll.objects.link(cut_b); cut_b.location = (x_portal, DY, 0); cut_b.hide_render = True; cut_b.hide_viewport = True
    bmb = hill.modifiers.new("cutb", 'BOOLEAN'); bmb.operation = 'DIFFERENCE'; bmb.object = cut_b; bmb.solver = 'EXACT'
    cut_c = bpy.data.objects.new("tunnel_cut_c", cut.data); coll.objects.link(cut_c); cut_c.location = (x_portal, 2 * DY, 0); cut_c.hide_render = True; cut_c.hide_viewport = True
    bmc = hill.modifiers.new("cutc", 'BOOLEAN'); bmc.operation = 'DIFFERENCE'; bmc.object = cut_c; bmc.solver = 'EXACT'
    cut.hide_render = True; cut.hide_viewport = True
    # portal frame
    fr = []
    outer = [(DY + (9.5 + DY) * math.cos(math.pi * i / seg), zc + 9.5 * math.sin(math.pi * i / seg)) for i in range(seg + 1)] + [(-9.5, -1), (9.5 + 2 * DY, -1)]
    nn = len(outer)
    fv = [(d * -.2, y, z) for (y, z) in outer] + [(d * 2.0, y, z) for (y, z) in outer]
    ff = [(i, (i + 1) % nn, nn + (i + 1) % nn, nn + i) for i in range(nn)] + [tuple(range(nn)), tuple(range(nn, 2 * nn))]
    frame = from_data("portal_frame", fv, ff, [conc], None, False, coll)
    frame.location = (x_portal, 0, 0)
    cut2 = bpy.data.objects.new("cut2", cut.data); coll.objects.link(cut2); cut2.location = (x_portal, 0, 0)
    cut2.hide_render = True; cut2.hide_viewport = True
    bm2 = frame.modifiers.new("cut", 'BOOLEAN'); bm2.operation = 'DIFFERENCE'; bm2.object = cut2; bm2.solver = 'EXACT'
    cut2b = bpy.data.objects.new("cut2b", cut.data); coll.objects.link(cut2b); cut2b.location = (x_portal, DY, 0); cut2b.hide_render = True; cut2b.hide_viewport = True
    bm2b = frame.modifiers.new("cutb", 'BOOLEAN'); bm2b.operation = 'DIFFERENCE'; bm2b.object = cut2b; bm2b.solver = 'EXACT'
    cut2c = bpy.data.objects.new("cut2c", cut.data); coll.objects.link(cut2c); cut2c.location = (x_portal, 2 * DY, 0); cut2c.hide_render = True; cut2c.hide_viewport = True
    bm2c = frame.modifiers.new("cutc", 'BOOLEAN'); bm2c.operation = 'DIFFERENCE'; bm2c.object = cut2c; bm2c.solver = 'EXACT'
    # interior: lining shell + ceiling lights + end wall
    tin = []
    iv = [(d * (-.0), y * .985, z * .985 - .0 + (0 if True else 0)) for (y, z) in prof]
    L = depth
    light = emission_mat("tunnel_light", (1.0, .85, .6), 10.0)
    ls = box("tunnel_lights", (2.2, .25, .08), (x_portal + d * 8, 0, zc + R - .3), light, coll=coll)
    md = ls.modifiers.new("a", 'ARRAY'); md.count = int(L / 9); md.use_relative_offset = False
    md.use_constant_offset = True; md.constant_offset_displace = (d * 9, 0, 0)
    ls2 = box("tunnel_lights", (2.2, .25, .08), (x_portal + d * 8, DY, zc + R - .3), light, coll=coll)
    md = ls2.modifiers.new("a", 'ARRAY'); md.count = int(L / 9); md.use_relative_offset = False
    md.use_constant_offset = True; md.constant_offset_displace = (d * 9, 0, 0)
    ls3 = box("tunnel_lights", (2.2, .25, .08), (x_portal + d * 8, 2 * DY, zc + R - .3), light, coll=coll)
    md = ls3.modifiers.new("a", 'ARRAY'); md.count = int(L / 9); md.use_relative_offset = False
    md.use_constant_offset = True; md.constant_offset_displace = (d * 9, 0, 0)
    for sy_ in (-(R - .15), 2 * DY + (R - .15)):
        sl = box("tunnel_side", (L, .1, .09), (x_portal + d * L / 2, sy_, 1.4), emission_mat("tunnel_cyan", (.1, .6, 1.0), 2.5), coll=coll)
    return hill, frame

# ---------- trees ----------
def tree_mesh(name, kind='conifer'):
    rng = random.Random(hash(name) & 0xffff)
    verts = []; faces = []
    def cone(z0, h, r, seg=11, rot=0.0):
        b = len(verts)
        for i in range(seg):
            a = 2 * math.pi * i / seg + rot; rr = r * rng.uniform(.8, 1.12)
            verts.append((rr * math.cos(a), rr * math.sin(a), z0 + rng.uniform(-.18, .18)))
        verts.append((rng.uniform(-.12, .12), rng.uniform(-.12, .12), z0 + h))
        for i in range(seg): faces.append((b + i, b + (i + 1) % seg, b + seg))
        faces.append(tuple(b + i for i in reversed(range(seg))))
    if kind == 'conifer':
        for k in range(9): cone(1.0 + k * 1.2, 2.8, 2.7 - k * .27, rot=k * .7)
    elif kind == 'cedar':  # tall slender
        for k in range(12): cone(1.6 + k * 2.0, 4.4, 3.3 - k * .25, rot=k * .6)
    elif kind == 'round':
        for k, (zz, rr) in enumerate(((1.8, 2.5), (2.8, 2.2), (3.8, 1.7), (4.6, 1.1))): cone(zz, 2.3, rr, 12, rot=k * .9)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    return me

def scatter_trees(coll, kinds, n, region, hf, avoid, seed, mats, scale=(.8, 1.4)):
    rng = random.Random(seed)
    x0, x1, y0, y1 = region
    trunk = cyl_mesh_cached("trunk")
    placed = 0; tries = 0
    meshes = [(tree_mesh(f"tree_{k}_{seed}", k)) for k in kinds]
    for me in meshes:
        me.materials.append(mats[0])
    while placed < n and tries < n * 6:
        tries += 1
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1)
        if avoid(x, y): continue
        z = hf(x, y)
        me = rng.choice(meshes)
        o = bpy.data.objects.new("tree", me); coll.objects.link(o)
        s = rng.uniform(*scale)
        o.location = (x, y, z - .3); o.scale = (s, s, s * rng.uniform(.9, 1.3)); o.rotation_euler[2] = rng.uniform(0, 6.28)
        placed += 1

_cache = {}
def cyl_mesh_cached(name):
    return None
