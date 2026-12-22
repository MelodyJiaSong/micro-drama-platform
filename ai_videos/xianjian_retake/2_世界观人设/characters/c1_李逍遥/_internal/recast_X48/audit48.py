from publish48 import *
from tools.production_checklist import ProductionChecklist
from urllib.parse import quote
import urllib.request
from PIL import Image
def packs():
 active=read(pp)['content']['scenes'];man={}
 for s in active:
  for h in s['shots']+s['groups']:
   p=ep/'scenes'/s['id']/('groups'if '_g'in h['id']else 'shots')/h['id'].split('_')[-1]/'资料包/manifest.json'
   assert p.is_file() and p.resolve().is_relative_to((ep/'scenes').resolve())and '_internal' not in p.relative_to(ep).parts,p
   m=read(p);assert m['key']==h['id']
   man[h['id']]=p
 assert len(man)==118
 return man
def backuppacks():
 paths=packs()
 for k,p in paths.items():
  m=read(p)
  if any(r['kind']=='image' and 'c1_李逍遥'in r['src'] for r in m['refs']):
   for q in p.parent.rglob('*'):
    if q.is_file():
     assert q.resolve().is_relative_to(p.parent.resolve())
     backup(q)
 print(ts(),len(paths))
def digest():
 view=li/'views'/(li.name+'_views.png')
 signatures=set();refs=set();applied=set();total=0
 for key,p in packs().items():
  m=read(p)
  for r in m['refs']:
   if r['kind']!='image':continue
   assert 'recast_X48' not in r['src'] and 'blocking_v3'not in r['src']
   if 'c1_李逍遥' not in r['src']:continue
   assert r['src']==rel(view),r['src']
   assert sha(view)==r['sha256']==sha(p.parent/r['file'])
   u=p.parent/r['upload'];signatures.add(sha(u));refs.add(rel(u));total+=1
   with Image.open(u)as im:im.verify()
 for scene in read(sb)['scenes']:
  for h in scene['shots']:
   for g in h.get('generationPacks',[]):
    for i in g['images']:
     if i.get('name')=='李逍遥':
      assert i['path']in refs and ms(i['path'])==i['mtime'];applied.add(i['path'])
 assert len(signatures)==1 and applied==refs and len(refs)==110
 return dict(checked=118,refs=total,unique=len(signatures),linked=len(applied))
def allchecks():
 result=read(ward/'result.json')
 assert result['adopted']==len(read(ward/'jobs.json'))==len(read(ward/'seen.json'))==184 and result['mapped']==199 and not result['unlinked']
 assert set(read(ward/'seen.json'))==set(t['code']for t in read(ward/'jobs.json'))
 assert sha(gallery)==sha(photo)
 d=read(gallery);c=card(read(cc));assert c['audition']['sha256']==sha(video)==sha(li/(li.name+'_turntable.mp4'))
 assert 'X28'not in json.dumps(c,ensure_ascii=False)
 assert (li/'views'/(li.name+'_audio.mp3')).is_file()
 assert sha(li/'views'/(li.name+'_audio.mp3'))==read(prior)['voice_samples']['1']['sha256']
 assert len(d['items'])==399 and len(d['chapters'])==47
 unique={f['original']for h in d['items']for f in h['frames'] if '/recast_X48/'in f.get('original','')}
 assert unique=={t['out']for t in read(ward/'jobs.json')}
 for info in [d,read(live)]:
  for r in info['items']:
   assert r['frames'][0]['image']==r['image']
   ticks=[t['t']for t in r['frames']];assert sorted(ticks)==ticks
   for f in r['frames']:assert (root/f['image']).is_file()
  assert (root/info['audio']).is_file()
 for path in (sb,live,photo,cc,nav):
  contents=path.read_text(encoding='utf8')
  lingering=[i for i,t in result['rows'].items()if '"'+t['old']+'"' in contents]
  if lingering:print('old paths',path.name,len(lingering),lingering[:14])
 fresh=digest()
 facts=dict(checked=ts(),board=sha(sb),video=sha(video),frames=len(unique),occurrences=len([f for r in d['items']for f in r['frames'] if '/recast_X48/'in f['image']]),gallery=sha(gallery),packs=fresh,shots=result['shots'],scenes=len({t['sid']for t in read(ward/'jobs.json')}))
 print(facts);save(work/'checks.json',facts)
def reset():
 prev=read(work/'before/production_checklist.json')
 assert sha(work/'audition_ready.json')==sha(show/'production_checklist.json')
 args=list(prev['inputs'])+[rel(cc),rel(sb),rel(li/(li.name+'.png')),rel(nav),rel(gallery),rel(src),rel(video),rel(work/'decision.json')]
 assert all((root/f).is_file()for f in args)
 ProductionChecklist().bind(show,list(dict.fromkeys(args)))
 print(ts(),'下一次剧集拍摄需要按换角后的材料复核。')
if __name__=='__main__':globals()[sys.argv[1]]()

