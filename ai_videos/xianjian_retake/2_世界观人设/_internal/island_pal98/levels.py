"""同源工程抽取。逐级移除细物、保留碰撞框、楼层、站位、门洞与机位，记录实际面数。"""
import os,sys;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from composition import *
from mathutils import Matrix
def persist(dst,k,s,meta):
 file=dst/(k+'.blend')
 if file.exists():raise FileExistsError(file)
 from identity import mark
 mark(s,k,dst.name,meta)
 bpy.context.view_layer.update()
 bpy.data.orphans_purge(do_recursive=True)
 bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,check_existing=False)
 output={**meta,'parent':meta['project'],'project':digest(file),'count':len(s.objects)}
 save(dst/(k+'_scout.json'),output)
 print('写入',k,len(s.objects),file.stat().st_size,flush=True)
 return output
def tally(s,k,n,file):
 names=set();meshsets=Counter();faces=draw=verts=0
 cams={};doorframes=defaultdict(list)
 for o in s.objects:
  if o.type=='CAMERA':
   cams[o.name]=[list(o.location),list(o.rotation_euler),o.data.lens,o.data.ortho_scale,o.data.clip_start]
  if o.type!='MESH':continue
  name=o.data.name
  draw+=len(o.data.polygons)
  if o.get('part','').endswith('.doors')or o.name.startswith(('石栏顶','过梁下框','正门槛')):
   doorframes[o.name]=[list(o.matrix_world@Vec(v))for v in o.bound_box]
  if name in names:continue
  names.add(name);faces+=len(o.data.polygons);verts+=len(o.data.vertices)
  meshsets[o.get('part','')]+=len(o.data.polygons)
 def pin(e):return hashlib.sha256(json.dumps(e,sort_keys=True).encode('utf8')).hexdigest()
 out=dict(level=n,file=file.relative_to(Path.cwd()).as_posix(),bytes=file.stat().st_size,sha256=digest(file),scene=s.name,meshes=len(names),objects=len(s.objects),polygons=faces,evaluatedInstances=draw,vertices=verts,groups=dict(meshsets),cameras=len(cams),optics=pin(cams),doorframes=len(doorframes),structure=pin(doorframes),libraries=[lib.filepath for lib in bpy.data.libraries],unpacked=[i.name for i in bpy.data.images if i.users and i.source in ['FILE','TILED']and not i.packed_file])
 return out
def prune(s,lod,family):
 discard=[];purged=Counter();reset=set()
 for o in list(s.objects):
  if o.type not in ('MESH','FONT','CURVE','SURFACE'):continue
  name=o.name.split('.')[0];tag=o.get('part','')
  if tag.startswith('blocking.'):continue
  zap=False
  if lod==1:
   if tag in ('forest.bud','tomb.memorial','outside.reeds','stonegate.spray','outside.back'):zap=True
   if tag=='outside.ferns'and name.startswith('蕨叶'):zap=True
   if tag.startswith('forest.')and name.startswith('花径与落英'):zap=True
   if tag in ['outside.foreshore','outside.bank','forest.fringe'] and name.startswith('叶片'):zap=True
   if tag in ('stonegate.bush','stonegate.gardenedge')and name.startswith(('叶丛','叶片')):zap=True
   if name.startswith(('气泡','碎花','贴水睡莲','落英','山脚竹叶','野草','护像叶脉')):zap=True
  if lod==2:
   if tag in ('outside.ferns','outside.foreshore','outside.bank','tomb.tuft','stonegate.gardenedge','stonegate.bush','forest.fringe'):zap=True
   if tag in ('forest.garden','island.groves','island.ravine')and name.startswith(('叶片','嫩叶','竹叶')):zap=True
   if name.startswith(('叶片','林叶','冢草','稀疏树冠','枝桠','圆砾散铺','釉口余光','衣裾纹','刻字笔触','釉面裂纹','墙面短缝','竹簟纹','花针','幔纹','板缝','莲心','花蕊','香灰','花藕','香纹','云纹','莲瓣','蕊点','折枝','冠饰','额珠','风铃','杯纹')):zap=True
   if tag in ('island.pebble','lotus.design')and name.startswith(('退潮漂石','桥面阴刻','花纹','踏线','刻纹')):zap=True
   for mod in list(o.modifiers):
    if mod.type in ('BEVEL','SUBSURF','WEIGHTED_NORMAL','DISPLACE'):o.modifiers.remove(mod)
  if lod==3:
   if tag in ('outside.mount','forest.garden','lotus.nymphaea','stonegate.tree','tomb.edge','tomb.soil','island.pebble','stonegate.ground','stonegate.bush','outside.reeds','maze.leaves','lotus.design','outside.ocean')and not name.startswith(('墓园草地','东回转草径','西回转草径','草甸与野径','石径褐土')):zap=True
   if tag in ('forest.gully','island.groves')and name.startswith(('山桃','竹林','林梢','岸石')):zap=True
   if name.startswith(('仰覆莲瓣','玉带','榫缝','雕花','颈纹','廊顶小楣','柱顶','花丝','莲花','滴水','瓦当','筒瓦脊','瓦片搭缝','衣纹','提花','发髻','发丝','袖褶','云栏','璎珞','冠珠','修指','花瓣','灯芯','浮叶','花萼','莲蕊','莲杆','烛焰','布褶','光圈','细腰线','回边','石棱','匾心边线','切缝','金线','窗格','透窗纹','阴刻','纹饰','小砾','碎石','晒线','筒瓦','脊饰','细笋','蜡泪'))and not tag.endswith('.doors'):zap=True
  if zap:
   purged[tag]+=1;discard.append(o)
 if not discard:raise RuntimeError('没有可裁细节')
 bpy.data.batch_remove(ids=discard)
 if lod==3:
  # LOD3 retains a light-weight water surface for staging, with real world altitude.
  geo=bpy.data.meshes.new('水位基准')
  geo.from_pydata([(-287,-348,-.4),(243,-348,-.4),(243,192,-.4),(-287,192,-.4)],[],[(0,1,2,3)])
  m=bpy.data.materials.new('水位 · 青碧');m.diffuse_color=(.063,.167,.161,1);geo.materials.append(m)
  o=bpy.data.objects.new('水位基准',geo);o['part']='outside.ocean';s.collection.objects.link(o)
  for a in bpy.data.screens:
   for area in a.areas:
    if area.type=='VIEW_3D':area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
 # No previous file is touched by this process.
 bpy.data.orphans_purge(do_recursive=True)
 bpy.context.view_layer.update()
 print('精度降级',lod,len(discard),len(s.objects),flush=True)
 return dict(purged)
def make(ver,k):
 dst,meta,s=load(ver,k)
 out=dst/'lod'/k;out.mkdir(parents=True,exist_ok=True)
 files=[dst/(k+'.blend')]
 note={0:'完整可拍模型与实尺度走位。',1:'去除远处细叶及分散植被，保留墙身、构件与道具。',2:'去除细部雕纹和高频植被，保留主要陈设与结构。',3:'清理远山及散点小构件，用于快速定轴和走位。'}
 levels={}
 for q in range(4):
  if q>0:
   reductions=prune(s,q,k)
   s['分级']=note[q];s['来源摘要']=meta['project']
   link=out/(f'{k}_LOD{q}.blend')
   if link.exists():raise FileExistsError(link)
   bpy.ops.wm.save_as_mainfile(filepath=str(link),compress=True,check_existing=False)
   files.append(link)
  levels[q]=dict(method=note[q],dropped=reductions if q else {})
 old=None;errors=[];basecam=None
 for q,file in enumerate(files):
  bpy.ops.wm.open_mainfile(filepath=str(file));scene=bpy.context.scene
  bpy.context.view_layer.update();stats=tally(scene,k,q,file)
  if stats['libraries']or stats['unpacked']:errors.append('依赖 '+str(q))
  if old is not None and (stats['polygons']>=old['polygons'] or stats['evaluatedInstances']>=old['evaluatedInstances']):errors.append('级差 '+str(q))
  if basecam and any(stats[tag]!=basecam[tag]for tag in ('cameras','optics','doorframes','structure','scene')):errors.append('门框或机位 '+str(q))
  if not basecam:basecam=stats
  old=stats
  print(k,q,stats['polygons'],stats['cameras'],stats['doorframes'],flush=True)
  levels[q].update(stats)
 assert levels[0]['sha256']==meta['project']
 save(out/'inspection.json',dict(instance=k,project=meta['project'],levels=levels,issues=errors))
 if errors:raise RuntimeError(errors)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:make(ver,k)
