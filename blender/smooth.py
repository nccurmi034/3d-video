# v8: round off boxy geometry (bevel + weighted normals + smooth shading)
import bpy
SKIP=('neon','gate_glow','beacon','antenna','holo','pylon_glow','cy_','glow','dome_light','stn_band','col_slit','lamp','floor','pl_line','gate_beam','gate_bar','portal_ring','S3_crack','t101_belt')
def _bev(o, frac, wmin, wmax, seg=3):
    d=sorted(x for x in o.dimensions if x>1e-4)
    if not d: return
    w=max(wmin,min(wmax,d[0]*frac))
    m=o.modifiers.new('bev8','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=0.6
    wn=o.modifiers.new('wn8','WEIGHTED_NORMAL'); wn.keep_sharp=True; wn.weight=50
    me=o.data
    if hasattr(me,'polygons'): me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
n=0
for o in bpy.data.objects:
    if o.type!='MESH' or any(s in o.name for s in SKIP): continue
    if any(m.type in('BEVEL',) for m in o.modifiers): continue
    nm=o.name
    if nm.startswith(('bldg','roof_unit','corner_pillar','stn_','col_','slab','canopy','parapet','deck','psd_','platform','tower','t101','pag')) or nm.startswith(('cap','base','fut_')):
        _bev(o,.10,.08,1.4); n+=1
    elif o.users_collection and o.users_collection[0].name=='Train' and len(o.data.vertices)<=60:
        _bev(o,.12,.04,.35,4); n+=1
print('v8 smooth objs',n)
