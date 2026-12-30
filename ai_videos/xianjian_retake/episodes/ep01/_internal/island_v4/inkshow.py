from inkrender import *
import uuid
vfile=U/'review.mp4';sound=U/'listen.m4a'
def replace(p,obj,h=None):
 stage=p.parent/(uuid.uuid4().hex+'.tmp');wr(stage,obj)
 assert (sha(p)if p.exists()else None)==h,p
 stage.replace(p)
def pub():
 proof=rd(U/'quality.json');h=sha(vfile);s=sha(sound);score=rd(U/'score.json')
 assert proof['video']==h and proof['story']==sha(U/'shots.json')and s==proof['audio']
 assert (U/'approval.json').is_file()and rd(U/'approval.json')['video']==h
 assert rd(U/'sources.json')['modelInputs']==[]
 page.mkdir(exist_ok=True)
 folder=page/'_internal'/h[:12];folder.mkdir(parents=True,exist_ok=True)
 def put(f,dest):
  if not dest.exists():shutil.copy2(f,dest)
  assert sha(f)==sha(dest);return rel(dest)
 film=put(vfile,page/f'screen_{h[:12]}.mp4');track=put(sound,folder/'sound.m4a')
 shots=rd(U/'shots.json')['shots'];chapters=[]
 segments={'s31':'登岸 · 被谁盯上了','s32':'叶底 · 第一次拔刀','s33':'空地 · 风从哪儿来','s34':'水光 · 雾里的岔路'}
 for i,item in enumerate(shots):
  if item['id']=='n2':item['title']=item['title'].replace('一只爪','一双爪子')
  ch=item['chapter']
  item['title']=item['title'].replace(' · ','-',1)
  if item['detail']==item['note']:item.pop('detail')
  if not chapters or chapters[-1]['id']!=ch:chapters.append(dict(id=ch,title=segments[ch],t=item['t']))
  image=put(R/item['image'],folder/f'{i+1:02d}.png')
  item.update(image=image,frames=[dict(t=item['t'],image=image,original=image,referenceUse='review-only')])
  assert 0<=item['t']<item['end']<=N/24 and item['t']==(shots[i-1]['end']if i else 0)
 assert len(chapters)==4 and shots[-1]['end']==N/24
 pending=bool(score['pending'])
 raw=[dict(label='实机原声 · 扑击与风咒',href=url(E/'previews/ep03_grove_playback')),dict(label='实机 · 小船与海岛',href=url(E/'previews/game_arc_02')),dict(label='实机 · 荷叶迷阵',href=url(E/'previews/game_arc_03'))]
 notes=[dict(title='先看这几个地方',items=[ts(t['c2'])+'　草丛里有什么在看着他？他回头的时候，树根下什么也没有。',ts(t['e1'])+'　发带往左，叶子却往右。这时他才把手放到刀柄上。',ts(t['g1'])+'　第一扑仓促架住，第二扑学会让开。大妖隔着林间空地才出现。',ts(t['k1'])+'　林子里那滴水落在了水洼里。再见到水珠时，接住它的荷叶已经容得下一个人。']),dict(title='这版怎么听',items=[('“快到了”和心声先看字幕，靠岸的叮嘱与道谢有配音。'if pending else'对白和心声已配音。'),'三段游戏原曲都保留了前奏，配合实机中的扑击、格挡和风咒声。',fmt])]
 q=dict(title=title,version=2,lang='zh',part='ep03',duration=N/24,chapters=chapters,items=shots,tagline=f'纯故事板 · {len(shots)} 镜 · {round(N/24)//60} 分 {round(N/24)%60:02d} 秒 · 仅供审看'+(' · 新台词暂用字幕' if pending else ''),notes=notes)
 qf=dict(q,video=film,sha256=h,editVersion=h[:12],navigation=[dict(label='逐镜看故事板',href=url(page)+'&audio=1')]+raw)
 cues=[]
 for i,(a,b,w)in enumerate(words):
  shot=next(x for x in shots if x['t']<=a<x['end'])
  cues.append(dict(chapter=shot['chapter'],shot=shot['shot'],t=a,end=b,text=w,who=('张四'if i<3 else'李逍遥' if i==3 else'李逍遥心声'),castId=('c29'if i<3 else 'c1')))
 fname='grove_'+h[:12]+'.zip'
 qa=dict(q,kind='storyboard',eyebrow='影视改编 · 林战故事板',audio=track,cues=cues,version='grove_'+h[:12],navigation=[dict(label='连续播放视频',href=url(page))]+raw,downloads=[dict(file=fname,label='下载分镜图和镜头表')])
 z=page/fname
 if not z.exists():
  with zipfile.ZipFile(z,'w',zipfile.ZIP_STORED)as box:
   fields=['镜号\t起点\t终点\t画面\t对白\t用途']
   for i,it in enumerate(shots):
    key=it['chapter']+'_'+it['shot'];box.write(R/it['image'],f'{i+1:02d}_{key}.png')
    fields.append('\t'.join([key,ts(it['t']),ts(it['end']),it['note'],it['subtitle'],'仅供审看']))
   box.writestr('分镜表.tsv','\n'.join(fields).encode('utf-8-sig'))
 with zipfile.ZipFile(z)as box:assert box.testzip()is None and len(box.namelist())==len(items)+1
 for name,data in [('preview',qf),('audio_preview',qa)]:
  p=page/(name+'.json')
  if p.exists():
   if rd(p)!=data:
    prior=rd(U/'published.json')['review' if name=='preview'else 'board']
    assert sha(p)==prior and rd(p)['title']==title
    replace(p,data,prior)
  else:replace(p,data)
 prev=rd(nav);old=sha(nav);arr=prev['scenePreviews']
 if not any(x['path']==rel(page)for x in arr):
  assert not any(x['id']=='s31-s33'for x in arr)
  j=next(i for i,x in enumerate(arr) if x['path'].endswith('ep03_shore_and_grove'))
  arr.insert(j,dict(id='s31-s33',part='ep03',title=title,path=rel(page)))
  shutil.copy2(nav,U/('nav_'+old[:12]+'.json'))
  replace(nav,prev,old)
 wr(U/'published.json',dict(url=url(page)+'&audio=1',video=url(page),review=sha(page/'preview.json'),board=sha(page/'audio_preview.json'),sha=h,navigation=sha(nav)))
 print(url(page),len(items),h[:12])
if __name__=='__main__':pub()
