from harbourcut import *
from copy import deepcopy
import os
def mk(v,scene,j,name,note,t,photo):
 v.append(dict(shot=f's{scene}_st{j}',title=f'S{scene} · st{j} · {name}',chapter=f's{scene}',note=note,detail=note,t=t,photoAt=photo))
def sections(q):
 out=[part for part in q['items']if part['t']<j0/24-.001]
 start=j0/24
 def put(scene,j,title,desc,t,still):
  mk(out,scene,j,title,desc,start+t,start+still)
 put(29,1,'冲出客栈','一把提起包袱，跨出客栈，沿院墙疾跑。',0,1.03)
 put(29,2,'穿过晾布','他从晾晒的布匹后冲出来，拐进通往海边的窄巷。',ts(0,119),ts(0,151))
 put(29,3,'巷尾起风','他没停步，越跑越急。巷口传来闷雷。',ts(1,1),ts(1,33))
 put(29,4,'冲上栈桥','越过巷口才看见海，船家们正忙着把船缆拉紧。',ts(1,55),ts(1,161))
 put(30,1,'向船家们求救','逍遥冲到正在收船的几人面前，喘着气抱拳求船。',ts(2,7),ts(2,68))
 put(30,2,'老船家的顾虑','老人攥着缆绳，告诉他岛外是暗流，登岸也未必找得到路。',ts(2,120),ts(2,164))
 put(30,3,'认出水生叔','逍遥一愣，看见先前在岸边说起仙灵岛的水生叔，赶紧叫住他。',ts(2,237),ts(2,270))
 put(30,4,'浪打上来','水生叔指向扑上栈桥的浪，劝他别拿性命冒险。',ts(2,288),ts(2,321))
 put(30,5,'还有谁肯去','逍遥停下来，喘息间回头继续找人。',ts(2,329),ts(2,370))
 for j,item in enumerate(q['items'][-4:],6):
  assert item['t']>=j1/24-.001
  t=item['t']+delta/24
  if j==9:
   mk(out,31,1,'小船破浪出海','船头迎着浪驶向仙灵岛。',t,t+1.7)
  else:
   ti=['张四开口','念旧情','上船'][j-6]
   desc=['张四叫住逍遥。逍遥赶紧上前，说明婶婶性命危在旦夕。','张四想起李大娘平日待人不错，决定冒险试试。','张四弯下腰，招呼逍遥上船。'][j-6]
   mk(out,30,j,ti,desc,t,t+[1.91,2.76,1.93][j-6])
 q['items']=out
 q['duration']=count/24
 for h in q['chapters']:
  if h['id']in ['s29','s30','s31']:h['t']=next(i['t'] for i in out if i['chapter']==h['id'])
 q['chapters'][-3]['title']='S29 · 冲出客栈，奔向码头'
 q['chapters'][-2]['title']='S30 · 求船出海'
 q['tagline']='7 分 03 秒 · 720p · 客栈到渡口'
 q['notes']=[dict(title='风浪之前',items=['洪大夫诊过脉，逍遥决定去仙灵岛为婶婶求药。提起包袱前，他想起了水生叔的话。','06:10 逍遥冲出客栈，穿过晾布的巷子。直到跑出巷口，才看清码头上收船的人。','06:29 逍遥向船家们求救。听完老船家和水生叔的顾虑，身后终于有人叫住他。'])]
def prepare(n):
 pg=[p1,p2][n-1];src=C/f'final{n}.mp4';proof=rd(C/f'proof{n}.json')
 assert not proof['failed']and proof['video']==sha(src)
 q=deepcopy([a,b][n-1]);hh=proof['video'];ver=hh[:12]
 lines=rd(C/('one.json'if n==1 else 'two.json'))
 assert len(lines)==proof['cues']
 if n==1:
  q['notes'][-1]['items'][1]='醉汉背靠客栈门口的木柱讨酒，逍遥怕婶婶骂他，转身听见恳求又停下来。'
  q['notes'][-1]['items'].insert(2,'03:44 从客房催菜到尝酒吃鸡，蓝巾客与青衣客各用自己的定妆试音。')
  q['tagline']='5 分 47 秒 · 720p · 客栈声音与画面修订'
 else:sections(q)
 target=pg/f'screen_{ver}.mp4'
 if not target.exists():shutil.copy2(src,target)
 assert sha(target)==hh
 q.update(video=rel(target),sha256=hh,editVersion=ver)
 thumbs=pg/'_internal'/ver;thumbs.mkdir(exist_ok=True,parents=True)
 seen=set();photos={}
 rows=q['items']
 for idx,x in enumerate(rows):
  start=x['t'];end=x['end']=rows[idx+1]['t'] if idx+1<len(rows) else q['duration']
  x['badge']=f'{end-start:.2f} 秒'
  x['subtitle']=' '.join(s for l,r,s in lines if min(end,r)-max(l,start)>.11)
  photo=x.get('photoAt',(start+end)/2)
  at=max(round(start*24),min(round(end*24)-1,round(photo*24)))
  assert at not in photos and end-start>.101 and x['shot'] not in seen
  seen.add(x['shot']);x['photoAt']=at/24
  p=thumbs/f'still{idx:03}.jpg';x['image']=rel(p)
  if not p.exists():photos[at]=p
 if photos:
  cap=cv2.VideoCapture(str(src),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,6])
  first=0
  while photos and cap.grab():
   if first in photos:
    ok,pix=cap.retrieve();assert ok
    img=cv2.resize(pix,(640,360),interpolation=cv2.INTER_AREA)
    assert cv2.imwrite(str(photos.pop(first)),img,[cv2.IMWRITE_JPEG_QUALITY,91])
   first+=1
  cap.release()
  assert not photos
 assert all((R/x['image']).is_file()for x in rows)
 assert all(abs(z['t']-next(v['t']for v in rows if v['chapter']==z['id']))<.07 for z in q['chapters'])
 assert abs(q['duration']*24-proof['frames'])<.02
 wr(C/f'next{n}.json',q);print('Prepared',n,ver,q['duration'],len(rows),len(q['chapters']),flush=True)
def publish():
 for n,pg in enumerate([p1,p2],1):
  dest=pg/'preview.json'
  q=rd(C/f'next{n}.json')
  assert rd(dest)in (rd(C/f'prior{n}.json'),q)
  assert sha(R/q['video'])==q['sha256']
 for n,pg in enumerate([p1,p2],1):
  dest=pg/'preview.json';q=rd(C/f'next{n}.json')
  if rd(dest)!=q:
   tmp=pg/'_internal'/q['editVersion']/'to_publish.json'
   wr(tmp,q);assert rd(dest)==rd(C/f'prior{n}.json')
   os.replace(tmp,dest)
  print('http://127.0.0.1:8766/episode-preview?path='+rel(pg)+'&v='+q['editVersion'])
if __name__=='__main__':
 if 'publish'in sys.argv:publish()
 else:
  for n in (1,2):prepare(n)
