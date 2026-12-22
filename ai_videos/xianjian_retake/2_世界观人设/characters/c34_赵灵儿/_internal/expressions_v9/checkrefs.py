from publish import *
import re
raw=(c.parent/'_internal/request_log.md').read_text(encoding='utf8')
events=[json.loads(v) for v in re.findall(r'```json\n(.*?)\n```',raw,re.S) if 'expressions_v9' in v]
for i,f in enumerate(images()):
 e=[v for v in events if Path(v['target'])==f]
 assert e[0]['event']=='request'
 k=looks[i][0]
 expected=[sha(originals[k])] if k else [sha(f)for f in originals.values()]
 assert [v['sha256'] for v in e[0]['request']['references']]==expected
 print(f.stem,k if k else list(originals),e[-1]['event'])
 if 'final' in sys.argv:
  assert e[-1]['event']=='result' and e[-1]['request_id']==e[0]['request_id'] and e[-1]['response']['returncode']==0 
  with Image.open(f) as im:
   assert im.width==im.height and im.width>=1024
   im.verify()
