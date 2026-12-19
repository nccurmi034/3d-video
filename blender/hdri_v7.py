# ---- v4: real HDRI skies per scene (replaces procedural sky colour; sun lamps keep lighting, aligned to HDRI) ----
import os
HD = os.environ.get('HDRI_DIR', '/mnt/user-data/outputs/hdr')
# scene k: (file, hdri sun/glow az, el [Blender world az], wanted az, strength, clamp)
HDR = [
    ('qwantani_dusk_2_puresky_2k.hdr',      127.9, 11.3, -35, .3, 8),
    ('rogland_clear_night_2k.hdr',           78.8, 33.8, 160, .7, 8),
    ('citrus_orchard_road_puresky_2k.hdr',  118.6,  3.6,  70, .6, 8),
    ('rogland_clear_night_2k.hdr',           78.8, 33.8,-150, 1.4, 8),
    ('aarfontein_dawn_2k.hdr',              -17.5, 31.4,  40, .35, 8),
]
_imgs = {}
def _img(fn):
    if fn not in _imgs:
        im = bpy.data.images.load(os.path.join(HD, fn)); im.pack(); _imgs[fn] = im
    return _imgs[fn]
acc = None
for k, (fn, a0, e0, aw, st, cl) in enumerate(HDR):
    mp = wn('ShaderNodeMapping'); mp.vector_type = 'POINT'
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(aw - a0))
    nt.links.new(nrm.outputs[0], mp.inputs['Vector'])
    et = wn('ShaderNodeTexEnvironment'); et.image = _img(fn); et.interpolation = 'Linear'
    nt.links.new(mp.outputs[0], et.inputs['Vector'])
    cp = wn('ShaderNodeVectorMath', operation='MINIMUM'); cp.inputs[1].default_value = (cl, cl, cl)
    nt.links.new(et.outputs['Color'], cp.inputs[0])
    sk = wn('ShaderNodeVectorMath', operation='SCALE'); sk.inputs['Scale'].default_value = st
    nt.links.new(cp.outputs[0], sk.inputs[0])
    wv = wn('ShaderNodeValue', label=f"w{k}")
    for kk in range(5):
        wv.outputs[0].default_value = 1.0 if kk == k else 0.0
        wv.outputs[0].keyframe_insert('default_value', frame=1 + kk * SEG)
    wk = wn('ShaderNodeVectorMath', operation='SCALE'); nt.links.new(sk.outputs[0], wk.inputs[0]); nt.links.new(wv.outputs[0], wk.inputs['Scale'])
    if acc is None: acc = wk.outputs[0]
    else:
        ad = wn('ShaderNodeVectorMath', operation='ADD'); nt.links.new(acc, ad.inputs[0]); nt.links.new(wk.outputs[0], ad.inputs[1]); acc = ad.outputs[0]
for l in list(bgn.inputs['Color'].links): nt.links.remove(l)
nt.links.new(acc, bgn.inputs['Color'])
set_const_all(nt)
