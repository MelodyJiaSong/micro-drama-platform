import sys,json,os,hashlib,traceback
from pathlib import Path
from PIL import Image
import numpy as np
from tools import asset_registry as ar
from tools import environment_review as er
from collections import Counter
base=Path(sys.argv[1]);owner=Path('ai_videos/xianjian_retake').resolve();root=Path.cwd()
reg=ar.Registry.model_validate_json((owner/ar.CATALOG).read_bytes())
tree=ar.SpatialCatalog.model_validate_json((owner/ar.SPACES).read_bytes())
try:
 tree.validate_assets(reg)
 stage='verified'
except Exception as e:stage=str(e)
table={a.id:a for a in reg.assets}
for f,n in [('shuiyue_hallway','hallway01'),('shuiyue_after_hallway','afterhall01')]:
 d=base/'review'/n
 kit=json.loads((base/'kits'/(f+'.json')).read_bytes());i=kit['instance'];s=kit['space']
 card=next(v for v in reg.environments.values() if v.instance=='shuiyue' and v.area=='hallway').select(i)
 data={'registry':stage,'tree':tree.nodes[s].model_dump(mode='json'),'gaps':tree.gaps(s,i),'card':card.model_dump(mode='json'),'cardGaps':card.gaps(),'passages':[p.model_dump(mode='json') for p in tree.passages if s in (p.start,p.end)],'verify':{},'luma':{}}
 for k,ref in {**card.views,'project':card.blender,'layout':card.layout}.items():
  item=table[ref.id]
  target=kit[k] if k in ['project','layout'] else kit['cameras']['hallway']['views'][k]
  try:ar.verify_file(root,item);a='ok'
  except Exception as e:a=str(e)
  data['verify'][k]=[a,item.path==target['path'],item.sha256==target['sha256'],item.version,item.id]
 for k in ['views','comparisons']:
  for key,info in kit['cameras']['hallway'][k].items():
   im=np.asarray(Image.open(info['path']).convert('RGB')).astype('float32');y=im@np.array([.2126,.7152,.0722])
   data['luma'][k+key]=[list(im.shape[:2]),[round(x,2) for x in np.percentile(y,[1,5,50,95,99])],round(float((y<4).mean()),5),round(float((y>251).mean()),5)]
 data['levels']={}
 for k,v in json.loads(Path(kit['levels']['path']).read_bytes())['levels'].items():
  path=Path(v['file']);data['levels'][k]=[str(path),path.stat().st_size,hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),str(v)[:480]]
 survey=json.loads(Path(kit['measurements']['survey']['path']).read_bytes())
 data['grid']={y:[int(e[0]) for e in survey['seen'] if e[1]==y and 104<=e[0]<=118] for y in (79,74,69,68,65)}
 data['grid_source']=survey['checkpoint']
 data['grid_eval']=json.loads(Path(kit['measurements']['evaluation']['path']).read_bytes())
 data['align']=[]
 for entry in kit['footage']:
  record=json.loads(Path(entry['alignment']['path']).read_bytes());source=Path(record['source']['path'])
  data['align'].append([record['matches'][0],str(source),source.is_file() and hashlib.file_digest(source.open('rb'),'sha256').hexdigest()==record['source']['sha256']])
 (d/'schema.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf-8')
 print(n,stage,data['gaps'],data['cardGaps'],data['verify'],data['grid'],data['align'])
