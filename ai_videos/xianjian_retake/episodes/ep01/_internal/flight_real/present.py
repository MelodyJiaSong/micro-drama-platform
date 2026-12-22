from room import *
from sluice_views import current,freeze,stampf
import zipfile
todo=z/'staged';todo.mkdir(exist_ok=True);t=z/'natural'
navtitle='S1 · 木头剑 · 水帘追影'
tape=ep/'previews/abyss_review_s1'
main=release/'preview.json'
def refs():
 indices={}
 for k in ['g1','g3','g4','g5','g6','g7','g8','st19','st21']:
  p=current('ep1_s1_'+k,'main'if k[0]=='g'else 'cover')
  manifest=read(pack(p['key'])/'manifest.json')
  p['label']={'g1':'崖上补拍 · 动作 A','g3':'洞内补拍 · 动作 B','st19':'暗板开启','st21':'暗板合拢','g8':'探身与应声','g4':'卧房当前主镜包'}.get(k,'沿用主镜')
  frozen=copy.deepcopy(p)
  for pic in frozen['images']:
   pic.pop('mtime');pic['path']=freeze(root/pic['path'])
  if k in ('g1','g3','g8','st19','st21'):
   row=read((t if k in ('g1','g3')else z)/'ledger'/(p['key']+'.json'))
   assert row['prompt']==manifest['prompt_sha256'] and row.get('sid')
  indices[k]=[p,frozen]
 save(todo/'refs.json',indices)
def render():
 q=read(main)
 assert sha(movie)==q['sha256']
 snapshots={int(r['shot'][2:]):r for r in q['items']}
 regdoc=read(reg)
 for f in snapshots.values():
  dst=root/f['image']
  assert dst.exists()and sha(dst)not in regdoc['allowed']
  regdoc['review'][sha(dst)]=rel(dst)
 compact(todo/reg.name,regdoc)
 board=read(z/'board.json')
 book,navi=read(cc),read(nav)
 index=read(todo/'refs.json')
 for d in [book,navi]:
  target=next(r for r in d['sceneCuts']if r['id']=='s1')
  assert target['path']in [rel(release),rel(ep/'previews/s1_abyss_cut')]
  target.update(title=navtitle,path=rel(release))
 mats=get(book,'c1')
 if not any(i['path']==rel(z/'linen.png')for i in mats['images']):mats['images'].append(dict(label='开场补拍 · 半湿麻布后摆',path=rel(z/'linen.png')))
 for card in [get(book,'wedge'),get(book,'hatch')]:
  for src in card['sources']:
   if src.get('label')=='梯口':src['label']='暗门入口'
 board['notes'][0]='画面只供审看。模型用独立定妆、道具和环境，开场另附动作白模。床尾内藏开关，地板下只留一根直杆。'
 extras={6:[36],7:[41],14:[35],16:[42],19:[43,44],21:[45]}
 ids=list(snapshots)
 for n in [1,23,24,25]:
  i=ids.index(n)+1
  extras[n]=[]
  while i<len(ids)and ids[i]>25:
   extras[n].append(ids[i]);i+=1
 for n,j in rows.items():
  title=f"st{n} · "+j['point']
  key=j['id']
  group='g1'if n in (1,23,24)else 'g3'if n==25 else 'g4'if n<=6 else 'g5'if n<=10 else 'g6'if n<=14 else 'g7'if n<=18 else 'g8'
  keys=[group]+(['st19']if n in (6,19)else ['st21']if n==21 else [])
  film=snapshots[{6:36,19:44,21:45}.get(n,n)]
  pic=stampf(root/film['image'])
  j.update(image=pic,reviewOnly=True,generationPacks=[index[u][0]for u in keys])
  navi['frameThumbs']['s1/'+key]=pic
  for g in book['groups']:
   for card in g['cards']:
    for pose in card.get('shots',[]):
     if pose.get('scene')=='s1'and pose['shot']==key:pose.update(image=pic['path'],title=title)
 board['scenes'][0]['shots']=list(rows.values())
 for p,doc in [(cc,book),(nav,navi),(bp,board)]:compact(todo/p.name,doc)
 for name in ['abyss_review_s1','abyss_review_s1_s6','abyss_photo_review']:
  p=z/(name+'.json');page=read(p)
  if name=='abyss_review_s1':page['title']=navtitle
  page['tagline']='第一场已更新。故事板画面仅供审看，模型参考另列。剪辑成片在「5_剪辑」。'
  page['notes'][0]['items'][-1]='动作已经确认。连播保留原白模与游戏声轨，补拍用的无声动作参考在后两个按钮里。'
  page['notes'][2]={'title':'床尾的机关','items':['床脚外侧没有按钮。手指摸到缝，木板弹起。洞中只留一根竖杆。婶婶在楼下喊人，他还来不及下去。']}
  page['notes'][3]={'title':'第一场 · 如何对照','items':['故事板与参考图沿用同一条对白预览。成片按表演节奏剪辑，两处时间码不同。','首轮动作片里，布摆、树冠和岩壁容易被当成硬物。补拍用同一台相机和同一组动画曲线，去掉这些辅助外形。','主镜参考图与插镜分开。沿用的卧房中景可在剪辑记录中查原始来源。']}
  study=page['motionStudy']
  study['description']='动作已确认。前三项是导演审看的白模，末两项是补拍用的同轨迹简化版。人物、镜头和速度不变。'
  for i,part in [(1,'A'),(2,'B')]:
   item=copy.deepcopy(study['clips'][i]);item.update(video=rel(t/(part+'.mp4')),label=part+' 补拍参考')
   for v in item['items']:v.pop('image',None)
   study['clips'].append(item)
  seen=[]
  for item in page['items']:
   if item['chapter']!='s1':continue
   n=int(item['shot'][2:]);j=rows[n];seen.append(n)
   event=[snapshots[a]for a in [n]+extras.get(n,[])if a in snapshots]
   tm=item['t'];length=item['end']-tm
   fr=[]
   for i,ft in enumerate(event):
    offset=(ft['t']-event[0]['t'])/(event[-1]['end']-event[0]['t'])
    fr.append(dict(t=round(tm+length*offset,5),image=ft['image'],original=ft['image'],referenceUse='review-only'))
   packages=[index[p['key'].split('_')[-1]][1]for p in j['generationPacks']]
   item.update(title=j['id']+' · '+j['point'],image=fr[0]['image'],detail=j['action'],note='画面仅供审看。'+j['action'],frames=fr,referencePacks=packages,badge=f'{length:.2f} 秒',flag='pending')
   assert not re.search('铜钮|提销|落锁|木梯|脚踏|铁箍|上版对照',str(item)),str(item)[:188]
  assert len(seen)==25
  compact(todo/p.name,page)
  print(p.name,(todo/p.name).stat().st_size)
def stage_docs():
 p=drama/'README.md';text=p.read_text('utf8')
 text=text.replace('## 第一场 · 石林追影','## 第一场 · 水帘追影').replace('本轮只审梦境 A、B 两镜，尚未开始新一轮正式生成。','A、B 动作已确认并完成正式拍摄。首轮直接用获准白模，补拍沿用动作和机位，去掉容易被照搬成实物的预演布条、树冠和岩面。').replace('previews/s1_abyss_cut)','previews/s1_waterfall_cut)')
 docs={p:text}
 for i,k in [(oldstop,'wedge'),(oldframe,'hatch')]:
  md=i.with_suffix('.md')
  o=get(read(cc),k)
  docs[md]='# '+o['name']+'\n\n'+md.read_text('utf8').splitlines()[2]+'\n\n'+o['summary']+'\n\n'+o['evidence']+'\n\n## 拍摄要点\n\n床尾靠近地板的地方藏着木舌，手伸到里面才摸得着。板面木纹与周围相连，掀开时朝远端上翻，洞里只有一根竖杆，杆顶略低于地面。逍遥低头看了一眼便被叫回。闭合后再按一下，地板依旧平整。\n'
 f=white/'开场动作与实拍.md'
 docs[f]=f.read_text('utf8').replace('当前审看动作。两条都等导演确认，尚未提交正式生成。','两条动作已确认并用于拍摄。补拍保留逐帧动作和相机，隐藏了衣摆硬条、块状树冠与放射状石片。').replace('等这两条确认后，再给','实拍配合')
 save(todo/'docs.json',{rel(k):v for k,v in docs.items()})
 archive=tape/'opening-motion.zip'
 with zipfile.ZipFile(snap(archive))as oldz,zipfile.ZipFile(todo/archive.name,'w')as out:
  for name in oldz.namelist():
   out.writestr(name,docs[f].encode()if name==f.name else oldz.read(name))
  for k in ['A.mp4','B.mp4','chase0.mp4','chase1.mp4','videos.json']:out.write(t/k,arcname='补拍动作参考/'+k)
 with zipfile.ZipFile(todo/archive.name)as oldz:assert not oldz.testzip()
if __name__=='__main__':
 if 'prepare'in sys.argv:refs();stage_docs()
 if 'make'in sys.argv:render()

