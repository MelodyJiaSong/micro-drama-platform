"""同一份总装工程拆出独立可下载的实景。所有导出恢复统一坐标、材质、门槛和宫内摄影机。"""
import os,sys;sys.dont_write_bytecode=True;sys.path.insert(0,os.path.dirname(__file__))
from levels import *
from lightwell import lintel
from repair import suffix
from anchors import metric
from mathutils import Matrix
def move(s):
 pack=defaultdict(list)
 for o in list(s.objects):
  if o.get('part')!='stonegate.tree':continue
  if o.name.startswith('枝干'):pack[suffix(o)//10].append(o)
  if o.name.startswith('林叶'):pack[suffix(o)//42].append(o)
 assert len(pack)==24 and all(len(t)==52 for t in pack.values())
 # Keep room for every west and east peripheral turning cell, including 135 outside the old crop.
 targets={0:(-11.791,.073),1:(-11.916,-5.799),2:(-10.364,3.843),3:(-8.113,4.699),4:(-11.126,-7.422),9:(-12.324,2.208),10:(-9.141,4.72),11:(-11.52,4.021),12:(10.783,.134),13:(10.474,-4.094),14:(11.967,3.288),15:(9.894,4.762),16:(11.017,-7.611),20:(9.718,-8.302),21:(11.41,1.441),22:(9.166,5.151),23:(11.259,2.489)}
 for tag,(x,y)in targets.items():
  nodes=pack[tag]
  trunk=next(o for o in nodes if o.name.startswith('枝干')and suffix(o)%10==0)
  p=center(trunk);dy=y-p.y
  edge=max((o.matrix_world@Vec(b)).y for o in nodes for b in o.bound_box)
  delta=Vec((x-p.x,min(7.908-edge,dy),0))
  for o in nodes:o.location+=delta
 # The photogrammetric root systems travel with their tree, not with the soil grid.
 roots={0:0,1:1,2:6,3:7,4:8,5:12,6:13,7:18,8:19,9:20}
 for o in list(s.objects):
  if o.get('part')!='outside.ferns'or not o.name.startswith('林根'):continue
  number=suffix(o)
  if number not in roots:continue
  key=roots[number];pos=targets.get(key)
  if not pos:continue
  o.location.x=pos[0];o.location.y=pos[1]
 # Trunks over the playable outer path are inspected in the physical survey.
 bpy.context.view_layer.update()
def strip(s,m,region):
 # No map split inside a building. The island project retains the entire GPS-free scene.
 remove=[];omit=set();portraits=set()
 if region=='north':
  parts=('maze.','island.');limit=-76
  omit.update('landing path forest spark willow guardianward mazestart mazeleaf mazepost lotusmaze mercy leafboard leafride leafturn island'.split())
 elif region=='pond':
  parts=('island.',);limit=-126
  omit.update('landing path'.split())
 else:return
 for o in list(s.objects):
  tag=o.get('part','')
  if tag.startswith(parts):remove.append(o);continue
  if tag=='outside.ferns'and o.location.y<limit:remove.append(o);continue
  if tag.startswith('blocking.')and tag.split('.')[1]in omit:remove.append(o);continue
  if o.type=='CAMERA':
   if o.name.split('_')[0]in omit or o.location.y<limit:
    portraits.add(o.name);remove.append(o);continue
  if tag.startswith('outside.')and o.type=='MESH' and tag not in ('outside.ocean','outside.mount','outside.back'):
   if max((o.matrix_world@Vec(q)).y for q in o.bound_box)<limit-.02:remove.append(o)
 m['cameras']={n:p for n,p in m['cameras'].items()if p['camera']not in portraits}
 m['rehearsal']=[a for a in m['rehearsal']if a['area']not in omit]
 bpy.data.batch_remove(ids=list(set(remove)))
 for i in range(3):
  for c in list(bpy.data.collections):
   if not c.objects and not c.children:bpy.data.collections.remove(c)
def select_cam(s,name):
 s.camera=s.objects[name]
 for screen in bpy.data.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    view=area.spaces.active;view.camera=s.camera;view.clip_start=.02;view.clip_end=826
    view.overlay.show_extras=False;view.overlay.show_floor=False
    view.region_3d.view_perspective='CAMERA';view.region_3d.view_camera_zoom=11.716;view.region_3d.view_camera_offset=(0,0)
def teach(s):
 # Native Blender text travels with a download, including its collection guide.
 f=bpy.data.texts.new('请先读 · 勘景与比例')
 f.write('''仙灵岛 / 水月宫 · 98 柔情版环境勘景
南立面石门中心是原点。北沿 +Y，东沿 +X。1 格实尺为 1 米。角色、动作仅用于测距。
01 主供殿，02 甬道，03 正门，04 丹房，05 清泉室，06 榻室，10 长桥与莲池，11 墓地，12 桃花九池。
在大纲视图查找相机，用 Ctrl + 数字键 0 指定机位。数字键 0 切换透视浏览，Shift + 反引号进入行走。
shrine_whole 俯瞰，shrine_open 剖视；stonegate_front 正面，stonegate_reverse 由内看桥，hallway_front 望入主厅。
想看站位，在「18 · 人体」打开显示与渲染开关。试卧请关掉 vow 组后再开 recline。勿把替身当作剧情人物或定装参考。
相机 plan 的剖视由近裁剪面完成，实体屋面和门楣保持在位。石材、透光高窗、后墙和视野外山形属于实景推断。
正式定装以项目资产库的原始五向图片及最新验收为准。工程内渲染只作勘景对照。
''')
def model(ver,k,source='v09'):
 dst=D/ver;dst.mkdir(exist_ok=True,parents=True)
 _,meta,s=load(source,k)
 move(s);strip(s,meta,'north')
 s.name=k;s['场地范围']='宫门、主殿、两翼、榻室、墓地、莲池长桥及南侧桃林。全岛总装含登岛海岸、峡谷和完整迷阵。'
 s['层级']='01主殿，02廊，03门户，04丹房，05清泉，06榻室，10池桥，11灵月墓，12花径，14天海远山，18替身。'
 s['状态说明']='苗人袭后，安葬前。28 号组可查看伏卧排演。'if k=='shuiyue_after'else '水月宫初访。宫后只有灵月旧墓，未逢袭击。'
 select_cam(s,'stonegate_front'if k=='shuiyue'else 'after_palace_front')
 teach(s)
 meta['studyArea']='north';meta['site']=k
 meta['grid']={name:[[list(pt),list(pos)]for pt,pos in sorted(table.items())]for name,table in metric(k=='shuiyue_after').items()}
 persist(dst,k,s,meta)
if __name__=='__main__':
 ver,*keys=sys.argv[sys.argv.index('--')+1:]
 for k in keys:model(ver,k)
