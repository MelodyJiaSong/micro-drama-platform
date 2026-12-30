from pathlib import Path
import hashlib,json,sys,os
mine=Path(os.environ['REVIEW_DIR'])
root=mine.parent.parent
proj=root.parents[2]
rel=lambda p:Path(p).resolve().relative_to(Path.cwd()).as_posix()
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
write=lambda name,obj:(mine/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
kitpath=root/'kits/v2'/f"{os.environ['KIT_NAME']}.json"
from PIL import Image
k=read(kitpath)
assert k['instance']==k['space']=='mercy' and k['checkpoint']==read(mine/'ticket.json')['checkpoint']
def refs(k,name=''):
 if type(k)==dict:
  if 'path' in k and 'sha256' in k:
   yield name,k
  else:
   for key,v in k.items():yield from refs(v,name+'.'+key)
inputs=[]
for key,ref in refs(k):
 p=Path(ref['path'])
 r={'key':key,**ref,'actual':sha(p) if p.is_file() else None,'size':p.stat().st_size if p.is_file() else None}
 if p.suffix in {'.jpg','.png'} and p.is_file():
  with Image.open(p) as im:
   r['pixels']=list(im.size)
   im.verify()
 print(key,r['size'],r.get('pixels',''),r['actual']==r['sha256'])
 inputs.append(r)
result={'kit':rel(kitpath),'sha256':sha(kitpath),'files':inputs}
if '--compare' in sys.argv:assert read(mine/'inputs.json')==result
else:write('inputs.json',result)
print('unique',len(set(r['actual'] for r in inputs)))
for row in inputs:
 if row['path'].endswith('.json'):
  content=read(row['path'])
  print(row['key'],[(key,len(val) if isinstance(val,(list,dict)) else str(val)[:100]) for key,val in content.items()][:38])

