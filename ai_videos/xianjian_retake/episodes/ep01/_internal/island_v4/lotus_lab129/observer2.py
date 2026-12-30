from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.parent/'lotus_take128'))
from units import *
import shutil,cv2,numpy as np
from tools.review_codex import task_permissions,session_from_log
from PIL import Image
L=I/'lotus_lab129';N=E/'previews/ep03_lotus_lab129';data=read(N/'preview.json')
p=Path('.audit/adhoc_agents/2026-12-27','lotus129-'+sha(N/'preview.json')[:10]).resolve()
p.mkdir(exist_ok=True,parents=True);log=p/'events.jsonl';out=p/'result.txt'
if not (p/'dispatch.json').exists():
 args,evidence=task_permissions(Path.cwd(),p,p)
 images=[];c=cv2.VideoCapture(data['video'])
 for i in range(4):
  group=[]
  for j in range(i*20,(i+1)*20):
   n=round(24*data['seedance']['groups'][j]['shots'][0]['referenceTime'])
   while c.get(1)<n:assert c.grab()
   ok,fr=c.read();assert ok
   v=cv2.resize(fr,(384,216),interpolation=cv2.INTER_AREA)
   cv2.putText(v,str(j+1),(7,21),0,.52,(0,0,0),3,16);cv2.putText(v,str(j+1),(7,21),0,.52,(255,255,255),1,16)
   group.append(v)
  f=p/f'frame{i}.jpg'
  cv2.imwrite(str(f),np.vstack([np.hstack(group[q:q+4]) for q in range(0,20,4)]));images.append(f)
 c.release()
 g=data['seedance']['groups'][19]
 for k in [g['inputs'][0],g['alternatives'][0]['inputs'][-2],g['alternatives'][1]['inputs'][0]]:
  f=p/f'input{len(images)}.png'
  shutil.copyfile(k['path'],f);images.append(f)
 text='只看附图，独立冷眼检查，不能查文件或调用工具。前四张为完整预演按时间顺序的80幅取样。先从观众角度用自己的话复述发展，有什么读不懂的地方。再看第19、20、21镜，描述人物在做什么、关注哪里、支撑物与反应是否连得上。最后三幅是专供第20镜的环境试验，A用图5提供环境外观，B用图5和图6，C只用图7。请点出每组可能看见什么、危险点、是否存在阻止试拍此镜的确定冲突。图6仅为空间定位。不作已看动态或听过声音的声明。中文450字以内。以下为第20镜拍摄文字，另请看一次表演是否衔接，三组差异只在参考。'+Path(g['promptPath']).read_text('utf8')
 write(p/'dispatch.json',dict(when=utc(),source=sha(N/'preview.json'),permissions=evidence,prompt=text,images={q.name:sha(q)for q in images}))
 with log.open('xb')as events,(p/'stderr.txt').open('xb')as err:
  cmd=[shutil.which('codex.cmd')or 'codex','exec',*args,'--skip-git-repo-check','--json','--output-last-message',str(out)]
  proc=sp.run(cmd+[v for x in images for v in ('-i',str(x))]+['-'],input=text.encode('utf8'),cwd=p,stdout=events,stderr=err,timeout=480)
if out.exists():
 rec=dict(source=read(p/'dispatch.json')['source'],session=session_from_log(log.read_text('utf8')),conclusion=out.read_text('utf8'))
 write(L/'observer.json',rec); print(rec['conclusion'])
else:print(log.read_text('utf8')[-199:],(p/'stderr.txt').read_text('utf8')[-199:])