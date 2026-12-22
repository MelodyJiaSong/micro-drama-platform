from film4 import *
from boards import packpics,shift,section,still
from concurrent.futures import ThreadPoolExecutor
from viewer import ask
import asr4,zipfile
asr4.work=q
navitems={v['id']:root/v['path']for v in read(nav)['scenePreviews']}
dest=q/'pages';dest.mkdir(exist_ok=True)
def name(n):return full if not n else inn
def preview(n):return ep/'previews'/name(n)
def create(n):
 st=stg(n);ed=read(st/'edl.json');qc=read(st/'qc.json');mov=movie(n)
 assert sha(mov)==qc['sha']and not any(qc[i] for i in ['freeze','silence','black'])
 f=preview(n);pics=f/'_internal/frames';pics.mkdir(exist_ok=True,parents=True)
 shutil.copy2(mov,f/mov.name)
 for fn in ['edl.json','mix.json','zh.srt','qc.json','qc.log']:shutil.copy2(st/fn,pics.parent/fn)
 def mk(tup):
  m,b=tup;a=m['t'];b=b['t'];pic=pics/(m['shot']+'.webp')
  if n==0 and m['chapter']=='s2' and (preview(2)/'_internal/frames'/(m['shot'][3:]+'.webp')).exists():shutil.copy2(preview(2)/'_internal/frames'/(m['shot'][3:]+'.webp'),pic)
  else:ffcmd('-y','-ss',round(m['photoAt'],4),'-i',mov,'-map','0:v','-frames:v','1','-quality',91,pic)
  assert pic.stat().st_size>1100 and a<=m['photoAt']<b,m
  m.update(image=rel(pic),end=b,note=m['detail'],badge='%.2f 秒'%(b-a),subtitle='　'.join(x for l,r,x in ed['subs']if a<=l+.15*(r-l)<b))
 marks=ed['marks']
 with ThreadPoolExecutor(5)as pool:list(pool.map(mk,zip(marks,marks[1:]+[{'t':ed['duration']}])))
 info=dict(title=titles[n],tagline='第 1 集 · Seedance 720p · 剪辑审看',lang='zh',video=rel(f/mov.name),duration=ed['duration'],items=marks,chapters=ed.get('chapters',[dict(t=0,id='s2',title=titles[2])]),version=name(n),sha256=qc['sha'],notes=[dict(title='本版审看',items=(['留意大娘从招呼客人转回逍遥的一刻，以及黑衣客递钱时在看谁。']if n else ['从梦醒到三更之约。本次补拍了第二场的迎客和赏钱两段，点时间线可回看任意一镜。']))],links=[dict(label='对照有声故事板',href='/episode-preview?path='+rel(src2 if n else src01)+'&audio=1')])
 save(q/(name(n)+'.json'),info)
 print('preview ready',n,stamp())
def cold(n):
 st=stg(n);ed=read(st/'edl.json');screens=[];screen.work=q
 scope=['chase','wake','guest','coins','door','meal','pot','one','pact']
 if n==2:seq=[(2,0,31,2.45,'s2a'),(2,31,42,2.35,'s2b')]
 else:seq=[(1,0,36,1.1,'chase'),(1,36,46,1,'wake'),(1,82,48,1,'exit'),(2,0,34,1,'guest'),(2,34,38,1,'coins'),(3,0,40,1.3,'door'),(4,0,28,1.4,'meal'),(4,28,42,1.25,'return'),(5,0,40,1.4,'one'),(6,0,48,1.3,'pact')]
 tag0=('sightline_frame_'if n else 'episode_sightline_')+sha(movie(n))[:10]
 for i,a,b,r,h in seq:
  h=tag0+h;screen.sheet(stg(i)/'picture.mp4',h,r,a,b,292 if n==2 else 197,5 if n==2 else 6);screens.append(q/'screen'/(h+'.jpg'))
 purpose='只看第二场的独立剪辑。重点看称呼与朝向、请客进门、包店、递钱时说话对象以及下楼衔接。视线是否自然，有无人对着观众讲话，区分确凿问题与无法从缩略帧判断的细节。'if n else '审整集。核对梦醒进入客栈，客人退酒，醉汉喝光一壶，最后剑术之约，能否让观众看懂、想追下一集。'
 ask(tag0,'作为唯一独立冷眼观众。'+purpose+'下方是连续成片定时抽帧和字幕，抽帧时间按每场另起。不要调用工具。不声称听过声音。指出足以影响理解的必改项，和可选改善，给明确通过或不通过结论。不要因为抽帧间少动作就推定实际没有，250字内。\n'+'\n'.join(x for a,b,x in ed['subs']),screens)
def listen(n):
 a=asr4.voicecheck(name(n)+'_'+sha(movie(n))[:10],movie(n))
 if a is None:print('未完成转写',n);return
 x=hz(''.join(x for l,r,x in read(stg(n)/'edl.json')['subs']));y=hz(a['text'])
 sm=SequenceMatcher(None,x,y,autojunk=False)
 out=dict(ratio=sm.ratio(),changes=[(x[i:j],y[l:r])for tag,i,j,l,r in sm.get_opcodes()if tag!='equal'],sha=sha(movie(n)))
 save(stg(n)/'speech.json',out);print('ASR:',str(out)[:520],flush=True)
def prepPages(n):
 src=read(q/(name(n)+'.json'));ed=read(stg(n)/'edl.json')
 a=deepcopy(page(src2)if n else ori);f=src2 if n else src01
 for i in a['items']:
  ch=i['chapter']
  if ch=='s1':continue
  ss=i['shot']if n else ch+'_'+i['shot'];m=next(m for m in src['items']if m['shot']==ss)
  group=next(j['id']for j in jobs().values()if 'ep1_'+ch+'_'+i['shot']in j['shots'])
  i.update(title=m['title'].split(' · ',1)[1],detail=m['detail'],note=m['detail']+'｜仅供审看，点击参考图可核对实际上传内容。',image=m['image'],t=m['t'],end=m['end'],badge=m['badge'],frames=[dict(t=m['t'],image=m['image'],original=m['image'],referenceUse='review-only')],referencePacks=[dict(key=group,label='实传参考',images=packpics(group),kind='main')])
 assert len(a['cues'])==len(ed['subs'])
 for v,(l,r,x)in zip(a['cues'],ed['subs']):v.update(t=l,end=r,text=x)
 for i in a['items']:i['subtitle']='　'.join(v['who']+'：'+v['text']for v in a['cues']if i['shot']==v['shot']and i['chapter']==v.get('chapter',i['chapter']))
 a.update(duration=ed['duration'],title=titles[n],chapters=src['chapters'],tagline='从分镜切换到实传参考，比较同一时刻的走位与造型。',notes=[dict(title='预览和参考',items=['故事板只供审看。人物、空间和道具按本版实际提交的参考显示。'])])
 assert all(abs(i['end']-j['t'])<.01 for i,j in zip(a['items'],a['items'][1:]+[{'t':a['duration']}]))
 def pageout(page,f,offset=None):
  p=f/'_internal/inn_v4.m4a';args=['-ss',offset]if offset is not None else []
  ffcmd('-y',*args,'-i',movie(n),'-t',page['duration'],'-vn','-c:a','copy'if offset is None else 'aac',*(['-b:a','224k']if offset is not None else []),p)
  page.update(version=f.name+'_inn4',audio=rel(p),downloads=[] if offset is not None or n==0 else [dict(label='下载双版预览与字幕',file='review_inn4.zip')])
  assert abs(float(probe(p)['streams'][0]['duration'])-page['duration'])<.07
  save(dest/(f.name+'.json'),page)
 pageout(a,f)
 if not n:
  for i in range(3,7):
   ff=navitems['s'+str(i)];x=section(a,i,i);y=page(ff)
   for k in ('cues','items','chapters','duration','notes'):y[k]=x[k]
   y.update(title=titles[i],tagline=a['tagline']);pageout(y,ff,a['chapters'][i-1]['t'])
  ff=navitems['s1-s47'];z=page(ff);start=z['chapters'][6]['t'];tail=shift(section(z,7,47),a['duration'])
  for k in ['items','cues','chapters']:z[k]=a[k]+tail[k]
  p=ff/'_internal/inn_v4.m4a';z['duration']=z['items'][-1]['end']
  ffcmd('-y','-i',root/a['audio'],'-ss',start,'-i',root/z['audio'],'-filter_complex','[0:a][1:a]concat=n=2:v=0:a=1[aa]','-map','[aa]','-t',z['duration'],'-c:a','aac','-b:a','192k',p)
  assert abs(float(probe(p)['streams'][0]['duration'])-z['duration'])<.09
  z.update(audio=rel(p),version=ff.name+'_inn4');save(dest/(ff.name+'.json'),z)
 print('boards',n,stamp())
if __name__=='__main__':
 n=int(sys.argv[1])
 if len(sys.argv)>2:
  for cmd in sys.argv[2:]:globals()[cmd](n)
 else:
  with ThreadPoolExecutor(3)as pool:
   fut=[pool.submit(fn,n)for fn in [listen,cold]]
   create(n);prepPages(n)
   for ff in fut:ff.result()
