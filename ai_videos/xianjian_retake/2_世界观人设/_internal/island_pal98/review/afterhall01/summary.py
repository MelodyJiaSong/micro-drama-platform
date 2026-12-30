import sys,json,math,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
base=d.parents[1]
i='shuiyue' if d.name=='hallway01' else 'shuiyue_after'
read=lambda p:json.loads(p.read_bytes())
data=read(d/'schema.json');r=read(d/'retest.json');c=read(d/'independent.json');kit=read(base/'kits'/(i+'_hallway.json'))
print(i,r['hash'],r['hash']==c['sha256']==kit['project']['sha256'],c['tone'],c['lights'],c['libs'],len(c['unpacked']),c['textures'])
print('active',r['examples'],r['locations'])
print('excluded',r['tree'][:3],'rig',r['rig'],'windows',r['window'])
for x,v in r['motion'].items():print(x,{k:t for k,t in v.items() if k!='surface'})
for k,v in r['actors'].items():
 if '替身' not in k:continue
 lo=[min(q[0][axis] for q in v.values()) for axis in range(3)];hi=[max(q[1][axis] for q in v.values()) for axis in range(3)]
 print('actor',k,len(v),lo,hi,round(hi[2]-lo[2],4))
for w in ('0','1','4.4','5.35','8.96'):
 print(w,c['sections'][w]['1.2'][0],c['sections'][w]['up'][2][-1])
print('aim max',max(v['lookError'] for v in c['views'].values()))
for k,v in c['materials'].items():
 if '朱绒' in k: print(k,v)
print(data['card']['materials'],data['card']['master'])
for k,v in read(Path(kit['levels']['path']))['levels'].items():
 print('Level',k,v['bytes']==data['levels'][k][1],v['sha256']==data['levels'][k][2])
print('Grid',data['grid'],data['grid_source'])
print('Practice sight',[(k,v['sight'][2][1],v['sight'][3][1]) for k,v in c['views'].items() if k in ['front','reverse','side','wide']])
print('Disturbances',[(key,values[0]) for key,values in read(d/'corridor-objects.json').items() if any(t in key for t in ['落叶','踩踏','鞋印','足印','足迹','泥印','断叶','枯叶','残叶'])][:4])
print('Luma',data['luma']['views正向'],data['luma']['views反向'],data['luma']['comparisons正向'])
