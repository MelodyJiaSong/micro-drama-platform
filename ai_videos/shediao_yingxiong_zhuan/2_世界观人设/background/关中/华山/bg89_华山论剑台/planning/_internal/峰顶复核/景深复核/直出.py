import bpy,hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
stage=root/'新稿'
model=stage/'bg89.blend'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=sha(model)
bpy.ops.wm.open_mainfile(filepath=str(model),load_ui=False)
s=bpy.context.scene
assert s.name=='华山论剑台' and s.camera.name.startswith('A')
night=bpy.data.scenes['华山论剑台 · 月隐']
extra=next(c for c in s.collection.children if c.name.startswith('08'))
art=bpy.data.scenes['华山论剑台 · 亭旗备选']
assert s.view_layers[0].layer_collection.children[extra.name].exclude and not art.view_layers[0].layer_collection.children[extra.name].exclude
cams={o.name[0]:o for o in s.objects if o.type=='CAMERA'}
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.refresh_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
names=dict(A='广角3D',B='对掌平视',C='崖缘反打',D='石壁受影',E='临崖俯视',F='崖后再入',G='坐石观战',H='迎日下坡',I='月隐',J='亭旗备选',K='亭旗对照空景')
dest=root/'渲染回执.json'
prior=json.loads(dest.read_text(encoding='utf8'))if dest.is_file()else {}
wanted=sys.argv[sys.argv.index('--')+1:]
for k in wanted or names.keys():
 sc=night if k=='I'else art if k=='J'else s
 c=cams['B' if k=='I' else 'J'if k=='K'else k]
 out=stage/('bg89_'+names[k]+'.jpg')
 if prior.get(k,{}).get('model')==source and out.exists()and prior[k]['hash']==sha(out):continue
 bpy.context.window.scene=sc
 sc.camera=c;sc.render.filepath=str(out);sc.render.resolution_percentage=100
 assert sc.render.resolution_x==3200 and sc.render.resolution_y==1800
 bpy.ops.render.render(write_still=True,scene=sc.name)
 prior[k]={'image':out.name,'hash':sha(out),'model':source,'scene':sc.name,'art':k=='J','camera':c.name,'lens':c.data.lens,'xyz':list(c.location),'euler':list(c.rotation_euler),'samples':sc.cycles.samples,'renderer':sc.render.engine,'blender':bpy.app.version_string}
 dest.write_text(json.dumps(prior,ensure_ascii=False,indent=2),encoding='utf8')
 print(k,out.stat().st_size,flush=True)
