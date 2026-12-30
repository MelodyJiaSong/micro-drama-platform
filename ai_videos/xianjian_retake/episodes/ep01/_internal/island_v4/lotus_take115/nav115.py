from select115 import *
import re
path=D/'2_世界观人设/_internal/review_navigation.json'
source=path.read_bytes()
s=source.decode('utf8')
if not (W/'navbefore.json').exists():(W/'navbefore.json').write_bytes(source)
links=[('sceneCuts','ep03_grove_final111',dict(id='s33-s38-v115',part='ep03',title='第 3 集 · 荷叶水阵 · 拍摄样片',path=rel(scene)))]
for key,before,row in links:
 prior=json.loads(s)[key]
 if row in prior:continue
 assert not any(x['id']==row['id'] for x in prior)
 assert (R/row['path']/'preview.json').is_file()
 i=s.index(before,s.index('"'+key+'"'))
 pos=list(re.finditer(r'^    \{\r?$',s[:i],flags=re.M))[-1].start()
 ins='    '+json.dumps(row,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
 s=s[:pos]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[pos:]
 curr=json.loads(s)[key];assert [x for x in curr if x!=row]==prior and curr[curr.index(row)+1]['path'].endswith(before)
assert path.read_bytes()==source
if source!=s.encode():
 p=path.with_suffix('.part115');p.write_bytes(s.encode());assert path.read_bytes()==source;p.replace(path)
print([(k,read(path)[k].index(x))for k,_,x in links])

