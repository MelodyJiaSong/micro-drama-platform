import json,sys,hashlib
from pathlib import Path
from tools import asset_registry as ar
base=Path(sys.argv[1])
for rule,model in [('drama-assets',ar.Registry),('environment-spaces',ar.SpatialCatalog)]:
 d=json.loads(Path('tools/schemas/'+rule+'.schema.json').read_bytes())
 print(rule,d.pop('$schema',None), d==model.model_json_schema())
print('本轮原片比对')
import cv2,numpy as np
cv2.setNumThreads(1)
def read(p):return json.loads(Path(p).read_bytes())
stats=[]
for i in ['000','014']:
 j=read(base/'film/frames'/('ep04_promise09_'+i+'.json'))
 image=cv2.imdecode(np.fromfile(j['image']['path'],dtype=np.uint8),1)
 v=Path(j['source']['path'])
 assert v.is_file() and hashlib.file_digest(v.open('rb'),'sha256').hexdigest()==j['source']['sha256']
 cap=cv2.VideoCapture(str(v))
 frame=j['matches'][0]['frame']
 cap.set(cv2.CAP_PROP_POS_FRAMES,frame)
 ok,a=cap.read()
 assert ok
 item=(v.as_posix(),j['source']['sha256'],frame,a.shape,cap.get(cv2.CAP_PROP_FPS),cap.get(cv2.CAP_PROP_FRAME_COUNT),round(np.abs(image.astype('float64')-a).mean(),6))
 cap.release()
 print(item);stats.append(item)
for n in ['palace01','afterpalace01']:(base/'review'/n/'filmcheck.txt').write_text('\n'.join(map(str,stats)),encoding='utf8')