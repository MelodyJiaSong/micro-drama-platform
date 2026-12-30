import numpy as np
from action_replay import *
os.chdir(R)
from white3 import captions,sr,edge,publish,link
import io,soundfile as sf
from scipy.signal import resample_poly
from functools import lru_cache
pre=E/'previews';root=pre/'ep03_island_full';spring=pre/'first_meeting_zl75'
dest=pre/'ep03_spring_game';work=dest/'_internal';work.mkdir(parents=True,exist_ok=True)
library=fold('c34')/'skills'/'雷咒';library.mkdir(parents=True,exist_ok=True)
bank=[('退到远处，再试探着喊她',1388428,1066),('沿着原路跑回来',1391738,1098),('四下找人，身边已空',1394238,1134),('第一响 · 树桩旁',1397290,1138),('环顾四周，问怎么打雷了',1398490,1154),('第二响 · 反侧封路',1400482,1157),('第三响 · 追到水边',1402182,1173),('两声密雷，追着转向',1403682,1189),('又一响，他踉跄后退',1404182,1194),('最后一响，倒地求饶',1405568,1206),('灵儿现身，脚下有光环',1407513,1233),('她开口质问',1410713,1275)]
fight=[('起身，作出施法动作',2384390,486),('头发扬起，保持施法姿势',2384740,493),('雷击对手，雷光消散',2385070,498),('收势，出现伤害数字',2385490,509)]
takes=[('bank1','泉边 · 原速',1,bank,1412110),('bank2','追雷 · 半速',2,[(k,t+400,j)for k,t,j in bank[3:-1]],1411113),('battle1','客栈雷咒 · 原速',1,[('同伴先出剑，灵儿在后',2383110,478),*fight,('对手反击',2385850,518)],2386680),('battle2','改用防守 · 四分之一速',4,[('逍遥先守，灵儿起手',2381950,431)]+[(k,t-2250,j-49)for k,t,j in fight],2383600)]
def compare():
 matches=[]
 for tag,tag2 in [('bank1','bank2'),('battle1','battle2')]:
  rolls=[]
  for name in [tag,tag2]:
   d=home/name;f=Frames(d);proof=rd(d/'capture.json')
   assert sha(d/'frames.dat')==proof['raw'] and sha(d/'events.tsv')==proof['events']
   if tag=='bank1':
    low=next(i.t for i in f.logs if i.n and i.k=='touch'and i.a==214)
    high=next(i.t for i in f.logs if i.n and i.k=='msg'and i.a==1940)+1
   else:
    low=next(i.t for i in f.logs if i.n and i.k=='player'and i.a==1 and i.c==316)
    high=next(i.t for i in f.logs if i.n and i.k=='foe'and i.t>low)
   a=[(i.t-low,i.k,i.a)for i in f.logs if low<=i.t<high and i.k in ('sfx','msg')]
   rolls.append(a);f.close()
  assert rolls[0]==rolls[1],rolls
  matches.append(rolls)
 assert [x[2]for x in matches[0][0]if x[1]=='sfx']==[107]*7+[170]
 assert [x[2]for x in matches[1][0]if x[1]=='sfx']==[10,106]
 return matches
@lru_cache(32)
def sound(k):
 v,fs=sf.read(io.BytesIO(waves[abs(k)]),dtype='float32',always_2d=True)
 return resample_poly(v,sr,fs,axis=0).mean(axis=1)
def study():
 global waves
 matches=compare();waves=game.mkf('sounds')
 movie=dest/'game.mp4'
 hist=[];items=[];cues=[];chapters=[];shots=[];total=0;cards=[];soundlist=[]
 for tag,title,slow,marks,last in takes:
  f=Frames(home/tag)
  base=marks[0][1];frames=round((last-base)*.05*slow)
  chapters.append(dict(id=tag,title=title,t=total/50))
  group=dict(label=title,pictures=[])
  for j,(name,t,pose) in enumerate(marks):
   stop=marks[j+1][1]if j+1<len(marks)else last
   a=(total+round((t-base)*.05*slow))/50;b=(total+round((stop-base)*.05*slow))/50
   assert t<=f.ts[pose]<stop,(name,t,stop,f.ts[pose])
   target=library/(tag+'_%02d.png'%(j+1));f.still(pose).save(target)
   hl='泉边剧情，施术者在最后一响之后才现身。'if tag.startswith('bank')else'后续客栈战，赵灵儿使用雷咒。此处只参考动作。'
   item=dict(shot=tag+'_'+str(j+1),title=name,t=a,end=b,chapter=tag,image=rel(target),badge='%.2f 秒'%(b-a),detail=hl,note=hl)
   items.append(item);cues.append((a,b,title+'　 /　'+name));group['pictures'].append(dict(label=name,path=rel(target)))
   shots.append(dict(**item,source=tag,gameMs=[t,stop],pose=int(pose),poseTime=int(f.ts[pose]),sha256=sha(target)))
  if tag in ('bank1','battle2'):cards.append(group)
  events=[(x.t,x.a)for x in f.logs if x.k=='sfx'and base<=x.t<last]
  hist.append(dict(name=tag,start=total,frames=frames,at=base,stop=last,speed=1/slow,source=rd(home/tag/'capture.json'),sound=events))
  if slow==1:
   soundlist.extend([(total/50+(t-base)/1000,k,(total+frames)/50) for t,k in events])
  f.close();total+=frames
 captions(work,cues,31)
 y=np.zeros(round(sr*total/50),'float32')
 for t,k,stop in soundlist:
  offset=round(t*sr);value=sound(k)[:round(stop*sr)-offset];y[offset:offset+len(value)]+=value
 y*=.74/max(.1,abs(y).max());sf.write(work/'game.wav',y,sr)
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-s','320x200','-pix_fmt','bgr0','-framerate','50','-i','pipe:0','-i','game.wav','-vf','scale=960:600:flags=neighbor,pad=1280:720:160:18:0x0b141a,subtitles=words.ass,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-threads','5','-g','25','-c:a','aac','-movflags','+faststart',movie]
 p=subprocess.Popen(cmd,stdin=subprocess.PIPE,cwd=work)
 for span in hist:
  f=Frames(home/span['name']);ids=[]
  for step in range(span['frames']):
   idx=f.at(span['at']+step*20*span['speed']);ids.append(idx);p.stdin.write(f.frame(idx).tobytes())
  span['represented']=len(set(ids));span['distinctTimes']=len(set(f.ts[(f.ts>=span['at'])&(f.ts<span['stop'])]))
  print(span['name'],len(set(ids)),span['distinctTimes'],[s['title']for s in shots if s['source']==span['name']and s['pose']not in ids],flush=True)
  span['index']=ids;f.close()
 p.stdin.close();assert p.wait()==0
 assert all(a['end']==b['t']for a,b in zip(items,items[1:]))
 publish(dest,movie,'桃花泉 · 七声追雷与战斗雷咒','ep03',items,chapters,'两次走回泉边，两次在客栈交战。先看逍遥怎么躲，再对照灵儿在战斗里怎样起手。原速有游戏音效，慢放静音。',[
 '泉边从远处喊话开始，连续保留走回、找人、七次雷声、倒地求饶和灵儿现身。七次是游戏的音效触发次数，中间两声仅隔 0.10 秒。',
 '后两段取自另一场战斗，只用来核对施法姿态。逍遥分别先用剑和先防御，灵儿两次都放雷咒。',
 '原速段按实机时间混入游戏已有的音效，未加解说或配乐。'], [('看改编 · 泉边初遇',spring),('看完整连剪',root)])
 wr(work/'capture_plan.json',rd(home/'capture_plan.json'))
 wr(work/'evidence.json',dict(sha=sha(movie),events=matches,clips=hist,markers=shots,cards=cards))
if __name__=='__main__':study()
