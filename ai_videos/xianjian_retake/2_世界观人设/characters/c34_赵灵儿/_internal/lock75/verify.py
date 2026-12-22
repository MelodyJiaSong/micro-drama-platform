from integrate import *
from urllib.parse import urlparse,parse_qs
def verify():
 report=[];used=[]
 for n in range(1,11):
  f=new(n)/'audio_preview.json';m=read(f);o=read(old(n)/'audio_preview.json')
  chk=read(w/f'web{n}.json');full=read(w/f'through{n}.json');changes=read(w/f'uses{n}.json')
  assert sha(f)==chk['digest']==full['sha']
  assert sha(m['audio'])==sha(o['audio'])==read(prev/'release.json')['episodes'][n-1]['sound']
  for v in ['cues','chapters','duration']:assert m[v]==o[v]
  assert len(full['images'])==sum(len(r['frames'])for r in m['items'])
  assert len(m['items'])==len(o['items'])
  refcount=0
  for t,u in zip(m['items'],o['items']):
   assert [t[k] for k in ('t','end','chapter','shot')]==[u[k]for k in ('t','end','chapter','shot')]
   assert [x['t']for x in t['frames']]==[x['t']for x in u['frames']]
   refs=[]
   for q in t.get('referencePacks',[]):
    for pic in q['images']:
     assert Path(pic['path']).is_file(),pic['path']
     if 'lock75/frames/' in pic['path']:
      assert pic['role']=='审看用' and pic['mtime']==stamp(pic['path']),pic
      continue
     if 'c34_赵灵儿' in pic['path']:
      assert pic['path']in (rel(sheet),rel(src)) and pic['mtime']==stamp(pic['path']),pic
      refs.append(pic['path'])
   if refs:
    refcount+=1;assert set(refs)=={rel(sheet),rel(src)},refs
   for x,y in zip(t['frames'],u['frames']):
    if 'lock75/frames/'in x['image']:assert refs and x['referenceUse']=='review-only'
    else:assert sha(x['image'])==sha(y['image'])
  for navitem in m['navigation']:
   if 'episode-preview'in navitem['href']:
    dest=parse_qs(urlparse(navitem['href']).query)['path'][0]
    assert (root/dest/'audio_preview.json').exists() and '_arc_v6'in dest
  used.extend(k[-1]for k in changes)
  report.append(dict(ep=n,manifest=sha(f),sound=sha(m['audio']),scenes=len(m['chapters']),shots=len(m['items']),frames=len(full['images']),seconds=m['duration'],changes=len(changes),refs=refcount,unique=len(set(q[-1]for q in changes))))
 assert set(used)==set(chosen)
 totals={k:sum(t[k]for t in report)for k in ('scenes','shots','frames','seconds','changes','unique','refs')}
 print(totals)
 assert totals['frames']==808 and totals['unique']==116 and totals['shots']==660
 audit=(chars/'_internal/request_log.md').read_text(encoding='utf8')
 events=[json.loads(v)for v in re.findall(r'```json\n(.*?)\n```',audit,re.S)if 'lock75' in v]
 providers=[]
 for j in range(len(groups)):
  stem=f'b{j:02}'
  f=next(x for suffix in ['_travel','_gpt','_r2','']if (x:=w/(stem+suffix+'.png')).exists())
  assert sha(f)==sha(w/(stem+'.png'))
  ev=[x for x in events if Path(x['target'])==f and x['operation']in ['image_gen','image_fetch.create']][-2:]
  assert ev[0]['request_id']==ev[1]['request_id']and ev[1]['event']=='result'
  assert [v['sha256']for v in ev[0]['request']['references']]==[sha(src)]
  if ev[0]['operation']=='image_gen':assert ev[1]['response']['returncode']==0
  else:
   data=read(f.with_suffix('.job.json'));assert data['hash']==sha(f) and data['gid']==ev[1]['response']
  providers.append(dict(file=f.name,reference=sha(src),provider=ev[0]['provider'],request=ev[0]['request_id']))
 print(collections.Counter(x['provider']for x in providers))
 assert len(set(sha(get(k))for k in chosen))==116
 save(w/'release.json',dict(version=6,episodes=report,totals=totals,source=sha(src),jobs=providers,images={str(k):sha(get(k))for k in chosen},verified=ts(),checks='全片浏览器解码与定位、音频起播和原轨哈希、字幕时轴、参考图与下载包。试镜经远程转写确认，未重新逐句听审剧集配音。'))
def final():
 ru=read(ep/'_internal/reference_use.json')
 refs=[]
 for f in (ep/'scenes').glob('s*/**/资料包/manifest.json'):
  if 'c34_赵灵儿.png'not in f.read_text(encoding='utf8'):continue
  m=read(f);probs=reference_use.inspect_pack(root,ep,f.parent,m);assert not probs,(f,probs)
  for x in m['refs']:
   if x['key']==role:
    assert x['src']==rel(sheet)and x['sha256']==sha(sheet)
    refs.append(m['key'])
 assert len(refs)>=32
 for k in chosen:assert ru['review'][sha(get(k))]==rel(get(k))
 for mf in [cc,nav,sb]+[Path(x)for x in read(w/'other.json')]:
  s=mf.read_text(encoding='utf8')
  for key in ('ZL60.png','/lock60/','zl60_'):assert not key in s,(key,mf)
 t=card(read(cc))
 assert all('lock75' in x['image']for x in t['shots'])
 assert sha(root/t['audition']['path'])==sha(video)==sha(movie)
 assert sum(len(t['pictures'])for t in t['studies']['groups'])==31
 assert read(w/'webcard.json')['video']==sha(video)
 for s in scene_board.scenes(ep):
  if s['id'] in mapping:assert not scene_board.stale(ep,s)
 print('packs',len(refs),'gallery',len(t['shots']),'planning',len(read(w/'plan-index.json')))
 save(w/'linked.json',dict(packs=refs,cardShots=len(t['shots']),views=sha(sheet),video=sha(video),time=ts()))
if __name__=='__main__':
 verify()
 if 'final'in sys.argv:final()

