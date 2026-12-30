from base import *
p=d/'_internal/environment_surveys.json';proof=read(p)
F=art/'_internal/stages/field685/routes'
def pick(tag,i,j):
 f=F/tag/str(i)/f'{j}.png'
 return dict(path=f.as_posix(),sha256=sha(f),label=f'复走 {i+1} · {tag} · 操作 {j}')
for k,v in proof.items():
 tag,name=k.split('/')
 pair=dict(lower=[11,22],loft=[23,37],west=[26,30],middle=[31,32],hall=[51,52],bed=[26,27],drealm=[1,1]).get(name)
 if pair:
  group='boot' if name in ('bed','drealm') else 'rooms'
  if tag.endswith('after'):
   v['note']+=' 对照为战前客栈，战后移位取自剧本。'
  v['files']=[pick(group,i,j) for i,j in enumerate(pair)]+v['files'][2:]
 if tag=='tower':
  v['files']=[pick('forbidden',0,152),pick('forbidden',1,155)]+v['files'][2:]
 if tag=='shuiyue_after':v['note']+=' 灯台倒伏和跪垫移位属改编。'
 if name=='drealm':v['note']+=' 重走开局只用于确认梦境切入，无法由黑背景推回空间。'
 if name in ('middle','west','lower'):v['note']+=' 仅取客栈同区参考，房间编号尚未逐门证实。'
save(p,proof)
for k,v in proof.items():
 for x in v['files']:assert sha(Path(x['path']))==x['sha256']
print(len(proof),sum(1 for v in proof.values() if v['files'][0]['sha256']==v['files'][1]['sha256']))
