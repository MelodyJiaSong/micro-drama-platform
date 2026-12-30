from treetitles import *
def post():
 contract()
 proof=rd(W/'mechanical.json');motion=rd(W/'movement.json')
 assert len(proof)==14 and len(rd(W/"board_check.json"))==28 and set(motion)==set(M)and not rd(W/'decision.json')['approved']
 master=proof['all']['sha'];revision=master[:12];dest=Z/'_internal'/revision;dest.mkdir(exist_ok=True,parents=True)
 def keep(f,q,h):
  if not q.is_file():shutil.copy2(f,q)
  assert h==sha(q)==sha(f);return rel(q)
 main=keep(W/'sequence.mp4',Z/f'study_{revision}.mp4',master)
 chapters=[dict(id='s31',title='登岸与入林',t=0)];items=copy.deepcopy(scene());angles=[];clips=[];offset=intro
 assert rd(W/'listen_proof.json')['sha']==master
 for r in items:
  r['subtitle']='';r.pop('referencePacks',None)
  if r['id']=='e4':r['title']='S31-st26 · 手按剑柄';r['note']='他盯着叶子聚拢的地方，右手按住剑柄。'
 files=[]
 for j,(k,p)in enumerate(M.items()):
  cut=names[j];code=cut[0];chapter=['s32','s32b','s33','s33b','s33c','s33d','s34walk','s34'][j]
  chapters.append(dict(id=chapter,t=offset,title=cut))
  n=p['frames'];d=n/24;times=[round(a*24)/24 for a in p['times']]
  project=W/k/'island.blend'
  files.append((project,f'{code}/motion.blend'))
  for name in (['frames','top']if k not in 'hd'else ['frames']):
   alt=name=='top'
   f=W/k/(name+'.mp4')
   video=keep(f,dest/(k+'_'+name+'.mp4'),proof[k+name]['sha'])
   row=[];files.append((f,f'{code}/'+('overhead.mp4'if alt else 'camera.mp4')))
   for i,(a,b,w,com) in enumerate(zip(times,times[1:]+[d],p['shots'],comments[j].split('|'),strict=True)):
    imid=min(n-1,round(24*a)) if w in ['架剑挡住','小妖扑上树皮','拨开第三扑','第一鞭抽在树上','挥剑逼退它','追鞭砸上树干','架剑向外拨开','斩断绷紧的藤','侧步架开扑击','短挡向下压','卸力拨开','跃过横扫','试探叶甲','用剑拨开追击','架剑格挡','迎面一刺','回身劈中','挑开','斜架格挡','挥剑断藤','劈在叶甲上','挡开正面一鞭','侧腹挨了一下','斩断主根']else min(n-1,int((a+b)*12))

    still=dest/(k+name+str(i)+'.jpg')
    if not still.is_file():shutil.copy2(W/k/name/f's{imid:04d}.jpg',still)
    r=dict(chapter=chapter,shot=code.lower()+'_st'+str(i+1),title=code+str(i+1).zfill(2)+' · '+w,detail=com,note=com,t=a,end=b,image=rel(still),badge=f'{b-a:.2f} 秒')
    row.append(r)
    if not alt:items.append(dict(r,t=a+offset,end=b+offset,referenceUse='review-only'))
   side='俯视 '+code if alt else cut
   (angles if alt else clips).append(dict(label=side,video=video,duration=d,items=row,note=('同一动作，固定俯视。'if alt else '')+mid[j]))
  offset+=d
 assert offset==143
 chapters.extend([dict(id='s34walk',t=143,title='循水穿林'),dict(id='s34',t=168,title='初见荷阵')])
 items+=closing();offset+=37
 assert offset==N/24 and all(abs(a['end']-b['t'])<.001 for a,b in zip(items,items[1:]))
 archive=Z/f'motion_{revision}.zip'
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED)as z:
  for f,key in files:z.write(f,key)
  wr(W/'movement_review.json',{n[0]:motion[k]for n,k in zip(names,M)})
  for f in ('review_plan.json','movement_review.json','decision.json','staging.json'):z.write(W/f,f)
  z.writestr('README.txt','Blender 5.2 / 24 fps / m\nA 树后避扑　B 分开迎击　C 借树避鞭　D 强攻受挫　E 风咒与追鞭　F 断藤破甲\ncamera 为主视角，overhead 为核对距离用的俯视。全部无声，待审。本次未提交生成。\n')
 with zipfile.ZipFile(archive)as z:assert z.testzip()is None
 raw=url(Z);snd=raw+'&v='+revision
 switch=raw+'&audio=1&view=motion&v='+revision
 short.mkdir(exist_ok=True,parents=True);sha0=proof['fight']['sha']
 cut=keep(W/'fight.mp4',short/f'fight_{sha0[:12]}.mp4',sha0)
 duel=url(short)+'&v='+sha0[:12]
 nav=[dict(label='从双妖夹击开始 · 1 分 57 秒',href=duel),dict(label='分段白模 · 主视角与俯视',href=switch),dict(label='实机 · 叶妖与风咒',href=url(G)),dict(label='实机 · 荷池迷宫',href=url(E/'previews/game_arc_03'))]
 voice=rd(W/'mix.json')
 notice='心声用本剧已有的角色录音试配。新版台词的录音仍未返回，待听审。' if voice['mode']=='archive' else '新录心声用于动作试配。'
 q=dict(version=3,part='ep03',title=title,items=items,chapters=chapters,tagline='3 分钟 · 真人故事板登岛 · 六段战斗白模 · 战后回到真人故事板',lang='zh',navigation=nav,video=main,sha256=master,editVersion=revision,duration=N/24,notes=[dict(title='动作审看',items=[f'{a}　{u}'for a,u in zip(names,mid)]),dict(title='预览说明',items=[notice,'风声只标施法时间。两个机位均不含风效。待确认白模后再提交正片。',fx])])
 qcut=copy.deepcopy(q);qcut.update(title=title2,video=cut,duration=N/24-intro,editVersion=sha0[:12],sha256=sha0,tagline='双妖夹击 · 借树避鞭 · 风咒与反扑 · 循水穿林 · 荷池迷宫',chapters=[dict(t=r['t']-intro,title=r['title'],id=r['id'])for r in chapters[1:]],items=[dict(r,t=r['t']-intro,end=r['end']-intro)for r in items if r['t']>=intro],navigation=[dict(label='完整预览 · 从登岛开始',href=snd),*nav[1:]])
 q2=copy.deepcopy(q);q2.pop('video');q2.pop('sha256')
 track=dest/'mix.m4a'
 run(['-i','sequence.mp4','-vn','-c:a','copy','-movflags','+faststart',track])
 q2.update(kind='storyboard',audio=rel(track),cues=[],navigation=[dict(label='完整有声预览',href=snd),*nav],title='第 3 集 · 林战白模 · 分段审看',downloads=[dict(label='下载白模与工程',file=archive.name)],tagline='画面与完整预览同步。白模先审动作，风效留给正式拍摄。')
 for i,row in enumerate(q2['items']):
  row['id']='grove'+str(i);row['referenceUse']='review-only';row['frames']=[dict(t=row['t'],image=row['image'],original=row['image'],referenceUse='review-only')]
 for j,r in enumerate(voice['voice']):
  row=next(x for x in q2['items']if x['t']<=r['at']<x['end'])
  text=('（心声）'if r['inner']else '')+r['text'];row['subtitle']=text
  q2['cues'].append(dict(chapter=row['chapter'],shot=row['shot'],t=r['at'],end=r['stop'],text=text,who='张四'if j<2 else '李逍遥',castId='c29'if j<2 else 'c1'))
 q2['motionStudy']=dict(approved=False,label='林战白模',title='林战白模 · 借树避鞭与风后反击',description='战斗共六段，各有主视角和俯视角。白模无声。请到「完整有声预览」听心声和风咒，战后穿林和荷池用真人故事板。',clips=clips+angles,fps=24,archive=rel(archive),images=[dict(caption=r['title'],path=r['image'])for r in rd(G/'preview.json')['items']])
 for dst,obj in [(Z/'audio_preview.json',q2),(Z/'preview.json',q),(short/'preview.json',qcut)]:
  tmp=dst.with_suffix('.groveshelter.tmp')
  if dst.exists():assert rd(dst)['title']==obj['title']
  wr(tmp,obj);os.replace(tmp,dst)
 nfile=A/'_internal/review_navigation.json';v=rd(nfile);sh=sha(nfile)
 if not any(j['path']==rel(Z)for j in v['scenePreviews']):
  wr(W/'nav_before.json',v)
  u=v['scenePreviews'];prev=next(i for i in u if i['id']=='s32-s34')
  assert prev['path']==rel(E/'previews/ep03_grove_rapids')
  prev.update(title=title,path=rel(Z))
  # The old silent workprint entry is replaced by the current continuous fight. Original files stay available.
  old=next(i for i in u if i['id']=='s32-s33')
  assert old['path']==rel(E/'previews/ep03_grove_run')
  u.remove(old);old.update(title=title2,path=rel(short));u.insert(u.index(prev)+1,old)
  tmp=nfile.with_suffix('.groveshelter.tmp');wr(tmp,v);assert sha(nfile)==sh;os.replace(tmp,nfile)
 rec=dict(approval=False,allow_submission=False,main=snd,clips=switch,duel=duel,hash=master,zipHash=sha(archive),clipsChecked=proof,version=revision,storyboard=rel(S),game=url(G))
 wr(W/'published.json',rec)
 print('main',snd,'clips',switch,'fight',duel,flush=True)
if __name__=='__main__':post()
