from pathlib import Path
import json,hashlib,sys,re,subprocess,math
from functools import lru_cache
rd=Path(__file__).resolve().parent;b=rd.parent;ep=b.parents[1];w=ep/'_internal/market_720/cut';root=ep.parents[3]
read=lambda f:json.loads(Path(f).read_text('utf8'))
save=lambda f,q:Path(f).write_text(json.dumps(q,ensure_ascii=False,indent=1)+'\n','utf8')
@lru_cache(None)
def sha(x):
 with open(x,'rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def rel(f):return Path(f).resolve().relative_to(root).as_posix()
old=read(w/'edl.json');ed=old['edits'];pg=ep/'previews'
pieces=[w/z.split("'")[1]for z in (w/'cuts.txt').read_text().splitlines()]
def have(n):
 f=next((rd/'ledger').glob('ep1_s'+str(n)+'_*.json'));z=read(f)
 if z['status']=='stored':
  assert sha(z['path'])==z['sha']
  return z
def crop(w,x,y=0):
 assert not w%32
 return f'crop={w}:{w*9//16}:{x}:{y},scale=1280:720:flags=lanczos'
def layout(plan=False):
 clips=[];marks=[];voices=[];cur=0
 def part(i,l,h,*,alt=None,src=None,raw=False,fx='',label='',dry=True,vol=0,info='',speed=1,video=None):
  nonlocal cur
  m=ed[i];off=m['start'];origin=m['frames'][0]
  if src is None:src=l
  length=h-l
  count=round(length/speed)
  assert count>0
  if alt:
   z=have(alt)
   if not z:
    assert plan,alt
    tag=next(k for k in read(rd/'keys.json')if k.startswith('ep1_s'+str(alt)+'_'));file=None
   else:file=root/z['path'];tag=z['key']
   start=src;base=src
   assert start+length<=read(rd/'scope.json')['packs'][tag]['duration']*24
  else:
   base=origin+src-off
   file=root/m['source'] if raw else pieces[i];start=base if raw else src-off
   tag=m['key'];assert start>=0 and (raw or start+length<=m['frames'][1]-origin),(tag,l,h,start)
  if video:
   vi,base=video;start=base;m=ed[vi];file=root/m['source'];tag=m['key']
  assert base>=0
  clips.append(dict(ix=i,key=tag,path=rel(file) if file else None,sha=sha(file)if file else None,source=(rel(file)if file else None)if alt else m['source'],source_sha=(sha(file)if file else None)if alt else m['source_sha'],frames=[start,start+length],base_frames=[base,base+length],at=cur,count=count,fx=fx,audio=(origin+l-off if dry else None),old=[l,h]if dry else None,vol=vol,info=info))
  if label:marks.append((label,cur))
  if dry:
   for it in old['items']:
    t=round(it['t']*24)
    if it['chapter']==ed[i]['key'].split('_')[1]and l<=t<h and not(label and l==t):
     marks.append((it['shot'],cur+round((t-l)/speed)))
   assert speed==1
  cur+=count
 def ins(i,k,a,n,info='',label='',fx='',vol=0):
  part(i,0,n,alt=k,src=a,label=label,info=info,fx=fx,dry=False,vol=vol)
 # Kitchen: stay with the sigh, let the steam cover his rise to the stove.
 part(0,0,324)
 part(1,324,365,alt=7,src=18,info='灶火承接收钱和起身，保留轻声庆幸')
 part(1,365,698)
 # Well: first arrive through the courtyard, then follow the departing feet.
 part(2,698,769)
 part(5,2034,2145,info='先见喂鸡的小院，再入相邻井台')
 part(2,769,1148)
 ins(3,8,3,54,'先迈步离开井台','s8_st5')
 part(3,1148,1207,alt=8,src=57,info='先闻问话再切妇人')
 part(3,1207,1411)
 part(4,1411,1712)
 part(4,1712,1755,src=1712,video=(3,264),info='把模糊木桥换成旺财嫂的笑，听到小虎才回到逍遥')
 part(4,1755,2034)
 # The girl starts to speak; let the boy remember the well before he answers.
 part(6,2145,2381)
 part(7,2374,2381,raw=True,dry=False,info='先听脚步，切到水岸后才听到小虎呼喊')
 part(7,2381,2825)
 part(8,2825,2842,src=2825,raw=True,dry=False,label='s9_st8',info='先到晒场，留出童谣的呼吸')
 part(8,2825,2916,src=2842)
 part(8,2916,2976,alt=9,src=26,info='保持绳影和红鞋的方向')
 part(8,2976,3030)
 part(8,3030,3063,alt=9,src=86,info='脚步收住，过到同框')
 part(8,3063,3148)
 part(8,3148,3202)
 part(8,3202,3238,src=3242,fx=crop(736,55,126),info='贴近眼睛，没有拉回先前的远景')
 part(8,3238,3280,alt=10,src=6,info='最后两拍童谣带进菜地')
 ins(9,10,48,23,'锄头落下，先听见田间的鸟声','s10_st1')
 part(9,3280,3541)
 part(9,3599,3677,label='s10_st4',info='收住笑意后直接答话')
 part(9,3677,3698,info='停在应声后，找正经工作的提醒归给肉摊大叔')
 # Courtyard, no mirrored reaction and no pot behind her.
 part(10,3835,4172,label='s11_st1')
 part(10,4172,4233,alt=11,src=16,info='收回辣椒，少女仍在庭院')
 part(10,4233,4294)
 part(11,4336,4393,raw=True,label='s11_st6',info='原方向，避开离开后忽然折返')
 part(11,4393,4463,raw=True,fx=crop(768,386,47),info='原方向近景，先应声才走开')
 part(12,4479,4919,info='药铺的画外声分离到回忆声场')
 part(13,4919,5183)
 part(13,5183,5258,fx=crop(864,290,34),info='眼神近景，避开反肩白巾')
 part(13,5258,5414,fx="huesaturation=colors=r+m:saturation=-0.58:lightness=1",info='压低突然升高的脸红')
 part(13,5414,5511,fx=crop(832,0,72),info='停在香兰和门边的妹妹身上')
 part(13,5511,5567,info='含笑目送后沿街去码头')
 part(14,5523,5608,raw=True,dry=False,src=5523,label='s14_st1',info='原片未翻转全景，码头房子始终在右')
 part(14,5608,6113)
 ins(14,14,5,90,'渔船已撑开，逍遥沿街再找船家')
 part(15,6113,6458)
 # Merchant quotes first. Then the scale and the bag, before coins change hands.
 part(16,6458,6546,fx=crop(768,510,161),info='买果的妇人在摊外先打招呼，摊主在近处')
 part(16,6546,6599,fx=crop(512,16,432),info='接到逍遥的手，他正挑果子')
 part(16,6632,6679,fx=crop(768,128,0),label='s16_st3',info='问价前只看摊主')
 part(16,6737,6790,label='s16_st4')
 part(16,6790,6830,alt=16,src=16,label='s16_st5',info='报完价格，秤盘已放好一兜果')
 ins(16,16,56,87,'装袋后再听见零钱声')
 part(17,6855,6963,raw=True,fx=crop(1120,60,0),info='让观众看到刚买到的布兜')
 part(17,6963,7104,raw=True)
 part(17,7104,7140,video=(0,1),fx=crop(768,508,34)+',eq=gamma=1.045:saturation=0.84',info='想起早晨的婶婶在忙，特意回用开场同一瞬间')
 part(17,7140,7179,raw=True,fx=crop(896,236,34),info='抬眼反驳')
 part(17,7179,7346,raw=True,info='保留完整离摊轨迹，话落在望向河面时')
 ins(17,14,98,45,'船尾的水纹带到下一条街')
 # Rebuild actual shot marks and cue timings in frames.
 marks=sorted(marks,key=lambda x:x[1]);out=[];oitems={x['shot']:x for x in old['items']}
 move={'s8_st2':None,'s9_st11':None,'s10_st4':None,'s16_st5':None,'s14_st1':None,'s11_st6':None}
 seen=set()
 for name,n in marks:
  if name in seen:continue
  seen.add(name)
  if name=='s8_st2':n-=79
  if name=='s14_st2':n-=24
  if name=='s16_st9':n=next(a['at']for a in clips if a['old']==[7179,7346])+68
  out.append(dict(oitems[name],t=n/24))
 assert set(oitems)-seen=={'s10_st5'},set(oitems)-seen
 for j,v in enumerate(old['cues']):
  if j==30:continue
  def target(t,side):
   options=[z for z in clips if z['old']and ed[z['ix']]['key']==v['key']]
   k=min(options,key=lambda z:max(0,z['old'][0]-24*t,t*24-z['old'][1]))
   return (k['at']+min(k['count'],max(0,t*24-k['old'][0])))/24
  a=target(v['a'],1);end=target(v['b'],-1)
  if j==18:a-=.496;end-=.496
  assert end-a>.25,(v,a,end)
  voices.append(dict(v,id=j,a=a,b=end))
 x=next(z for z in clips if z['old']==[2381,2825])
 voices.append(dict(id=93,a=(x['at']+143)/24,b=(x['at']+180)/24,key='ep1_s9_g2',index=0,speaker='旺财嫂（回想）',shot='st5',text='小虎跑到仙灵岛上。'))
 voices.sort(key=lambda q:q['a'])
 for x,y in zip(voices,voices[1:]):
  assert x['b']<y['a']+.01,(x,y)
 adjusts={'s11_st4':'竹匾边的悄悄话','s16_st5':'称够一斤','s8_st5':'听到身后的话','s14_st7':'离岸','s10_st1':'锄刃翻土'}
 chapters=[]
 for x,y in zip(out,out[1:]+[dict(t=cur/24)]):
  sid=x['shot'];ch=x['chapter']
  if not chapters or chapters[-1]['id']!=ch:chapters.append(dict(next(z for z in old['chapters'] if z['id']==ch),t=x['t']))
  dur=y['t']-x['t'];assert dur>.12,(x,y)
  x.update(end=y['t'],photoAt=x['t']+.42*dur,badge='%.2f 秒'%dur)
  if sid in adjusts:x['title']=x['title'].rsplit(' · ',1)[0]+' · '+adjusts[sid]
  if sid=='s16_st5':x.update(detail='果子称够一斤，整兜提起，付了零钱后拎到隔壁。',note='三只红果先上秤再提走。')
  if sid=='s9_st5':x.update(detail='逍遥想起井边的话，重新打量眼前的孩子。',note='小虎远赴仙灵岛的传闻在耳边响起。')
 return dict(clips=clips,items=out,chapters=chapters,cues=voices,frames=cur)
if __name__=='__main__':
 plan='plan'in sys.argv;q=layout(plan);save(rd/('plan.json'if plan else 'edit.json'),q);print(q['frames'],len(q['items']),len(q['cues']),q['chapters'])
