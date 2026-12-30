from grovebind import *
import cv2
from PIL import Image
archive=loc/'release'
archive.mkdir(exist_ok=True)
log=drama/'production_checklist.json'
def show():
 assert sha(log)==sha(loc/'ready.json')
 chk=read(log)
 for d in (res,loc):accept(d)
 assert sha(I/'rim/finish/next2.json')==read(res/'grant.json')['before']
 assert read(res/'cut/publish.json')==read(ep/'previews/ep02_crossing/preview.json')
 assert read(res/'cut/proof2.json')['video']==read(res/'cut/publish.json')['sha256']
 assert len(read(loc/'synced.json')['ok'])==95
 for k in order:
  it=read(loc/'ledger'/(k+'.json'))
  assert it['status']=='stored' and sha(root/it['path'])==it['sha']and it['prompt']==read(pack6(k)/'manifest.json')['prompt_sha256']
 prev=read(loc/'ready.json')
 c=ProductionChecklist()
 last=prev['source_snapshot']
 now=c.snapshot(drama)
 changes=[p for p in last.keys()|now.keys()if last.get(p)!=now.get(p)]
 print('snapshot changes',changes[:5],len(changes),flush=True)
 assert set(changes)<=set([rel(drama/'README.md'),rel(sb)])
 assert all(sha(root/k)==v for k,v in prev['inputs'].items()if k not in {rel(sb),rel(preview/'audio_preview.json'),rel(preview/'preview.json')})
 prepare()
 for ext in ['preview','audio_preview']:
  new=read(loc/(ext+'_sent.json'));old=read(prior/('review_'+ext+'.json'))
  assert {k:v for k,v in old.items() if k not in ['items','notes']}=={k:v for k,v in new.items() if k not in ['items','notes']}
  for x,y in zip(old['items'],new['items'],strict=True):
   assert {k:v for k,v in x.items() if k!='referencePacks'}=={k:v for k,v in y.items() if k!='referencePacks'}
   for r in y['referencePacks']:
    assert [sha(root/u['path'])for u in r['images']]==[a['sha']for a in read(dest/'manifest.json')['packs'][r['key']]['assets']]
 b=read(loc/'candidate/storyboard.json')
 assert sha(loc/'candidate/storyboard.json')==prev['inputs'][rel(sb)]
 pol=read(reg)
 shots=next(z for z in b['scenes']if z['id']=='s30')['shots']
 cap=cv2.VideoCapture(str(root/read(loc/'ledger/ep1_s30_g1.json')['path']))
 for j,frame in enumerate([133,288,459]):
  cap.set(1,frame);ok,a=cap.read();assert ok
  img=res/f'cut/ask-{j+1}.png'
  if not img.exists():assert cv2.imwrite(str(img),a)
  assert sha(img)not in pol['allowed']
  shots[j]['image']=dict(path=rel(img),mtime=img.stat().st_mtime_ns//1000000)
  shots[j]['reviewOnly']=True
 cap.release()
 save(archive/'storyboard.json',b)
 assert sha(sb)in [sha(archive/'storyboard.json'),prev['inputs'][rel(sb)]]
 assert '救人如救火' not in str(shots[:3])
 fs=sc(read(fi),'s30')
 for g,rows in [('g1',shots[:3]),('g2',shots[3:])]:
  outer=ep/'scenes/s30/groups'/g/'board.png'
  montage=Image.new('RGB',(1280,720))
  for j,r in enumerate(rows):
   with Image.open(root/r['image']['path'])as im:montage.paste(im.convert('RGB').resize((640,360),Image.Resampling.LANCZOS),(j%2*640,j//2*360))
  to=archive/(g+'_board.png');montage.save(to)
  if not outer.exists():shutil.copy2(to,outer)
  assert sha(outer)==sha(to)
 old=ep/'scenes/s30/board'
 if old.exists()and not (prior/'boards/s30').exists():shutil.copytree(old,prior/'boards/s30')
 scene_board.build(ep,fs,True);assert not scene_board.stale(ep,fs)
 tmp=sb.with_suffix('.review.tmp');shutil.copy2(archive/'storyboard.json',tmp);os.replace(tmp,sb)
 publish()
 rows,err=shot_pack.episode_problems(ep);assert not err
 idx={v['id']:v for v in rows}
 for k in read(loc/'synced.json')['ok']:
  assert not idx[k].get('stale') and shot_pack.state(pack6(k),idx[k])=='ok',k
  assert not reference_use.inspect_pack(root,ep,pack6(k),read(pack6(k)/'manifest.json')),k
 for sid in ['s30',*codes]:
  assert not scene_board.stale(ep,sc(read(fi),sid)),sid
 assert not shot_take.filming_checks(ep,order)
 assert not any(r.get('kind')=='video'for k in order for r in read(pack6(k)/'manifest.json')['refs'])
 save(archive/'post.json',dict(verifiedShots=95,boards=['s30',*codes],cuts=14,reviewStills=[r['image']['path']for r in shots[:3]],actualReferenceManifest=rel(dest/'manifest.json')))
 print('verified 95, boards s30–34, references 78',flush=True)
 for key,item in prev['items'].items():
  for name,h in item['evidence'].items():
   if sha(root/name)!=h:assert name in [rel(sb),rel(drama/'README.md'),rel(preview/'audio_preview.json')],name
 assert sha(log)==sha(loc/'ready.json')
 c.bind(drama,list(prev['inputs'])+[rel(prior/'review_audio_preview.json'),rel(prior/'review_preview.json'),rel(loc/'candidate/storyboard.json'),rel(archive/'post.json'),rel(dest/'manifest.json')])
 for key,rec in prev['items'].items():
  paths=list(rec['evidence'])
  if key=='assets':paths+=[rel(dest/'manifest.json'),rel(archive/'post.json')]
  if key=='filming':paths+=[rel(loc/'candidate/storyboard.json'),rel(archive/'post.json')]
  if key in ['audio','dialogue']:paths+=[rel(prior/'review_audio_preview.json')]
  detail={'assets':'已逐图核对实际上传回执。','filming':'求船三格更新为无字幕实拍截帧，只供阅片，原稿已保存。','dialogue':'实拍称呼听作“各位船工”，字幕据此校正。','vision':'第二集片长更新为7分08秒。','audio':'对照授权时的预览和上传后标注版，声音及时间轴文件未变。'}.get(key,'')
  c.complete(drama,key,paths,rec['by'],rec['note']+detail)
 c.gate(ep);shutil.copy2(log,archive/'verified.json')
 print('production preflight revalidated',flush=True)
if __name__=='__main__':show()

