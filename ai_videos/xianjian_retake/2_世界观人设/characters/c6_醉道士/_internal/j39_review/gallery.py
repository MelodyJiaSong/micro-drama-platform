from pathlib import Path
import hashlib,json,zipfile,shutil
from PIL import Image
out=Path(__file__).resolve().parent
base=out.parents[2]/'_internal/casting/G003'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=base/'index.json';prev=out/'before.json'
if not prev.exists():shutil.copy2(old,prev)
idx=json.loads(prev.read_text('utf-8-sig'));assert idx['edition']=='v4'and len(idx['roles'])==1
role=idx['roles'][0];idx['edition']='v5';folder=base/idx['edition'];folder.mkdir(exist_ok=True)
alts=[
('笑眼藏锋','青灰旧袍，细髭尖须。讨酒时眼角有笑，最接近 J39。'),
('两鬓微霜','灰发多了些，眉眼温厚。讨酒时仰脸抬眉，像个老顽童。'),
('剑师敛笑','深灰袍，束发利落。收起笑时眉峰压低，目光最锐。'),
('散发醉意','发丝松散，胡须稍长。笑得开怀，静下来还有几分醉意。'),
('银发长须','白发束髻，浅麻旧袍。气色温润，笑起来却像个孩子。'),
('披发游侠','墨青袍、短披肩，长发过肩。笑时洒脱，敛目时最有侠气。')]
options=[]
for num,(trait,note)in enumerate(alts,41):
 f=out/('J39'+chr(65+num-41)+'.png')
 with Image.open(f)as img:assert img.width>1440 and 1.75<=img.width/img.height<=2.25;img.verify()
 code='J'+str(num);target=folder/(code+'.png')
 if not target.exists():shutil.copy2(f,target)
 assert sha(f)==sha(target)
 options.append(dict(code=code,trait=trait,note=note,sha256=sha(f)))
for opt in role['options']:
 f=base/'v4'/(opt['code']+'.png');dst=folder/f.name
 assert sha(f)==opt['sha256']
 if not dst.exists():shutil.copy2(f,dst)
 assert sha(dst)==sha(f)
role['options']=options+sorted(role['options'],key=lambda x:x['code']!='J39')
role['caption']='J41–J46 是以 J39 为底的六版多视图。每张左边看正、侧、背，右边看四种神态。点开大图可并排比较，J39 原照排在六版之后。'
for p,opts in [(folder/'G003-cast.zip',role['options']),(out/'J41-J46.zip',options)]:
 with zipfile.ZipFile(p,'w')as arc:
  for op in opts:
   fname=op['code']+'.png';arc.write(folder/fname,arcname=fname)
 with zipfile.ZipFile(p)as arc:assert len(arc.namelist())==len(opts) and not arc.testzip()
assert sha(old)==sha(prev)
tmp=old.with_suffix('.candidate');tmp.write_text(json.dumps(idx,ensure_ascii=False,indent=2)+'\n',encoding='utf8');tmp.replace(old)
print(len(role['options']),folder)

