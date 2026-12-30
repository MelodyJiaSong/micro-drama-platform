import bpy,sys,json
from pathlib import Path
a=bpy.data
s=bpy.context.scene
out = dict(scene=s.name,units=[s.unit_settings.system,s.unit_settings.scale_length],collections=[c.name for c in a.collections if any(v in c.name for v in ('替身','丹房','侧室','卧','试','排演'))],cameras=[c.name for c in a.objects if c.type=='CAMERA' and ('pill' in c.name or 'vow' in c.name)],examples={})
for key in ['青石榻','白玉药瓶.012','薄红锦衾','席前红毯','皮枕','清泉室入侧室 · 立挺','西廊去丹房 · 立挺','vow_front']:
 o=a.objects.get(key)
 if o:out['examples'][key]=[[(k,str(v)[:150]) for k,v in o.items()], [q.name for q in o.users_collection],list(o.dimensions),o.hide_render,o.hide_viewport]
out['actors']=[(q.name,[(k,str(v)[:130]) for k,v in q.items()],[c.name for c in q.users_collection]) for q in a.objects if any(w in q.name for w in ('替身','眉心','右掌','左掌','捧盒','右手','足尖'))][:3]
out['named']=[(c.name,len(c.objects), c.hide_viewport,c.hide_render) for c in a.collections if len(c.objects)>0][:40]
out['material']=[m.name for m in a.materials]
Path(sys.argv[-1]).write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
print('DONE',s.name,len(a.objects))
