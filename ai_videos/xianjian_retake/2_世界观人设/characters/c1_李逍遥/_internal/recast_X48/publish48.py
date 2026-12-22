from common48 import *
from PIL import Image
live=ep/'previews/arc_s1_s47_blocking_v3/audio_preview.json'
photo=ep/'audio_preview.json'
gallery=ep/'previews/x48_photo_review/audio_preview.json'
paths=[sb,cc,nav,live,photo]
def ms(s):return (root/s).stat().st_mtime_ns//1000000
def webp(t):
 path=root/t['out'];q=ward/'frames'/(path.stem+'.webp');q.parent.mkdir(exist_ok=True)
 if not q.is_file()or ms(rel(q))<ms(t['out']):
  with Image.open(path)as im:
   assert im.width>=1050 and 1.66<im.width/im.height<1.9
   im.verify()
  ff('-i',path,'-vf','scale=1280:720:force_original_aspect_ratio=increase:flags=lanczos,crop=1280:720','-c:v','libwebp','-quality','90','-compression_level','3',q)
 return rel(q)
def prep():
 queue=read(ward/'jobs.json')
 ready=[t for t in queue if(root/t['out']).exists()]
 with ThreadPoolExecutor(4)as pool:
  for t,v in zip(ready,pool.map(webp,ready)):t['thumb']=v
 return ready
def freeze():
 snap=ward/'inputs'
 for p in paths:
  k=snap/p.relative_to(show)
  if not k.exists():
   k.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(p,k)
def base(p):return read(ward/'inputs'/p.relative_to(show))
def label(h):return (h['chapter'],h.get('shot')or h['title'].split()[0])
def generate(ready):
 freeze()
 board,book,links,reel,photoReel=map(base,paths)
 original=read(ward/'inventory.json')+read(ward/'extra.json')
 sources={r['code']:r['src'] for r in original}
 bynumber={i:t for t in ready for i in t['keys']}
 bysource={sources[i]:t for i,t in bynumber.items()}
 indexByPath={v:k for k,v in sources.items()}
 revised={};mappings={};linked=set();packrefs=set()
 for t in ready:
  assert not t['out'].endswith('.jpg')and sha(root/t['out'])!=t['old']
  for k in t['keys']:
   assert sha(root/sources[k])==t['old']
   revised[k]=dict(old=sources[k],source_sha256=t['old'],current=t['out'],thumb=t['thumb'],sha256=sha(root/t['out']),uses=[])
 def log(v,key):
  for n in bysource.get(v,{}).get('keys',[]):
   if v==sources[n] and key not in revised[n]['uses']:revised[n]['uses'].append(key)
 def adjust(q,typ):
  for f in q.get('frames',[]):
   v=f.get('original');t=bysource.get(v)
   if t:
    log(v,typ+':'+('/'.join(label(q))))
    if f['image']==q['image']:q['image']=t['thumb']
    f.update(original=t['out'],image=t['thumb'],referenceUse='review-only')
 def pic(t):return dict(path=t['out'],mtime=ms(t['out']))
 cuts={label(r):r for r in reel['items']}
 photos={label(r):r for r in photoReel['items']}
 assert len(cuts)==399 and cuts.keys()==photos.keys()
 lookup={}
 for s in board['scenes']:
  for h in s['shots']:
   k=(s['id'],h['id']);sub='/'.join(k);lookup[k]=h;current=cuts[k];photoCue=photos[k]
   for pack in h.get('generationPacks',[]):
    for i in pack['images']:
     if i.get('role','').startswith('李逍遥')or i.get('name')=='李逍遥':
      i['mtime']=ms(i['path']);packrefs.add(i['path'])
     assert 'recast_X48'not in i['path']
   for pos,i in enumerate([h['image']]+h.get('inserts',[])):
    v=i['path'];z=bysource.get(v)
    if not z:continue
    log(v,'board:'+sub);i.update(pic(z));i['reviewOnly']=True;h['reviewOnly']=True
    if pos==0:
     links['frameThumbs'][sub]=dict(path=z['thumb'],mtime=ms(z['thumb']))
     mappings[k]=z['out']
     h['framePrompt']=rel(ward/'prompts'/(z['key']+'.txt')) if (ward/'prompts'/(z['key']+'.txt')).exists() else rel(next((ward/'prompts').glob(z['key']+'_*.txt')))
   if int(k[0][1:])<=6:
    extras=[]
    for f in photoCue['frames']:
     v=f.get('original')
     if v not in bysource:continue
     n=indexByPath[v]
     offset=(f['t']-photoCue['t'])/(photoCue['end']-photoCue['t'])*(current['end']-current['t'])
     extras.append((offset,n))
    if k==('s1','st24') and 900 in bynumber:extras.append((11.6,900))
    if k==('s1','st7') and 902 in bynumber:extras.append((1.8,902))
    if extras:
     candidates=sorted(extras)
     inserted=set();relabeled=set()
     for offset,n in candidates:
      z=bynumber[n];title={900:'听风回头',902:'撑床起身'}.get(n,h['point'])
      delta=round(max(0,min(h['duration']-.1,offset)),2)
      if z['out']not in inserted:
       h.setdefault('inserts',[]).append(dict(path=z['out'],at=delta,label='X48 · '+title,reviewOnly=True))
       inserted.add(z['out']);log(sources[n],'insert:'+sub)
     h['inserts'].sort(key=lambda f:f.get('at',0))
     mappings[k]=bynumber[candidates[0][1]]['out']
   else:
    adjust(current,'cue')
   adjust(photoCue,'photo')
 for sub,second,n in [(('s1','st24'),21.12,900),(('s1','st7'),56.66667,902)]:
  if n not in bynumber:continue
  z=bynumber[n]
  seq=photos[sub]['frames']
  seq.append(dict(original=z['out'],image=z['thumb'],t=second,referenceUse='review-only'))
  seq.sort(key=lambda f:f['t']);log(sources[n],'photo:'+('/'.join(sub)))
 links['scenePreviews'].insert(0,dict(id='s1-s47',path=rel(gallery.parent),title='李逍遥 X48 · 真人故事板 · 全 47 场',audio=True))
 for g in book['groups']:
  for c in g['cards']:
   for point in c.get('shots',[]):
    k=(point['scene'],point['shot'])
    if k in mappings:point['image']=mappings[k]
    elif point.get('image') in bysource:point['image']=bysource[point['image']]['out']
 for r in [reel,photoReel]:
  r['tagline']='李逍遥 X48 · 真人分镜与调度图仅供审看。生成参考按镜头列在资料包中。'
  for h in r['items']:
   assert h['image']==h['frames'][0]['image']
   assert all(h['t']-.05<=f['t']<h['end']+.05 for f in h['frames'])
 photoReel['title']='李逍遥 X48 · 真人故事板'
 photoReel['tagline']='角色造型审看 · 保留原有对白和配乐，按镜头查看新定妆。画面仅供审看。'
 photoReel['links']=[]
 photoReel['navigation']=[dict(label='李逍遥 X48 · 人物卡',href='/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c1'),dict(label='故事板与生成参考',href='/drama?drama=ai_videos/xianjian_retake&deck=board')]
 reel['navigation']=[dict(label='X48 · 真人故事板',href='/episode-preview?path='+rel(gallery.parent)+'&audio=1')]+reel.get('navigation',[])
 board['notes']=[reel['tagline']]+[q for q in board['notes']if 'X48'not in q]
 report=dict(time=ts(),adopted=len(ready),mapped=len(revised),shots=len(mappings),packrefs=len(packrefs),unlinked=[i for i,t in revised.items()if not t['uses']],rows=revised)
 print({k:v for k,v in report.items()if k!='rows'})
 for path,d in zip(paths,[board,book,links,reel,photoReel]):
  if path==sb:txt(ward/'candidate'/path.relative_to(show),json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
  else:save(ward/'candidate'/path.relative_to(show),d)
 save(ward/'result.json',report)
 if 'apply'in sys.argv:
  assert not report['unlinked']
  assert 'X48' in card(book)['audition']['label']
  for p in paths:
   if (ward/'active.json').exists():
    assert read(ward/'active.json')[rel(p)]==sha(p),p
   else:assert sha(ward/'inputs'/p.relative_to(show))==sha(p),p
  promote(ward/'candidate'/photo.relative_to(show),gallery)
  for p in paths:promote(ward/'candidate'/p.relative_to(show),p)
  save(ward/'active.json',{rel(p):sha(p)for p in paths})
if __name__=='__main__':
 ready=prep();print(ts(),len(ready),flush=True)
 if 'ready'not in sys.argv:generate(ready)

