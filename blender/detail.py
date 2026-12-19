# ---- v7 detail pass: station columns, platform screen doors, floor inlays ----
c = CC["S1_Station"]; b = BASE[0]
for o in list(c.objects):
    if o.name == "col" or o.name.startswith("col."): bpy.data.objects.remove(o, do_unlink=True)
metal = mat("roof_metal", (.05, .055, .07), .35, .85)
pink = emission_mat("fut_slit", (1.0, .15, .7), 8.0); cyan_ = emission_mat("fut_slit_c", (.1, .9, 1.0), 8.0)
cx0 = b + 20; cy_ = -11.5
for nm_, sz, loc, mm in (("col_shaft", (.7, .7, 9.6), (cx0, cy_, 5.0), metal), ("col_base", (1.5, 1.5, .5), (cx0, cy_, 1.5), metal),
                         ("col_base2", (1.1, 1.1, .9), (cx0, cy_, 2.0), metal), ("col_cap", (1.2, 1.2, .3), (cx0, cy_, 9.7), metal),
                         ("col_ring", (1.28, 1.28, .07), (cx0, cy_, 9.45), pink), ("col_slit1", (.07, .05, 7.2), (cx0, cy_ + .36, 5.2), pink),
                         ("col_slit2", (.07, .05, 7.2), (cx0, cy_ - .36, 5.2), cyan_), ("col_slit3", (.05, .07, 7.2), (cx0 + .36, cy_, 5.2), cyan_)):
    _arr(box(nm_, sz, loc, mm, coll=c), 14, 20)
# platform screen doors (glass + frame + neon header)
gl = mat("psd_glass", (.35, .55, .75), .05, .0, alpha=.18)
n_ = 71; pitch = 3.7; x0 = b + 12
_arr(box("psd_glass", (3.5, .06, 2.7), (x0 + 1.85, -2.7, 2.7), gl, coll=c), n_, pitch)
_arr(box("psd_post", (.14, .14, 2.9), (x0, -2.7, 2.7), metal, coll=c), n_ + 1, pitch)
box("psd_header", (n_ * pitch, .16, .22), (x0 + n_ * pitch / 2, -2.7, 4.15), metal, coll=c)
box("psd_neon", (n_ * pitch, .05, .06), (x0 + n_ * pitch / 2, -2.62, 4.0), cyan_, coll=c)
# floor inlays
inl = emission_mat("fut_inlay", (.9, .2, .8), 2.5)
_arr(box("floor_inlay", (.12, 11.5, .012), (b + 30, -9.0, 1.262), inl, coll=c), 13, 20)
box("floor_center", (260, .1, .012), (b + 140, -9.5, 1.262), emission_mat("fut_inlay2", (.1, .8, 1.0), 2.5), coll=c)
# station building: lit window facade instead of a flat dark wall
sb = bpy.data.objects.get("station_bldg")
if sb:
    sb.data.materials.clear(); sb.data.materials.append(building_mat("stn_facade", (.03, .035, .05), (.15, .8, 1.0), glow=.8, pitch_z=1.5, pitch_h=1.4))
