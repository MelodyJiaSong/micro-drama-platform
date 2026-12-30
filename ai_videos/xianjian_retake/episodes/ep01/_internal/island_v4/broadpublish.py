from tidepublish import *
from broadtimeline import *
cleanpath=P/'ep03_grove_blocking'
cleantitle='第 3 集 · 林战 · 无声动作参考'
def publish():
 f=O/'draft.mp4';silent=O/'combined.mp4'
 checks=rd(O/'checkwide.json');audio=rd(O/'heard.json');ref=rd(O/'handoff.json')
 assert checks['sha']==sha(f)==audio['sha'] and not checks['black'] and not checks['holds']
 assert len(audio['spoken'])>=6 and len(ref['allowedMotion'])==2
 assert all(sha(R/p['motion'])==p['sha'] for p in ref['allowedMotion'])
 assert rd(O/'timing.json')['assets']==[sha(p)for p,*x in allclips]
 assert rd(O/'timing.json')['voice']==wordline
 vpath=tpath/'preview.json';r=rd(vpath)
 if r['sha256']!=sha(f):
  assert r['sha256']=='70d90d33ef61d9bd07da3ffff809eb3da026604ac40fde172a72dc810c8a561f'
 else:print('already published');return
 save(O/'prior.json',r)
 h=sha(f)
 r['title']='登岛与林战 · 逆风的叶子'
 r['tagline']='远景有声预演 · 1 分 27 秒 · 00:20 至 01:20 为动作白模'
 r['chapters'][2]['title']='大妖 · 隔林起风'
 rhs={2:'大妖现身',3:'隔着空地相持',4:'大妖压低身体',5:'蓄势',6:'风声逼近',7:'逍遥迎风失衡',8:'止住退势',13:'双方相持',14:'侧身进步',15:'挥刀断藤',20:'循水声望去'}
 lhs={2:'风吹枝叶',3:'落叶逆行',4:'目光追着树叶',6:'地上的叶丛动了',7:'小妖抬头',9:'小妖跳扑',10:'架住第一扑',12:'想起那晚的邀约',13:'侧身闪过第二扑',16:'小妖落地'}
 flat=rd(O/'plan.json')
 for n,ts in ((32,lhs),(33,rhs)):
  entry=flat[f'tide{n}']
  for k,title in ts.items():entry['shots'][k-1]=title
 save(O/'plan.json',flat)
 for row in r['items']:
  row['subtitle']=' '.join(t for l,u,t in wordline if l<row['end']and u>row['t'])
  ch=row['chapter'];idx=int(row['shot'][2:])
  if ch in ['s32','s33'] and row['t']<80:
   ti=flat['tide'+ch[1:]]['shots'][idx-1]
   row.update(title=f'{ch.upper()} · st{idx} · {ti}',note='动作白模 · '+ti,detail='动作白模 · '+ti)
  if ch=='s33'and row['t']==80:row['note']=row['detail']='收刀后向水声走去。'
 r['notes']=[dict(title='本次审看',items=['登岛后先看林口。小妖从约 4.7 米外扑来，第一次被架住，第二次落空。','第一扑后，逍遥想起酒剑仙说过的话。大妖隔着约 12.8 米施咒，跃近后仍相距约 5 米。','四处心声与一段学剑回忆来自现有角色录音。扑击、刀击与风咒使用游戏原声。','预览中的飘叶只为交代异常。给模型的两段动作参考都去掉了飘叶提示、风咒特效、声音和字幕。'])]
 r['navigation']=[dict(label='看无声动作参考 · 两段各 30 秒',href=url(cleanpath))]+[v for v in r['navigation']if v['href']!=url(cleanpath)]
 crows=[]
 for x in r['items']:
  if 20<=x['t']<80:
   z=copy.deepcopy(x)
   for key in ('t','end','photoAt'):
    if key in z:z[key]=round((z[key]-20)*24)/24
   code=z['chapter']+'/'+z['shot']
   title={'s32/st1':'停步','s32/st2':'望向林间','s32/st3':'视线沿地面移动','s32/st4':'回头察看','s32/st12':'稳住身形','s33/st6':'双方保持距离','s33/st7':'失衡后退','s33/st8':'再次站稳'}.get(code,z['title'].split(' · ')[-1])
   z.update(title=z['chapter'].upper()+' · '+z['shot']+' · '+title,note=title,detail=title,subtitle='')
   crows.append(z)
 assert len(crows)==37
 clean=dict(version=2,title='林战 · 无声动作参考',part='ep03',lang='zh',duration=60,items=crows,chapters=[dict(id='s32',t=0,title='小妖 · 跳扑与侧闪'),dict(id='s33',t=30,title='大妖 · 相持与反击')],tagline='无声 · 两条各 30 秒的参考连播 · 未提交生成',notes=[dict(title='参考用途',items=['只参考距离、动作节拍和机位。风咒特效留给 Seedance。','此处为无声连播，模型参考分别保存为两个 30 秒文件。'])],navigation=[dict(label='回到有声动作预演',href=url(tpath)),dict(label='实机原声 · 扑击与风咒',href=url(epath))])
 for x in [r,clean,ref,flat,rd(O/'timing.json')]:
  text=str(x)
  assert all(bad not in text for bad in ['往一边躲','藤条得收','藤条回收','就是现在','风柱','八米外','八句新编','等它绷直'])
 pictures(crows,cleanpath,sha(silent),silent)
 pictures(r['items'],tpath,h,f)
 validate(clean,1440);validate(r,total)
 if (cleanpath/'preview.json').exists():assert rd(cleanpath/'preview.json')['sha256']==sha(silent)
 if not (cleanpath/'preview.json').exists():install(cleanpath,silent,clean)
 assert rd(vpath)==rd(O/'prior.json')
 install(tpath,f,r)
 save(O/'board.json',dict(cut=h,usage='review_only',adaptation=r,motionOnly=ref,version='broad',submit=False))
 nh=sha(nav);nv=rd(nav)
 rows=nv['scenePreviews'];at=next(j for j,v in enumerate(rows) if v['path']==rel(tpath))
 rows[:]=[x for x in rows if x['path']!=rel(ash)]
 assert not any(row.get('id')=='s32-s33'and row['path']!=rel(cleanpath) for row in rows)
 if not any(row['path']==rel(cleanpath) for row in rows):
  rows.insert(at+1,dict(id='s32-s33',path=rel(cleanpath),title=cleantitle,part='ep03'))
  shutil.copy2(nav,O/f'before_nav_{nh[:10]}.json')
  write(nav,nv,nh)
 sp=epath/'preview.json';before=sha(sp);doc=rd(sp)
 for n in doc.get('notes',[]):
  n['items']=[s.replace('侧身躲开第二扑、风柱穿过空地和断藤是动作改编。','侧身躲开第二扑和断藤是动作改编。')for s in n['items']]
 if rd(sp)!=doc:write(sp,doc,before)
 print(url(tpath),url(cleanpath),url(epath))
if __name__=='__main__':publish()

