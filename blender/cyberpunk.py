# ---- v6 cyberpunk pass: dark metals, wet floors, neon colours, night lighting ----
def _P(m):
    return [n_ for n_ in m.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED'][0]
def _aim(name, az, el, energy, color):
    o = bpy.data.objects[name]; d = Vector(sdirv(az, el))
    o.rotation_euler = Vector((0, 0, -1)).rotation_difference(-d).to_euler()
    o.data.energy = energy; o.data.color = color
_aim("sun_S1", -35, 10, .45, (1, .35, .7)); _aim("fill_S1", 150, 20, .5, (.3, .5, 1))
_aim("sun_S2", 160, 40, .25, (.5, .65, 1)); _aim("fill_S2", 20, 20, .5, (1, .3, .8))
_aim("sun_S3", 70, 5, 1.6, (1, .35, .5)); _aim("fill_S3", -90, 30, .6, (.4, .5, 1))
_aim("sun_S5", 40, 5, 2.2, (1, .5, .6)); _aim("fill_S5", -120, 30, .5, (.5, .6, 1))
for nm_, col_, rg, mt in (("fut_frame", (.05, .055, .07), .3, .85), ("platform", (.07, .07, .09), .16, .1), ("slab", (.1, .1, .12), .3, .1),
                          ("stn_wall", (.04, .045, .06), .22, .7), ("deck", (.08, .08, .1), .25, .3), ("canopy_steel", (.06, .065, .08), .3, .8)):
    m_ = bpy.data.materials.get(nm_)
    if m_:
        b_ = _P(m_); b_.inputs['Base Color'].default_value = (*col_, 1); b_.inputs['Roughness'].default_value = rg; b_.inputs['Metallic'].default_value = mt
dg = bpy.data.materials.get("fut_dome_glass")
if dg: _P(dg).inputs['Base Color'].default_value = (.5, .2, .8, 1)
for nm_ in ("fut_dome_light",):
    m_ = bpy.data.materials.get(nm_)
    if m_:
        for n_ in m_.node_tree.nodes:
            if n_.type == 'BSDF_PRINCIPLED': n_.inputs['Emission Color'].default_value = (1.0, .35, .85, 1); n_.inputs['Emission Strength'].default_value = 5.0
for nm_, col_ in (("fut_band", (1.0, .1, .65)), ("fut_holo_panel", (1.0, .2, .75)), ("fut_edge", (.1, .9, 1.0)), ("sign_em", (1.0, .2, .7))):
    m_ = bpy.data.materials.get(nm_)
    if m_:
        for n_ in m_.node_tree.nodes:
            if n_.type == 'BSDF_PRINCIPLED': n_.inputs['Emission Color'].default_value = (*col_, 1); n_.inputs['Base Color'].default_value = (*col_, 1)
# Taipei 101 lit up
for nm_, col_, st_ in (("t101_glass", (.1, 1.0, .85), 2.5), ("t101_gold", (1.0, .6, .1), 6.0)):
    m_ = bpy.data.materials.get(nm_)
    if m_:
        b_ = _P(m_); b_.inputs['Emission Color'].default_value = (*col_, 1); b_.inputs['Emission Strength'].default_value = st_
# neon track strips alternate magenta (left) / cyan (right) via extra cyan strips on right
for k in range(5):
    c = CC[["S1_Station", "S2_Taipei", "S3_Alishan", "S4_SunMoonLake", "S5_Kenting"][k]]; b = BASE[k]
    x0, x1 = (b + 0, b + 520) if k == 0 else (b - 60, b + 520)
    box(f"neon_cyan{k}", (x1 - x0, .16, .08), ((x0 + x1) / 2, 2 * DY + 2.5, -.01), emission_mat("cy_neon", (.05, .9, 1.0), 9.0), coll=c)
