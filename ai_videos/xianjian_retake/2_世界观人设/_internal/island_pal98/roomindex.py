"""重开宫后内室，量测几何与照明，为实体修补与接缝复测提供数据。"""
import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from levels import load, D,save
from wallfoot import bounds
import bpy
for spec in sys.argv[sys.argv.index('--')+1:]:
    v,k=spec.split('/')
    _,m,s=load(v,k)
    out={}
    for o in s.objects:
        part=o.get('part','')
        if o.type=='LIGHT' and o.location.y>18:
            out[o.name]=dict(part=part,xyz=list(o.location),energy=o.data.energy,hue=list(o.data.color),light=o.data.type)
            continue
        if not part.startswith(('pill.','vow.','clearwell.','hallway.','day.','palace.','stonegate.','blocking.')) or o.type not in ('MESH','CURVE','FONT'):continue
        out[o.name]=dict(part=part,xyz=list(o.matrix_world.translation),bb=bounds(o),mt=[i.name for i in o.data.materials if i],nv=len(o.data.vertices) if o.type=='MESH'else -1,lay=o.get('layout_ref',''),users=o.data.users,hidden=o.hide_render,mods=[x.type for x in o.modifiers])
    save(D/'reconciliation'/(v+'_'+k+'_index.json'),out)
    print(k,len(out),s.view_settings.exposure,s.view_settings.view_transform,flush=True)
