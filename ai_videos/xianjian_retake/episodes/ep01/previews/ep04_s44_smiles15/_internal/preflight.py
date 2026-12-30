import json,hashlib,re
from pathlib import Path
z=Path(__file__).resolve().parent.relative_to(Path.cwd())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
src=z.parent/'preview.json'
plan=json.loads(src.read_bytes())['seedance']
before=json.loads((z.parents[1]/'ep04_s44_color12/preview.json').read_bytes())['seedance']
cast=['李逍遥','赵灵儿','姥姥'];expected=['012','2','10','2','1','2','0','012']
for n,(group,prior,keys) in enumerate(zip(plan['groups'],before['groups'],expected,strict=True),1):
 prompt=Path(group['promptPath']).read_text('utf8')
 refs=group['inputs'];imgs=[r for r in refs if r['kind']=='image']
 assert [r['sha256'] for r in refs if r['kind']=='audio']==[r['sha256'] for r in prior['inputs'] if r['kind']=='audio']
 assert imgs[0]['sha256']==prior['inputs'][0]['sha256'] and imgs[1]['sha256']==prior['inputs'][1]['sha256']
 assert imgs[2]['sha256']==sha(z/f'stage{n}.png')
 assert len(imgs)==3+2*len(keys)+(n in (3,5))<=9
 assert [r['tag'] for r in refs]==re.findall(r'@(?:图片|音频)\d+',prompt)
 for j,key in enumerate(keys):
  view,face=imgs[3+2*j:5+2*j]
  who=cast[int(key)]
  assert view['role'].startswith(who) and face['role'].startswith(who)
  assert face['sha256']==sha(z/'cast'/(['xiaoyao','LY45','laolao'][int(key)]+'_faces.png'))
  if key=='1':assert view['sha256']==sha(z/'cast/linger_views.png')
 if n in (3,5):assert imgs[-1]['sha256']=='df5a005ff6b0332686612c329ca83c430a447744918371f7b78a9b028c8f0ecd'
 print(n,len(imgs),len(refs)-len(imgs))
if __name__=='__main__' and __import__('sys').argv[-1]=='publish':
 f=z.parents[2]/'_internal/scene_reviews/s44/shot_inputs.json'
 link=json.loads(f.read_bytes());assert 'faces14' in link['source']
 link.update(requireSchema=True,source=src.as_posix(),sha256=sha(src))
 tmp=f.with_suffix('.13tmp');tmp.write_text(json.dumps(link,indent=2)+'\n','utf8');tmp.replace(f)
