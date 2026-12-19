# ---- v10: S5 terminus station (train stops here) ----
c5 = CC["S5_Kenting"]; b5 = BASE[4]; ZP = 1.26
station(c5, b5 + 25, HZ[4])
_new = [o for o in c5.objects if o.name.startswith(("platform", "pl_line", "col", "roof", "station_bldg", "stn_glass", "sign"))]
for o in _new:
    if o.name.startswith("station_bldg"):
        o.data.materials.clear(); o.data.materials.append(building_mat("stn_facade5", (.035, .03, .05), (1.0, .55, .25), glow=.8, pitch_z=1.5, pitch_h=1.4))
    elif o.name.startswith(("platform", "col")) and not any(m_.type == 'BEVEL' for m_ in o.modifiers):
        _bev(o, .05, .01, .08, 2)
edge = emission_mat("fut_edge5", (1.0, .45, .15), 9.0)
box("plat_edge_glow5", (262, .18, .04), (b5 + 165, -2.3, 1.28), edge, coll=c5)
for yy, col_ in ((-5.0, (1.0, .35, .7)), (-11.0, (.2, .9, 1.0))):
    box("roof_strip5", (262, .25, .1), (b5 + 165, yy, 8.5), emission_mat("fut_dome_light5", col_, 6.0), coll=c5)
# station name sign (ASCII; Blender's default font has no CJK)
cu = bpy.data.curves.new("kenting_txt", 'FONT'); cu.body = "KENTING"; cu.size = 2.6; cu.extrude = .08; cu.align_x = 'CENTER'
tobj = bpy.data.objects.new("kenting_txt", cu); c5.objects.link(tobj)
tobj.location = (b5 + 232, -4.4, 6.2); tobj.rotation_euler = (math.pi / 2, 0, math.pi)
cu.materials.append(emission_mat("sign_em5", (1.0, .6, .2), 5.0))
box("kenting_panel", (13, .2, 3.6), (b5 + 232, -4.25, 6.2), mat("kenting_bg", (.02, .02, .03), .4, .6), coll=c5)
# props
tact5 = mat("tactile", (.95, .68, .05), .55, 0.)
box("tactile_strip", (262, .55, .03), (b5 + 165, -3.45, ZP + .015), tact5, coll=c5)
for j in range(8):
    bx = b5 + 55 + j * 32; by = -7.5
    box("bench_seat", (2.4, .6, .09), (bx, by, ZP + .55), bench_w, coll=c5)
    box("bench_back", (2.4, .08, .5), (bx, by - .3, ZP + .9), bench_w, coll=c5)
    for dx_ in (-1.0, 1.0): box("bench_leg", (.12, .55, .55), (bx + dx_, by, ZP + .27), bench_m, coll=c5)
    box("bench_neon", (2.4, .03, .03), (bx, by + .31, ZP + .5), vend_c if j % 2 else vend_p, coll=c5)
    cyl("bin", .28, .95, (bx + 2.8, by - .2, ZP + .48), bin_m, coll=c5, seg=16)
for j in range(5):
    vx = b5 + 70 + j * 45; vy = -14.6
    box("vend_body", (1.0, .85, 2.0), (vx, vy, ZP + 1.0), bench_m, coll=c5)
    box("vend_panel", (.9, .04, 1.3), (vx, vy + .44, ZP + 1.15), vend_c if j % 2 == 0 else vend_p, coll=c5)
for o in list(c5.objects):
    if o.name.startswith(('bench_seat', 'bench_back', 'bench_leg', 'vend_body', 'bin', 'tactile')) and not any(m_.type == 'BEVEL' for m_ in o.modifiers):
        _bev(o, .1, .01, .06, 2)
print('v10 done')
