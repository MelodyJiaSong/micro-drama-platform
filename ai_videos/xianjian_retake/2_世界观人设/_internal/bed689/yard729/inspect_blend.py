import bpy,sys,hashlib,json,pathlib
from mathutils import Vector
base=pathlib.Path(__file__).resolve().parent
for tag in ['yuhang','yuhang_after']:
    path=base.parent/'m38'/(tag+'_689.blend')
    if (base/(tag+'.json')).exists(): continue
    print('OPEN',path,flush=True)
    hh=hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    s=bpy.context.scene
    print('LOADED',tag,len(s.objects),hh,flush=True)
    out={}
    def vec(x):return [round(a,4) for a in x]
    for ob in s.objects:
        corners=[ob.matrix_world@Vector(x) for x in ob.bound_box]
        lower=[min(a) for a in zip(*corners)]
        upper=[max(a) for a in zip(*corners)]
        out[ob.name]=[vec(lower),vec(upper),vec(ob.matrix_world.to_euler()),int(ob.hide_render),ob.type,ob.parent.name if ob.parent else None]
    ma=dict(path=str(path),sha256=hh,units=s.unit_settings.system,scale=s.unit_settings.scale_length,scene=s.name,objects=out)
    (base/(tag+'.json')).write_text(json.dumps(ma,ensure_ascii=False,separators=(',',':')),'utf8')
    print('SAVED',tag,flush=True)
