"""Replace only the unapproved bedroom in both inn states. All measurements are in metres."""
from pathlib import Path
import sys,re,collections
work=Path(__file__).resolve().parent;sys.path.insert(0,str(work))
from setup_room import *
from storage_merge import relocate,store_cameras
from cellar import create_store,STORE
version=sys.argv[sys.argv.index('--')+1]
assert re.fullmatch(r'm[0-9]+',version)
folder=w/version
folder.mkdir(exist_ok=True)
origin=w.parent/'instances'
def savefile(f):
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=True)
def bounds(o):
 pts=[o.matrix_world@V(v)for v in o.bound_box]
 return [f(p[k]for p in pts)for f in (min,max)for k in range(3)]
def oldWing(scene):
 gone=[];trim=[];changed=[];tiles=[];records=[]
 for c in list(scene.collection.children):
  if c.library:
   assert c.name=='卧房 · 窗边棋局与盆景'
   scene.collection.children.unlink(c)
 for lib in list(bpy.data.libraries):
  assert 'bed_detail688' in lib.filepath
  bpy.data.libraries.remove(lib)
 for o in list(scene.objects):
  label=o.name.split('.')[0]
  if o.type=='CAMERA':continue
  if o.type=='LIGHT':
   if (o.location-V((7.5,0,6.72))).length<.1 or (o.location-V((7.5,4,6.72))).length<.1:gone.append(o)
   continue
  if o.type!='MESH':continue
  a,b,c,d,e,f=bounds(o);x,y,z=(a+d)/2,(b+e)/2,(c+f)/2
  if any(k.name.startswith('房间 · bed')for k in o.users_collection):
   gone.append(o);continue
  if label.startswith('二层细作') and a>5 and b>2 and c>=3.58 and f<7.21:
   gone.append(o);continue
  if label.startswith('构件与植被') and d>5 and f>3.6:
   # a mixed detail mesh also carries items from several unaffected rooms
   mesh=o.data.copy();bm=bmesh.new();bm.from_mesh(mesh)
   pool=set(bm.verts);verts=set();samples=[]
   while pool:
    v=pool.pop();workset=[v];chunk={v}
    while workset:
     v=workset.pop()
     for edge in v.link_edges:
      u=edge.other_vert(v)
      if u in pool:pool.remove(u);workset.append(u);chunk.add(u)
    pts=[o.matrix_world@v.co for v in chunk]
    center=(sum(pts,V((0,0,0)))/len(pts))
    if center.x>=4.97 and center.y>-1.87 and center.z>3.6:
     assert min(a.z for a in pts)>3.365 and min(a.x for a in pts)>4.7,(o.name,tuple(center))
     verts.update(chunk);samples.append([round(v,3)for v in center])
   if samples:print('trim',o.name,len(samples),samples[:4],flush=True)
   if verts:
    assert not any(a in verts and b not in verts or b in verts and a not in verts for a,b in (ed.verts for ed in bm.edges)),o.name
    trim.append((o.name,len(verts)));bmesh.ops.delete(bm,geom=list(verts),context='VERTS')
    bm.to_mesh(mesh);o.data=mesh
   bm.free();continue
  if label in ['墙裙','格窗','楣板','格','棂']and c>3.59 and y>5.74:
   if a>=4.98:gone.append(o)
   elif d>4.98:
    o.dimensions.x=4.98-a;o.location.x=(4.98+a)/2;changed.append(o.name)
   continue
  if label=='柱' and x>4.9 and y>5.87 and z>4:gone.append(o);continue
  if label in ['门楣','垫脚','门框','房门侧墙']and abs(x-5)<.02 and y>=-1.5 and z>3.61:
   gone.append(o);continue
  if label=='隔墙' and x>5 and y>1.99 and z>3.61:gone.append(o);continue
  if label=='山墙' and x>9.7 and z>3.61:
   o.dimensions.y=4;o.location.y=-4;changed.append(o.name);continue
  if label=='楼板' and x>5:
   o.dimensions.x=1.6;o.location.x=4.20;changed.append(o.name);continue
  if label in ('坡瓦','檐口','脊') and d>10.34 and a<-10.3 and z>7:
   o.dimensions.x+=2.5;o.location.x+=1.25;changed.append(o.name)
  if label=='筒瓦' and x>10.33 and z>7:tiles.append(o)
 print('remove',collections.Counter(t.name.split('.')[0]for t in gone),'trim',trim,'wing',changed,'tiles',[t.name for t in tiles],flush=True)
 for o in gone:
  records.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
 assert len(tiles)==2
 for o in tiles:
  for j in range(1,12):
   k=o.copy();k.data=o.data;k.location.x+=.233*j;o.users_collection[0].objects.link(k)
 bpy.context.view_layer.update()
 return dict(removed=records,trimmed=trim,rescaled=changed)
def aim(s,k):
 cam=s.objects['bed' if k=='yuhang' else 'after_bed'];s.camera=cam
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type!='VIEW_3D':continue
   space=a.spaces.active
   space.camera=cam;space.overlay.show_overlays=False
   space.shading.color_type='MATERIAL';space.shading.type='SOLID'
   space.shading.show_cavity=True;space.shading.cavity_type='BOTH'
   space.shading.studiolight_rotate_z=1.8
   space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=6
   space.region_3d.view_distance=4.9;space.region_3d.view_location=coords((3.72,3.25,1.1))
 for o in list(bpy.context.selected_objects):o.select_set(False)
 bpy.context.view_layer.objects.active=s.objects['暗板 · 提起（X 轴 −88°）']
def byname(s,prefix):
 a=next((o for o in s.objects if o.name.split('.')[0]==prefix),None);assert a,prefix
 return [a.name,*[round(q,5)for q in a.location]]
def consolidate(k,pins,path):
 orig=origin/k/f'{k}_688.blend'
 bpy.ops.wm.open_mainfile(filepath=str(orig))
 s=bpy.context.scene
 assert s.name==k
 old=oldWing(s)
 layout=json.loads((origin/k/'layout688.json').read_bytes())
 from wings import remodel
 old['lodge']=remodel(s,layout,k!='yuhang')
 floorpath=folder/'store_module689.blend'
 with bpy.data.libraries.load(str(floorpath),link=True,relative=True) as (src,des):des.collections=[STORE]
 s.collection.children.link(des.collections[0])
 suffix='.001' if k=='yuhang_after'else ''
 col=s.collection.children['房间 · bed'+suffix]
 with bpy.data.libraries.load(str(path),link=True,relative=True) as (src,des):des.collections=[MODULE]
 col.children.link(des.collections[0])
 bpy.context.view_layer.update()
 print('linked',k,len(col.all_objects),flush=True)
 R,o=hatch_in(s)
 from sash import casements
 casements(R)
 from hinged695 import pair
 pair(R)
 s['南门两扇']='展开逍 · 04b，选开门 · 西扇或东扇，沿 Z 转动。西扇 −172°，东扇 +172° 时让开北廊，Alt+R 闭门。'
 s["四扇窗"]="展开逍 · 03b，选开窗轴，西扇沿 Z 旋转 78°，东扇 −78°。Alt+R 闭合。默认全闭。"
 cam=setup_views(s,k!='yuhang')
 storeviews=store_cameras(s,k!='yuhang')
 save(folder/(k+'_storeviews.json'),storeviews)
 s['柴房入口']='store 或 after_store。沿柴堆向上，单杆直达卧房。'
 s['柴房模块']=digest(floorpath);s['柴房复走']=digest(w/'game/grid_lower.json')
 s.collection.children.unlink(R.root);col.children.link(R.root)
 s['实机']='PAL98 · G001 / 以一步 0.50 米换算，尺寸为布景估值。'
 s['卧房入口']='bed 或 after_bed。选中暗板并沿 X 转 -88° 打开，Alt+R 闭合。'
 s['空间用途']='排机位和验证走位。不得截取三维画面充当生成背景。'
 s['房间模块']=digest(path);s['复走记录']=digest(w/'game/grid.json')
 aim(s,k);config(s);bpy.context.view_layer.update()
 if k=='yuhang':
  layout['bed']=dict(anchors={**pins,**R.pins},materials=['weathered_wood','walnut','natural_linen','straw','aged_brass','earthenware','vermilion_lattice'],views={n:a for n,a in cam.items()if n in ('front','reverse','side','wide','plan')})
  layout['store']=dict(anchors=json.loads((folder/'store_pins.json').read_bytes()),materials=['weathered_wood','split_wood','grey_tile','glazed_pottery','vermilion_lattice'],views={n:a for n,a in storeviews.items()if n in ('front','reverse','side','wide','plan')})
 save(folder/(k+'_layout.json'),layout);save(folder/(k+'_views.json'),cam)
 save(folder/(k+'_delta.json'),old)
 for key in layout:
  if s.get('取景_'+key): save(folder/(k+'_'+key+'views.json'),json.loads(s['取景_'+key]))
 bpy.ops.file.pack_libraries()
 result=folder/(k+'_689.blend')
 savefile(result)
 bpy.ops.wm.open_mainfile(filepath=str(result));s=bpy.context.scene
 assert len(bpy.data.libraries)==2 and all(l.packed_file is not None for l in bpy.data.libraries)
 print('projects',s.name,len(s.objects),len(s.collection.children[colname:='房间 · bed'+suffix].all_objects),flush=True)
 problems=[]
 for key,row in layout.items():
  for tag,(name,*pos) in row['anchors'].items():
   obj=s.objects.get(name)
   if not obj or (obj.location-V(pos)).length>.002:problems.append((key,tag,name,pos,list(obj.location)if obj else None))
  for n in row['views'].values():
   if not s.objects.get(n['camera']):problems.append(n['camera'])
 print('problems',problems,flush=True);assert not problems
 print('OK',result,digest(result),flush=True)
def build():
 module=folder/'bed_module689.blend'
 r=construct()
 # centre generated path/cloth data on the actual form before freezing any anchor
 pins=r.pins
 for tag,q in pins.items():
  o=r.scene.objects[q[0]]
  if (o.location-BASE).length<.0001 and o.type=='MESH':
   center=sum((V(v)for v in o.bound_box),V((0,0,0)))/8
   o.data.transform(Matrix.Translation(-center));o.location+=center
   q[1:]=[round(i,5)for i in o.location]
 save(folder/'pins.json',pins)
 savefile(module)
 r2=create_store()
 save(folder/'store_pins.json',r2.pins)
 savefile(folder/'store_module689.blend')
 for k in ('yuhang','yuhang_after'):consolidate(k,pins,module)
if __name__=='__main__':
 if '--pairs' in sys.argv:
  for k in (sys.argv[sys.argv.index('--pairs')+1:] or ['yuhang','yuhang_after']):consolidate(k,json.loads((folder/'pins.json').read_bytes()),folder/'bed_module689.blend')
 elif '--reuse' in sys.argv:
  other=w/sys.argv[sys.argv.index('--reuse')+1]
  import shutil
  for nm in ['bed_module689.blend','pins.json','store_module689.blend','store_pins.json']:shutil.copyfile(other/nm,folder/nm)
  for k in ('yuhang','yuhang_after'):consolidate(k,json.loads((folder/'pins.json').read_bytes()),folder/'bed_module689.blend')
 else:build()

