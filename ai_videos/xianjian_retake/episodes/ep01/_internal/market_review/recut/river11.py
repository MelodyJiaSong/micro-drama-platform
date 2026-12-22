from context9 import *
from submit6 import pr
import copy,math
run11=rd/'finish';run11.mkdir(exist_ok=True);prev11=rd/'tenth'
book=read(ep/'previews/ep02_arc_v4/audio_preview.json')
cut11=read(prev11/'edit.json')
ref11={}
for j in (3,4):
 spec=read(ep/f'previews/ep02_arc_v{j}/audio_preview.json')
 for k in spec['items']:
  if k['chapter']in ('s18','s22') and int(k['shot'][2:])<12:
   for z in k['referencePacks'][0]['images']:
    path=z['path'];key=Path(path).name.split('_')[0].split('.')[0]
    ref11[key+'v'+str(j)]=path
for j in [8,9,13,23,26,41,48,56]:
 f=next((drama/'2_世界观人设/background/yuhang').glob('bg%d_*'%j))
 ref11['bg'+str(j)]=rel(f/(f.name+'.png'))
if __name__=='__main__':
 print('prepared',stamp(),flush=True)
 if not(run11/'models.json').exists():save(run11/'models.json',invoke('GET /v1/models',dict(purpose='第二集码头和香兰报急两场 720p 正式视频，核对服务可用性'),lambda:MediaClient().request('GET','/v1/models',timeout=25)))
 assert next(m for m in read(run11/'models.json')['models']if m['id']=='jimeng_video')['available']
 reg0=read(reg)
 pairs=[];seen=set()
 for s,path in ref11.items():
  f=root/path;h=finger(f);print(s,h[:7],h in reg0['review'],reg0['assets'].get(path,{}).get('bindings'),flush=True)
  if h not in seen:seen.add(h);pairs.append((s,f))
 print(panel(pairs,rd/'r11ref_',312,190,4,30))
 print([str(x) for x in [pp,reg,w7]])
