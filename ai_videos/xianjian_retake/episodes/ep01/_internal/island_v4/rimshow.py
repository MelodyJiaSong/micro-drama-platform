from rimrender import *
from rimrefs import link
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
 shots=rd(U/'shots.json')['shots'];chapters=[];link(shots,folder)
 segments={'s31':'登岸 · 被谁盯上了','s32':'叶底 · 第一次拔刀','s33':'缠斗 · 叶甲与风咒','s34':'石堤 · 雾里的岔路'}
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
 notes=[dict(title='这次的四处变化',items=[ts(t['p2'])+'　他回过头没看见。观众却从草缝里看到一只眼睛。',ts(t['y1'])+'　先是藤鞭。逍遥被拖倒，砍断缠脚的细藤，却砍不动合拢的叶甲。',ts(t['t1'])+'　最后一阵风替他掀开了叶甲。逍遥等风势减弱，绕到侧面再出刀。',ts(t['v1'])+'　干燥的山路接上高石堤，水面低于堤顶。到尽头才看见巨荷叶。']),dict(title='同一时间轴，两种画面',items=['点「故事板」看表演和效果，点「模型参考」看每镜准备上传的独立素材。点参考图可暂停放大。','风咒、真人表演分镜和旧视频都不进参考包。仅供审看，尚未上传给视频模型。','“快到了”和心声暂用字幕。码头道别有配音，原版乐曲和实机音效已加入。'])]
 q=dict(title=title,version=2,lang='zh',part='ep03',duration=N/24,chapters=chapters,items=shots,tagline=f'纯故事板 · {len(shots)} 镜 · {round(N/24)//60} 分 {round(N/24)%60:02d} 秒 · 仅供审看'+(' · 新台词暂用字幕' if pending else ''),notes=notes)
 qf=dict(q,video=film,sha256=h,editVersion=h[:12],navigation=[dict(label='故事板与模型参考 · 同步切换',href=url(page)+'&audio=1'), dict(label='直接看模型参考',href=url(page)+'&audio=1&view=references')]+raw)
 cues=[]
 for i,(a,b,w)in enumerate(words):
  shot=next(x for x in shots if x['t']<=a<x['end'])
  cues.append(dict(chapter=shot['chapter'],shot=shot['shot'],t=a,end=b,text=w,who=('张四'if i<3 else'李逍遥' if i==3 else'李逍遥心声'),castId=('c29'if i<3 else 'c1')))
 fname='grove_'+h[:12]+'.zip'
 qa=dict(q,kind='storyboard',eyebrow='影视改编 · 林战故事板',audio=track,cues=cues,version='grove_'+h[:12],navigation=[dict(label='连续播放视频',href=url(page))]+raw,downloads=[dict(file=fname,label='下载分镜图和镜头表')])
 footage='pond_steps_'+h[:12]+'.zip';za=page/footage
 if not za.exists():
  with zipfile.ZipFile(za,'w',zipfile.ZIP_STORED)as box:
   for x in rd(U/'play/edge/evidence.json'):
    if x['frame']in [1527,1562,1666,1685,1785,1855,1886,2009,2051,2207]:box.write(R/x['image'],Path(x['image']).name)
   box.writestr('说明.txt','实机复跑。197 山路转弯。198 高石堤和池水。199 出堤。202 与 205 踏叶。文件名下划线后为实机帧号。'.encode('utf-8-sig'))
 with zipfile.ZipFile(za)as zf:assert zf.testzip()is None and len(zf.namelist())>=10
 qa['downloads'].append(dict(file=footage,label='下载本次实机池岸截图'))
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
    prior=rd((U if (U/'published.json').exists()else I/'first_light')/'published.json')['review' if name=='preview'else 'board']
    assert sha(p)==prior and rd(p)['title']==title
    shutil.copy2(p,U/(p.stem+'_'+prior[:10]+'.json'));replace(p,data,prior)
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
