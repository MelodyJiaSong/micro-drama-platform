from common111 import *
import re
path=D/'2_世界观人设/_internal/review_navigation.json'
source=path.read_bytes()
s=source.decode('utf8')
if not (W/'navbefore.json').exists():(W/'navbefore.json').write_bytes(source)
out=E/'previews/ep03_lotus110'
links=[('sourceReels','ep03_lotus_game110',dict(id='g141',title='大叶妖 · 风咒、怪叫与消失',path=rel(E/'previews/ep03_spell_game111'),collection='仙灵岛 · 林战'))]
if 'film'in sys.argv:links.append(('sceneCuts','ep03_grove_final110',dict(id='s31-s33-v111',part='ep03',title='第 3 集 · 林战 · 风咒与枯叶 · 正片 111',path=rel(E/'previews/ep03_grove_final111'))))
for key,before,row in links:
 prior=json.loads(s)[key]
 if row in prior:continue
 assert not any(x['id']==row['id'] for x in prior)
 assert (R/row['path']/('preview.json'if key!='scenePreviews' else 'audio_preview.json')).is_file()
 i=s.index(before,s.index('"'+key+'"'))
 pos=list(re.finditer(r'^    \{\r?$',s[:i],flags=re.M))[-1].start()
 ins='    '+json.dumps(row,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
 s=s[:pos]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[pos:]
 curr=json.loads(s)[key];assert [x for x in curr if x!=row]==prior and curr[curr.index(row)+1]['path'].endswith(before)
assert path.read_bytes()==source
if source!=s.encode():
 p=path.with_suffix('.part111');p.write_bytes(s.encode());assert path.read_bytes()==source;p.replace(path)
print([(k,read(path)[k].index(x))for k,_,x in links])


if 'film'in sys.argv:
 a=out/'audio_preview.json';d=read(a)
 target='/episode-preview?path='+rel(E/'previews/ep03_grove_final111')
 if not d['navigation'][-1]['href'].endswith('ep03_grove_final111'):
  assert d['navigation'][-1]['href'].endswith('ep03_grove_final110')
  assert d['editVersion']=='6262cd8ec743' and read(V/'postweb.json')['sha']==d['sha256']
  d['navigation'][-1]['href']=target
  save(a,d)
