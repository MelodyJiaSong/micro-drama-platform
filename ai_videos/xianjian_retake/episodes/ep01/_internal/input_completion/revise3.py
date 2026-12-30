from catalog import *
from extended import cast,info
from frames_v3 import target
def characters():
 for i,(_,desc,*_) in enumerate(cast):
  name,_,cid,f=info(i)
  pid=cid+'_extra-01'
  if not (f/'portrait.png').exists():continue
  if pid not in packs:
   p=dict(id=pid,character=name,characterId=cid,stage='番外补选',costume=desc,version='extra-01',portrait=None,views=None,voice=None,status='pending')
   packs[pid]=p;reg['packages'].append(p)
  p=packs[pid]
  if p['status']=='current':continue
  for slot,filename in [('portrait','portrait.png'),('views','views.png'),('voice','voice/sample_s1.wav')]:
   file=f/filename
   if file.exists() and not p.get(slot):
    p[slot]=add(file,pid+'_'+slot,slot,cid,name+' · '+slot,kind='audio' if slot=='voice' else 'image',status='source',sources=[p['portrait']] if slot=='views' else [],variant=p['version'],character=name)
 for p in packs.values():
  if p['status']=='pending' and p.get('voice'):publish(p)
def revise(k,mapping):
 scene=scenes[k];loc=w/'layouts_v3'/k;rows=read(loc/'projection.json')
 if not all(a['pid'] in packs for r in rows for a in r['actors']):return
 if mapping[k][rows[0]['id']][-1].endswith('_v3'):return
 geo=add(loc/'layout.blend',k+'_layout_v3','geometry',k,scene['title']+' · 布景机位三版','镜头','geometry','source')
 for row,pick in zip(rows,scene['shots'],strict=True):
  st=row['id'];sid=row['key'];prefix=k+'_'+st;assert st==pick['id']
  folder=target(k,row)
  old=[assets[q] for q in mapping[k][st]]
  origin=ref(paths[row['source']])
  out=[]
  for i,(slot,filename) in enumerate([('plate','plate.jpg'),('overhead','overhead.png'),('blocking','blocking.jpg')]):
   orig=old[i];filename=folder/filename
   if sha(filename)==orig['sha256'] and slot=='plate':
    out.append(ref(orig));continue
   if slot!='plate':
    orig['status']='retired';owners.pop(orig['sha256'],None)
   elif orig['id'].startswith(prefix+'_plate') and sum(g[0]==orig['id'] for map0 in mapping.values() for g in map0.values())==1:
    orig['status']='retired';owners.pop(orig['sha256'],None)
   out.append(add(filename,prefix+'_'+slot+'_v3',slot,orig['subject'],orig['title']+' · 三版',orig['category'],sources=([origin,geo],[geo],out)[i],shot=orig.get('shot')))
  mapping[k][st]=[q['id'] for q in out+[geo]]
  pick['references']=out+[q for q in pick['references'] if assets[q['id']]['category']=='道具']
  pick['characterPackages']={a['name']:a['pid'] for a in row['actors']}
  for name in pick['speakers']:
   if name not in pick['characterPackages']:pick['characterPackages'][name]=next(p['id'] for p in packs.values() if p['character']==name)
  pick['unresolved']=[]
if __name__=='__main__':
 previous=sha(regpath);before=sha(sel);mapping=read(w/'mapping.json')
 characters()
 if 'layouts' in sys.argv:
  for k in read(w/'beds.json'):revise(k,mapping)
 Registry.model_validate(reg)
 assert previous==sha(regpath) and before==sha(sel)
 print(len(packs),collections.Counter(p['status'] for p in packs.values()),len(assets))
 if 'write' in sys.argv:
  save(regpath,reg);save(sel,doc);save(w/'mapping.json',mapping)


