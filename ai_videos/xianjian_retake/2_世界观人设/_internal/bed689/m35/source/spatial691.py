"""从同一套整楼工程坐标更新空间树。只登记有测量的连接。"""
import json,math
from pathlib import Path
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
 for i,lo in enumerate(add(off,yard[0])):low[i]=min(low[i],math.floor(lo))
 for i,hi in enumerate(add(off,yard[1])):high[i]=max(high[i],math.ceil(hi))
 boxes={'f1':[[-14,-12.5,0],[12.5,6,3.6]],'f2':[[-14,-12.5,3.6],[12.5,6,7.2]]}
 n['town']['placement']=pose(centre([low,high]),sub(high,low))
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
  'sickbed':('从一楼大堂的楼梯脚向东，先到李大娘卧房。房内灰砖地，东北侧帐床，邻床有一盆花，东侧木方桌，桌旁一把木椅。','一楼的南格扇与柴房南门同墙。按已拍 EP02 使用红褐锦被、米色纱帐、床边一盏矮灯、四扇格窗和桌上的壶与碗。靠床的北窗能望见屋瓦。'),
  'hall':('一楼北墙的两扇门分别通往大娘卧房和柴房。西侧过砖廊去厨房。三席错开，西边是柜台和木梯。','从柴房出门可直行至黑陶壶一桌。中席白壶，南席白瓶。打斗后中席凳倒茶洒。标示范围包含楼梯和转角。'),
  'loft':('木梯通至西侧转角。往东依次是西客房、中客房和逍遥卧房。尽端有盆花。','回廊从西侧转向东，栏外挑空可俯看茶座。标示范围是两段回廊的共同外接框。'),
  'west':('从二楼西转角到第一道可进入的格扇。桌上花瓶和茶具，桌边三椅，西墙立轴，北面偏东有帐床。','三幅立轴（两端疏梅，中间墨竹）、两处开架与屉柜按楼上西间配置。桌旁西、北、南三把椅子各自留有绕行余地，过门需先绕开内折门扇才能向右转身。'),
  'middle':('楼上居中的可进入格扇，木地面，方桌边有茶具，北面偏东有帷帐，西墙三幅立轴，两端墨竹，中间疏梅。','南侧入口，西墙挂画，北窗下花盆和矮柜，方桌南侧和东侧设椅。'),
  'kitchen':('从一楼西墙门洞向西穿过灰砖走道，再向北进后厨。木地板上有方桌，北墙两座双眼灶，西侧菜案和碗柜。','两座砖灶设四口黑锅，旁置柴堆与陶缸。通往后厨的砖廊也属于这一取景区。'),
  'lower':('本次逐格复走未发现此房的独立游戏入口。','保留为影片补景，侧廊与厨区相通。没有在用的镜头借此代指柴房。'),
  'annex':('本次逐格复走未发现此房的独立游戏入口。','保留为影片补景，经梯后侧廊进入。'),
  'inn':('街道通过相邻的两格门位进入大堂。','街道和主楼共用门槛中点。主楼、院墙、井栏和庭院地坪属于同一套工程。')}
 n['yuhang']['built']='按两层实机路线校正客栈。北墙楼上三间，楼下两间。柴房杆顶正对卧房暗口，梯脚和厨廊连通。门中为拍摄原点，外界不含院外延伸树冠。'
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
 refs={'hall':['sillDoor/00','sillDoor/02','doorTable/02','doorTable/06','hallLeft/03','hallLeft/06'],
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
     files.append(dict(path=img.as_posix(),sha256=data['sha256'],label=f"实机 · 地图 {data['map']} · ({data['u']:g}, {data['v']:g})"))
    field['files']=files
   if key in ('lower','annex'):
    field['files']=[]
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
 tree['passages']=[q for q in tree['passages']if q not in prev]+new
 return site_ref

