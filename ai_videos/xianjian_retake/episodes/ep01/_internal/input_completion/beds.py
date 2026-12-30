from base import *
mapping=read(w/'mapping.json')
revisions={}
for k in ['s1','s23','s25','s36','s50','s30']:
 loc=Path(assets[next(iter(mapping[k].values()))[-1]]['path']).parent
 revisions[k]=read(loc/'projection.json')
 for r in revisions[k]:
  if k=='s30' and r['id']!='st1':
   r.update(eye=.8,dist=6.35,lens=34.5+r['num']*.52)
   for j,a in enumerate(r['actors']):
    a['x']=r['cx']+(-.85 if j==0 and len(r['actors'])>1 else .69)
  if k=='s1' and not any(a['pose']=='lying' for a in r['actors']):continue
  if k not in ['s1','s50'] and not any(a['pose']=='lying' for a in r['actors']):continue
  for a in r['actors']:
   f=1280*r['lens']/36/(r['dist']+a['y'])
   if a['pose']=='lying':
    a['h']=1.55 if k=='s1' else 1.03
    a['x']=round(r['cx']+((635 if k=='s1' else 1085)-640)/f,3)
    a['face']='右前' if k=='s1' else '左前'
   else:
    screen=908 if k=='s1' else (1095 if a['name']=='李大娘' else 832)
    a['x']=round(r['cx']+(screen-640)/f,3)
    a['face']='左前' if k=='s1' or a['name']=='李大娘' else '右前'
save(w/'beds.json',revisions)
def emit(old,new):
 s=(w/old).read_text('utf-8-sig').replace('layouts_v2','layouts_v3').replace('camera_refs_v2','camera_refs_v3').replace('frame_v2.js','frame_v3.js').replace('revised.json','beds.json')
 (w/new).write_text(s,'utf8')
emit('layout_v2.py','layout_v3.py');emit('frames_v2.py','frames_v3.py')
p=w/'frame_v3.js'
s=(w/'frame_v2.js').read_text('utf-8-sig').replace("box(-20,25,95,22,a.color+'b0',9);dot(a,-27,30,10)","box(-33,2,76,14,a.color+'b0',6);dot(a,-42,7,8)")
p.write_text(s,'utf8')
p=w/'revise3.py'
s=(w/'revise.py').read_text('utf-8-sig').replace('frames_v2','frames_v3').replace('_v2','_v3').replace('二版','三版').replace('revised.json','beds.json')
p.write_text(s,'utf8')

