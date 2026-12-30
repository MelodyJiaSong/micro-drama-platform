"""卧房三屉柜 · 布景可动附件。只在本次打开的内存中装配。原始整楼工程和定装不变。
直接运行示例见余杭客栈交接说明。需要保存修改时，请另存为个人副本。"""
from pathlib import Path
import sys,math,json,hashlib
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from handhold698 import *
def shape(s,base,orig):
 # The exact front fittings are retained. Reduce the 380-mm facing to 374 mm
 # when fitting it inside the stile reveal, then build oak boxes behind it.
 bank=bpy.data.collections.new('卧房 · 三屉柜实用附件');s.collection.children.link(bank)
 empty=[];panels=[];linings=[];all_items=[]
 names=set(n for row in orig for n in row['parts'])
 originals={name:s.objects[name] for name in names}
 source=next(iter(originals.values())).users_collection[0]
 assert not source.children and all(q in source.objects[:] for q in originals.values()),source.name
 # Exclude only the source dressing collection. Link stationary pieces unchanged.
 def layers(item):
  yield item
  for child in item.children:yield from layers(child)
 layers0=[q for q in layers(bpy.context.view_layer.layer_collection) if q.collection==source]
 assert len(layers0)==1
 clones={}
 for q in list(source.objects):
  if q.name in originals:
   local=q.copy();local.name='活动 · '+q.name;bank.objects.link(local);clones[q.name]=local
  else:bank.objects.link(q)
 layers0[0].exclude=True
 bpy.context.view_layer.update()
 assert all(q.name not in bpy.context.view_layer.objects for q in originals.values())
 assert all(not q.library for q in clones.values())
 def cube(tag,centre,sizes,mat,parent):
  vs=[tuple(V((a*sizes[0],b*sizes[1],c*sizes[2]))*.5)for a in(-1,1) for b in(-1,1)for c in(-1,1)]
  faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
  mesh=bpy.data.meshes.new(tag);mesh.from_pydata(vs,[],faces);mesh.update()
  ob=bpy.data.objects.new(tag,mesh);bank.objects.link(ob);mesh.materials.append(mat)
  ob.location=base+V(centre);bevel=ob.modifiers.new('磨边','BEVEL')
  bevel.width=.00135;bevel.segments=3;bevel.harden_normals=True
  ob.parent=parent;ob.matrix_parent_inverse=parent.matrix_world.inverted()
  return ob
 for j,label in enumerate(['下','中','上']):
  h=.238+.266*j
  origin=base+V((.729,4.002,h))
  ctrl=bpy.data.objects.new(label+'屉 · 选中后 G X 滑动',None);bank.objects.link(ctrl)
  ctrl.location=origin;ctrl.empty_display_type='CIRCLE';ctrl.empty_display_size=.058
  ctrl.lock_location=(False,True,True);ctrl.lock_rotation=(True,)*3;ctrl.lock_scale=(True,)*3
  ctrl['操作']='选中后按 G X，向外拉动。行程 25 厘米。'
  guide=ctrl.constraints.new('LIMIT_LOCATION');guide.name='限位 · 合拢至前拉二十五厘米'
  guide.owner_space='WORLD';guide.use_min_x=guide.use_max_x=True
  guide.min_x=origin.x;guide.max_x=origin.x+.25;guide.use_transform_limit=True
  bpy.context.view_layer.update()
  old=orig[j]['parts'];front=next(clones[q]for q in old if q.split('.')[0]=='卧 · 抽屉')
  assert abs(front.dimensions.y-.38)<.0001 and not front.library and not front.parent
  front.data=front.data.copy()
  # Faces on the two edges keep their bevel. Only the long span contracts.
  assert abs(front.scale.y-1)<.0001
  for v in front.data.vertices:
   if abs(v.co.y)>.005:v.co.y-=math.copysign(.003,v.co.y)
  front.data.update()
  parts=[]
  for name in old:
   ob=clones[name];assert not ob.library and not ob.parent
   ob.parent=ctrl;ob.matrix_parent_inverse=ctrl.matrix_world.inverted()
   parts.append(ob)
  wood=front.data.materials[0];light=clones[orig[1]['parts'][1]].data.materials[0]
  # 342-mm deep drawer with a recessed plank bottom, a back and two side boards.
  tray=[]
  for sign in (-1,1):
   tray.append(cube(label+'屉 · 侧板',(.4275,4.002+sign*.171,h-.004),(.342,.016,.182),wood,ctrl))
  tray.append(cube(label+'屉 · 后板',(.2645,4.002,h-.004),(.016,.326,.182),wood,ctrl))
  for j1 in range(4):
   tray.append(cube(label+'屉 · 薄底板',(.4355,4.002+(j1-1.5)*.0815,h-.085),(.326,.08132,.014),light,ctrl))
  empty.append((ctrl,origin));panels.append(parts);linings.append(tray);all_items.append(parts+tray)
 bpy.context.view_layer.update()
 return empty,panels,linings,all_items
def move(ctrl,offset):
 obj,anchor=ctrl;obj.location=anchor+V((offset,0,0))
def assemble_env(s,base,all_items):
 fixed=[];movable=set(q for row in all_items for q in row)
 for ob in bpy.context.view_layer.objects:
  if ob in movable or ob.type not in {'MESH','CURVE','SURFACE'}or ob.hide_render or ob.hide_viewport:continue
  box=[ob.matrix_world@V(q)-base for q in ob.bound_box]
  if all(max(p[i]for p in box)>=a and min(p[i]for p in box)<=b for i,(a,b)in enumerate(((.12,1.23),(3.15,4.735),(.06,1.15)))):fixed.append(ob)
 deps=bpy.context.evaluated_depsgraph_get()
 def flat(objs):
  pts=[];fs=[];labels=[]
  for q in objs:
   v,f=rigid(q,deps);n=len(pts);pts.extend(v);fs.extend(tuple(p+n for p in tri) for tri in f)
   labels.extend([q.name]*len(f))
  return pts,fs,labels
 return flat(fixed),[flat(row)for row in all_items]
def verify(s,base,all_items,ctrl):
 stat,dyn=assemble_env(s,base,all_items)
 fixed=mesh_tree(*stat[:2])
 original=[mesh_tree(*row[:2])for row in dyn]
 post=[i for i,v in enumerate(stat[2])if '侧立柱'in v]
 assert post
 bounds=[]
 for i,obj in enumerate([q[0]for q in ctrl]):
  faces=[q for q in all_items[i]if q.name.split('.')[0]=='活动 · 卧 · 抽屉'];assert len(faces)==1
  obj=faces[0];bounds.append(round(obj.dimensions.y,6))
  assert abs(obj.dimensions.y-.374)<.00001
 sweep=[];hits=collections.Counter();near=1.
 for index in [*range(101),*range(99,-1,-1)]:
  off=index*.0025;record=[]
  trees=[]
  for j,(pts,fs,tags) in enumerate(dyn):
   shifted=mesh_tree([p+V((off,0,0))for p in pts],fs)
   obstacles=set((tags[a],stat[2][b]) for a,b in shifted.overlap(fixed))
   for k in range(3):
    if k!=j and shifted.overlap(original[k]):obstacles.add((str(j),str(k)))
   for k,prior in enumerate(trees):
    if shifted.overlap(prior):obstacles.add((str(j),str(k)))
   trees.append(shifted)
   hits.update(obstacles)
   record.append(sorted(obstacles))
  if index in (0,1,5,50,75,99,100):
   for q in ctrl:move(q,off)
   bpy.context.view_layer.update()
   for j,objects in enumerate(all_items):
    delta=objects[0].matrix_world.translation-base-V((.646,4.002,.238+.266*j))
    assert (delta-V((off,0,0))).length<.0001,delta
  sweep.append([off,record])
 print('SLIDES',len(sweep),'hits',hits.most_common(10),flush=True)
 assert not hits,hits.most_common(10)
 for q in ctrl:move(q,.42)
 bpy.context.view_layer.update()
 assert all(abs((o.matrix_world.translation-a).x-.25)<.000001 for o,a in ctrl)
 for q in ctrl:move(q,-.10)
 bpy.context.view_layer.update()
 assert all((o.matrix_world.translation-a).length<.000001 for o,a in ctrl)
 return dict(width=bounds,environment=len(stat[1]),movable=[len(raw[1])for raw in dyn],sweep=sweep,limits=[0,.25])
def camera(s,base):
 lens=34.5
 camera=bpy.data.objects.new('三屉柜 · 东南侧俯看',bpy.data.cameras.new('三屉柜操作'))
 s.collection.objects.link(camera);camera.data.lens=lens;camera.data.clip_start=.018
 camera.location=base+V((2.386,3.162,1.554))
 camera.rotation_euler=(base+V((.775,4.013,.614))-camera.location).to_track_quat('-Z','Y').to_euler()
 s.camera=camera
 return camera
def main(version,key,mode='inspect'):
 assert version=='m36'and key in ('yuhang','yuhang_after')
 d=root/version;src=d/(key+'_689.blend')
 sheet=d/(key+'_westrow_v1.json')
 ref=json.loads(sheet.read_bytes());sig=digest(src)
 assert ref['project']==sig
 if mode!='verify':
  record=d/(key+'_joinery.json');source=json.loads(record.read_bytes())
  assert source['project']==sig and source['program']==digest(Path(__file__)) and source['static']==digest(sheet)
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
 s=bpy.context.scene;base=V((5,-.5,3.6));bpy.context.view_layer.update()
 ctrl,panels,trays,all_items=shape(s,base,ref['drawers'])
 if mode=='verify':
  result=verify(s,base,all_items,ctrl)
  result.update(instance=key,project=sig,static=digest(sheet),program=digest(Path(__file__)),parts=[len(q)for q in all_items],span='三屉柜可动附件与静态整楼严格配套。仅在内存中装配。三块屉面沿宽向各收六毫米，保持纹理、面心与五金。')
  dest=d/(key+'_joinery.json')
  assert not dest.exists()
  dest.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
 elif mode in ('inspect','render','smoke'):
  for c,delta in zip(ctrl,[.0,.233,.0]):move(c,delta)
  cam=camera(s,base);bpy.context.view_layer.update()
  assert all(abs((c[0].matrix_world.translation-c[1]).x-amt)<.000001 for c,amt in zip(ctrl,[0,.233,0]))
  if mode=='render':
   from setup_room import render
   file=d/'inspection/access_yuhang';tag='cabinet'
   assert not (file/(tag+'.jpg')).is_file()
   render(s,{tag:dict(camera=cam.name)},file,[tag],1440,24)
   (file/'cabinet.json').write_text(json.dumps(dict(project=sig,program=digest(Path(__file__)),source=digest(record),image=digest(file/'cabinet.jpg'),eye=list(cam.location),opening=.233),ensure_ascii=False,indent=2)+'\n','utf8')
  if mode=='inspect':
   bpy.ops.object.select_all(action='DESELECT')
   obj=ctrl[1][0];obj.select_set(True);bpy.context.view_layer.objects.active=obj
   for screen in bpy.data.screens:
    for area in screen.areas:
     if area.type=='VIEW_3D':
      space=area.spaces.active;space.camera=cam;space.region_3d.view_perspective='CAMERA'
      space.overlay.show_overlays=True
      space.shading.type='SOLID';space.shading.color_type='MATERIAL'
      space.clip_start=.012
   # Mark the interactive file unsaved by leaving edits only in memory.
   print('本次已打开中屉。操作三屉柜请在大纲中选择对应空物体并按 G X。请另存为副本。',flush=True)
 else:raise ValueError(mode)
 assert digest(src)==sig
 print('CABINET',sig[:8],mode,flush=True)
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
