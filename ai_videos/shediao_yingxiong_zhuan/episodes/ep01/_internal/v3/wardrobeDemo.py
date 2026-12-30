import bpy,sys,json
from pathlib import Path
from mathutils import Vector
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V))
from sitprobe import opening,save,simple
def boxes(place,stills,names):
 s,_,p,m=opening(place)
 allnames=names.split(' ')
 q=[]
 for f in stills:
  s.frame_set(f)
  for ob in list(s.objects):
   if simple(ob).split(" ")[0]not in allnames or (len(stills)>1 and f!=stills[0] and simple(ob) not in ['素服包','稻草','斗篷','箭','惊马之箭','刀','革索','牵索','矛','马头','马身','马鞍','缚腕拖绳']):continue
   if ob.type not in ('CURVE','MESH'):continue
   b=[ob.matrix_world@Vector(x) for x in ob.bound_box]
   q.append([f,ob.name,ob.parent.name if ob.parent else None,[[round(mode(t),3)for t in zip(*b)]for mode in [min,max]],ob.hide_render,ob.data.materials[0].name if len(ob.data.materials)>0 else ''])
 save(V/'retake'/('details_'+place+'.json'),q)
 print(place,len(q),flush=True)
boxes('market',[33],'地形 楼 宅 竹篓 柱子 灯笼 布卷 立篾 木台 地表 地表细部 灯罩 围篾 实景校订 碗 梁柱 马身 马头 实景校订 · 临安街巷')
boxes('stop',[1,131,193,345,411,485],'前壁 檐柱 床架 被褥 枕头 帐子 稻草 木墙 板条 桌面 案足 瓷瓮 帐缝 灯芯 素服包 白花 斗篷')
boxes('turn',[119,140,217,246,312],'马头 马身 马鞍 牵索 矛 刀 革索 盔 披肩 甲衣 护颊 蒙面 甲片 箭 惊马之箭 老干')
boxes('road',[81,784,1205,1471],'岔路口路标 马头 马身 马鞍 盔 披肩 甲衣 护颊 蒙面 甲片 蹄印 灯芯 老干 缚腕拖绳')
