from boards import *
island=ep/'_internal/island_v4'
f=p/'first_meeting_zl75'
a=read(f/'preview.json')
b=read(f/'_internal/edits.json')
print(b.keys(),a.keys(),a['items'][0])
print('p refs',collections.Counter(v['path'].split('c34_赵灵儿/')[-1] for s in read(pp)['content']['scenes']for r in s['groups']+s.get('shots',[])for v in r.get('refs',[]) if 'c34_'in v.get('path','')))
for k in ['shots','items']:
 if k in b: print(k,len(b[k]),str(b[k][0])[:310],collections.Counter(Path(v.get('path','')).parent.name for v in b[k]))
print('edits',[(q.name,q.stat().st_size) for q in (island/'reeds').glob('*.json')])
print('files',[(q.name,q.stat().st_size) for q in (p/'ep03_island_full/_internal').glob('*.json')])
print('referenceuse',[(k[-72:],str(v)[:200]) for k,v in read(ep/'_internal/reference_use.json')['assets'].items() if 'c34_' in k])
print('packs',[(q['id'],len(q.get('groups',[])),len(q.get('shots',[])))for q in read(pp)['content']['scenes']if 'c34_'in str(q)])
