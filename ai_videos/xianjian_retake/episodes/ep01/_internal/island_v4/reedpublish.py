from reedreview import *
title='第 3 集 · 林战白模 · 四段连看'
names=['A  扑击与格挡','B  藤袭与脱身','C  风咒与破甲','D  荷池迷宫']
mid=['第一扑用刀挡，第二扑撤到侧面，等叶妖落地再反击。','高藤扫过，低藤才缠住脚。解开后试攻，打不穿叶甲，只好退回树前。','风咒只看受力方向和落叶。等树枝卡住叶甲，才从树后冲出去斩根。','从走上石堤到看清水路，一镜到底。人物停住，只有镜头继续越过肩头。']
comments=[
'观察地面，没有立刻发起攻击。|先让两点亮色露出来。|叶妖先伏低再弹起。|留出起跳到接触的空间。|接触当帧看刀与叶妖的距离。|先被撞退，再低头确认手里的刀。|给迟疑和下决心留出时间。|叶妖从正面扑来，人物斜向退至攻击线外。|俯视角能看清双方错开。|等它重新落地，横移再回劈。|刀收在身体外侧。|停下听另一侧传来的动静。',
'小叶妖退场后才出现大叶妖。|看清藤蔓从哪一侧来。|抬头前先等它扫过去。|第二条藤从低处绕到脚边。|先拉紧再摔倒。|右脚仍被扣住。|砍脚外侧的藤，留意刀和脚踝的间隔。|收脚，重心回到前脚。|往前冲，仍是普通挥刀。|这一刀受阻，怪还站着。|留意藤尖收紧。|人往后倒，刀仍在手中。|连续撤步，重新拉开距离。|回到能借树躲风的位置。',
'双方隔着一片空地。|叶甲张开，给观众辨认蓄力的时间。|风从画右往画左掠过。|横向绕开树干，别直冲树。|身体压低，借树干挡住第二波风。|抬头看上面的树杈。|同一根树枝绕着连接点回摆。|断枝抵住外层叶片。|对手暂时不能合甲。|先迈出掩体再加速。|连续跑过空地，沿用右手持刀。|最后一步压低重心。|从开口砍向承重根。|解体位置在横倒的主根旁。|看清不再动了，才放松下来。',
'石面高于池水，沿岸前进。|双脚留在干石面，之后不再挪步。|水面和石堤之间保持高差。|视线越过人物，辨认几条不同的水路。|只看荷叶、石墙和远处的岔路，不揭示出口。']
def post():
 proof=rd(W/'mechanical.json');motion=rd(W/'movement.json')
 assert len(proof)==8 and set(motion)==set(M)and not rd(W/'decision.json')['approved']
 master=proof['all']['sha'];revision=master[:12];dest=Z/'_internal'/revision;dest.mkdir(exist_ok=True,parents=True)
 def keep(f,q,h):
  if not q.is_file():shutil.copy2(f,q)
  assert h==sha(q)==sha(f);return rel(q)
 main=keep(W/'sequence.mp4',Z/f'study_{revision}.mp4',master)
 chapters=[];items=[];angles=[];clips=[];offset=0
 files=[]
 for j,(k,p)in enumerate(M.items()):
  cut=names[j];chapter='s'+str([32,33,33,34][j])+('b'if k=='c'else '')
  chapters.append(dict(id=chapter,t=offset,title=cut))
  n=p['frames'];d=n/24;times=[round(a*24)/24 for a in p['times']]
  project=W/k/'island.blend'
  files.append((project,f'{k.upper()}/motion.blend'))
  for name in (['frames','top']if k!='d'else ['frames']):
   alt=name=='top'
   f=W/k/(name+'.mp4')
   video=keep(f,dest/(k+'_'+name+'.mp4'),proof[k+name]['sha'])
   row=[];files.append((f,f'{k.upper()}/'+('overhead.mp4'if alt else 'camera.mp4')))
   for i,(a,b,w,com) in enumerate(zip(times,times[1:]+[d],p['shots'],comments[j].split('|'),strict=True)):
    imid=min(n-1,round(24*a)) if w in ['架刀后退','趁落地斜劈','斩根','挡住重击','叶甲挡刀','卡开叶甲']else min(n-1,int((a+b)*12))
    if w=='劈断绷紧的藤':imid=157
    still=dest/(k+name+str(i)+'.jpg')
    if not still.is_file():shutil.copy2(W/k/name/f's{imid:04d}.jpg',still)
    r=dict(chapter=chapter,shot=k+'_st'+str(i+1),title=k.upper()+str(i+1).zfill(2)+' · '+w,detail=com,note=com,t=a,end=b,image=rel(still),badge=f'{b-a:.2f} 秒')
    row.append(r)
    if not alt:items.append(dict(r,t=a+offset,end=b+offset))
   side='俯视 '+k.upper() if alt else cut
   (angles if alt else clips).append(dict(label=side,video=video,duration=d,items=row,note=('同一动作，固定俯视。'if alt else '')+mid[j]))
  offset+=d
 assert offset==56 and all(a['end']==b['t']for a,b in zip(items,items[1:]))
 archive=Z/f'motion_{revision}.zip'
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED)as z:
  for f,key in files:z.write(f,key)
  for f in ('plan.json','movement.json','decision.json'):z.write(W/f,f)
  z.writestr('README.txt','Blender 5.2 / 24 fps / m\nA 扑击与格挡　B 藤袭与脱身　C 风咒与破甲　D 荷池迷宫\ncamera 为主视角，overhead 为核对距离用的俯视。全部无声，待审。本次未提交生成。\n')
 with zipfile.ZipFile(archive)as z:assert z.testzip()is None
 raw=url(Z);snd=raw+'&v='+revision
 switch=raw+'&audio=1&view=motion&v='+revision
 nav=[dict(label='分段白模 · 主视角与俯视',href=switch),dict(label='实机 · 叶妖与风咒',href=url(G)),dict(label='实机 · 荷池迷宫',href=url(E/'previews/game_arc_03')),dict(label='前版故事板',href=url(S)+'&audio=1')]
 q=dict(version=3,part='ep03',title=title,items=items,chapters=chapters,tagline='动作预演 · 56 秒 · 24 帧/秒 · 待审',lang='zh',navigation=nav,video=main,sha256=master,editVersion=revision,duration=N/24,notes=[dict(title='四段动作',items=[f'{a[0]}  {a[1].strip()}　{u}'for a,u in zip(names,mid)]),dict(title='审看范围',items=['游戏原曲和动作音效只在连播版里出现。风咒没有预制的光效。','分段白模可逐帧查看、切换机位、下载 Blender 工程。尚未确认动作，未再次生成正片。'])])
 older=rd(S/'audio_preview.json')
 q2=copy.deepcopy(older);q2['navigation']=[dict(label='白模有声连播',href=snd),dict(label='分段白模',href=switch),*nav[1:3]]
 q2['title']='第 3 集 · 林战 · 前版故事板对照'
 q2['downloads']=[dict(label='下载白模与工程',file=archive.name)]
 q2['tagline']='前版分镜与当时的模型参考保留作对照。白模另按本次动作计时。'
 q2['notes']=[dict(title='两条时间线',items=['故事板和模型参考来自前一版，按原分镜计时。进入「林战白模」按本次动作逐段查看。'])]
 q2['motionStudy']=dict(approved=False,label='林战白模',title='林战白模 · 分段审看',description='A 至 C 可换俯视角看间距。D 只看迷宫。单段无声，可逐帧查看。',clips=clips+angles,fps=24,archive=rel(archive),images=[dict(caption=r['title'],path=r['image'])for r in rd(G/'preview.json')['items']])
 for name,obj in [('audio_preview',q2),('preview',q)]:
  tmp=dest/(name+'.tmp');dst=Z/(name+'.json')
  if dst.exists():assert rd(dst)==obj or rd(dst).get('title')==obj['title']
  wr(tmp,obj);os.replace(tmp,dst)
 nfile=A/'_internal/review_navigation.json';v=rd(nfile);sh=sha(nfile)
 if not any(j['path']==rel(Z)for j in v['scenePreviews']):
  wr(W/'nav_before.json',v)
  u=v['scenePreviews'];assert not any(i['id']=='s32-s34' for i in u)
  u.insert(next(i for i,r in enumerate(u)if r['id']=='s31-s33'),dict(id='s32-s34',title=title,part='ep03',path=rel(Z)))
  tmp=nfile.with_suffix('.reed.tmp');wr(tmp,v);assert sha(nfile)==sh;os.replace(tmp,nfile)
 rec=dict(approval=False,allow_submission=False,main=snd,clips=switch,hash=master,zipHash=sha(archive),clipsChecked=proof,version=revision,storyboard=rel(S))
 wr(W/'published.json',rec)
 print('main',snd,'clips',switch,flush=True)
if __name__=='__main__':post()

