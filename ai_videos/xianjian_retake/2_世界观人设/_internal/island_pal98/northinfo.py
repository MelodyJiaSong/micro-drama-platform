"""水月宫的实机观察、空间意图与模型定位。控制点位于各节点局部坐标原点。"""
import json,hashlib
from survey import root,sha,dump
from tools import environment_review as er
get=lambda p:json.loads(p.read_bytes())
parts=['stonegate','hallway','palace','pill','clearwell','vow']
coll=dict(zip(parts,['03 · 水月宫门与门前路','02 · 金边红毯甬道','01 · 主供殿','04 · 丹房与西甬道','05 · 清泉室与东甬道','06 · 榻前侧室']))
door={
 '正门槛':['stonegate','hallway'],'南廊进殿':['hallway','palace'],'西廊去丹房':['palace','pill'],'东廊去清泉室':['palace','clearwell'],'清泉室入侧室':['clearwell','vow']}
origin={'isles':([0,0,0],[530,720,152]),'shuiyue':([0,10,3.5],[32,51,17]),
 'inner':([0,20.8,3.75],[28,28,15]),'inner.level1':([0,20.8,3.75],[27,27.8,14.6]),
 'shuiyue.stonegate':([0,-4.25,2.6],[25,20.5,9.8]),'shuiyue.hallway':([0,4.48,2.75],[4.6,10.2,8.5]),
 'shuiyue.palace':([0,15.12,4],[25.4,13.68,11.8]),
 'shuiyue.pill':([-5,26.9,2.3],[10.86,12.55,8.8]),'shuiyue.clearwell':([5,26.9,2.3],[10.86,12.55,8.8]),
 'shuiyue.vow':([.25,24.37,2.14],[7.1,5.26,7.2])}
surface=dict(palace=['冷青拼石墙','浅砂色矿石地坪','旧铜坐像与兽足炉','两尊白石立像','金线朱毯与绒垫','深褐供案与朱蜡'],
 hallway=['青石立框与内嵌墙板','砂石地面','双道细金线朱毯','木石屋架'],
 stonegate=['青灰石墙与矩形石过梁','黛青筒瓦','刻字匾额','褐灰卵石路','白花与红花灌丛','临水风化立像'],
 pill=['冷灰石墙','浅色砂石','浅木隔架','白瓷收口瓶'],
 clearwell=['青灰墙身','浅砂色地面','水下石阶','青碧池水与淡莲','磨面铜镜'],
 vow=['青灰石墙、石榻','素竹席与褐色硬枕','暗朱织物','素瓷瓶、花枝与角烛'])
notes={
 'isles':('98 柔情篇。渡船抵滩，经林路、浮叶石阵、桃林花池、长桥进入水月宫。','六处相接的场地共用米制坐标，以宫门门槛为原点，向北为 +Y。','在编辑器切换场地时保留相同轴向。节点尺寸是收容活动空间的定位包围盒。','实机场景 15 至 21。地平线以外海域、垂直高差与整岛海拔为低置信度延伸。'),
 'shuiyue':('双立像之后，石子路弯向一座横长窄门，室内纵廊接横殿。两条外侧林路通向宫后。','两翼同层，前门居中。石廊在左右两端收窄形成层次。','门楣南面是坐标原点。前场保留绕行支路，门前不设高台和拜殿阶梯。','地图 20、21，首访 268 至 290，重访 380 至 388。看不见的屋面组合、窗高及光源按实景推定。'),
 'inner':('主供殿有左右支路，供台不正对入口。丹房和清泉室分列其后。','采用同一承重墙与连续地坪。保持门、厅与后侧两翼的相对方向。','宫门及廊在室内南侧，供台贴西墙，丹房在西北，清泉室在东北。','地图 21 的两次独立通走。不可见梁架与屋面坡度为设计选择。'),
 'inner.level1':('实机从甬道走入供殿，经两侧方口进入后部，全程没有换层。','只设实机可核实的这一层。侧室从池侧进入，避免从供台后凭空加门。','地面以 ±0.00 米为准。池内台阶、榻面与供案另计。','基准与遇袭后完整可达图分别测量，不以无碰撞空壳替代陈设。'),
 'stonegate':('两尊望向来路的立像靠近桥头，穿过灌木与碎石小径可入窄方口。墙面分格，石匾题水月宮。','保留自门向外看桥的斜向视廊。墙身为石青，不另装木门或石狮。','屋面转角、石门楣及两侧背墙均可绕近。门槛通往红毯甬道。','地图 20 的 268 至 274，另见二访 380。门宽、侧墙厚与高低檐按站立尺度推定。'),
 'hallway':('从门槛顺着窄而长的朱毯到横向大殿，地面两边露浅色。','冷石廊用高位采光，在南北开口保留自然亮差。','毯边两道金线。沿中轴走 8.96 米到供殿，入殿后向左转身看像。','实机 277、290、381。毯长与方向可见，廊顶、梁与窗为实景推断。'),
 'palace':('长案前后有红烛，后供台为一铜两白的造像。案前红毯有两枚跪垫，兽足炉在毯外。角上石座承木匣。','横向宽厅，西墙供奉。南入后左转，北侧分支分别至丹房、清泉室。','保留灯案、香炉和跪垫之间的通行余量。遇袭前后供器与门洞不移动。','实机 278 至 282、382 至 388。灯光衰减、石材微表面与高窗形制为艺术推断。'),
 'pill':('三座同高的双层药架沿墙排列，每层五瓶。站在架前可以沿墙移动。','西侧廊进入，瓷瓶按层分立，保留伸手取瓶与双人站位。','三组十瓶，瓶身、领口与承托分别建模。影片借入池边的药架属另一状态。','地图 21，实机 284 至 287。架厚与层高为根据人手可及高度的推断。'),
 'clearwell':('内室方池中有莲，水阶靠对墙，圆镜在上方。池边另有通向榻室的方口。','池岸可通行。让池水反光照到石壁，室内不设第二面镜。','由主殿东北口进入，可以绕池，侧门通榻前。与室外桃林沐浴池分开。','实机 283 及清泉室全域复走。镜材、池深和高窗为实景推断。'),
 'vow':('池室相邻的榻前有枕席、角烛、花几与红毯。只有一个通往池边的开口。','保留绕榻进门、站谈与坐卧，不另开套间。','榻侧通身，门开向清泉室。寝具与花几不占门道。','地图 21 复走。宫中夜话取景于此；人物对房间的专属归属证据不足，未另造姥姥卧房。')}
notes={('shuiyue.'+z if z in parts else z):note for z,note in notes.items()}
limits='室内门洞关系和主要陈设见实机。不可见高窗、梁瓦、墙厚、照度与米制换算为实景推断。'
after='遇袭后，安葬前。低照度、残烛与踩踏痕为美术推断。伏卧替身在第 28 组单独开关；实机未见倒灯、移垫或整墙坍塌。'
def distance(a,b):return [round(x-y,6)for x,y in zip(a,b)]
def mapdata(path,inst,cards,measure,cam):
 names=get(root.parent/'bed689/l08/shuiyue_map.json')
 data={}
 for c in cards:
  m=names[c];zone=m['room'];pos={}
  for key,(obj,*_)in m['anchors'].items():
   item=measure['items'][obj]
   pos[key]=[obj,*[round(i,6)for i in item['position']]]
  views={v:measure['cameras'][cam[c]+(''if v=='default'else'_'+v)]for v in ['front','reverse','side','wide','plan','default']}
  mats=list(surface[zone])
  if inst in ('shuiyue_cut','shuiyue_wedding'):
   for name,record in measure['items'].items():
    label=record.get('label','')
    if label in ('接戏药瓶','榻面锦衾','喜烛1','喜烛2')or label.startswith('池侧搁板'):
     pos[label]=[name,*[round(i,6)for i in (record['center']if label=='榻面锦衾'else record['position'])]]
   if inst=='shuiyue_cut':
    assert '接戏药瓶'in pos and '池侧搁板6'in pos
    mats.extend(['双层深褐木板','乳白瓷瓶'])
   else:
    assert '榻面锦衾'in pos and '喜烛2'in pos
    mats.extend(['胭脂生绢','细金滚边','双烛暖光'])
  data[c]=dict(anchors=pos,room=zone,materials=mats,views=views)
 dump(path,data)
 return data
def checkgrid(parent,k,tech,s,layout):
 result=dict(site=k,project=tech['project'],layout=sha(layout),issues=tech['issues'],mesh=sha(parent/(k+'_technical.json')))
 for section,folder,title in [('entrance','stonegate','殿前'), ('interior','sanctuary_after'if k=='shuiyue_after'else'sanctuary_stable','主殿与两翼')]:
  f=root/'traversal'/folder/'survey.json'
  pts,blocked=er.check_grid(get(f));arr=s['grid']['stonegate'if section=='entrance'else'shuiyue']
  assert set(tuple(x[0])for x in arr)==pts
  edges=sum((x+1,y)in pts for x,y in pts)+sum((x,y+1)in pts for x,y in pts)
  measured=next(q for q in tech['survey']if q['name']==title)
  assert measured['samples']>=edges and not measured['events']and not tech['cast']['collisions']and not tech['dependencies']
  result[section]=dict(grid=sha(f),standing=len(pts),neighbours=edges,blocked=len(blocked),sampled=measured['samples'],projection=sha(parent/(k+'_scout.json')))
 if parent.name in ('north05','dress06','dress07'):
  # 全殿与殿前的连续行走用稳定结构底图。送审的剧情档按实测范围另列，不能相互代作。
  result['分区实走']={}
  from bundles import scope
  areas={'shuiyue':parts,'shuiyue_after':['stonegate','hallway','palace'],'shuiyue_cut':['clearwell'],'shuiyue_wedding':['vow']}[k]
  for area in areas:
   tag,ch,num,_,_=scope(k,area,parent.name)
   q=root/'traversal'/tag/'survey.json'
   actual=get(q)
   assert actual['checkpoint'].endswith(f'ch{ch}/before{num}.rpg')
   assert sha(root.parents[2]/actual['checkpoint'])==actual['sha']
   pts={tuple(x)for x in actual['seen']}
   grid={tuple(x[0])for x in s['grid']['stonegate'if area=='stonegate'else'shuiyue']}
   assert pts&grid
   result['分区实走'][area]=dict(游戏地图=actual['map'],检查点=actual['checkpoint'],存档摘要=actual['sha'],行走表=sha(q),实测可达=len(pts),实测阻挡=len(actual['blocked']),与全区底图重合=len(pts&grid),底图另含=len(grid-pts),该档另含=len(pts-grid),说明='坐标按同一张游戏地图比对。剧情存档可含宫外或其他房间的可达格，入口、换图与剧情阻挡另记，不视作模型新增或减少。')
 dump(parent/(k+'_evaluation.json'),result)
 return result
