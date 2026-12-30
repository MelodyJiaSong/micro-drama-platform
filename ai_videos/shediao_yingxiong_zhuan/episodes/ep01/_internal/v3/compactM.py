"""本集审看附件。每个场地共用一张广角总图，每镜另带同机位空景与白模动画。"""
from packM import *
def group(q,prev):
 pl=q['place'];s,lib,allphotos=library(pl)
 k=q['sid'];n=q['n'];gid=f'G{n:03}';key=q['key'];root=V/'refM'/gid;up=root/'upload';record=lib['views'][key]
 stage=describe(q,prev,record)
 inputs=[];people=[];byref={}
 def add(src,tag,filename,role,expected,width,height,seconds=None):
  p=up/filename
  copyref(src,p,expected)
  d=dict(tag=tag,name=filename,kind='video'if seconds else'image',role=role,path=rel(p),bytes=p.stat().st_size,sha256=expected,width=width,height=height)
  if seconds:d['seconds']=seconds
  inputs.append(d);byref[tag]=rel(src)
 overview=lib['overview'];actual=R/overview['path']
 with Image.open(actual)as im:assert im.size==(3200,1800)
 add(actual,'@图片1','01.jpg','场景主图 · 广角',overview['sha256'],3200,1800)
 add(R/record['src'],'@图片2','02.jpg','同位空景',record['sha256'],2560,1440)
 for index,j in enumerate(sorted(q['actors'],key=lambda k:(int(k)!=q['lead'],int(k))),3):
  name=role(q,j);code=costume(q,j);where=V/'fittings'/code;asset=where/'reference.png';test=get(where/'check.json')
  assert test['size']==[1024,1536] and test['sha256']==sha(asset)
  tag='@图片'+str(index)
  add(asset,tag,f'{index:02}.png',name+'全身',test['sha256'],1024,1536)
  people.append(tag+' '+name)
 v=qclip(n);receipt=get(v.with_suffix('.json'))
 assert receipt['binding']['original']==s['model'] and receipt['binding']['key']==key
 a=receipt['file'];assert a['frames']==q['frames']and not a['audio']
 add(v,'@视频1',v.name,'白模视频 · 走位',a['sha256'],1920,1080,a['duration'])
 prefix='南宋武侠，写实横屏。@图片1 定格局，@图片2 定透视。'+('入夜了。门外灯影晃过，床边只亮一盏油灯，白皮帽在灯影里很醒目。'if k in ('e23','e24')else'天色泛白，冷光从柴门透进来，灯芯已灭。'if k=='c39'else'积雪反光，院门已有第一道天光。'if k=='c40'else'晨光穿过窗纸照到热粥。'if k in ('c41','c42')else'数月后，早春夜里，灯影压在低处。'if k.startswith('d')and pl=='home'else sun[pl])
 if people:prefix+='造型依次为'+'，'.join(people)+'。'
 seconds=q['frames']/24.;lens=record['sample']['lens'];focal=('%g'%lens)+'mm'
 line=f'单镜，{q["location"]}，{q["time"]}。参考{focal}。常速 24fps，取{q["frames"]}帧（{seconds:.2f}秒）。@视频1 定走位节奏。'+stage['positions']+'。'+directions[k]
 for note in dict.fromkeys([detail.get(k,'')]+list(stage['changes'].values())):
  if note and note not in line:line+=note+('。' if note[-1]not in '。？！'else'')
 speeches=[]
 for c in sub:
  if c['sid']!=k:continue
  speaker=c['speaker']+('（画外）' if str(c['who'])not in q['actors']else'')
  speeches.append(f'{(c["enter"]-q["frame"])/24:.2f}秒起，{speaker}说“{c["words"]}”')
 line+=('，'.join(speeches)if speeches else '无对白。')+' 现场声保留'+fx[pl]+'。'
 suffix='落脚与接物可信，造型、视线连续。无慢动作、文字、现代物件或配乐。'
 master=dict(tag='@图片1',layoutSha256=s['model'],anchors=lib['anchors'][:4],views={'wide':overview['sha256']},view='wide')
 space=dict(place=pl,mode='video',layout=lib['layout'],sha256=s['model'],why='核对走位与遮挡',master=master)
 msg='\n'.join((prefix,line,suffix));target=root/'prompt.txt'
 write(target,msg);dump(root/'reference_sources.json',dict(item=n,boardSid=k,selection=byref,shotMeasuredBy=rel(rootset(pl)/'camera.json'),middle=record['sample']['frame'],model=s['model']))
 assert len(inputs)<=10 and len(msg)<1600
 return dict(id=gid,title=key+' · '+q['title'],seconds=max(4,math.ceil(seconds)),prefix=prefix,suffix=suffix,promptPath=rel(target),promptSha256=sha(target),inputs=inputs,space=space,shots=[dict(item=n,text=line,staging=stage)])
def sheet(q,g):
 cam=library(q['place'])[1]['views'][q['key']]
 film=proof(q['place'],'white')[1]
 return dict(action=directions[q['sid']],actorNames={j:role(q,j) for j in q['actorNames']},wardrobe={j:costume(q,j) for j in q['actorNames']},staging=g['shots'][0]['staging'],camera=cam,group=g['id'],positions='camera 的 start、sample、end 内含实际平面坐标、旋转及投影。at 为摄影机坐标。',model=film['model'],reference=g['promptPath'])
def make_groups(extract):
 prev={};gs=[]
 for q in tl:
  if extract and q['place']not in extract:continue
  g=group(q,prev);gs.append(g)
  if len(gs)%20==0:print('复核到',g['id'],flush=True)
 if not extract:
  assert len(gs)==len(tl)
  dump(V/'inputsM.json',gs)
  dump(V/'filmingM.json',dict(project='射雕英雄传',episode='ep01',edition='3M',status='review',fps=24,shots=[{k:val for k,val in q.items()if k not in ('action','pic','base','cast','actors','actorNames','eye','at','focal','moves')}|sheet(q,g)for q,g in zip(tl,gs)]))
 print(len(gs),'组，共',sum(len(a['inputs'])for a in gs),'份本地原件')

if __name__=='__main__':make_groups(sys.argv[1:])
