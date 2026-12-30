from after109 import *
import re
path=D/'2_世界观人设/_internal/review_navigation.json'
source=path.read_bytes()
s=source.decode('utf8')
if not (W/'navbefore.json').exists():(W/'navbefore.json').write_bytes(source)
links=[('sceneCuts','ep03_grove_native108',dict(id='s31-s33-v109',part='ep03',title='第 3 集 · 登岛与林战 · 迎风反击 · 正片 109',path=rel(E/'previews/ep03_grove_final109'))),('scenePreviews','ep03_grove_guard109',dict(id='s33-s43',part='ep03',title='出林以后 · 六像破阵与水月宫 · 有声故事板',path=rel(out),audio=True))]
for key,before,row in links:
 prior=json.loads(s)[key]
 if row in prior:continue
 assert not any(x['id']==row['id'] for x in prior)
 assert (R/row['path']/('preview.json'if key=='sceneCuts' else 'audio_preview.json')).is_file()
 i=s.index(before,s.index('"'+key+'"'))
 pos=list(re.finditer(r'^    \{\r?$',s[:i],flags=re.M))[-1].start()
 ins='    '+json.dumps(row,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
 s=s[:pos]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[pos:]
 curr=json.loads(s)[key];assert [x for x in curr if x!=row]==prior and curr[curr.index(row)+1]['path'].endswith(before)
assert path.read_bytes()==source
if source!=s.encode():
 p=path.with_suffix('.part109');p.write_bytes(s.encode());assert path.read_bytes()==source;p.replace(path)
print([(k,read(path)[k].index(x))for k,_,x in links])

