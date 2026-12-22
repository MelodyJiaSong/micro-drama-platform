from casting import *
from PIL import Image
import re
import collections
def receipts():
 t=(chars/'_internal/request_log.md').read_text(encoding='utf8')
 history=collections.defaultdict(list)
 for match in re.finditer(r'\x60\x60\x60json\s*\n(.*?)\n\x60\x60\x60',t,re.S):
  s=match[1]
  if 'G001' not in s or 'v6' not in s:continue
  d=json.loads(s)
  if d.get('provider')=='codex_imagegen' and 'target'in d and dest in Path(d['target']).parents:
   history[Path(d['target'])].append(d)
 return history
def check(f,entries):
 evt=[d for d in entries[f]if d['event']=='request']
 ans=[d for d in entries[f]if d['event']=='result' and d['response'].get('returncode')==0]
 assert len(ans)==1 and ans[0]['request_id']in[x['request_id']for x in evt],(f,[(k['event'],k.get('response',{}).get('returncode'))for k in entries[f]])
 result=ans[0]
 with Image.open(f) as pic:
  w,h=pic.size; assert pic.format=='PNG' and w>=900 and .72<=w/h<=.86,(f,pic.size)
  pic.verify()
 digest=sha(f)
 assert not result['response'].get('sha256') or digest==result['response']['sha256']
 return dict(file=rel(f),sha256=digest,request_id=result['request_id'],size=[w,h])
if __name__=='__main__':
 events=receipts()
 for f in sorted(events):
  print(f.name,' '.join(str(e['event']) for e in events[f]),end=' ')
  if f.exists():
   print(Image.open(f).size,flush=True)
   if not (base/(f.stem+'.jpg')).exists():
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(f),'-vf','scale=512:-2:flags=lanczos','-frames:v','1','-q:v','2',str(base/(f.stem+'.jpg'))],check=True)
  else:print('...')

