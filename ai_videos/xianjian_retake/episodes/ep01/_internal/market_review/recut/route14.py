from mix9 import *
from picture9 import part,probe,ThreadPoolExecutor
from scan9 import take,sheet,cv2
import shutil,uuid
out=rd/'mix14';out.mkdir(exist_ok=True)
prev=read(rd/'edit.json')
source=read(pg/'ep02_arc_v3/audio_preview.json')
board=read(rd/'boardlist.json')
frames0=source['chapters'][10]['t']
assert board['input']==sha(pg/'ep02_arc_v3/audio_preview.json')
items0={z['shot']:z for z in prev['items']}
items1={z['chapter']+'_'+z['shot']:z for z in source['items'] if z['t']>=frames0}
def layout():
 u=0;chap=[];marks=[];cuts=[];stems=[];cues=[]
 def chapter(j,title):
  chap.append(dict(id='s%d'%j,title='S%d '%j+title,t=u/24))
 def shot(j,title,note='',delta=0):
  key=chap[-1]['id']+'_st%d'%j
  marks.append(dict(shot=key,t=(u+delta)/24,chapter=chap[-1]['id'],title=key.replace('s','S',1).replace('_',' · ')+' · '+title,detail=note,note=note,flag='pending'))
 def seg(i,l,h,fx='',extra=0):
  nonlocal u
  if extra:
   alt=have(extra);path=alt['path'];k=alt['key'];digest=alt['sha']
  else:
   m=ed[i];path=m['source'];k=m['key'];digest=m['source_sha']
  cuts.append(dict(ix=i,at=u,count=h-l,path=path,sha=digest,frames=[l,h],fx=fx,key=k));u+=h-l
 def sound(i,l,h,ids=(),delta=0):
  stems.append(dict(ix=i,at=u+delta,a=l,b=h))
  for j in ids:
   c=old['cues'][j].copy();m=ed[i];shift=m['frames'][0]-m['start']
   assert c['key']==m['key']
   a0=round(c['a']*24)+shift;b0=round(c['b']*24)+shift
   if j==4:a0=179;c['text']='我马上就去！'
   if j==13:a0=335;c['text']='小虎子还真行哪。'
   if j==21:a0=298
   a0=max(a0,l);b0=min(b0,h);assert b0>a0
   cues.append(dict(c,id=j,a=(u+delta+a0-l)/24,b=(u+delta+b0-l)/24))
 # Cook first. The acknowledgement begins over the stove and resolves on his smile.
 chapter(7,'只买新鲜的')
 shot(2,'灶间托付','婶婶一手拿着碗，交代买虾。菜市没有就去问船家。')
 seg(1,4,27,extra=7)
 sound(0,49,329,[1])
 seg(0,49,194);shot(3,'收下买虾钱','逍遥把买虾钱收入怀中。');seg(0,194,329)
 shot(6,'马上就去')
 sound(1,172,270,[4,5],delta=10)
 seg(1,47,68,extra=7);seg(1,183,209)
 shot(7,'要新鲜的');seg(1,209,270)
 shot(9,'出门','婶婶的话音落下，逍遥转身往外跑。')
 sound(1,339,384);seg(1,339,384)
 shot(10,'镇上清晨','越过屋顶，从客栈走进镇子。')
 sound(2,1,71);seg(2,1,71)
 chapter(11,'一锅甜粥')
 shot(1,'院口遇见秀兰','水从秀兰手里的布巾滴落。墙边两只木桶，逍遥从田边走来。')
 sound(10,2,499,[31,32,33,34,35])
 seg(10,2,27,crop(672,16,342)+',eq=gamma=1.16');seg(10,27,163);shot(2,'谁起得早');seg(10,163,268)
 shot(3,'谁像你这么闲');seg(10,268,349)
 shot(4,'姐姐天没亮就起了','秀兰在晒辣椒的竹匾旁，故意提起姐姐煮的粥。')
 seg(10,349,367);seg(10,14,82,extra=11)
 shot(5,'煮给谁吃');seg(10,435,499)
 chapter(13,'请你和婶婶一起来')
 shot(1,'院门边的香兰','顺着逍遥的笑，切到院门边的香兰。秀兰还在门边看着。')
 sound(13,2,669,[43,44,45,46,47])
 seg(13,2,56);shot(2,'香兰开口');seg(13,56,180)
 shot(3,'来尝尝吧');seg(13,180,286)
 shot(4,'好呀');seg(13,286,361,crop(992,230,34))
 shot(5,'还记得红豆汤');seg(13,361,517,'huesaturation=colors=r+m:saturation=-0.68:lightness=1')
 shot(6,'一定要来',delta=-24);seg(13,517,549,crop(864,0,66))
 shot(7,'回头看妹妹','姐妹对望。逍遥继续往菜市走。');seg(13,549,614,crop(864,0,66));seg(13,614,669)
 chapter(8,'井边听说了一个孩子')
 shot(2,'婶婶怎么没来')
 sound(2,110,452,[7,8,9]);seg(2,110,323)
 shot(3,'客栈来人了');seg(2,323,400)
 shot(4,'劳碌命');seg(2,400,452)
 shot(5,'盐铺老王病了','旺财嫂趁着洗衣，压低声说起盐铺的怪事。')
 seg(3,56,77,crop(640,96,360))
 sound(3,1,264,[10,11]);seg(3,1,181)
 shot(6,'老王不是好好的吗');seg(3,181,264)
 shot(7,'儿子去求药','只在两位妇人之间切换。听见仙灵岛，逍遥才回过头来。')
 sound(4,1,232,[12])
 seg(4,1,78,crop(512,740,38));seg(4,78,121,crop(576,0,73))
 seg(4,121,209,crop(512,740,32));seg(4,219,241)
 shot(8,'小虎子还真行','听到小虎的名字，逍遥在树旁回头。')
 sound(4,328,392,[13]);seg(4,358,422)
 chapter(9,'小虎追了上来')
 shot(4,'逍遥哥哥','刚才大家说的孩子追到菜市，想让逍遥带他掏鸟窝。')
 sound(7,2,138,[19]);seg(7,2,138)
 shot(5,'今天有事','逍遥弯下身，提醒小虎自己要替婶婶办事。')
 sound(7,168,285,[20]);seg(7,168,285)
 shot(6,'明天呢')
 sound(7,285,453,[21,22]);seg(7,285,405)
 shot(7,'再说啦');seg(7,405,453)
 chapter(16,'你看看人家小虎子')
 shot(6,'摊主接话','小虎还等着明天的约定。逍遥含糊应了一句，听见的摊主转脸就夸小虎。')
 sound(17,12,504,[59,60,61,62]);seg(17,12,121,crop(864,196,0))
 shot(7,'替父求药');seg(17,121,262)
 shot(8,'要是我婶婶','逍遥想起早晨在灶台忙碌的婶婶。只闪回画面，保留此刻的环境声。')
 seg(0,6,42,crop(768,508,34)+',eq=gamma=1.045:saturation=0.84')
 seg(17,298,337,crop(896,236,34))
 seg(17,337,383,crop(896,176,0));shot(9,'我也会去');seg(17,383,504)
 chapter(14,'鱼市没有虾')
 shot(1,'顺着他的目光看向水面','逍遥还惦记着婶婶交代的差事。')
 sound(14,30,436,[48,49,50]);seg(14,30,89)
 shot(2,'空篓');seg(14,89,217)
 shot(3,'买虾吗');seg(14,217,288)
 shot(4,'风浪太大');seg(14,288,376)
 shot(5,'没有新鲜的虾');seg(14,376,435)
 shot(6,'他望向船家');seg(14,482,522)
 shot(7,'去问船家','他想起出门前的嘱咐，顺着水面望向船家。')
 seg(14,522,562);seg(14,12,50,extra=14)
 split=u
 def boards(j,title,indices):
  nonlocal u
  chapter(j,title)
  for n in indices:
   key='s%d_st%d'%(j,n)
   x=items1[key];note=x['detail'];label=x['title'].split(' · ',1)[-1]
   if key=='s22_st3':note='听到李大娘三个字，逍遥眉头一紧，急忙向香兰追问。'
   if key=='s18_st1':label='问到船上';note='看见渔船，逍遥到栈桥上向张四打听鲜虾。'
   if key=='s18_st11':note='逍遥瞥向水面，转身踏上石岸，向街口走去。'
   if key=='s21_st4':label='带刀出门';note='铜钱留在柜上，李逍遥佩刀走出铁匠铺。'
   if key=='s22_st1':note='脚步打断河边的闲话。香兰一路跑来，再叫李家哥哥时声音已经变了。'
   shot(n,label,note)
   a=round((x['t']-frames0)*24);h=round((x['end']-frames0)*24)
   if key=='s21_st1':a+=48
   if key=='s21_st4':h=a+55
   p=rd/'newback.mp4';offset=a
   if key=='s21_st4':
    p=out/'street.mp4';offset=0
    if not p.exists():
     ff('-framerate',24,'-i',rd/'board_plates/061.png','-framerate',24,'-i',rd/'board_plates/062.png','-filter_complex','[0:v]loop=26:size=1,setpts=N/24/TB,fps=24[a];[1:v]loop=27:size=1,setpts=N/24/TB,fps=24[b];[a][b]concat=n=2:v=1,format=yuv420p[out]','-map','[out]','-an','-c:v','libx264','-crf',14,'-preset','veryfast','-threads',3,p)
   cuts.append(dict(ix=-1,at=u,count=h-a,path=rel(p),sha=sha(p),frames=[offset,offset+h-a],fx='',key=key))
   stems.append(dict(ix=-1,at=u,a=a,b=h,key=key))
   for z in source['cues']:
    if z['chapter']+'_'+z['shot']==key and key!='s21_st4':
     cues.append(dict(id=len(cues)+200,key=key,speaker=z['who'],text=z['text'],shot=z['shot'],a=u/24,b=(u+h-a)/24))
   u+=h-a
 boards(18,'船家各执一词',[1,2,3,4,5,6,7,8,9,10,11])

 # Second frame of the exit beat, silent. No extra line from the trader.
 raw=items1['s18_st15']['image']
 p=out/'ashore.mp4'
 ff('-loop',1,'-framerate',24,'-i',raw,'-frames:v',42,'-vf','scale=1280:720:flags=lanczos,setsar=1,format=yuv420p','-c:v','libx264','-crf',14,'-preset','veryfast','-threads',3,'-an',p)
 cuts.append(dict(ix=-1,at=u,count=42,path=rel(p),sha=sha(p),frames=[0,42],fx='',key='s18_st11_exit',board=raw,boardSHA=sha(raw)))
 u+=42
 boards(22,'又一声李家哥哥',[1,2,3,4,5,6])
 for m,r in zip(marks,marks[1:]+[dict(t=u/24)]):
  m['end']=r['t'];dur=m['end']-m['t'];assert dur>.4,m
  cs=[z for z in cues if z['a']<r['t']-.02 and z['b']>m['t']+.03]
  m['subtitle']=' '.join(z['text']for z in cs)
  if m['shot']=='s18_st1':m['subtitle']='张四哥，今天有鲜虾吗？'
  if not m['detail']:m['detail']=m['note']=' '.join(z['speaker']+'：'+z['text']for z in cs)or m['title'].split(' · ')[-1]
  m.update(photoAt=m['t']+.52*dur,badge='%.2f 秒'%dur)
  if m['shot']=='s18_st11':m['photoAt']=m['end']-.83
  if m['shot']=='s16_st8':m['photoAt']=m['t']+.7
 return dict(chapters=chap,items=marks,clips=cuts,cues=cues,audio=stems,frames=u,split=split)
def render(o):
 with ThreadPoolExecutor(4)as pool:parts=list(pool.map(part,o['clips']))
 for name,sl in [('all',len(parts)),('town',sum(z['ix']!=-1 for z in o['clips']))]:
  file=out/(name+'.txt');dest=out/(name+'_raw.mp4')
  file.write_text(''.join("file '%s'\nduration %.9f\n"%(p.as_posix(),x['count']/24)for p,x in zip(parts[:sl],o['clips'])),'utf8')
  ff('-f','concat','-safe','0','-i',file,'-map','0:v:0','-c','copy','-an','-video_track_timescale',24000,dest)
  assert int(probe(dest)[0]['nb_frames'])==(o['frames']if name=='all'else o['split'])
 print('video ready',flush=True)
if __name__=='__main__':
 o=layout();print(o['split']/24,o['frames']/24,len(o['items']),o['chapters'],flush=True);save(out/'edit.json',o)
 if 'check' not in sys.argv:render(o)
