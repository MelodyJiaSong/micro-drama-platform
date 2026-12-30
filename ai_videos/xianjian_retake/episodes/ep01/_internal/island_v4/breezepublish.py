from breezecues import *
from airnav import write
import time
dest=P/'ep03_ly45_screen'
room=dest/'_internal'
lotus=P/'game_arc_80'
def takegrid(rows,folder):
 assert len(rows)==238
 def balanced(expr):
  v=list(expr)
  while len(v)>1:
   v=['('+'+'.join(v[i:i+3])+')' for i in range(0,len(v),3)]
  return v[0]
 parts='select='+ balanced('eq(n\\,'+str((x['frame']+x['stop'])//2)+')'for x in rows)+',scale=480:270'
 run(['-threads',6,'-i',cut/'master.mp4','-an','-vf',parts,'-fps_mode','passthrough','-start_number',0,'-q:v',2,folder/'frame_%03d.jpg'])
 assert all((folder/('frame_%03d.jpg'%i)).is_file() for i in range(238))
def quality():
 active=[rd(T/'ledger'/(k+'.json')) for k in keys]
 assert len({x['sid']for x in active})==len(active)==34
 reports=[]
 for x in active:
  k=x['key'];q=rd(T/'checks'/k/'state.json');meta=rd(clips/(k+'.json'))
  assert x['status']=='stored' and x['sha']==q['sha']==meta['sha']==sha(getsource(k))
  assert q['ok'] or not q['expected']
  assert meta['frames']==positions[k]['last']-positions[k]['first']
  reports.append(q)
 assert len([line for x in reports for line in x['expected']])==30
 amp=rd(cut/'mix.json')
 assert sha(T/'underscore.wav')==amp['score']
 assert len(amp['thunder'])==7
 assert not rd(cut/'analysis.json')['flat']
 return dict(credits=sum(x['credits']for x in active),duration=17594/24,frame=17594,shoot=34,lines=30,checks=[dict(key=x['key'],file=x['path'],digest=x['sha'],heard=x['ok'])for x in reports],mix=amp)
def promote():
 rows=rd(cut/'points.json');movie=cut/'master.mp4'
 h=sha(movie);assert h==rows['sha']
 z=quality()
 room.mkdir(exist_ok=True,parents=True)
 gridfolder=room/h[:12];gridfolder.mkdir(exist_ok=True)
 shots=realign(rows['shots'])
 if not all((gridfolder/('frame_%03d.jpg'%i)).is_file() for i in range(len(shots))):takegrid(shots,gridfolder)
 items=[]
 for j,x in enumerate(shots):
  t=x['title'].split(' · ',2)[-1];f=gridfolder/('frame_%03d.jpg'%j)
  items.append(fc('s',x['frame'],x['stop'],t,x['chapter'],int(x['shot'][2:]),f,x['words']))
 z.update(sha=h,shots=shots);save(room/'edit.json',z)
 links=[('对照有声分镜',whole),('实机 · 林战与风咒',lit),('实机 · 莲池与水月宫',lotus),('实机 · 桃花泉与追雷',game),('实机 · 六像走法',P/'ep04_lotus_path'),('林战动作白模',ash)]
 for _,g in links:
  q=rd(g/'preview.json');assert Path(q['video']).is_file()
 heads={x['id']:x['title'] for x in master['chapters']}
 notes=['从客栈病榻、风雨登岛、林中遇袭、六像破阵，到桃花泉初遇和水月宫取药。进度条可逐段回放。','林战六句心声已配音。' if z['mix']['fightvoice'] else '林战的六句心声暂以字幕呈现。荷叶阵与泉边的心声也用字幕。','桃花泉采用木瓢、湿发、岸边衣物和人物反应交代相遇。七声追雷按回片重新对齐。']
 publish(dest,movie,items,'第 3 集 · 仙灵岛 · 正片剪辑审看版','林战、荷叶阵与桃花泉初遇 · 12 分 13 秒 · 720p',heads,notes,links)
 nav=A/'_internal/review_navigation.json';prior=sha(nav);o=rd(nav);k='sceneCuts'
 snapshot=cut/'nav_before.json'
 if not snapshot.exists():shutil.copy2(nav,snapshot)
 tag='s23-s43-v3'
 assert all(x['id']!=tag or x['path']==rel(dest) for x in o[k])
 row=dict(id=tag,title='第 3 集 · 仙灵岛 · 林战与初遇 · 正片剪辑',path=rel(dest),part='ep03')
 o[k]=[row]+[x for x in o[k] if x['path']!=rel(dest)]
 if o!=rd(nav):write(nav,o,prior)
 assert rd(nav)[k][0]==row
 for g in (lit,game,lotus,P/'ep03_island_ly45'):
  f=g/'preview.json';prior=sha(f);q=rd(f)
  link=dict(label='第三集正片剪辑',href=url(dest))
  q['navigation']=[link]+[o for o in q.get('navigation',[])if o['href']!=link['href']]
  if q!=rd(f):write(f,q,prior)
 print('delivered',url(dest),len(items),len(heads),len(links),flush=True)
if __name__=='__main__':
 if 'wait'in sys.argv:
  for j in range(105):
   if (cut/'points.json').exists():break
   time.sleep(3)
 promote()
