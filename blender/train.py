from lib import *

HALF_W = 1.68
Z_BOT, Z_TOP = 0.50, 3.58
LEVELS = [0.5, 0.7, 0.95, 1.5, 1.75, 2.4, 2.8, 3.1, 3.3, 3.43, 3.5, 3.55, 3.58]
# material slots: 0 white 1 blue 2 graphite 3 roof grey 4 windshield
def band_of(zlo, zhi):
    zm = (zlo + zhi) / 2
    if zm < 0.95: return 2
    if zm < 1.5: return 1
    if zm > 3.05: return 3
    return 0

def section_pts(u, S):
    """profile ring at nose parameter u (0 tip .. 1 body). returns list of (y,z)"""
    a = HALF_W * (0.20 + 0.80 * u ** 0.62)
    zt = Z_TOP - (1 - u) ** 1.75 * (Z_TOP - 1.75)
    zb = Z_BOT + (1 - u) ** 2.2 * 0.22
    n = 6.0 - (1 - u) ** 1.1 * 3.4
    zc = (zt + zb) / 2; b = (zt - zb) / 2
    right = []
    for zl in LEVELS:
        t = (zl - Z_BOT) / (Z_TOP - Z_BOT)
        z = zb + t * (zt - zb)
        q = abs((z - zc) / b)
        y = a * max(0.0, 1 - min(q, 1.0) ** n) ** (1 / n) if q < 1 else 0.0
        # ridge on roof (N700S aero-wing line)
        if u < 1 and t > .8:
            z += .1 * math.sin(math.pi * u ** .8) * math.exp(-(y / .55) ** 2) * (t - .8) * 5
        right.append((y, z))
    pts = right + [(-y, z) for (y, z) in reversed(right[:-1])]
    return pts

def loft(name, S_list, nose_len, mats, coll):
    verts = []; faces = []; fmat = []
    rings = []
    for s in S_list:
        u = min(1.0, s / nose_len) if nose_len > 0 else 1.0
        pts = section_pts(u, s)
        rings.append(len(verts))
        for (y, z) in pts: verts.append((-s, y, z))
    npts = len(LEVELS) * 2 - 1
    for r in range(len(S_list) - 1):
        for i in range(npts):
            j = (i + 1) % npts
            a, b = rings[r] + i, rings[r] + j
            c, d = rings[r + 1] + j, rings[r + 1] + i
            faces.append((a, d, c, b))
            if i == npts - 1:  # floor
                fmat.append(2)
            else:
                k = i if i < len(LEVELS) - 1 else (2 * len(LEVELS) - 2 - i - 1)
                k = max(0, min(len(LEVELS) - 2, k))
                m = band_of(LEVELS[k], LEVELS[k + 1])
                sm = (S_list[r] + S_list[r + 1]) / 2
                if sm < nose_len and m == 3: m = 0
                fmat.append(m)
    if nose_len > 0:  # tip cap
        faces.append(tuple(range(rings[0], rings[0] + npts))[::-1]); fmat.append(0)
    return from_data(name, verts, faces, mats, fmat, True, coll)

def axle_mesh():
    verts = []; faces = []
    def add(r, h, c, seg=20):
        base = len(verts)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((c[0] + r * math.cos(a), c[1] - h / 2, c[2] + r * math.sin(a)))
            verts.append((c[0] + r * math.cos(a), c[1] + h / 2, c[2] + r * math.sin(a)))
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((base + 2 * i, base + 2 * i + 1, base + 2 * j + 1, base + 2 * j))
        faces.append(tuple(base + 2 * i for i in reversed(range(seg))))
        faces.append(tuple(base + 2 * i + 1 for i in range(seg)))
    add(.43, .14, (0, .72, 0)); add(.43, .14, (0, -.72, 0)); add(.07, 1.7, (0, 0, 0), 10)
    me = bpy.data.meshes.new("axle"); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    return me

def head_white():
    if "N700_headwhite" in bpy.data.materials: return bpy.data.materials["N700_headwhite"]
    m = bpy.data.materials.new("N700_headwhite"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    def N(t, **k):
        n = nt.nodes.new(t)
        for a, b in k.items(): setattr(n, a, b)
        return n
    out = N('ShaderNodeOutputMaterial')
    mix = N('ShaderNodeMixShader')
    w = N('ShaderNodeBsdfPrincipled'); g = N('ShaderNodeBsdfPrincipled')
    w.inputs["Base Color"].default_value = (.92, .94, .97, 1); w.inputs["Roughness"].default_value = .22
    if "Coat Weight" in w.inputs: w.inputs["Coat Weight"].default_value = .8
    g.inputs["Base Color"].default_value = (.003, .006, .012, 1); g.inputs["Roughness"].default_value = .03
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sp.inputs[0])
    def M(op, a=None, b=None, clamp=False):
        n = N('ShaderNodeMath', operation=op, use_clamp=clamp)
        if a is not None:
            if isinstance(a, (int, float)): n.inputs[0].default_value = a
            else: nt.links.new(a, n.inputs[0])
        if b is not None:
            if isinstance(b, (int, float)): n.inputs[1].default_value = b
            else: nt.links.new(b, n.inputs[1])
        return n.outputs[0]
    s_ = M('MULTIPLY', sp.outputs['X'], -1.0)
    t1 = M('DIVIDE', M('SUBTRACT', s_, 6.3), 2.5)
    t2 = M('DIVIDE', sp.outputs['Y'], 0.95)
    q = M('ADD', M('MULTIPLY', t1, t1), M('MULTIPLY', t2, t2))
    mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = .93; mr.inputs[2].default_value = 1.0
    mr.inputs[3].default_value = 1.0; mr.inputs[4].default_value = 0.0; mr.clamp = True
    nt.links.new(q, mr.inputs[0])
    zmask = M('GREATER_THAN', sp.outputs['Z'], 2.25)
    fac = M('MULTIPLY', mr.outputs[0], zmask)
    nt.links.new(fac, mix.inputs[0])
    nt.links.new(w.outputs[0], mix.inputs[1]); nt.links.new(g.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m

def build_train(coll, n_mid=6):
    M = {
        'white': mat("N700_white", (.92, .94, .97), .22, 0.0, coat=.8),
        'blue': mat("N700_blue", (.015, .09, .36), .28, .1, coat=.6),
        'grey': mat("N700_graphite", (.06, .065, .075), .55, .2),
        'roof': mat("N700_roof", (.55, .57, .6), .45, .3),
        'glass': mat("N700_glass", (.004, .008, .014), .04, .0, spec=1.0),
        'wglass': mat("N700_windshield", (.003, .006, .012), .03, .0, spec=1.0),
        'cyan': emission_mat("N700_cyan", (.1, .75, 1.0), 6.0),
        'head': emission_mat("N700_headlight", (1.0, .95, .85), 60.0),
        'tail': emission_mat("N700_tail", (1.0, .05, .03), 18.0),
        'steel': mat("N700_steel", (.35, .36, .38), .35, 1.0),
        'dark': mat("N700_dark", (.02, .02, .025), .7, .3),
    }
    body_mats = [M['white'], M['blue'], M['grey'], M['roof'], M['wglass']]
    root = bpy.data.objects.new("Train", None); coll.objects.link(root)
    NL = 10.6; HEAD_LEN = 26.2; MID = 25.0; GAP = .45
    # head car loft
    S = [NL * (i / 22) ** 1.15 for i in range(23)] + [HEAD_LEN]
    head = loft("HeadCar", S, NL, [head_white()] + body_mats[1:], coll)
    midm = loft("MidCar", [0, MID], 0, body_mats, coll)
    # window / door detail meshes
    def wnd_obj(n, count, pitch, x0):
        w = box("W", (.74, .05, .66), (0, 0, 0), M['glass'], coll=coll, bevel=.05)
        md = w.modifiers.new("arr", 'ARRAY'); md.count = count; md.relative_offset_displace = (0, 0, 0)
        md.use_constant_offset = True; md.constant_offset_displace = (-pitch, 0, 0); md.use_relative_offset = False
        mr = w.modifiers.new("mir", 'MIRROR'); mr.use_axis[0] = False; mr.use_axis[1] = True
        w.data.transform(Matrix.Translation((0, HALF_W + .004, 0)))
        w.location = (x0, 0, 2.08); w.name = n
        return w
    def strip(n, length, x0):
        s = box(n, (length, .012, .028), (x0 - length / 2, 0, 1.5), M['cyan'], coll=coll)
        s.data.transform(Matrix.Translation((0, HALF_W + .005, 0)))
        mr = s.modifiers.new("mir", 'MIRROR'); mr.use_axis[0] = False; mr.use_axis[1] = True
        return s
    def door(n, x):
        d = box(n, (1.35, .03, 1.95), (x, 0, 1.62), mat("N700_door", (.78, .8, .84), .35, .2), coll=coll, bevel=.03)
        d.data.transform(Matrix.Translation((0, HALF_W + .006, 0)))
        mr = d.modifiers.new("mir", 'MIRROR'); mr.use_axis[0] = False; mr.use_axis[1] = True
        return d
    def axle_set(parent, xs, sgn=1):
        me = bpy.data.meshes.get("axle") or axle_mesh(); me.materials.clear(); me.materials.append(M['steel'])
        for k, xa in enumerate(xs):
            ax = bpy.data.objects.new("axle", me); coll.objects.link(ax)
            ax.parent = parent; ax.location = (xa, 0, .43)
            dr = ax.driver_add("rotation_euler", 1).driver
            v = dr.variables.new(); v.name = "x"; v.type = 'TRANSFORMS'
            v.targets[0].id = root; v.targets[0].transform_type = 'LOC_X'; v.targets[0].transform_space = 'WORLD_SPACE'
            dr.type = 'SCRIPTED'; dr.expression = ("x/0.43" if sgn > 0 else "-x/0.43")
    def bogie(parent, xc, sgn=1):
        f = box("bogie", (3.0, 1.9, .30), (xc, 0, .72), M['dark'], coll=coll); f.parent = parent
        for dx in (-1.25, 1.25):
            pass
        axle_set(parent, [xc - 1.25, xc + 1.25], sgn)
    def pantograph(parent, xc):
        base = box("pan_base", (2.2, 1.6, .18), (xc, 0, 3.62), M['grey'], coll=coll); base.parent = parent
        for sgn in (-1, 1):
            ins = box("pan_ins", (.12, .12, .3), (xc + sgn * .7, 0, 3.78), M['dark'], coll=coll); ins.parent = parent
        a1 = box("pan_arm1", (.06, .06, 1.35), (xc - .35, 0, 4.25), M['steel'], rot=(0, .52, 0), coll=coll); a1.parent = parent
        a2 = box("pan_arm2", (.06, .06, 1.25), (xc + .02, 0, 4.82), M['steel'], rot=(0, -.62, 0), coll=coll); a2.parent = parent
        hd = box("pan_head", (.1, 2.2, .06), (xc - .2, 0, 5.28), M['steel'], coll=coll); hd.parent = parent
    def gang(parent, x):
        g = box("gangway", (GAP + .1, 3.05, 3.1), (x, 0, 2.0), mat("N700_gang", (.55, .57, .6), .5, .1), coll=coll, bevel=.15); g.parent = parent

    cars = []
    xpos = 0.0
    # head
    head.parent = root; cars.append(head)
    wnd_obj_h = wnd_obj("HW", 15, 1.0, -NL - 1.3); wnd_obj_h.parent = head
    door("HD1", -NL - 2.6).parent = head
    strip("HS", HEAD_LEN - NL, -NL).parent = head
    bogie(head, -HEAD_LEN + 4.3); bogie(head, -NL - 2.5 - 0)
    xpos = -HEAD_LEN - GAP
    gang(root, -HEAD_LEN - GAP / 2)
    for i in range(n_mid):
        c = bpy.data.objects.new(f"MidCar{i}", midm.data); coll.objects.link(c)
        c.parent = root; c.location = (xpos, 0, 0)
        w = wnd_obj(f"MW{i}", 22, 1.0, -1.6); w.parent = c
        door(f"MD{i}a", -3.6).parent = c; door(f"MD{i}b", -MID + 3.6).parent = c
        strip(f"MS{i}", MID, 0).parent = c
        bogie(c, -4.4); bogie(c, -MID + 4.4)
        if i in (1, 4): pantograph(c, -MID / 2)
        cars.append(c)
        gang(root, xpos - MID - GAP / 2)
        xpos -= MID + GAP
    # tail car = rotated head
    tail = bpy.data.objects.new("TailCar", head.data); coll.objects.link(tail)
    tail.parent = root; tail.rotation_euler = (0, 0, math.pi); tail.location = (xpos - HEAD_LEN + 0.0, 0, 0)
    tail.location = (xpos - HEAD_LEN, 0, 0)
    # children of head are not shared -> duplicate detail for tail
    wt = wnd_obj("TW", 15, 1.0, -NL - 1.3); wt.parent = tail
    door("TD1", -NL - 2.6).parent = tail
    strip("TS", HEAD_LEN - NL, -NL).parent = tail
    bogie(tail, -HEAD_LEN + 4.3, -1); bogie(tail, -NL - 2.5, -1)
    # nose lights (head and tail)
    for car, sgn in ((head, 1),):
        for sy in (-1, 1):
            h = box("headlamp", (.5, .38, .13), (-1.55, sy * .5, 1.17), M['head'], rot=(0, .15, sy * .3), coll=coll, bevel=.04)
            h.parent = car
    for sy in (-1, 1):
        t = box("taillamp", (.5, .38, .13), (-1.55, sy * .5, 1.17), M['tail'], rot=(0, .15, sy * .3), coll=coll, bevel=.04)
        t.parent = tail
    bpy.data.objects.remove(midm)
    total_len = -(xpos - HEAD_LEN)
    root["length"] = total_len
    return root, dict(head=head, tail=tail, length=total_len, mats=M)
