import bpy,sys,hashlib,json,pathlib,re
from mathutils import Vector
base=pathlib.Path(__file__).resolve().parent
for tag in ['yuhang','yuhang_after']:
    path=base.parents[1]/'m46'/(tag+'_689.blend')
    print('OPEN',path,flush=True)
    with path.open('rb')as f: hh=hashlib.file_digest(f,'sha256').hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    print('LOADED',tag,len(s.objects),hh,flush=True)
    out={}; detail={}
    def vec(x):return [round(a,4) for a in x]
    for ob in s.objects:
        corners=[ob.matrix_world@Vector(x) for x in ob.bound_box]
        lower=[min(a) for a in zip(*corners)];upper=[max(a) for a in zip(*corners)]
        out[ob.name]=[vec(lower),vec(upper),vec(ob.matrix_world.to_euler()),int(ob.hide_render),ob.type,ob.parent.name if ob.parent else None]
        if upper[1]>-39 and lower[1]<-12 and lower[0]<17 and upper[0]>-15 and re.search('井|水面|盆|桶|茅|柴|洗|苔|提梁|衣|门石|院门|踏石|竹篱|闸|柱脚|井绳|石道|栈门|槽|瓦匠|扉|巷口|篱|灯|檐|路|地坪|铺|街|转角|地砖|院地|街角|屋顶|草苫|瓦坡|巷|西舍|小舍|inn_',ob.name):
            detail[ob.name]=dict(origin=vec(ob.matrix_world.translation),collections=[c.name for c in ob.users_collection],mats=[x.name for x in ob.material_slots],hide_viewport=ob.hide_viewport,props={k:str(v)[:200]for k,v in ob.items()if not k.startswith('_')},camera=vec(ob.matrix_world.to_quaternion()@Vector((0,0,-1))) if ob.type=='CAMERA'else None)
    ma=dict(path=str(path),sha256=hh,units=s.unit_settings.system,scale=s.unit_settings.scale_length,scene=s.name,objects=out,detail=detail,view=[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure],meta={k:str(v)[:450]for k,v in s.items()if not k.startswith("_")},materials={m.name:[(n.type,{p.name:round(p.default_value,3) if not p.is_linked else p.links[0].from_node.type for p in n.inputs if p.name in ["Roughness","Normal","Metallic","Scale","Strength"] and (p.is_linked or p.type=="VALUE")})for n in m.node_tree.nodes if n.type in ["BSDF_PRINCIPLED","BUMP","NORMAL_MAP","TEX_NOISE","TEX_IMAGE"]] for m in bpy.data.materials if m.node_tree},libraries=[[lib.name,bool(lib.packed_file)]for lib in bpy.data.libraries])
    (base/(tag+'.json')).write_text(json.dumps(ma,ensure_ascii=False,separators=(',',':')),'utf8')
    print('SAVED',tag,flush=True)

