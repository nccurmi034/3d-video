import bpy, bmesh, math, random
DY = 4.6   # centre distance between neighbouring tracks
TY = (0.0, DY, 2 * DY)   # three parallel tracks
from mathutils import Vector, Matrix

# ---------- helpers ----------
def new_obj(name, mesh, coll=None):
    o = bpy.data.objects.new(name, mesh)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o

def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in p.children: p.children.link(c)
    return c

_mats = {}
def mat(name, color=(.8, .8, .8), rough=.5, metal=0., emit=None, estr=0., coat=0., alpha=1., spec=.5, trans=0.):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k in ("Specular IOR Level",):
        if k in b.inputs: b.inputs[k].default_value = spec
    if coat and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    _mats[name] = m
    return m

def from_data(name, verts, faces, mats=(), fmat=None, smooth=True, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats: me.materials.append(m)
    if fmat is not None:
        for p, i in zip(me.polygons, fmat): p.material_index = i
    me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = new_obj(name, me, coll)
    return o

def box(name, size, loc, m, rot=(0, 0, 0), coll=None, smooth=False, bevel=0.0):
    sx, sy, sz = [s / 2 for s in size]
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = from_data(name, v, f, [m], None, smooth, coll)
    o.location = loc; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new("bev", 'BEVEL'); md.width = bevel; md.segments = 2
    return o

def cyl(name, r, h, loc, m, axis='Z', seg=24, coll=None, rot=None, r2=None):
    verts = []; faces = []
    r2 = r if r2 is None else r2
    for i in range(seg):
        a = 2 * math.pi * i / seg
        verts.append((r * math.cos(a), r * math.sin(a), -h / 2))
        verts.append((r2 * math.cos(a), r2 * math.sin(a), h / 2))
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    faces.append(tuple(2 * i for i in reversed(range(seg))))
    faces.append(tuple(2 * i + 1 for i in range(seg)))
    o = from_data(name, verts, faces, [m], None, True, coll)
    o.location = loc
    if axis == 'X': o.rotation_euler = (0, math.pi / 2, 0)
    elif axis == 'Y': o.rotation_euler = (math.pi / 2, 0, 0)
    if rot: o.rotation_euler = rot
    return o

def emission_mat(name, color, strength):
    return mat(name, color=color, rough=1, emit=color, estr=strength)

def smoothstep(x):
    x = max(0., min(1., x)); return x * x * (3 - 2 * x)

def sgnpow(v, p):
    return math.copysign(abs(v) ** p, v)
