# ---- v5: future-tech look: glass-dome station, neon guide lines, light gates, hologram pylons, glowing portals ----
def _arc_shell(name, x0, x1, cy, cz, ry, rz, n, m, coll, a0=0.0, a1=math.pi, wy=0.0):
    v = []; f = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        y = cy + ry * math.cos(a); z = cz + rz * math.sin(a)
        v += [(x0, y, z), (x1, y, z)]
    for i in range(n): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    return from_data(name, v, f, [m], None, True, coll)

def _arr(o, count, dx):
    md = o.modifiers.new("a", 'ARRAY'); md.count = count; md.use_relative_offset = False
    md.use_constant_offset = True; md.constant_offset_displace = (dx, 0, 0); return o

NEON = [(1.0, .1, .65), (.1, .9, 1.0), (1.0, .3, .8), (.2, .9, 1.0), (1.0, .5, .2)]
frame_mat = mat("fut_frame", (.82, .86, .9), .25, .6)
dark_mat = mat("fut_dark", (.03, .035, .045), .4, .7)

for k in range(5):
    c = CC[["S1_Station", "S2_Taipei", "S3_Alishan", "S4_SunMoonLake", "S5_Kenting"][k]]; b = BASE[k]
    col = NEON[k]
    neon = emission_mat(f"fut_neon{k}", col, 7.0)
    x0, x1 = (b + 0, b + 520) if k == 0 else (b - 60, b + 520)
    # guide light strips along the track
    for sy in (-2.5, DY / 2, 1.5 * DY, 2 * DY + 2.5): box(f"neon_strip{k}", (x1 - x0, .14, .07), ((x0 + x1) / 2, sy, -.02), neon, coll=c)
    # light gates (U-frame with glowing top bar)
    if k == 0: gx = [b + 290 + 45 * i for i in range(3) if not (300 < 290 + 45 * i < 325)]
    elif k == 4: gx = [b + 25 + 45 * i for i in range(1)]
    else: gx = [b + 25 + 45 * i for i in range(int((L_OPEN - 50) / 45))]
    for x in gx:
        for sy in (-5.4, 2 * DY + 5.4):
            box(f"gate_post{k}", (.32, .32, 7.4), (x, sy, 3.5), frame_mat, coll=c)
            box(f"gate_glow{k}", (.1, .1, 7.0), (x, sy * .985, 3.5), neon, coll=c)
        box(f"gate_beam{k}", (.32, 10.9 + 2 * DY, .32), (x, DY, 7.4), frame_mat, coll=c)
        box(f"gate_bar{k}", (.1, 10.4 + 2 * DY, .1), (x, DY, 7.18), neon, coll=c)
    # hologram pylons beside the line
    px = b + (330 if k == 0 else 10)
    for sy in (-16, 16):
        pl = box(f"pylon{k}", (.5, .5, 15), (px, sy, 7.5), dark_mat, coll=c); _arr(pl, 10, 70)
        pg = box(f"pylon_glow{k}", (.62, .62, 2.2), (px, sy, 14.2), neon, coll=c); _arr(pg, 10, 70)
        pr = cyl(f"pylon_ring{k}", 2.0, .12, (px, sy, 16.2), emission_mat(f"fut_holo{k}", col, 3.0), coll=c, seg=40); _arr(pr, 10, 70)
    # glowing portal rings
    portals = [(b + 420, 1)] if k == 0 else ([(b, -1)] if k == 4 else [(b, -1), (b + L_OPEN, 1)])
    for xp, d in portals:
        _arc_shell(f"portal_ring{k}", xp - d * .35, xp - d * .35 + d * .25, DY, 2.4, 9.9 + DY, 9.9, 36, neon, c)
        _arc_shell(f"portal_ring_in{k}", xp - d * .35, xp - d * .35 + d * .25, DY, 2.4, 9.4 + DY, 9.4, 36, neon, c)

# ---- S1 station: glass dome, ribs, ceiling light, holo signs ----
c = CC["S1_Station"]; b = BASE[0]
for o in list(c.objects):
    if o.name.startswith(("roof", "roof_glass")): bpy.data.objects.remove(o, do_unlink=True)
dome_glass = mat("fut_dome_glass", (.7, .85, .95), .05, .0, alpha=.12)
sx0, sx1 = b + 10, b + 275
_arc_shell("dome", sx0, sx1, -5.5, 1.2, 12.5, 12.5, 40, dome_glass, c)
for sgn_ in (0,):
    rib = _arc_shell("dome_rib", sx0, sx0 + .6, -5.5, 1.2, 12.5, 12.5, 40, frame_mat, c); _arr(rib, 23, 12)
    rib2 = _arc_shell("dome_rib_in", sx0, sx0 + .6, -5.5, 1.2, 11.9, 11.9, 40, frame_mat, c); _arr(rib2, 23, 12)
box("dome_light", (sx1 - sx0, .5, .12), ((sx0 + sx1) / 2, -5.5, 13.4), emission_mat("fut_dome_light", (.85, .95, 1.0), 6.0), coll=c)
for yy in (-0.5, -10.5):
    box("dome_light2", (sx1 - sx0, .25, .1), ((sx0 + sx1) / 2, yy, 11.6 if False else 12.3), emission_mat("fut_dome_light", (.85, .95, 1.0), 6.0), coll=c)
box("plat_edge_glow", (265, .18, .04), (b + 140, -2.3, 1.28), emission_mat("fut_edge", (.1, .85, 1.0), 9.0), coll=c)
holo = emission_mat("fut_holo_panel", (.15, .75, 1.0), 4.5)
hp = box("holo_panel", (9, .06, 2.6), (b + 50, -4.4, 5.0), holo, coll=c); _arr(hp, 6, 40)
hp2 = box("holo_panel2", (9, .06, .18), (b + 50, -4.4, 6.5), emission_mat("fut_holo2", (.9, .98, 1.0), 12.0), coll=c); _arr(hp2, 6, 40)
wm = bpy.data.materials.get("stn_wall")
if wm:
    bs = [n_ for n_ in wm.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs['Base Color'].default_value = (.9, .93, .96, 1); bs.inputs['Roughness'].default_value = .18; bs.inputs['Metallic'].default_value = .2
for i in range(3):
    box("stn_band", (258, .12, .35), (b + 140, -17.8, 4.0 + i * 3.4), emission_mat("fut_band", (.1, .8, 1.0), 6.0), coll=c)

# ---- train accent glow ----
m_ = bpy.data.materials.get("N700_cyan")
if m_:
    for n_ in m_.node_tree.nodes:
        if n_.type == 'EMISSION': n_.inputs['Strength'].default_value = 12.0
        if n_.type == 'BSDF_PRINCIPLED': n_.inputs['Emission Strength'].default_value = 12.0
