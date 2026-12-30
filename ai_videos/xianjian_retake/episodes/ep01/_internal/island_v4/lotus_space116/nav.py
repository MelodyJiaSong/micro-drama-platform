from compose import *
import re
path=E.parents[1]/'2_世界观人设/_internal/review_navigation.json'
raw=path.read_bytes();s=raw.decode('utf8');orig=json.loads(s)['scenePreviews']
if not (L/'navbefore.json').exists():(L/'navbefore.json').write_bytes(raw)
new=dict(id='s34-s36',title='荷叶水阵 · 95 镜机位与俯视图',part='ep03',path=V.as_posix(),audio=False)
if new not in orig:
 assert all(it['id']!=new['id'] and new['path']!=it['path']for it in orig)
 pos=s.index('ep03_lotus114',s.index('"scenePreviews"'))
 start=list(re.finditer(r'^    \{\r?$',s[:pos],re.M))[-1].start()
 ins='    '+json.dumps(new,ensure_ascii=False,indent=2).replace('\n','\n    ')+',\n'
 after=s[:start]+(ins.replace('\n','\r\n')if '\r\n'in s else ins)+s[start:]
 assert [t for t in json.loads(after)['scenePreviews'] if t!=new]==orig
 tmp=path.with_suffix('.p116');tmp.write_bytes(after.encode());assert raw==path.read_bytes();tmp.replace(path)
print(read(path)['scenePreviews'].index(new))