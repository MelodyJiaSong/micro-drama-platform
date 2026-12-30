from tidereel import *
from crosspublish import write,validate,pictures
import shutil
nav=A/'_internal/review_navigation.json'
reviewtitle='第 3 集 · 登岛与林战 · 动作预演'
rawtitle='仙灵岛 · 扑击与风咒 · 实机原声'
def poseproof():
 stats={}
 for n in (32,33):
  loc=O/f'tide{n}'
  lookup=rd(loc/'keys.json')
  tr=np.load(loc/'mats.npy',mmap_mode='r')
  def get(f,k):return tr[f,lookup.index(k),:,-1].astype('float64')
  def blade(f,k):
   a=get(f,'03_Prop/grip');v=get(f,'03_Prop/swordtip')-a;u=get(f,k)-a
   return float(np.linalg.norm(u-v*np.clip(np.dot(u,v)/np.dot(v,v),0,1)))
  if n==32:
   stats['block']=blade(400,'Leaf1/bulb')
   stats['slash']=blade(606,'Leaf1/bulb')
   stats['dodge']=float(min(np.linalg.norm(get(f,'Leaf1/bulb')-get(f,'02_Xiao/tip'))for f in range(535,556)))
   stats['foot_shift']=float(get(547,'02_Xiao/boot1')[1]-get(515,'02_Xiao/boot1')[1])
   assert stats['block']<.31 and stats['slash']<.21 and stats['dodge']>.90 and stats['foot_shift']>.58
  else:
   stats['attack_gap']=float(np.linalg.norm(get(180,'Leaf2/bulb')[:2]-get(180,'02_Xiao/tip')[:2]))
   stats['postleap_gap']=float(np.linalg.norm(get(327,'Leaf2/bulb')[:2]-get(327,'02_Xiao/tip')[:2]))
   stats['vine_block']=blade(355,'Root/claw-1')
   stats['cut']=min(blade(f,'Root/claw-1') for f in range(480,489))
   assert stats['attack_gap']>7.5 and stats['postleap_gap']<2.8 and stats['vine_block']<.1 and stats['cut']<.18
  stats[f'blend{n}']=sha(loc/'island.blend')
  assert len(info(O/f'motion{n}.mp4'))==1
  assert int(info(O/f'motion{n}.mp4')[0]['nb_frames'])==720
 print({k:round(v,3)for k,v in stats.items()if not k.startswith('blend')},flush=True)
 save(O/'proof.json',stats)
def install(dest,f,q):
 path=dest/'preview.json'
 dest.mkdir(exist_ok=True,parents=True)
 cur=sha(path)if path.exists()else None
 h=sha(f);out=dest/f'screen_{h[:12]}.mp4'
 if not out.exists():shutil.copy2(f,out)
 assert h==sha(out)
 q.update(video=rel(out),sha256=h,editVersion=h[:12])
 n=int(info(f)[0]['nb_frames'])
 assert all((R/x['image']).is_file() for x in q['items'])
 if n/float(q['duration'])<26:validate(q,n)
 if cur:
  backup=O/'before'/dest.name/(cur+'.json');backup.parent.mkdir(exist_ok=True,parents=True)
  if not backup.exists():shutil.copy2(path,backup)
  assert sha(path)==cur
  write(path,q,cur)
 else:
  temp=dest/'_internal/new.json';save(temp,q);temp.replace(path)
 print(dest.name,len(q['items']),q['duration'],h[:12],flush=True)
def show():
 poseproof()
 film=O/'draft.mp4';m=rd(O/'mix.json')
 assert dur(film,total)
 receipt=rd(Y/'checkc.json')
 assert receipt['sha']==sha(film) and not receipt['black'] and not receipt['holds']
 assert len(m['events'])==21 and m['game']==sha(gs/'Sounds.mkf')
 h=sha(film);clips=[]
 for i,row in enumerate(intro):
  clips.append((sum(v[2] for v in intro[:i]),'s31',i+2,row[-2],row[-1]))
 for n in (32,33):
  for j,(f,title)in enumerate(parts[n]):
   clips.append((480+(n-32)*720+f,'s'+str(n),j+1,title,title))
 for j,row in enumerate(tail):clips.append((1920+80*j,'s33'if not j else 's34',len(parts[33])+1 if not j else 1,row[-2],row[-1]))
 items=[]
 for j,(f,ch,k,ti,dt)in enumerate(clips):
  u=clips[j+1][0] if j+1<len(clips)else total
  sub=' '.join(t for l,r,t in wordline if l<u/24 and r>f/24)
  typ='动作白模' if 480<=f<1920 else '既有实拍风格素材'
  detail=typ+' · '+dt
  items.append(dict(shot='st%d'%k,t=f/24,end=u/24,chapter=ch,title=f'{ch.upper()} · st{k} · {ti}',detail=detail,note=detail,subtitle=sub,badge=f'{(u-f)/24:.2f} 秒'))
 pictures(items,tpath,h,film)
 full={'s31':'登岸 · 记住归路','s32':'小妖 · 两扑一躲','s33':'大妖 · 八米外起风','s34':'初见荷塘'}
 chs=[dict(id=k,title=ti,t=next(x['t']for x in items if x['chapter']==k))for k,ti in full.items()]
 vnote='八句新编心声已经混入。' if m['thoughts']==8 else '八句新编心声目前用字幕标出。张四和逍遥在码头的对白、实机音效、环境声与配乐已混入。'
 q=dict(version=2,title='登岛与林战 · 逆风的叶子',part='ep03',lang='zh',duration=total/24,items=items,chapters=chs,tagline='动作预演 · 1 分 27 秒 · 00:20 至 01:20 为两段新白模',notes=[dict(title='本次审看',items=['逍遥先记住回渡口的路，再留意逆风的叶子。第一扑格挡，第二扑侧闪，等小怪回身才出刀。','大妖隔着约八米空地放风咒，风过才跃近。侧闪、风柱移动和断藤是改编动作。',vnote])],navigation=[dict(label=name,href=url(p)) for name,p in [('实机原声 · 扑击与风咒',epath),('实机慢放 · 十个动作',lit),('对照上一版白模',ash)]])
 save(O/'board.json',dict(cut=h,usage='review_only',adaptation=q,version='tidewalk',submit=False))
 install(tpath,film,q)
 raw=rd(O/'source_items.json')
 rch=[dict(id=k,title=label,t=next(z['t']for z in raw if z['chapter']==k))for k,label in [('s1','小妖扑击'),('s2','反击'),('s3','风咒与近扑')]]
 rawq=dict(version=2,title=rawtitle,part='ep03',lang='zh',duration=raw[-1]['end'],items=raw,chapters=rch,tagline='实机原速 · 仅保留游戏音效 · 7.92 秒',notes=[dict(title='实机取材',items=['从同一场景不同回合选段。按游戏事件的时间播放原版音效，无配乐。','游戏里逍遥站右边，预演中站左边。侧身躲开第二扑、风柱穿过空地和断藤是动作改编。'])],navigation=[dict(label='回到新版登岛和林战',href=url(tpath)),dict(label='逐招慢看',href=url(lit))])
 install(epath,O/'play.mp4',rawq)
 old=sha(nav);o=rd(nav)
 for key,ident,title,target in [('scenePreviews','s31-s34',reviewtitle,tpath),('sourceReels','g96',rawtitle,epath)]:
  assert not any(x.get('id')==ident and x['path']!=rel(target)for x in o[key])
  rows=[x for x in o[key]if x['path']!=rel(target)]
  at=next((j for j,b in enumerate(rows)if b.get('part')=='ep03'),0)
  row=dict(id=ident,path=rel(target),title=title)
  if key=='scenePreviews':row['part']='ep03'
  elif '妖怪动作 · 原速与慢放':row['collection']='妖怪动作 · 原速与慢放'
  if key=='scenePreviews':at=next(j+1 for j,r in enumerate(rows)if r['path']==rel(whole))
  rows.insert(at,row)
  o[key]=rows
 if o!=rd(nav):
  shutil.copy2(nav,O/f'nav_{old[:12]}.json')
  write(nav,o,old)
 for dir in (three,whole,ash,lit):
  f=dir/'preview.json';before=sha(f);q=rd(f)
  q['navigation']=[dict(label='登岛与林战 · 新版动作预演',href=url(tpath))]+[x for x in q.get('navigation',[])if x['href']!=url(tpath)]
  if q!=rd(f):write(f,q,before)
if __name__=='__main__':show()
