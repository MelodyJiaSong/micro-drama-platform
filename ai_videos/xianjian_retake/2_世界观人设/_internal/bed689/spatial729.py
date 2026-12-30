"""从同一套整楼工程坐标更新空间树。只登记有测量的连接。"""
import json,math
from pathlib import Path
from framepack729 import routes,cases
def apply_site(tree,site,m,R,read,sha,put,freeze,projects,proofs,survey,book):
 n=tree['nodes']
 through=[read(m/(key+'_through.json'))for key in ('yuhang','yuhang_after')]
 for index,t in enumerate(through):
  assert t['project']==projects[index]['sha256']and not t['incomplete'] and not t['contacts']
  assert len(t['measurements'])==21 and len(t['portals'])==9
  for name,r in t['measurements'].items():
   points=r['trace']
   expected=len(points) if name=='上楼梯' else 1+sum(max(1,math.ceil(math.dist(a,b)/.045))for a,b in zip(points,points[1:]))
   assert r['stations']==expected and expected==through[0]['measurements'][name]['stations'],(name,expected,r['stations'])
  assert all(not (r['gaps']or r['contacts']or r['blocked']) for r in t['measurements'].values())
  assert t['portals']==through[0]['portals']
  assert len(t['measurements']['上楼梯']['steps'])==22
 footprint=site['buildings'][0]
 assert all(all(x[k]==footprint[k]for k in ('main','yard','threshold','jamb')) for x in site['buildings'])
 add=lambda a,b:[round(x+y,6)for x,y in zip(a,b)]
 sub=lambda a,b:[round(x-y,6)for x,y in zip(a,b)]
 def centre(b):return [round((x+y)*.5,6) for x,y in zip(*b)]
 def size(b):return sub(b[1],b[0])
 def pose(origin,span):return dict(origin=origin,size=span,yaw=0.)
 for k in ('main','yard'):
  assert all(1<dim<80 for dim in size(footprint[k]))
 off=sub([0,0,0],footprint['threshold'])
 assert off==[-3.4,12.5,0.0]
 site.update(format='yuhang-location/v2',blenderToWorld=off,opening=add(off,[7.75,5.2,3.6]),measurement='沿用街道取材的 14 格和原主门中心。卧房、柴房的步幅分别换算。西厨、跨层梯和东翼接入两层格扇，后界覆盖新增布景。院内米制为拍摄设定。')
 yard=footprint['yard'];core=footprint['main']
 low,high=site['scope']
 # Grow only when necessary and keep the historical town frame fixed. Other
 # streets must not move when the street beside the inn is lengthened.
 home=centre([low,high])
 saved=n['town']['placement']
 assert saved['origin']==home and saved['yaw']==0.
 for i,size0 in enumerate(saved['size']):
  assert abs(high[i]-low[i]-size0)<1e-6
  assert abs(low[i]+size0/2-home[i])<1e-6

 for i,(lo,hi) in enumerate(zip(add(off,yard[0]),add(off,yard[1]))):
  margin=math.ceil(max(0.,low[i]-lo,hi-high[i]))
  low[i]-=margin;high[i]+=margin
 assert centre([low,high])==home
 boxes={'f1':[[-14,-12.5,0],[12.5,6,3.6]],'f2':[[-14,-12.5,3.6],[12.5,6,7.2]]}
 n['town']['placement']=pose(centre([low,high]),sub(high,low))
 assert n['town']['placement']['origin']==saved['origin']and all(x>=y for x,y in zip(n['town']['placement']['size'],saved['size']))
 assert {k:v for k,v in saved.items()if k!='size'}=={k:v for k,v in n['town']['placement'].items()if k!='size'}
 n['yuhang']['placement']=pose(sub(add(centre(yard),off),centre([low,high])),size(yard))
 n['main']['placement']=pose(sub(centre(core),centre(yard)),size(core))
 for k,f in boxes.items():n[k]['placement']=pose(sub(centre(f),centre(core)),size(f))
 n['yuhang.sickbed']['parent']='f1'
 rooms={
  'sickbed':[[-2.,-1.,0.],[7.08,6.,3.6]],
  'bed':[[5.,-.5,3.6],[12.5,6.,7.2]],
  'store':[[7.08,-1.,0.],[12.50,6.,3.6]],
  'middle':[[-2.5,-.5,3.6],[5,6.,7.2]],
  'west':[[-10.,-.5,3.6],[-2.5,6.,7.2]],
  'annex':[[-8.,-1.,0.],[-2.,6.,3.6]],
  'lower':[[-14.,-1.,0.],[-8.,6.,3.6]],
  'kitchen':[[-14.,-9.56,0.],[-6.,-1.,3.6]],
  'loft':[[-10.11,-12.5,3.6],[12.5,-.5,7.2]],
  'hall':[[-8.25,-12.5,0.],[12.5,-.94,3.6]],
  'inn':yard}
 notes={
  'bed':('从偏西的南格扇进屋，左手有两轴画、角柜、矮凳、屉柜和低格盘。西北靠墙是矮榻，东北设书案，东南立两排书架。床脚暗口通向柴房。','西墙三只抽屉均可拉出 25 厘米。房间外廓 7.50 × 6.50 米，架间净宽 1.076 米。低格盘只还原可见方格，不设棋子。床头背后保留木墙，两组外推窗分别在床尾以东和书案上方。'),
  'store':('从大堂北侧的格扇进柴房。西墙边有两组酒坛，西北柴堆可攀，过杆顶进入逍遥卧房。东边沿墙堆柴，中央留出灰砖地。','房间外廓 5.42 × 7.00 米。两组酒坛分别为八只、三只，另有两只木桶。灰褐方物按实机位置做成编织垫，游戏没有显示它的用途。'),
  'sickbed':('从一楼大堂的楼梯脚向东，先到李大娘卧房。房内灰砖地，东北侧帐床，邻床有一盆花，东侧木方桌，桌旁一把木椅。','一楼的南格扇与柴房南门同墙。定装使用红褐锦被、米色纱帐、床边一盏矮灯、四扇格窗和桌上的壶与碗。靠床的北窗能望见屋瓦。'),
  'hall':('一楼北墙的两扇门分别通往大娘卧房和柴房。西侧过砖廊去厨房。三席错开，西边是柜台和木梯。','从柴房出门可直行至黑陶壶一桌。中席白壶，南席白瓶。打斗后中席凳倒茶洒。标示范围包含楼梯和转角。'),
  'loft':('木梯通至西侧转角。往东依次是西客房、中客房和逍遥卧房。尽端有盆花。','回廊从西侧转向东，栏外挑空可俯看茶座。标示范围是两段回廊的共同外接框。'),
  'west':('从二楼西转角到第一道可进入的格扇。桌上花瓶和茶具，桌边三椅，西墙立轴，北面偏东有帐床。','三幅立轴（两端疏梅，中间墨竹）、两处开架与屉柜按楼上西间配置。桌旁西、北、南三把椅子各自留有绕行余地，过门需先绕开内折门扇才能向右转身。'),
  'middle':('楼上居中的可进入格扇，木地面，方桌边有茶具，北面偏东有帷帐，西墙三幅立轴，两端墨竹，中间疏梅。','南侧入口，西墙挂画，北窗下花盆和矮柜，方桌南侧和东侧设椅。'),
  'kitchen':('从一楼西墙门洞向西穿过灰砖走道，再向北进后厨。木地板上有方桌，北墙两座双眼灶，西侧菜案和碗柜。','两座砖灶设四口黑锅，旁置柴堆与陶缸。通往后厨的砖廊也属于这一取景区。'),
  'lower':('本次逐格复走未发现此房的独立游戏入口。','保留为影片补景，侧廊与厨区相通。与柴房分开登记。'),
  'annex':('本次逐格复走未发现此房的独立游戏入口。','保留为影片补景，经梯后侧廊进入。'),
  'inn':('游戏中可从相邻的两格门位进大堂。面向正门，井在右前，小屋在左。','本片定装将井移到门轴西侧，面向正门时在左手。对面的小屋改为带瓦檐的院门。井边两桶两盆，院东另有一桶一盆。晾衣架与巷道是补景。')}
 # Read from the evaluated mesh. These are local set dimensions, not PAL tile sizes.
 a,b=[read(m/(instance+'_camera_clearance.json')) for instance in ('yuhang','yuhang_after')]
 assert all(item['project']==proj['sha256'] and item['program']==sha(R/'travel698.py') for item,proj in zip((a,b),projects,strict=True))
 routes(m,a,b,sha)
 spare=min(h['minFree'] for item in (a,b) for route in item['paths']for h in route['heights'])
 assert .12<=spare<.13
 n['yuhang']['built']='主楼含檐约 28.34 × 20.87 米。一楼有大堂、后厨、李大娘卧房、柴房和两间补景。二楼三间房共用木回廊。床脚暗口与楼下竖杆相通。大门槛中点在 Blender 中为 (3.40, −12.50, 0) 米，二楼地面高 3.60 米。'
 n['yuhang']['design']='坐标向东为 +X，向北为 +Y。西南斜阳穿过格窗，楼上木地板和楼下青灰石砖各有反光。每个工程复测 71 段路线，含东南通往横街和东向街口两条路径，半径 16 厘米的小型云台在 1.24、1.50、1.74 米三档高度均可通过。最窄处在大堂通往梯后的承梁柱旁，机身余量约 12 厘米，未含脚架与操作员。'
 n['yuhang.bed']['design']='游戏里低格盘的用途尚未确认。木剑、床边手巾、草席、圆枕与旧麻衾作为生活细节。窗扇、暗板木舌与内销按实际开合需要设计。上楼先掀板至 88°，在洞中转向南，双靴竖直抬到楼面上方约 13 厘米，再向南移出落地。过早斜移会碰楼板。'
 n['yuhang.store']['design']='游戏用事件切换登垛和出入口。柴堆踏面、独杆与上方开口按实景布置。出洞先竖直提升，靴底高出二楼约 13 厘米再往南移，斜着出洞会碰楼板。实测仅表示空间允许，未验证攀爬受力。'
 n['yuhang.inn']['design']='以主楼南门中心为原点，井心向西 4.12 米、向南 8.23 米。对街院门在正门南面，出院走西南角巷道。井位按五向写实定装调整，取景注意东西方向。实机与布景的物件数量对照见院落剖视图。'
 n['yuhang.lower']['design']='靠近后厨的西端补景。深蓝床帐、斗笠和白巾用来辨认房间。游戏可核对后厨，不支持断言这间房在原作可进入。'
 n['yuhang.annex']['design']='楼梯后侧补景，以浅色床帐与灰蓝铺被区分。游戏可核对大堂及梯脚，本房内景按建筑余量和通行尺度设计。'
 if (m/'yuhang_court729.json').exists():
  from spatialV2701 import checked_court
  checked_court(m,False)
  notes['inn']=('面向主楼，井在右手，西边茅舍朝东开门。室外场景 5、地图 001，两处门格进入场景 4、地图 010。','洗衣妇事件 86 和 87 各带一只衣盆，角色自带盆时关闭同号集合。井后高桶、院东空盆和木桶是场地陈设。实机沿 (102, 40) 南下可达 (102, 51)，沿 (107, 26) 可向东。井沿提桶、晒架和隔街院门为补景。')
  n['yuhang.inn']['design']='南门中心为 (3.40, −12.50, 0) 米，井心向东 4.12 米、向南 8.231 米。西舍门心 (−8.44, −18.24)，向西入场景 10、地图 013，向东回院。仅交接入口，室内由相邻场景负责。东南通道在 (10.95, −26.58) 穿篱，沿旧墙到 (10.95, −39.471) 转向西，交接到横街 (6.41, −39.471)。向东从 (13.69, −16.03) 至 (18.348, −16.03)。原作街向依据场景 5 的走位，横街铺面及西南巷为取景补景。'
 for key,box in rooms.items():
  where='yuhang.'+key;item=n[where]
  parent=item['parent']
  container=yard if key=='inn' else boxes[parent]
  item['placement']=pose(sub(centre(box),centre(container)),size(box))
  if key in ('hall','loft','inn'):item['collections']={'yuhang':'房间 · '+key,'yuhang_after':'房间 · '+key+'.001'}
  if key in notes:item['observed'],item['built']=notes[key]
  if key in ('sickbed','kitchen','middle','west'):
   item['design']='按实机的主路线和房内可见物定位。局部尺寸、窗格、灯具和织物是实景布置选择。定装与独立复核结果见本房验收记录。'
  for row in book:
   if row['id']==key:row['summary']=item['observed']+' '+item['built']
 refs={'inn':['blind_innfinal03_3/00','blind_innfinal03_3/03','blind_innfinal03_2/03','blind_innfinal03_3/05','blind_innfinal03_3/09','blind_innfinal03_4/01'],
       'hall':['sillDoor/00','sillDoor/02','doorTable/02','doorTable/06','hallLeft/03','hallLeft/06'],
       'loft':['stairsOpen1/03','bedToStairs/01','bedToStairs/02','bedToStairs/04','bedToStairs/05','fromBedAcross/09'],
       'sickbed':['sillIn/01','sillIn/04','sillIn/07','hospital/04','site_ch21_165/00'],
       'kitchen':['backKitchen/03','cookInside/03','cookInside/05','cookInside/08','cookSide/08','cookSide/11'],
       'west':['eastToWest/07','eastToWest/09','eastToWest/13','westCorners/09','westCorners/11'],
       'middle':['eastToMiddle/05','eastToMiddle/06','eastToMiddle/07','eastToMiddle/10']}
 for k in ['yuhang','yuhang_after']:
  for key in rooms:
   tag=k+'/'+key
   if tag not in survey:continue
   item=n['yuhang.'+key];field=survey[tag]
   field['note']=item['observed']+' '+item['built']
   if key in refs:
    files=[]
    for frame in refs[key]:
     img=R/'game'/(frame+'.png')
     data=read(img.parent/'walk.json')[int(img.stem)]
     assert data['sha256']==sha(img)
     files.append(dict(path=img.as_posix(),sha256=data['sha256'],label=f"实机 · 场景 {data['map']} · ({data['u']:g}, {data['v']:g})"))
    field['files']=files
   if key in ('lower','annex'):
    field['files']=[]
   if k=='yuhang' and key in ('inn','store','bed'):
    import sys
    from spatialV2701 import extra
    source=field.get('files',[])
    field['files']=[r for r in source if not r['label'].startswith(('暗口实测 · ','院落实测 · ','柜体实测 · '))]+extra(m,key,'--apply' in sys.argv)
   cases(m,k,key,field,'--apply' in __import__('sys').argv)
   if m.name in ('m50','m51','m52'):
    from supplement741 import include
    include(m,k,key,field)
 site['frames']={key:n[key]['placement'] for key in ('town','yuhang','main','f1','f2',*['yuhang.'+key for key in rooms])}
 site['envelopes']=rooms
 site['samples']=[dict(file=(m/(t['site']+'_through.json')).as_posix(),sha256=sha(m/(t['site']+'_through.json'))) for t in through]
 site['grid']={}
 for key in refs:
  f=R/'game'/('walkable_'+key+'.json')
  data=read(f)
  assert sorted(set(tuple(v) for v in data['seen']))==sorted(tuple(v)for v in data['seen'])
  site['grid'][key]=dict(path=f.as_posix(),sha256=sha(f),cells=len(data['seen']),walls=len(data['blocked']),exits=data['exits'])
 freeze(m/'site.json',site)
 site_ref=put('map691_yuhang',m/'site.json','yuhang','余杭客栈 · 街口、室内路线与两层外接范围','plan',[*projects,*proofs])
 edges=[]
 for portal in through[0]['portals']:
  edges.append((portal['start'],portal['end'],'门',portal['origin'],portal['width'],portal['height']))
 # The seam between the 20th tread and the west landing has 1.388m between rails.
 edges.append(('loft','hall','楼梯',[-8.25,-2.835,3.6],1.388,2.05))
 new=[]
 for start,end,kind,o,width,height in edges:
  pair=dict(start='yuhang.'+start,end='yuhang.'+end,kind=kind,startPoint=sub(o,centre(rooms[start])),endPoint=sub(o,centre(rooms[end])),width=width,height=height)
  assert all(abs(v)<.001 for v in sub(add(centre(rooms[start]),pair['startPoint']),add(centre(rooms[end]),pair['endPoint'])))
  evidence=dict(pair,origin=o,projects=projects,measurements=site['samples'],map=site_ref)
  if kind=='楼梯':evidence.update(landing='上楼梯',method='20 级踏步，栏心距 1.488 米，扣除扶手宽 0.09 米及两侧合计 0.01 米余量。通行高度登记 2.05 米范围，实测净空另载。')
  file=m/('portal_'+start+'_'+end+'.json')
  freeze(file,evidence)
  pair['evidence']=put('joint691_'+start+'_'+end,file,'yuhang',n[pair['start']]['title']+'至'+n[pair['end']]['title']+' · '+kind,'plan',[*projects,site_ref,*proofs])
  new.append(pair)
 prev=[q for q in tree['passages']if q['start'].startswith('yuhang.')and q['end'].startswith('yuhang.')and q['kind']in('门','楼梯')]
 assert all(not q['evidence']for q in prev) and len(prev)==6
 # Keep the location of all previous entries. Only the old upstairs route
 # to the aunt's room is deliberately reconnected to its downstairs doorway.
 todo={q['start']:q for q in new}
 assert len(todo)==len(new)
 for i,q in enumerate(tree['passages']):
  if q not in prev:continue
  r=todo.pop(q['start'])
  assert q['kind']==r['kind'] and (q['end']==r['end'] or (q['start'],q['end'],r['end'])==('yuhang.sickbed','yuhang.loft','yuhang.hall'))
  tree['passages'][i]=r
 tree['passages'].extend(todo.values())
 return site_ref

