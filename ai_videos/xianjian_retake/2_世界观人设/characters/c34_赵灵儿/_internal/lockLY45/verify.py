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
     if 'lockLY45/frames/' in pic['path']:
      assert pic['role']=='审看用' and pic['mtime']==stamp(pic['path']),pic
      continue
     if 'c34_赵灵儿' in pic['path']:
      assert pic['path']in (rel(sheet),rel(src)) and pic['mtime']==stamp(pic['path']),pic
      refs.append(pic['path'])
   if refs:
    refcount+=1;assert set(refs)=={rel(sheet),rel(src)},refs
   for x,y in zip(t['frames'],u['frames']):
    if 'lockLY45/frames/'in x['image']:assert refs and x['referenceUse']=='review-only'
    else:assert sha(x['image'])==sha(y['image'])
  for navitem in m['navigation']:
   if 'episode-preview'in navitem['href']:
    dest=parse_qs(urlparse(navitem['href']).query)['path'][0]
    assert (root/dest/'audio_preview.json').exists() and '_arc_v7'in dest
  used.extend(k[-1]for k in changes)
  report.append(dict(ep=n,manifest=sha(f),sound=sha(m['audio']),scenes=len(m['chapters']),shots=len(m['items']),frames=len(full['images']),seconds=m['duration'],changes=len(changes),refs=refcount,unique=len(set(q[-1]for q in changes))))
 assert set(used)==set(chosen)
 totals={k:sum(t[k]for t in report)for k in ('scenes','shots','frames','seconds','changes','unique','refs')}
 print(totals)
 assert totals['frames']==808 and totals['unique']==117 and totals['shots']==660
 save(w/'release.json',dict(totals=totals,episodes=report))
if __name__=='__main__':verify()
